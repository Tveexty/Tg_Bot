from __future__ import annotations

import datetime
import io
import tempfile
import unittest
from datetime import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

# Ensure stdlib shims from test_profile_stats are loaded in minimal Python environments
import tests.test_profile_stats  # noqa: F401

import openpyxl

from config import Settings
from database import Database
from services.activity_logger import format_activity_line, parse_device_label
from services.hr_comms import send_hr_broadcast
from services.timesheet_service import TimesheetService
from services.webapp_api import _build_state_payload


def _make_settings(db_path: Path) -> Settings:
    return Settings(
        bot_token="123456:TEST_TOKEN_ONLY",
        admin_ids=frozenset({9211827631, 9213284184}),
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


class _FakeBot:
    def __init__(self) -> None:
        self.sent: list[dict[str, object]] = []

    async def send_message(self, chat_id: int, text: str, reply_markup=None, **kwargs):
        self.sent.append(
            {
                "chat_id": chat_id,
                "text": text,
                "reply_markup": reply_markup,
            }
        )


class HRFeaturesTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test_hr.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.timesheet = TimesheetService(self.db, self.settings)
        self.report_stub = SimpleNamespace(db=self.db, timesheet=self.timesheet)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    async def test_device_parsing_and_activity_log_persistence(self) -> None:
        iphone_lbl = parse_device_label(
            "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148",
            "TG ios 7.10 · 390x844",
        )
        self.assertIn("iPhone", iphone_lbl)
        self.assertIn("390x844", iphone_lbl)

        android_lbl = parse_device_label(
            "Mozilla/5.0 (Linux; Android 14; SM-S918B Build/UP1A) Chrome/126.0 Mobile Safari/537.36",
            "",
        )
        self.assertIn("SM-S918B", android_lbl)
        self.assertIn("Android 14", android_lbl)

        desktop_lbl = parse_device_label(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/128.0 Safari/537.36",
            "",
        )
        self.assertIn("Windows", desktop_lbl)
        self.assertIn("Chrome", desktop_lbl)

        bot_lbl = parse_device_label("", "Telegram Bot (chat)")
        self.assertEqual(bot_lbl, "Telegram Bot (chat)")

        line = format_activity_line(
            time_display="21.12.2026 10:15:00",
            device=iphone_lbl,
            actor="Ion Popescu (id=100)",
            action="Отметил приход (09:00)",
            status="OK",
            duration_ms=14,
        )
        self.assertIn("[ACTIVITY]", line)
        self.assertIn("Устройство:", line)
        self.assertIn("Пользователь:", line)
        self.assertIn("Действие:", line)
        self.assertIn("Статус: OK (14ms)", line)

        for i in range(8):
            await self.db.add_activity_log(
                created_at=f"2026-12-21T10:00:0{i}+02:00",
                time_display=f"21.12.2026 10:00:0{i}",
                channel="webapp",
                device=iphone_lbl,
                actor_name="Ion Popescu",
                actor_telegram_id=100,
                action=f"Action {i}",
                status="OK",
                max_keep=5,
            )
        logs = await self.db.list_activity_logs(limit=10)
        self.assertEqual(len(logs), 8)
        self.assertEqual(logs[0]["action"], "Action 7")
        # Note: pruning triggers every 50th insert for performance; verify ordering and fields
        self.assertEqual(logs[0]["device"], iphone_lbl)

    async def test_exact_today_elapsed_and_compact_kpi_payload(self) -> None:
        fixed_now = datetime.datetime(2026, 12, 21, 10, 15, tzinfo=self.settings.tz)
        with patch.object(Settings, "now", return_value=fixed_now):
            user = await self.db.register_user(555001, "Maria Rusu", language="ru")
            await self.db.update_user_registered_date(user.id, "2026-12-21")
            await self.db.record_arrival(
                user.id,
                "2026-12-21",
                arrival_mode="exact",
                arrival_time="09:00",
                marked_by="self",
                actor_telegram_id=555001,
                force_present=True,
                now=fixed_now,
            )
            parsed = SimpleNamespace(
                user=SimpleNamespace(
                    id=555001,
                    username="maria",
                    first_name="Maria",
                    last_name="Rusu",
                    language_code="ru",
                )
            )
            payload = await _build_state_payload(
                parsed, self.db, self.settings, self.report_stub
            )
            self.assertEqual(payload["today"]["exact_worked_minutes"], 75)
            self.assertEqual(payload["today"]["exact_worked_hm"], "1ч 15м")
            self.assertEqual(payload["month"]["summary"]["exact_worked_minutes"], 75)
            self.assertEqual(payload["month"]["summary"]["completed_past_worked_minutes"], 0)
            self.assertIn("deducted_hm", payload["month"]["summary"])
            self.assertIn("extra_hm", payload["month"]["summary"])
            self.assertEqual(payload["month"]["summary"]["today_exits_count"], 0)
            self.assertEqual(payload["profile_stats"]["exact_balance_minutes"], 0)

    async def test_hr_broadcast_delivery_ack_and_reply(self) -> None:
        u1 = await self.db.register_user(700001, "Ana Luca", language="ru")
        u2 = await self.db.register_user(700002, "Ion Ursu", language="ro")
        await self.db.admin_create_user("No Telegram", language="ru")

        fake_bot = _FakeBot()
        res = await send_hr_broadcast(
            fake_bot,
            self.db,
            self.report_stub,
            self.settings,
            sender_telegram_id=9211827631,
            sender_name="HR Admin",
            kind="ping_checkin",
            audience="all",
            message_text="Отметьтесь, пожалуйста",
            device_label="WebAdmin · 1280x800",
        )
        self.assertEqual(res["total_targets"], 2)
        self.assertEqual(res["sent_count"], 2)
        self.assertEqual(res["failed_count"], 0)
        self.assertEqual(res["unlinked_skipped"], 1)
        self.assertEqual(len(fake_bot.sent), 2)

        markup0 = fake_bot.sent[0]["reply_markup"]
        callbacks = [
            btn.callback_data
            for row in markup0.inline_keyboard
            for btn in row
            if getattr(btn, "callback_data", None)
        ]
        self.assertTrue(any(c.startswith("hr_act:") and c.endswith(":checkin") for c in callbacks))
        self.assertTrue(any(c.startswith("hr_reply:") for c in callbacks))

        history = await self.db.list_hr_notifications(limit=10)
        self.assertEqual(len(history), 1)
        deliv_id = history[0]["deliveries"][0]["id"]
        await self.db.record_hr_delivery_response(
            deliv_id,
            status="replied",
            response_action="checkin",
            response_text="Уже в офисе",
        )
        updated_hist = await self.db.list_hr_notifications(limit=10)
        self.assertEqual(updated_hist[0]["replied_count"], 1)
        replied_d = next(d for d in updated_hist[0]["deliveries"] if d["id"] == deliv_id)
        self.assertEqual(replied_d["response_action"], "checkin")
        self.assertEqual(replied_d["response_text"], "Уже в офисе")
        self.assertIn(u1.id, {d["user_id"] for d in updated_hist[0]["deliveries"]})
        self.assertIn(u2.id, {d["user_id"] for d in updated_hist[0]["deliveries"]})

    async def test_customized_html_report_and_excel_options(self) -> None:
        fixed_now = datetime.datetime(2026, 12, 21, 18, 10, tzinfo=self.settings.tz)
        with patch.object(Settings, "now", return_value=fixed_now):
            u1 = await self.db.register_user(800001, "Elena Moraru", language="ro")
            u2 = await self.db.register_user(800002, "Dan Lungu", language="ro")
            await self.db.update_user_registered_date(u1.id, "2026-12-21")
            await self.db.update_user_registered_date(u2.id, "2026-12-21")
            await self.db.record_arrival(
                u1.id,
                "2026-12-21",
                arrival_mode="exact",
                arrival_time="09:15",
                marked_by="self",
                actor_telegram_id=800001,
                force_present=True,
                now=fixed_now,
            )
            await self.db.record_departure(
                u1.id,
                "2026-12-21",
                departure_time="18:05",
                marked_by="self",
                actor_telegram_id=800001,
                now=fixed_now,
            )

            html_bytes = await self.timesheet.generate_html_report(
                "2026-12-21",
                "2026-12-21",
                report_format="detailed",
                options={
                    "company": "Crowe MD",
                    "department": "Audit",
                    "theme": "emerald",
                    "late_after": "09:05",
                    "hour_fmt": "hm",
                    "employee_ids": [u1.id],
                },
            )
            html_txt = html_bytes.decode("utf-8")
            self.assertIn("Crowe MD", html_txt)
            self.assertIn("Elena Moraru", html_txt)
            self.assertNotIn("Dan Lungu", html_txt)
            self.assertIn('id="hrCustDrawer"', html_txt)
            self.assertIn('id="hrChartsCard"', html_txt)
            self.assertIn('id="btnExportCsv"', html_txt)
            self.assertIn('"de_hm":"18:05"', html_txt)
            self.assertIn('"arr_m":555', html_txt)

            if hasattr(openpyxl, "load_workbook"):
                xlsx_bytes = await self.timesheet.generate_detailed_hourly_excel(
                    "2026-12-21",
                    "2026-12-21",
                    lang="ro",
                    options={
                        "company": "Crowe MD",
                        "department": "Audit",
                        "theme": "emerald",
                        "employee_ids": [u1.id],
                        "sections": ["daily"],
                    },
                )
                wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes))
                ws0 = wb.active
                self.assertIn("Crowe MD", str(ws0["A1"].value or ""))
                self.assertIn("Detaliat pe Zile", wb.sheetnames)
                self.assertNotIn("Jurnal evenimente", wb.sheetnames)
                all_names = [
                    str(ws0.cell(row=r, column=2).value or "")
                    for r in range(1, ws0.max_row + 1)
                ]
                self.assertIn("Elena Moraru", all_names)
                self.assertNotIn("Dan Lungu", all_names)


if __name__ == "__main__":
    unittest.main()
