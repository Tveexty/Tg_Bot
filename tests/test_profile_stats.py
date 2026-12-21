from __future__ import annotations

import os
import sys
import tempfile
import types
import unittest
from datetime import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

# Ensure stdlib shims from test_database_fixes are loaded in minimal Python environments
import tests.test_database_fixes  # noqa: F401

for _mod_name in (
    "aiohttp",
    "aiohttp.web",
    "aiogram",
    "aiogram.types",
    "aiogram.utils",
    "aiogram.utils.web_app",
    "aiogram.utils.keyboard",
    "openpyxl",
    "openpyxl.styles",
    "openpyxl.utils",
):
    if _mod_name not in sys.modules:
        try:
            __import__(_mod_name)
        except ModuleNotFoundError:
            _m = types.ModuleType(_mod_name)
            sys.modules[_mod_name] = _m

# Populate minimal attributes needed for importing services.webapp_api in stdlib-only env
if not hasattr(sys.modules["aiohttp"], "web"):
    _web = sys.modules["aiohttp.web"]
    for _cls in ("Request", "Response", "Application", "HTTPUnauthorized", "HTTPForbidden", "HTTPTooManyRequests"):
        setattr(_web, _cls, type(_cls, (Exception,), {}))
    sys.modules["aiohttp"].web = _web  # type: ignore[attr-defined]
if not hasattr(sys.modules["aiogram"], "Bot"):
    sys.modules["aiogram"].Bot = type("Bot", (), {})  # type: ignore[attr-defined]
if not hasattr(sys.modules["aiogram.types"], "InlineKeyboardButton"):
    class _ShimObj:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
    for _cls in (
        "InlineKeyboardButton",
        "InlineKeyboardMarkup",
        "KeyboardButton",
        "MenuButtonCommands",
        "MenuButtonWebApp",
        "Message",
        "ReplyKeyboardMarkup",
        "ReplyKeyboardRemove",
        "WebAppInfo",
    ):
        setattr(sys.modules["aiogram.types"], _cls, type(_cls, (_ShimObj,), {}))
if not hasattr(sys.modules["aiogram.utils.web_app"], "WebAppInitData"):
    sys.modules["aiogram.utils.web_app"].WebAppInitData = type("WebAppInitData", (), {})  # type: ignore[attr-defined]
    sys.modules["aiogram.utils.web_app"].safe_parse_webapp_init_data = lambda *a, **kw: None  # type: ignore[attr-defined]
if not hasattr(sys.modules["aiogram.utils.keyboard"], "InlineKeyboardBuilder"):
    class _ShimInlineKeyboardBuilder:
        def __init__(self):
            self._rows = []
        def row(self, *btns):
            self._rows.append(list(btns))
        def as_markup(self):
            return sys.modules["aiogram.types"].InlineKeyboardMarkup(inline_keyboard=self._rows)
    sys.modules["aiogram.utils.keyboard"].InlineKeyboardBuilder = _ShimInlineKeyboardBuilder  # type: ignore[attr-defined]
    sys.modules["aiogram.utils.keyboard"].ReplyKeyboardBuilder = type("ReplyKeyboardBuilder", (), {})  # type: ignore[attr-defined]
if not hasattr(sys.modules["openpyxl"], "Workbook"):
    sys.modules["openpyxl"].Workbook = type("Workbook", (), {})  # type: ignore[attr-defined]
if not hasattr(sys.modules["openpyxl.styles"], "Alignment"):
    for _cls in ("Alignment", "Border", "Font", "PatternFill", "Side"):
        setattr(sys.modules["openpyxl.styles"], _cls, type(_cls, (), {}))
if not hasattr(sys.modules["openpyxl.utils"], "get_column_letter"):
    sys.modules["openpyxl.utils"].get_column_letter = lambda n: "A"  # type: ignore[attr-defined]

from config import Settings, load_settings
from database import Database
from services.timesheet_service import TimesheetService
from services.webapp_api import _build_state_payload


def _make_settings(db_path: Path) -> Settings:
    return Settings(
        bot_token="123456:TEST_TOKEN_ONLY",
        admin_ids=frozenset({1001}),
        work_start=time(9, 0),
        work_end=time(18, 0),
        timezone_name="Europe/Chisinau",
        tz=ZoneInfo("Europe/Chisinau"),
        db_path=db_path,
        lunch_free_minutes=30,
        reminder_grace_minutes=5,
        reminder_check_interval_seconds=60,
        bot_username="CroweTime_bot",
    )


class ProfileStatsAndBotConfigTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test_profile.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.timesheet = TimesheetService(self.db, self.settings)
        self.report_stub = SimpleNamespace(db=self.db, timesheet=self.timesheet)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    def test_default_bot_username_is_crowetime_bot(self) -> None:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BOT_USERNAME", None)
            cfg = load_settings(require_token=False)
            self.assertEqual(cfg.bot_username, "CroweTime_bot")

    async def test_state_payload_includes_rich_profile_stats(self) -> None:
        today = self.settings.today()
        today_str = today.isoformat()
        user = await self.db.register_user(1001, "Максим Кистол", language="ru")

        await self.db.record_arrival(
            user.id, today_str, arrival_time="09:10", marked_by="self"
        )
        await self.db.create_office_exit(
            user.id,
            work_date=today_str,
            reason_type="personal",
            duration_minutes=60,
            comment="Bank",
        )
        await self.db.record_leave_or_remote(
            user.id,
            event_type="concediu",
            start_date=f"{today.year:04d}-12-28",
            end_date=f"{today.year:04d}-12-29",
            comment="Holiday",
        )

        parsed = SimpleNamespace(
            user=SimpleNamespace(
                id=1001,
                username="maxim_k",
                first_name="Максим",
                last_name="Кистол",
                language_code="ru",
            )
        )
        payload = await _build_state_payload(
            parsed,
            self.db,
            self.settings,
            self.report_stub,
            month_param=f"{today.year:04d}-{today.month:02d}",
        )

        self.assertTrue(payload["ok"])
        self.assertEqual(payload["schedule"]["bot_username"], "CroweTime_bot")
        self.assertEqual(payload["schedule"]["lunch_free_minutes"], 30)
        self.assertEqual(payload["telegram_user"]["username"], "maxim_k")

        self.assertTrue(payload["user"]["is_admin"])
        self.assertTrue(str(payload["admin_link"]).startswith("/admin?token="))
        self.assertIsNotNone(payload["office_roster"])

        pstats = payload["profile_stats"]
        self.assertIsNotNone(pstats)
        self.assertEqual(pstats["avg_arrival_hm"], "09:10")
        self.assertEqual(pstats["arrival_samples_count"], 1)
        self.assertEqual(pstats["month_exits_count"], 1)
        self.assertEqual(pstats["month_personal_exits_count"], 1)
        self.assertEqual(pstats["month_business_exits_count"], 0)
        self.assertGreaterEqual(pstats["month_deducted_minutes"], 60)
        self.assertEqual(pstats["year"], today.year)
        self.assertGreaterEqual(pstats["year_concediu_days"], 1)

    def test_main_menu_keyboard_is_clean_inline_with_admin_window(self) -> None:
        from keyboards import main_menu_keyboard
        emp_kb = main_menu_keyboard(
            is_admin=False,
            lang="ru",
            webapp_url="https://example.com/app",
        )
        self.assertIsNotNone(emp_kb)
        emp_buttons = [b.text for row in emp_kb.inline_keyboard for b in row]
        self.assertEqual(len(emp_buttons), 2)
        self.assertTrue(
            any(getattr(b, "callback_data", None) == "usr:team:all" for row in emp_kb.inline_keyboard for b in row)
        )
        for old_label in ("Отпуск", "Больничный", "Удалёнка", "Выйти из офиса", "Мой статус", "Язык"):
            self.assertFalse(any(old_label in txt for txt in emp_buttons))

        adm_kb = main_menu_keyboard(
            is_admin=True,
            lang="ru",
            webapp_url="https://example.com/app",
            admin_web_url="https://example.com/admin?token=abc",
        )
        self.assertIsNotNone(adm_kb)
        adm_buttons = [b for row in adm_kb.inline_keyboard for b in row]
        self.assertEqual(len(adm_buttons), 4)
        self.assertTrue(any(getattr(b, "callback_data", None) == "usr:team:all" for b in adm_buttons))
        self.assertTrue(any(getattr(b, "callback_data", None) == "adm:menu" for b in adm_buttons))
        self.assertTrue(any(getattr(b, "url", None) == "https://example.com/admin?token=abc" for b in adm_buttons))

    async def test_sync_all_admin_roles_promotes_existing_users(self) -> None:
        user = await self.db.register_user(1001, "Admin User", language="ru")
        # Simulate pre-existing user who was registered as 'employee' before admin ID was added
        async with self.db._lock:
            await self.db.conn.execute("UPDATE users SET role = 'employee' WHERE id = ?", (user.id,))
            await self.db.conn.commit()
        changed = await self.db.sync_all_admin_roles()
        self.assertEqual(changed, 1)
        refreshed = await self.db.get_user_by_id(user.id)
        assert refreshed is not None
        self.assertTrue(refreshed.is_admin)


if __name__ == "__main__":
    unittest.main()
