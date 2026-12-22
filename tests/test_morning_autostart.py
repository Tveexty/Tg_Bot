from __future__ import annotations

from datetime import datetime, time, timedelta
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
from keyboards import morning_broadcast_keyboard, morning_late_actions_keyboard, morning_late_eta_keyboard
from services.daily_broadcast_service import (
    auto_start_workday_if_due,
    send_morning_broadcasts_if_due,
)
from services.html_report import build_romanian_html_report
from services.reports import ReportService
from services.timesheet_service import TimesheetService, effective_status_label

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

try:
    from handlers.user import _parse_user_hhmm_or_offset
    HAS_USER_HANDLER = True
except Exception:
    HAS_USER_HANDLER = False


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_AUTOSTART",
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


def _extract_callbacks(markup) -> list[str]:
    out: list[str] = []
    for row in getattr(markup, "inline_keyboard", []):
        for btn in row:
            cb = getattr(btn, "callback_data", None)
            if cb:
                out.append(cb)
    return out


class _FakeBot:
    def __init__(self) -> None:
        self.sent: list[dict] = []

    async def send_message(self, chat_id: int, text: str, reply_markup=None, **kwargs) -> None:
        self.sent.append(
            {
                "chat_id": chat_id,
                "text": text,
                "callbacks": _extract_callbacks(reply_markup) if reply_markup else [],
            }
        )


def _dump_workbook_text(xlsx_bytes: bytes) -> str:
    wb = load_workbook(io.BytesIO(xlsx_bytes), data_only=True)
    parts: list[str] = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if val is not None:
                    parts.append(str(val))
    return "\n".join(parts)


class MorningAutoStartTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "autostart_test.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.tz = self.settings.tz
        self.ts_service = TimesheetService(self.db, self.settings)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    async def _seed_user(
        self,
        tg_id: int,
        name: str,
        *,
        lang: str = "ru",
        registered_date: str = "2026-01-05",
    ):
        return await self.db.register_user(
            telegram_id=tg_id,
            full_name=name,
            department_key="legal",
            position_key="lawyer",
            language=lang,
            registered_date=registered_date,
        )

    async def test_autostart_window_skips_and_dedup_after_admin_clear(self) -> None:
        u_ok = await self._seed_user(4001, "Ivan Auto")
        u_leave = await self._seed_user(4002, "Anna Leave")
        u_remote = await self._seed_user(4003, "Denis Remote")
        u_dep = await self._seed_user(4004, "Petr Gone")
        u_manual = await self._seed_user(4005, "Olga Early")
        u_future = await self._seed_user(4006, "New Hire", registered_date="2026-12-25")

        monday_early = datetime(2026, 12, 21, 8, 45, tzinfo=self.tz)
        sunday_morning = datetime(2026, 12, 20, 9, 5, tzinfo=self.tz)
        monday_900 = datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        today_str = monday_900.date().isoformat()

        await self.db.record_leave_or_remote(
            u_leave.id, event_type="concediu", start_date=today_str, end_date=today_str, comment="Отпуск", now=monday_900
        )
        await self.db.record_leave_or_remote(
            u_remote.id, event_type="remote", start_date=today_str, end_date=today_str, comment="Удалённо", now=monday_900
        )
        await self.db.record_departure(u_dep.id, today_str, departure_time="08:55", marked_by="self", now=monday_900)
        await self.db.record_arrival(u_manual.id, today_str, arrival_time="08:40", marked_by="self", now=monday_early)

        # Before 09:00 and on weekends: nothing starts
        self.assertEqual(await auto_start_workday_if_due(self.db, self.settings, now=monday_early), 0)
        self.assertEqual(await auto_start_workday_if_due(self.db, self.settings, now=sunday_morning), 0)

        # Exactly at 09:00 on workday: only u_ok is auto-started
        started = await auto_start_workday_if_due(self.db, self.settings, now=monday_900)
        self.assertEqual(started, 1)

        ts = await self.db.get_timesheet(u_ok.id, today_str)
        self.assertIsNotNone(ts)
        self.assertEqual(ts.status, "present")
        self.assertEqual(ts.arrival_time, "09:00")
        self.assertEqual(ts.arrival_marked_by, "auto")
        self.assertEqual(ts.checkin_status, "auto")
        self.assertIsNone(ts.expected_arrival_time)

        sessions = await self.db.get_presence_sessions(u_ok.id, today_str)
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].start_time, "09:00")
        self.assertIsNone(sessions[0].end_time)
        self.assertEqual(sessions[0].start_marked_by, "auto")

        # Future hire and skipped users were not auto-started
        self.assertIsNone(await self.db.get_timesheet(u_future.id, today_str))
        self.assertEqual((await self.db.get_timesheet(u_manual.id, today_str)).arrival_time, "08:40")
        self.assertIsNone((await self.db.get_timesheet(u_remote.id, today_str)).checkin_status)
        self.assertIsNone((await self.db.get_timesheet(u_leave.id, today_str)).checkin_status)

        # Dedup: clearing arrival by admin does NOT re-trigger auto-start same day
        await self.db.clear_arrival(u_ok.id, today_str)
        self.assertEqual(
            await auto_start_workday_if_due(self.db, self.settings, now=monday_900 + timedelta(minutes=15)),
            0,
        )
        ts_after_clear = await self.db.get_timesheet(u_ok.id, today_str)
        if ts_after_clear is not None:
            self.assertIsNone(ts_after_clear.arrival_time)
            self.assertIsNone(ts_after_clear.checkin_status)

    async def test_morning_broadcast_prompt_and_skip_confirmed_users(self) -> None:
        u_no_reply = await self._seed_user(4101, "No Reply", lang="ru")
        u_confirmed = await self._seed_user(4102, "Already Confirmed", lang="ru")
        u_late = await self._seed_user(4103, "Already Late", lang="ru")

        monday = datetime(2026, 12, 21, 9, 2, tzinfo=self.tz)
        today_str = monday.date().isoformat()
        await self.db.confirm_morning_on_time(u_confirmed.id, today_str, default_start_time="09:00", now=monday)
        await self.db.mark_morning_late(u_late.id, today_str, expected_arrival_time="09:30", now=monday)

        bot = _FakeBot()
        sent = await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=monday)
        self.assertEqual(sent, 1)
        self.assertEqual(len(bot.sent), 1)
        msg = bot.sent[0]
        self.assertEqual(msg["chat_id"], u_no_reply.telegram_id)
        self.assertIn("09:00", msg["text"])
        self.assertIn("опаздыва", msg["text"].lower())
        for cb in ("bc:morn:office", "bc:morn:late", "bc:morn:remote", "usr:team:all"):
            self.assertIn(cb, msg["callbacks"])

        # Keyboards for late ETA & actions
        eta_cbs = _extract_callbacks(morning_late_eta_keyboard(monday, "ru"))
        self.assertTrue(any(cb.startswith("bc:late:eta:") for cb in eta_cbs))
        act_cbs = _extract_callbacks(morning_late_actions_keyboard("ru"))
        self.assertIn("bc:late:arrived", act_cbs)
        self.assertIn("bc:late:adjust", act_cbs)

        # No-response default stays 09:00 + auto ("В работе (авто)")
        with patch.object(Settings, "now", return_value=monday + timedelta(minutes=30)):
            _, _, matrix, _, _ = await self.ts_service.resolve_period(today_str, today_str)
        rd = matrix[u_no_reply.id][today_str]
        self.assertEqual(rd.status, "present")
        self.assertEqual(rd.arrival_time, "09:00")
        self.assertEqual(rd.checkin_status, "auto")
        self.assertEqual(effective_status_label(rd, "ru"), "В работе (авто)")

    async def test_confirm_on_time_keeps_0900_and_late_eta_plus_adjust(self) -> None:
        u_ontime = await self._seed_user(4201, "Maria OnTime")
        u_late = await self._seed_user(4202, "Victor Late")

        monday_900 = datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        today_str = monday_900.date().isoformat()
        await auto_start_workday_if_due(self.db, self.settings, now=monday_900)

        # Confirm on-time at 09:07 keeps 09:00 start
        await self.db.confirm_morning_on_time(
            u_ontime.id,
            today_str,
            default_start_time="09:00",
            actor_telegram_id=u_ontime.telegram_id,
            now=monday_900 + timedelta(minutes=7),
        )
        ts_on = await self.db.get_timesheet(u_ontime.id, today_str)
        self.assertEqual(ts_on.arrival_time, "09:00")
        self.assertEqual(ts_on.arrival_marked_by, "self")
        self.assertEqual(ts_on.checkin_status, "on_time")
        sess_on = await self.db.get_presence_sessions(u_ontime.id, today_str)
        self.assertEqual(sess_on[0].start_time, "09:00")

        # Mark late with ETA 09:30
        await self.db.mark_morning_late(
            u_late.id,
            today_str,
            expected_arrival_time="09:30",
            actor_telegram_id=u_late.telegram_id,
            now=monday_900 + timedelta(minutes=3),
        )
        ts_late = await self.db.get_timesheet(u_late.id, today_str)
        self.assertEqual(ts_late.checkin_status, "late")
        self.assertEqual(ts_late.expected_arrival_time, "09:30")
        self.assertEqual(ts_late.arrival_time, "09:30")
        sess_late = await self.db.get_presence_sessions(u_late.id, today_str)
        self.assertEqual(sess_late[0].start_time, "09:30")

        # Adjust actual start to 09:24 -> keeps checkin_status='late' and expected_arrival_time='09:30'
        await self.db.mark_morning_late(
            u_late.id,
            today_str,
            actual_arrival_time="09:24",
            actor_telegram_id=u_late.telegram_id,
            now=monday_900 + timedelta(minutes=24),
        )
        ts_adj = await self.db.get_timesheet(u_late.id, today_str)
        self.assertEqual(ts_adj.checkin_status, "late")
        self.assertEqual(ts_adj.expected_arrival_time, "09:30")
        self.assertEqual(ts_adj.arrival_time, "09:24")
        sess_adj = await self.db.get_presence_sessions(u_late.id, today_str)
        self.assertEqual(sess_adj[0].start_time, "09:24")

    @unittest.skipUnless(HAS_USER_HANDLER, "handlers.user requires aiogram")
    def test_parse_user_hhmm_or_offset(self) -> None:
        ref = datetime(2026, 12, 21, 9, 5, tzinfo=self.tz)
        self.assertEqual(_parse_user_hhmm_or_offset("09:30", ref), "09:30")
        self.assertEqual(_parse_user_hhmm_or_offset("9.45", ref), "09:45")
        self.assertEqual(_parse_user_hhmm_or_offset("10", ref), "10:00")
        self.assertEqual(_parse_user_hhmm_or_offset("+20", ref), "09:25")
        self.assertEqual(_parse_user_hhmm_or_offset("20 мин", ref), "09:25")
        self.assertEqual(_parse_user_hhmm_or_offset("1 час", ref), "10:05")
        self.assertIsNone(_parse_user_hhmm_or_offset("скоро буду", ref))
        self.assertIsNone(_parse_user_hhmm_or_offset("25:99", ref))

    async def test_full_day_leave_deletes_unconfirmed_auto_session(self) -> None:
        u = await self._seed_user(4301, "Elena Sick")
        monday_900 = datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        today_str = monday_900.date().isoformat()
        await auto_start_workday_if_due(self.db, self.settings, now=monday_900)
        self.assertEqual(len(await self.db.get_presence_sessions(u.id, today_str)), 1)

        await self.db.record_leave_or_remote(
            u.id,
            event_type="medical",
            start_date=today_str,
            end_date=today_str,
            comment="Температура",
            now=monday_900 + timedelta(minutes=20),
        )
        self.assertEqual(await self.db.get_presence_sessions(u.id, today_str), [])
        ts = await self.db.get_timesheet(u.id, today_str)
        self.assertEqual(ts.status, "medical")
        self.assertIsNone(ts.checkin_status)
        self.assertIsNone(ts.expected_arrival_time)

        with patch.object(Settings, "now", return_value=monday_900 + timedelta(hours=3)):
            _, _, matrix, _, _ = await self.ts_service.resolve_period(today_str, today_str)
        self.assertEqual(matrix[u.id][today_str].worked_minutes, 0)

    async def test_reports_and_summaries_display_checkin_statuses(self) -> None:
        u_auto = await self._seed_user(4401, "Alex Auto")
        u_on = await self._seed_user(4402, "Bella OnTime")
        u_late = await self._seed_user(4403, "Chris Late")

        monday_900 = datetime(2026, 12, 21, 9, 0, tzinfo=self.tz)
        monday_1000 = datetime(2026, 12, 21, 10, 0, tzinfo=self.tz)
        today_str = monday_900.date().isoformat()

        await auto_start_workday_if_due(self.db, self.settings, now=monday_900)
        await self.db.confirm_morning_on_time(u_on.id, today_str, default_start_time="09:00", now=monday_900)
        await self.db.mark_morning_late(u_late.id, today_str, expected_arrival_time="09:30", now=monday_900)

        with patch.object(Settings, "now", return_value=monday_1000):
            # Telegram summaries
            live_txt = await self.ts_service.build_live_status_text(lang="ru")
            self.assertIn("Немного опаздывают", live_txt)
            self.assertIn("Chris Late", live_txt)
            self.assertIn("авто", live_txt.lower())

            user_summary = await self.ts_service.build_user_today_summary(u_late, lang="ru")
            self.assertIn("Немного опаздывает", user_summary)
            self.assertIn("09:30", user_summary)

            team_txt, _ = await self.ts_service.build_team_presence_text(lang="ru", now_dt=monday_1000)
            self.assertIn("Chris Late", team_txt)
            self.assertIn("~09:30", team_txt)

            # Romanian HTML report
            users, dates, matrix, leaves, exits = await self.ts_service.resolve_period(today_str, today_str)
            html_bytes = build_romanian_html_report(
                start_date=today_str,
                end_date=today_str,
                users=users,
                dates=dates,
                matrix=matrix,
                leaves=leaves,
                exits=exits,
                settings=self.settings,
                now=monday_1000,
            )
            html_str = html_bytes.decode("utf-8")
            self.assertIn("Întârzie puțin", html_str)
            self.assertIn("În lucru (auto)", html_str)
            self.assertIn('"cs":"late"', html_str)
            self.assertIn('"eta":"09:30"', html_str)
            self.assertIn("Start automat", html_str)

            # Excel reports (when openpyxl available)
            if HAS_OPENPYXL:
                brief_xlsx = await self.ts_service.generate_brief_timesheet_excel(today_str, today_str, lang="ru")
                brief_txt = _dump_workbook_text(brief_xlsx)
                self.assertIn("Немного опаздывает", brief_txt)
                self.assertIn("В работе (авто)", brief_txt)
                self.assertIn("На месте", brief_txt)

                detailed_xlsx = await self.ts_service.generate_detailed_hourly_excel(today_str, today_str, lang="ru")
                detailed_txt = _dump_workbook_text(detailed_xlsx)
                self.assertIn("Немного опаздывает", detailed_txt)
                self.assertIn("~09:30", detailed_txt)
                self.assertIn("Авто", detailed_txt)

    @unittest.skipUnless(HAS_REAL_AIOHTTP, "aiohttp not installed in minimal system Python")
    async def test_webapp_and_admin_api_morning_autostart_flow(self) -> None:
        from aiohttp import web
        from aiohttp.test_utils import TestClient, TestServer
        from services.webapp_api import register_webapp_routes

        user = await self._seed_user(4501, "Dina Api")
        init_data = _make_init_data(self.settings.bot_token, user.telegram_id, "Dina")
        monday_910 = datetime(2026, 12, 21, 9, 10, tzinfo=self.tz)
        today_str = monday_910.date().isoformat()

        app = web.Application()
        report_service = ReportService(self.db, self.settings)
        register_webapp_routes(
            app,
            bot=_FakeBot(),
            db=self.db,
            settings=self.settings,
            report_service=report_service,
        )

        with patch.object(Settings, "now", return_value=monday_910):
            async with TestClient(TestServer(app)) as client:
                # 1. State triggers auto-start at 09:10
                r_state = await client.post("/api/webapp/state", json={"initData": init_data})
                self.assertEqual(r_state.status, 200)
                d_state = await r_state.json()
                self.assertEqual(d_state["today"]["checkin_status"], "auto")
                self.assertEqual(d_state["today"]["arrival_time"], "09:00")
                self.assertEqual(d_state["today"]["display_status_label"], "В работе (авто)")

                # 2. Confirm on-time keeps 09:00
                r_conf = await client.post("/api/webapp/morning/confirm", json={"initData": init_data})
                self.assertEqual(r_conf.status, 200)
                d_conf = await r_conf.json()
                self.assertEqual(d_conf["today"]["checkin_status"], "on_time")
                self.assertEqual(d_conf["today"]["arrival_time"], "09:00")

                # 3. Mark late with ETA 09:35
                r_late = await client.post(
                    "/api/webapp/morning/late",
                    json={"initData": init_data, "expected_arrival_time": "09:35"},
                )
                self.assertEqual(r_late.status, 200)
                d_late = await r_late.json()
                self.assertEqual(d_late["today"]["checkin_status"], "late")
                self.assertEqual(d_late["today"]["expected_arrival_time"], "09:35")
                self.assertEqual(d_late["today"]["arrival_time"], "09:35")

                # 4. Adjust actual start to 09:28 preserving late + ETA
                r_adj = await client.post(
                    "/api/webapp/arrival/adjust",
                    json={"initData": init_data, "arrival_time": "09:28"},
                )
                self.assertEqual(r_adj.status, 200)
                d_adj = await r_adj.json()
                self.assertEqual(d_adj["today"]["arrival_time"], "09:28")
                self.assertEqual(d_adj["today"]["checkin_status"], "late")
                self.assertEqual(d_adj["today"]["expected_arrival_time"], "09:35")

                # 5. Admin timesheet exposes checkin_status / ETA / display_status_label
                r_adm = await client.get(
                    f"/api/admin/timesheet?start={today_str}&end={today_str}&lang=ru",
                    headers={"X-Admin-Password": self.settings.admin_web_password},
                )
                self.assertEqual(r_adm.status, 200)
                d_adm = await r_adm.json()
                row = next(r for r in d_adm["rows"] if r["user"]["id"] == user.id)
                cell = row["cells"][today_str]
                self.assertEqual(cell["checkin_status"], "late")
                self.assertEqual(cell["expected_arrival_time"], "09:35")
                self.assertEqual(cell["display_status_label"], "Немного опаздывает")
                self.assertEqual(row["user"]["today_checkin_status"], "late")
                self.assertEqual(row["user"]["today_expected_arrival"], "09:35")

                # 6. Admin update clears checkin_status when changing status to remote
                r_upd = await client.post(
                    "/api/admin/timesheet/update",
                    headers={"X-Admin-Password": self.settings.admin_web_password},
                    json={
                        "user_id": user.id,
                        "work_date": today_str,
                        "status": "remote",
                        "update_checkin_status": True,
                        "checkin_status": "late",
                    },
                )
                self.assertEqual(r_upd.status, 200)
                d_upd = await r_upd.json()
                self.assertEqual(d_upd["cell"]["status"], "remote")
                self.assertIsNone(d_upd["cell"]["checkin_status"])
                self.assertIsNone(d_upd["cell"]["expected_arrival_time"])

                # 7. Admin update back to present + late sets checkin_status='late'
                r_upd2 = await client.post(
                    "/api/admin/timesheet/update",
                    headers={"X-Admin-Password": self.settings.admin_web_password},
                    json={
                        "user_id": user.id,
                        "work_date": today_str,
                        "status": "present",
                        "update_checkin_status": True,
                        "checkin_status": "late",
                        "expected_arrival_time": "09:40",
                    },
                )
                self.assertEqual(r_upd2.status, 200)
                d_upd2 = await r_upd2.json()
                self.assertEqual(d_upd2["cell"]["checkin_status"], "late")
                self.assertEqual(d_upd2["cell"]["expected_arrival_time"], "09:40")


if __name__ == "__main__":
    unittest.main()
