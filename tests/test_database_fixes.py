from __future__ import annotations

from datetime import datetime, time
from pathlib import Path
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from zoneinfo import ZoneInfo

# Lightweight stdlib shims so the real Database & Settings code runs in minimal Python environments
if "dotenv" not in sys.modules:
    try:
        import dotenv  # noqa: F401
    except ModuleNotFoundError:
        _dotenv_mod = types.ModuleType("dotenv")
        _dotenv_mod.load_dotenv = lambda *a, **kw: False  # type: ignore[attr-defined]
        sys.modules["dotenv"] = _dotenv_mod

if "aiosqlite" not in sys.modules:
    try:
        import aiosqlite  # noqa: F401
    except ModuleNotFoundError:
        class _AsyncCursor:
            def __init__(self, cur: sqlite3.Cursor) -> None:
                self._cur = cur

            @property
            def lastrowid(self) -> int:
                return self._cur.lastrowid or 0

            @property
            def rowcount(self) -> int:
                return self._cur.rowcount

            async def fetchone(self):
                return self._cur.fetchone()

            async def fetchall(self):
                return self._cur.fetchall()

            async def close(self) -> None:
                self._cur.close()

            def __await__(self):
                async def _ret():
                    return self
                return _ret().__await__()

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                self._cur.close()
                return False

        class _AsyncConn:
            def __init__(self, conn: sqlite3.Connection) -> None:
                self._conn = conn

            @property
            def row_factory(self):
                return self._conn.row_factory

            @row_factory.setter
            def row_factory(self, val) -> None:
                self._conn.row_factory = val

            def execute(self, sql: str, params=()):
                return _AsyncCursor(self._conn.execute(sql, params))

            def executescript(self, sql: str):
                return _AsyncCursor(self._conn.executescript(sql))

            async def commit(self) -> None:
                self._conn.commit()

            async def close(self) -> None:
                self._conn.close()

        _aio_mod = types.ModuleType("aiosqlite")
        _aio_mod.Row = sqlite3.Row  # type: ignore[attr-defined]
        _aio_mod.Connection = _AsyncConn  # type: ignore[attr-defined]

        async def _connect(path, *a, **kw):
            return _AsyncConn(sqlite3.connect(str(path)))

        _aio_mod.connect = _connect  # type: ignore[attr-defined]
        sys.modules["aiosqlite"] = _aio_mod

# Avoid pulling openpyxl via services/__init__.py when running in minimal stdlib Python
try:
    import openpyxl  # noqa: F401
except ModuleNotFoundError:
    import importlib.util

    _root = Path(__file__).resolve().parent.parent
    _svc_pkg = types.ModuleType("services")
    _svc_pkg.__path__ = [str(_root / "services")]  # type: ignore[attr-defined]
    sys.modules["services"] = _svc_pkg
    _pc_spec = importlib.util.spec_from_file_location(
        "services.presence_calc", _root / "services" / "presence_calc.py"
    )
    assert _pc_spec is not None and _pc_spec.loader is not None
    _pc_mod = importlib.util.module_from_spec(_pc_spec)
    sys.modules["services.presence_calc"] = _pc_mod
    _pc_spec.loader.exec_module(_pc_mod)

from config import DEFAULT_ADMIN_IDS, Settings
from database import Database


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_FOR_UNIT_TESTS",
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
        webhook_base_url=None,
        standard_work_hours=9.0,
        admin_web_password="test-secret-password",
        gemini_api_key="",
        allowed_public_hosts=frozenset({"timetrack.example.com"}),
    )


class DatabaseAndSecurityFixTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.user = await self.db.register_user(10001, "Ivan Popescu", language="ru")

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    def test_default_admin_ids_include_configured_admins(self) -> None:
        self.assertEqual(DEFAULT_ADMIN_IDS, frozenset({9213284184, 9211827631}))
        from config import load_settings
        old_env = os.environ.get("ADMIN_IDS")
        try:
            os.environ["ADMIN_IDS"] = "5555555"
            loaded = load_settings(require_token=False)
            self.assertIn(9213284184, loaded.admin_ids)
            self.assertIn(9211827631, loaded.admin_ids)
            self.assertIn(5555555, loaded.admin_ids)
        finally:
            if old_env is None:
                os.environ.pop("ADMIN_IDS", None)
            else:
                os.environ["ADMIN_IDS"] = old_env

    async def test_record_arrival_splits_conflicting_leave_event(self) -> None:
        tz = self.settings.tz
        await self.db.record_leave_or_remote(
            self.user.id,
            event_type="concediu",
            start_date="2026-12-10",
            end_date="2026-12-14",
            actor_telegram_id=self.user.telegram_id,
        )
        now = datetime(2026, 12, 12, 9, 15, tzinfo=tz)
        await self.db.record_arrival(
            self.user.id,
            "2026-12-12",
            arrival_mode="exact",
            arrival_time="09:15",
            force_present=True,
            now=now,
        )
        leaves = await self.db.get_leave_events_range("2026-12-10", "2026-12-14", user_id=self.user.id)
        ranges = sorted((lv.start_date, lv.end_date) for lv in leaves)
        self.assertEqual(ranges, [("2026-12-10", "2026-12-11"), ("2026-12-13", "2026-12-14")])

    async def test_cancel_leave_reopens_closed_presence_session(self) -> None:
        tz = self.settings.tz
        today = self.settings.today_str()
        now_morning = datetime.fromisoformat(f"{today}T09:00:00").replace(tzinfo=tz)
        await self.db.record_arrival(
            self.user.id,
            today,
            arrival_mode="exact",
            arrival_time="09:00",
            force_present=True,
            now=now_morning,
        )
        ev, _ = await self.db.record_leave_or_remote(
            self.user.id,
            event_type="medical",
            start_date=today,
            end_date=today,
            actor_telegram_id=self.user.telegram_id,
        )
        sess_after_leave = await self.db.get_presence_sessions(self.user.id, today)
        self.assertEqual(len(sess_after_leave), 1)
        self.assertIsNotNone(sess_after_leave[0].end_time)

        await self.db.cancel_leave_event(ev.id, user_id=self.user.id)
        sess_after_cancel = await self.db.get_presence_sessions(self.user.id, today)
        self.assertEqual(len(sess_after_cancel), 1)
        self.assertIsNone(sess_after_cancel[0].end_time)

    async def test_close_open_office_exit_preserves_planned_duration_on_early_return(self) -> None:
        tz = self.settings.tz
        start_dt = datetime(2026, 12, 10, 12, 0, tzinfo=tz)
        planned_end = datetime(2026, 12, 10, 14, 0, tzinfo=tz)
        ex = await self.db.create_office_exit(
            self.user.id,
            work_date="2026-12-10",
            reason_type="personal",
            start_time=start_dt.isoformat(),
            end_time=planned_end.isoformat(),
            duration_minutes=120,
            now=start_dt,
        )
        # Early return 10 min after logging -> should keep 120 planned minutes, not shrink to 10
        early_now = datetime(2026, 12, 10, 12, 10, tzinfo=tz)
        closed = await self.db.close_open_office_exit(self.user.id, exit_id=ex.id, now=early_now)
        self.assertEqual(closed.duration_minutes, 120)
        self.assertIsNotNone(closed.returned_at)

    async def test_admin_upsert_timesheet_syncs_presence_sessions(self) -> None:
        tz = self.settings.tz
        now = datetime(2026, 12, 10, 10, 0, tzinfo=tz)
        await self.db.record_arrival(
            self.user.id,
            "2026-12-10",
            arrival_mode="exact",
            arrival_time="09:00",
            now=now,
        )
        await self.db.admin_upsert_timesheet(
            self.user.id,
            "2026-12-10",
            status="present",
            arrival_mode="exact",
            arrival_time="09:30",
            update_arrival=True,
            departure_time="17:45",
            update_departure=True,
        )
        sessions = await self.db.get_presence_sessions(self.user.id, "2026-12-10")
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].start_time, "09:30")
        self.assertEqual(sessions[0].end_time, "17:45")

    async def test_auto_clear_scope_expansion_resets_last_run_date(self) -> None:
        today = self.settings.today_str()
        u2 = await self.db.register_user(10002, "Maria Ionescu", language="ro")
        await self.db.set_auto_clear_settings(enabled=True, time_hhmm="22:00", scope="selected", user_ids=[self.user.id])
        await self.db.set_app_setting("auto_clear_last_run_date", today)
        cfg1 = await self.db.get_auto_clear_settings()
        self.assertEqual(cfg1["last_run_date"], today)

        # Adding a second employee expands scope on the same day -> must clear last_run_date
        cfg2 = await self.db.set_auto_clear_settings(scope="selected", user_ids=[self.user.id, u2.id])
        self.assertIsNone(cfg2["last_run_date"])

        await self.db.set_app_setting("auto_clear_last_run_date", today)
        cfg3 = await self.db.set_auto_clear_settings(scope="all")
        self.assertIsNone(cfg3["last_run_date"])

    async def test_fsm_sqlite_persistence(self) -> None:
        key = "1:100:100"
        self.assertIsNone(await self.db.get_fsm_state(key))
        await self.db.set_fsm_state(key, "UserStates:waiting_comment")
        await self.db.set_fsm_data(key, '{"event_type": "concediu", "days": 3}')
        self.assertEqual(await self.db.get_fsm_state(key), "UserStates:waiting_comment")
        self.assertEqual(await self.db.get_fsm_data(key), '{"event_type": "concediu", "days": 3}')
        await self.db.set_fsm_state(key, None)
        await self.db.set_fsm_data(key, "{}")
        self.assertIsNone(await self.db.get_fsm_state(key))
        self.assertEqual(await self.db.get_fsm_data(key), "{}")

    async def test_assistant_memory_persistence_and_clear(self) -> None:
        self.assertEqual(await self.db.get_assistant_messages(self.user.id), [])
        await self.db.add_assistant_message(self.user.id, "user", "Завтра работаю на удалёнке")
        await self.db.add_assistant_message(
            self.user.id,
            "bot",
            "Готово! Оформил удалёнку на завтра.",
            summary="Удалёнка · 18.12.2026",
            action_taken="record_leave",
        )
        msgs = await self.db.get_assistant_messages(self.user.id, limit=10)
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0]["role"], "user")
        self.assertEqual(msgs[0]["text"], "Завтра работаю на удалёнке")
        self.assertEqual(msgs[1]["role"], "bot")
        self.assertEqual(msgs[1]["summary"], "Удалёнка · 18.12.2026")
        self.assertEqual(msgs[1]["action_taken"], "record_leave")

        # Pruning keeps only most recent max_keep rows
        for idx in range(5):
            await self.db.add_assistant_message(self.user.id, "user", f"msg {idx}", max_keep=4)
        pruned = await self.db.get_assistant_messages(self.user.id, limit=10)
        self.assertEqual(len(pruned), 4)
        self.assertEqual(pruned[-1]["text"], "msg 4")

        # Clear wipes all history for user
        deleted = await self.db.clear_assistant_messages(self.user.id)
        self.assertEqual(deleted, 4)
        self.assertEqual(await self.db.get_assistant_messages(self.user.id), [])


if __name__ == "__main__":
    unittest.main()
