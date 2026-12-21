from __future__ import annotations

from datetime import datetime, time, timedelta
import hashlib
import hmac
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

# Load stdlib shims so real Database & services run in minimal system Python
import tests.test_profile_stats  # noqa: F401

from config import Settings
from database import Database
from keyboards import (
    evening_broadcast_keyboard,
    exit_comment_skip_keyboard,
    extra_active_keyboard,
    extra_hourly_keyboard,
    leave_confirm_keyboard,
    morning_broadcast_keyboard,
)
from services.daily_broadcast_service import (
    send_evening_broadcasts_if_due,
    send_hourly_extra_checkins_if_due,
    send_morning_broadcasts_if_due,
)
from services.reports import ReportService

try:
    import aiohttp.test_utils  # noqa: F401
    HAS_REAL_AIOHTTP = True
except (ImportError, ModuleNotFoundError):
    HAS_REAL_AIOHTTP = False


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_BROADCAST",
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


class DailyBroadcastsAndCommentsTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "broadcast_test.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.tz = self.settings.tz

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

    def test_keyboards_enforce_mandatory_comments_and_expose_broadcast_callbacks(self) -> None:
        for lang in ("ru", "en", "ro"):
            self.assertNotIn("lv:save", _extract_callbacks(leave_confirm_keyboard(lang)))
            self.assertNotIn("ex_comment:skip", _extract_callbacks(exit_comment_skip_keyboard(lang)))

            morn_cbs = _extract_callbacks(morning_broadcast_keyboard(lang))
            self.assertIn("bc:morn:office", morn_cbs)
            self.assertIn("bc:morn:remote", morn_cbs)
            self.assertIn("usr:team:all", morn_cbs)

            eve_cbs = _extract_callbacks(evening_broadcast_keyboard(lang))
            self.assertIn("bc:eve:finish", eve_cbs)
            self.assertIn("bc:eve:extra", eve_cbs)

            ext_cbs = _extract_callbacks(extra_hourly_keyboard(lang))
            self.assertIn("bc:ext:continue", ext_cbs)
            self.assertIn("bc:ext:finish", ext_cbs)

            self.assertIn("bc:ext:finish", _extract_callbacks(extra_active_keyboard(lang)))

    async def test_morning_broadcast_window_dedup_and_skips(self) -> None:
        u_active = await self._seed_user(1001, "Ivan Active")
        u_leave = await self._seed_user(1002, "Anna Vacation")
        u_dep = await self._seed_user(1003, "Petr Departed")
        await self._seed_user(1004, "NoTg Employee")  # replaced below with telegram_id=None
        async with self.db._lock:
            await self.db.conn.execute("UPDATE users SET telegram_id = NULL WHERE full_name = 'NoTg Employee'")
            await self.db.conn.commit()

        monday = datetime(2026, 12, 21, 9, 5, tzinfo=self.tz)
        today_str = monday.date().isoformat()
        await self.db.record_leave_or_remote(
            u_leave.id,
            event_type="concediu",
            start_date=today_str,
            end_date=today_str,
            comment="Отпуск",
            now=monday,
        )
        await self.db.record_departure(u_dep.id, today_str, departure_time="08:50", marked_by="self", now=monday)

        bot = _FakeBot()
        # Before window (08:30)
        self.assertEqual(
            await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 8, 30, tzinfo=self.tz)),
            0,
        )
        # Weekend (Sunday 2026-12-20 09:05)
        self.assertEqual(
            await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 20, 9, 5, tzinfo=self.tz)),
            0,
        )
        # Afternoon outside 3h window (14:00)
        self.assertEqual(
            await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 14, 0, tzinfo=self.tz)),
            0,
        )
        # Inside workday window -> only u_active receives
        self.assertEqual(await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=monday), 1)
        self.assertEqual([m["chat_id"] for m in bot.sent], [u_active.telegram_id])
        # Dedup on repeat call
        self.assertEqual(await send_morning_broadcasts_if_due(bot, self.db, self.settings, now=monday + timedelta(minutes=10)), 0)

    async def test_evening_broadcast_and_hourly_extra_tracking(self) -> None:
        u_office = await self._seed_user(2001, "Maria Office")
        u_remote = await self._seed_user(2002, "Denis Remote")
        u_dep = await self._seed_user(2003, "Olga Done")
        u_leave = await self._seed_user(2004, "Sergey Medical")

        eve = datetime(2026, 12, 21, 18, 5, tzinfo=self.tz)
        today_str = eve.date().isoformat()
        await self.db.record_arrival(u_office.id, today_str, arrival_time="09:00", marked_by="self", now=eve)
        await self.db.record_leave_or_remote(
            u_remote.id,
            event_type="remote",
            start_date=today_str,
            end_date=today_str,
            comment="Удалённо",
            now=eve,
        )
        await self.db.record_arrival(u_dep.id, today_str, arrival_time="09:00", marked_by="self", now=eve)
        await self.db.record_departure(u_dep.id, today_str, departure_time="17:45", marked_by="self", now=eve)
        await self.db.record_leave_or_remote(
            u_leave.id,
            event_type="medical",
            start_date=today_str,
            end_date=today_str,
            comment="Больничный",
            now=eve,
        )

        bot = _FakeBot()
        sent = await send_evening_broadcasts_if_due(bot, self.db, self.settings, now=eve)
        self.assertEqual(sent, 2)
        self.assertEqual({m["chat_id"] for m in bot.sent}, {u_office.telegram_id, u_remote.telegram_id})
        # Dedup on repeat call
        self.assertEqual(await send_evening_broadcasts_if_due(bot, self.db, self.settings, now=eve + timedelta(minutes=15)), 0)

        # Hourly Extra check-in lifecycle
        start_dt = datetime(2026, 12, 21, 18, 0, tzinfo=self.tz)
        await self.db.start_extra_tracking_session(
            u_office.id,
            today_str,
            started_at=start_dt,
            start_hm="18:00",
            next_prompt_at=start_dt + timedelta(hours=1),
        )
        # Not due at 18:45
        bot.sent.clear()
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 18, 45, tzinfo=self.tz)),
            0,
        )
        # Fires at 19:00
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 19, 0, tzinfo=self.tz)),
            1,
        )
        sess = await self.db.get_extra_tracking_session(u_office.id, today_str)
        self.assertEqual(sess["prompts_sent"], 1)
        # Not due at 19:30
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 19, 30, tzinfo=self.tz)),
            0,
        )
        # Fires at 20:00
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 20, 0, tzinfo=self.tz)),
            1,
        )
        sess = await self.db.get_extra_tracking_session(u_office.id, today_str)
        self.assertEqual(sess["prompts_sent"], 2)

        # Stops once closed
        closed = await self.db.close_active_extra_sessions_for_users(
            {u_office.id},
            today_str,
            ended_at=datetime(2026, 12, 21, 20, 15, tzinfo=self.tz),
            status="finished",
        )
        self.assertEqual(closed, 1)
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 21, 21, 5, tzinfo=self.tz)),
            0,
        )

        # Stale next-day session auto-closes without sending a message
        await self.db.start_extra_tracking_session(
            u_remote.id,
            today_str,
            started_at=start_dt,
            start_hm="18:00",
            next_prompt_at=datetime(2026, 12, 22, 0, 5, tzinfo=self.tz),
        )
        bot.sent.clear()
        self.assertEqual(
            await send_hourly_extra_checkins_if_due(bot, self.db, self.settings, now=datetime(2026, 12, 22, 0, 10, tzinfo=self.tz)),
            0,
        )
        self.assertEqual(len(bot.sent), 0)
        stale = await self.db.get_extra_tracking_session(u_remote.id, today_str)
        self.assertEqual(stale["status"], "auto_closed")

    @unittest.skipUnless(HAS_REAL_AIOHTTP, "aiohttp not installed in minimal system Python")
    async def test_webapp_api_requires_comments_on_leave_exit_and_extra(self) -> None:
        from aiohttp import web
        from aiohttp.test_utils import TestClient, TestServer
        from services.webapp_api import register_webapp_routes

        user = await self._seed_user(3001, "Elena Comment")
        init_data = _make_init_data(self.settings.bot_token, user.telegram_id, "Elena")
        today_str = self.settings.today_str()

        app = web.Application()
        report_service = ReportService(self.db, self.settings)
        register_webapp_routes(
            app,
            bot=_FakeBot(),
            db=self.db,
            settings=self.settings,
            report_service=report_service,
        )

        async with TestClient(TestServer(app)) as client:
            for endpoint, payload in [
                (
                    "/api/webapp/leave",
                    {"event_type": "concediu", "start_date": today_str, "end_date": today_str, "day_scope": "full"},
                ),
                (
                    "/api/webapp/exit",
                    {"will_return": True, "reason_type": "business", "mode": "log", "work_date": today_str},
                ),
                (
                    "/api/webapp/exit",
                    {"will_return": False, "after_exit_mode": "remote_rest", "work_date": today_str},
                ),
                (
                    "/api/webapp/extra",
                    {"work_date": today_str, "hours": 2},
                ),
            ]:
                for bad in ("", " ", "x"):
                    resp = await client.post(
                        endpoint,
                        json={**payload, "comment": bad, "initData": init_data},
                    )
                    self.assertEqual(resp.status, 400, f"Expected 400 for {endpoint} comment={bad!r}")

                resp_ok = await client.post(
                    endpoint,
                    json={**payload, "comment": "Валидная причина", "initData": init_data},
                )
                self.assertEqual(resp_ok.status, 200, f"Expected 200 for {endpoint} with valid comment")


if __name__ == "__main__":
    unittest.main()
