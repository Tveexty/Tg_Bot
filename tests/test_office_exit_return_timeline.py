from __future__ import annotations

from datetime import datetime, time
import hashlib
import hmac
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

# Load stdlib shims so real Database & services run in minimal system Python
import tests.test_profile_stats  # noqa: F401

from config import Settings
from database import Database
from keyboards import main_menu_keyboard
from services.html_report import build_romanian_html_report
from services.reports import ReportService
from services.timesheet_service import TimesheetService, build_workday_timeline

try:
    import aiohttp.test_utils  # noqa: F401
    HAS_REAL_AIOHTTP = True
except (ImportError, ModuleNotFoundError):
    HAS_REAL_AIOHTTP = False

try:
    from openpyxl import load_workbook
    HAS_OPENPYXL = True
except (ImportError, ModuleNotFoundError):
    HAS_OPENPYXL = False


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_TIMELINE",
        admin_ids=frozenset({9990001}),
        work_start=time(9, 0),
        work_end=time(18, 0),
        timezone_name="Europe/Chisinau",
        tz=tz,
        db_path=db_path,
        lunch_free_minutes=30,
        reminder_grace_minutes=10,
        reminder_check_interval_seconds=60,
        port=8080,
        webhook_base_url="https://time.crowe.example",
        standard_work_hours=8.0,
        admin_web_password="test-secret-password",
        gemini_api_key="",
        allowed_public_hosts=frozenset({"time.crowe.example"}),
        company_name="Crowe",
        portal_api_key="portal-test-key",
        extra_departments_json="",
    )


def _make_init_data(bot_token: str, telegram_id: int, first_name: str = "Test") -> str:
    user_json = json.dumps(
        {"id": telegram_id, "first_name": first_name, "language_code": "ru"},
        separators=(",", ":"),
    )
    pairs = {
        "auth_date": str(int(datetime.now().timestamp())),
        "query_id": "AAH_test_query",
        "user": user_json,
    }
    data_check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    sig = hmac.new(secret_key, data_check.encode("utf-8"), hashlib.sha256).hexdigest()
    pairs["hash"] = sig
    return urlencode(pairs)


def _dump_workbook_text(xlsx_bytes: bytes) -> str:
    wb = load_workbook(io.BytesIO(xlsx_bytes), data_only=True)
    parts: list[str] = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if val is not None:
                    parts.append(str(val))
    return "\n".join(parts)


class _FakeBot:
    async def send_message(self, *args, **kwargs) -> None:
        return None


class OfficeExitReturnTimelineTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "timeline_test.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.tz = self.settings.tz
        self.ts_service = TimesheetService(self.db, self.settings)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    async def _seed_user(self, tg_id: int, name: str, lang: str = "ru"):
        return await self.db.register_user(
            telegram_id=tg_id,
            full_name=name,
            department_key="legal",
            position_key="lawyer",
            language=lang,
            registered_date="2026-01-05",
        )

    def test_main_menu_keyboard_shows_return_button_only_with_open_exit(self) -> None:
        for lang in ("ru", "ro", "en"):
            kb_closed = main_menu_keyboard(
                is_admin=False,
                lang=lang,
                webapp_url="https://example.com/app",
                has_open_exit=False,
            )
            cbs_closed = [getattr(b, "callback_data", None) for r in kb_closed.inline_keyboard for b in r]
            self.assertEqual(len(cbs_closed), 2)
            self.assertNotIn("ex:return", cbs_closed)

            kb_open = main_menu_keyboard(
                is_admin=False,
                lang=lang,
                webapp_url="https://example.com/app",
                has_open_exit=True,
            )
            cbs_open = [getattr(b, "callback_data", None) for r in kb_open.inline_keyboard for b in r]
            self.assertEqual(cbs_open[0], "ex:return")
            self.assertEqual(len(cbs_open), 3)

    async def test_business_exit_and_return_full_timeline_and_reports(self) -> None:
        user = await self._seed_user(5001, "Maria Timeline", lang="ru")
        day_str = "2026-12-21"
        t_start = datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        t_exit = datetime(2026, 12, 21, 11, 15, tzinfo=self.tz)
        t_ret = datetime(2026, 12, 21, 12, 30, tzinfo=self.tz)
        t_now = datetime(2026, 12, 21, 14, 0, tzinfo=self.tz)

        await self.db.record_arrival(user.id, day_str, arrival_time="09:00", marked_by="self", now=t_start)
        await self.db.create_office_exit(
            user.id,
            work_date=day_str,
            reason_type="business",
            start_time=t_exit.isoformat(),
            end_time=None,
            comment="Банк",
            will_return=True,
            after_exit_mode="return",
            now=t_exit,
        )

        # While still stepped out
        with patch.object(Settings, "now", return_value=datetime(2026, 12, 21, 11, 40, tzinfo=self.tz)):
            rd_open = await self.ts_service.resolve_user_day(user.id, day_str)
            tl_open = build_workday_timeline(rd_open, self.settings, today_str=day_str, now_hm="11:40", lang="ru")
            self.assertTrue(tl_open["has_exit_return"])
            self.assertEqual(tl_open["intervals_display"], "09:00–11:15 (вне офиса)")
            self.assertEqual(tl_open["timeline_display"], "Старт 09:00 → Выход 11:15 (вне офиса)")

        # Return to office at 12:30
        closed = await self.db.close_open_office_exit(user.id, now=t_ret)
        self.assertIsNotNone(closed.returned_at)
        self.assertEqual(closed.duration_minutes, 75)

        with patch.object(Settings, "now", return_value=t_now):
            rd = await self.ts_service.resolve_user_day(user.id, day_str)
            self.assertEqual(rd.worked_minutes, 480)  # business exit => 0h deducted
            tl_ru = build_workday_timeline(rd, self.settings, today_str=day_str, now_hm="14:00", lang="ru")
            self.assertEqual(tl_ru["intervals_display"], "09:00–11:15; 12:30–...")
            self.assertEqual(tl_ru["timeline_display"], "Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе")

            summary = await self.ts_service.build_user_today_summary(user, lang="ru")
            self.assertIn("Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе", summary)

            # Romanian HTML report
            users, dates, matrix, leaves, exits = await self.ts_service.resolve_period(day_str, day_str)
            html_str = build_romanian_html_report(
                start_date=day_str,
                end_date=day_str,
                users=users,
                dates=dates,
                matrix=matrix,
                leaves=leaves,
                exits=exits,
                settings=self.settings,
                now=t_now,
            ).decode("utf-8")
            self.assertIn("Start 09:00 → Ieșire 11:15 → Revenire 12:30 → În lucru", html_str)
            self.assertIn("09:00–11:15; 12:30–...", html_str)
            self.assertIn('"tl":', html_str.replace('"tl":"', '"tl": "'))
            self.assertIn('"wi":"09:00–11:15; 12:30–..."', html_str)

            # Excel reports
            if HAS_OPENPYXL:
                brief_txt = _dump_workbook_text(
                    await self.ts_service.generate_brief_timesheet_excel(day_str, day_str, lang="ru")
                )
                self.assertIn("09:00–11:15; 12:30–...", brief_txt)

                det_txt = _dump_workbook_text(
                    await self.ts_service.generate_detailed_hourly_excel(day_str, day_str, lang="ru")
                )
                self.assertIn("09:00–11:15; 12:30–...", det_txt)
                self.assertIn("Старт 09:00 → Выход 11:15 → Возврат 12:30", det_txt)

    async def test_personal_exit_return_and_departure_plus_multiple_exits(self) -> None:
        u1 = await self._seed_user(5002, "Victor Personal")
        u2 = await self._seed_user(5003, "Alex Multi")
        day_str = "2026-12-21"

        # Personal exit 11:00 -> return 12:00 (open: 8h - 1h = 7h; closed at 18:00: 9h - 1h = 8h)
        await self.db.record_arrival(u1.id, day_str, arrival_time="09:00", marked_by="self", now=datetime(2026, 12, 21, 9, 0, tzinfo=self.tz))
        await self.db.create_office_exit(
            u1.id,
            work_date=day_str,
            reason_type="personal",
            start_time=datetime(2026, 12, 21, 11, 0, tzinfo=self.tz).isoformat(),
            end_time=None,
            comment="Врач",
            now=datetime(2026, 12, 21, 11, 0, tzinfo=self.tz),
        )
        await self.db.close_open_office_exit(u1.id, now=datetime(2026, 12, 21, 12, 0, tzinfo=self.tz))
        with patch.object(Settings, "now", return_value=datetime(2026, 12, 21, 16, 0, tzinfo=self.tz)):
            rd1_open = await self.ts_service.resolve_user_day(u1.id, day_str)
            self.assertEqual(rd1_open.worked_minutes, 420)  # 8h presumption - 1h personal exit = 7h
            self.assertEqual(rd1_open.deducted_minutes, 60)

        await self.db.record_departure(u1.id, day_str, departure_time="18:00", marked_by="self", now=datetime(2026, 12, 21, 18, 0, tzinfo=self.tz))

        # Multiple exits: 10:30-11:00 and 14:00-14:45
        await self.db.record_arrival(u2.id, day_str, arrival_time="09:00", marked_by="self", now=datetime(2026, 12, 21, 9, 0, tzinfo=self.tz))
        for s_h, s_m, e_h, e_m in ((10, 30, 11, 0), (14, 0, 14, 45)):
            await self.db.create_office_exit(
                u2.id,
                work_date=day_str,
                reason_type="business",
                start_time=datetime(2026, 12, 21, s_h, s_m, tzinfo=self.tz).isoformat(),
                end_time=None,
                comment="Встреча",
                now=datetime(2026, 12, 21, s_h, s_m, tzinfo=self.tz),
            )
            await self.db.close_open_office_exit(u2.id, now=datetime(2026, 12, 21, e_h, e_m, tzinfo=self.tz))

        with patch.object(Settings, "now", return_value=datetime(2026, 12, 21, 16, 0, tzinfo=self.tz)):
            rd1 = await self.ts_service.resolve_user_day(u1.id, day_str)
            self.assertEqual(rd1.worked_minutes, 480)  # 09:00-18:00 (540m) - 60m personal exit = 480m
            self.assertEqual(rd1.deducted_minutes, 60)
            tl1 = build_workday_timeline(rd1, self.settings, today_str=day_str, now_hm="16:00", lang="ru")
            self.assertEqual(tl1["intervals_display"], "09:00–11:00; 12:00–18:00")
            self.assertEqual(tl1["timeline_display"], "Старт 09:00 → Выход 11:00 → Возврат 12:00 → Уход 18:00")

            rd2 = await self.ts_service.resolve_user_day(u2.id, day_str)
            tl2 = build_workday_timeline(rd2, self.settings, today_str=day_str, now_hm="16:00", lang="ru")
            self.assertEqual(tl2["intervals_display"], "09:00–10:30; 11:00–14:00; 14:45–...")
            self.assertEqual(
                tl2["timeline_display"],
                "Старт 09:00 → Выход 10:30 → Возврат 11:00 → Выход 14:00 → Возврат 14:45 → В работе",
            )

    @unittest.skipUnless(HAS_REAL_AIOHTTP, "aiohttp not installed in minimal system Python")
    async def test_webapp_and_admin_api_exit_return_timeline(self) -> None:
        from aiohttp import web
        from aiohttp.test_utils import TestClient, TestServer
        from services.webapp_api import register_webapp_routes

        user = await self._seed_user(5010, "Dina ExitApi")
        init_data = _make_init_data(self.settings.bot_token, user.telegram_id, "Dina")
        day_str = "2026-12-21"
        app = web.Application()
        report_service = ReportService(self.db, self.settings)
        register_webapp_routes(
            app,
            bot=_FakeBot(),
            db=self.db,
            settings=self.settings,
            report_service=report_service,
        )

        await self.db.record_arrival(
            user.id, day_str, arrival_time="09:00", marked_by="self", now=datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        )

        async with TestClient(TestServer(app)) as client:
            with patch.object(Settings, "now", return_value=datetime(2026, 12, 21, 11, 15, tzinfo=self.tz)):
                r_ex = await client.post(
                    "/api/webapp/exit",
                    json={
                        "initData": init_data,
                        "work_date": day_str,
                        "will_return": True,
                        "reason_type": "business",
                        "mode": "log",
                        "comment": "Встреча с клиентом",
                    },
                )
                self.assertEqual(r_ex.status, 200)
                d_ex = await r_ex.json()
                self.assertIsNotNone(d_ex["open_exit"])
                self.assertIn("Выход", d_ex["today"]["timeline_display"])
                exit_id = d_ex["open_exit"]["id"]

            with patch.object(Settings, "now", return_value=datetime(2026, 12, 21, 12, 30, tzinfo=self.tz)):
                r_ret = await client.post(
                    "/api/webapp/exit/return",
                    json={"initData": init_data, "exit_id": exit_id},
                )
                self.assertEqual(r_ret.status, 200)
                d_ret = await r_ret.json()
                self.assertIsNone(d_ret["open_exit"])
                self.assertTrue(d_ret["today"]["has_exit_return"])
                self.assertEqual(d_ret["today"]["office_intervals_display"], "09:00–11:15; 12:30–...")
                self.assertEqual(
                    d_ret["today"]["timeline_display"],
                    "Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе",
                )

                r_adm = await client.get(
                    f"/api/admin/timesheet?start={day_str}&end={day_str}&lang=ru",
                    headers={"X-Admin-Password": self.settings.admin_web_password},
                )
                self.assertEqual(r_adm.status, 200)
                d_adm = await r_adm.json()
                row = next(r for r in d_adm["rows"] if r["user"]["id"] == user.id)
                cell = row["cells"][day_str]
                self.assertTrue(cell["has_exit_return"])
                self.assertEqual(cell["office_intervals_display"], "09:00–11:15; 12:30–...")
                self.assertEqual(cell["timeline_display"], "Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе")


if __name__ == "__main__":
    unittest.main()
