from __future__ import annotations

from datetime import datetime, time
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from zoneinfo import ZoneInfo

import tests.test_profile_stats  # noqa: F401
from config import Settings
from database import Database, LeaveEvent, OfficeExit
from services.assistant_service import parse_local_command
from services.reports import ReportService
from services.timesheet_service import (
    ResolvedDay,
    TimesheetService,
    classify_presence_bucket,
    get_active_remote_window,
)
from services.webapp_api import _build_office_roster_payload, _build_state_payload


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_TEAM_PRESENCE",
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
        admin_web_password="test-password",
        gemini_api_key="",
        allowed_public_hosts=frozenset({"time.crowe.example"}),
        company_name="Crowe",
    )


def _rd(
    *,
    status: str = "present",
    open_exit: OfficeExit | None = None,
    departure_time: str | None = None,
    remote_rest_from: str | None = None,
    partial_leaves: tuple[LeaveEvent, ...] = (),
) -> ResolvedDay:
    return ResolvedDay(
        user_id=1,
        work_date="2026-12-21",
        status=status,
        is_weekend=False,
        is_default=False,
        is_manual_override=False,
        base_minutes=480,
        deducted_minutes=0,
        worked_minutes=480,
        worked_minutes_override=None,
        note="private note",
        exits=(open_exit,) if open_exit else (),
        open_exit=open_exit,
        departure_time=departure_time,
        remote_rest_from=remote_rest_from,
        partial_leaves=partial_leaves,
    )


def _leave(event_type: str, start_time: str, end_time: str, day_scope: str = "partial") -> LeaveEvent:
    return LeaveEvent(
        id=1,
        user_id=1,
        event_type=event_type,
        start_date="2026-12-21",
        end_date="2026-12-21",
        comment="",
        created_by_telegram_id=1,
        created_at="2026-12-21T08:00:00+02:00",
        day_scope=day_scope,
        start_time=start_time,
        end_time=end_time,
        duration_minutes=120,
    )


def _open_exit() -> OfficeExit:
    return OfficeExit(
        id=1,
        user_id=1,
        work_date="2026-12-21",
        reason_type="personal",
        is_deductible=True,
        start_time="2026-12-21T14:00:00+02:00",
        end_time=None,
        duration_minutes=None,
        expected_minutes=60,
        comment="визит к стоматологу",
        reminded=False,
        created_at="2026-12-21T14:00:00+02:00",
        returned_at=None,
    )


class PresenceClassifierAndParserTests(unittest.TestCase):
    def test_classify_presence_bucket_all_scenarios(self) -> None:
        self.assertEqual(classify_presence_bucket(_rd(status="present"), "10:00"), "in_office")
        self.assertEqual(classify_presence_bucket(_rd(status="remote"), "10:00"), "remote")
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", remote_rest_from="13:00"), "12:59"),
            "in_office",
        )
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", remote_rest_from="13:00"), "13:00"),
            "remote",
        )
        partial_rem = (_leave("remote", "14:00", "16:00"),)
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", partial_leaves=partial_rem), "13:30"),
            "in_office",
        )
        self.assertIsNone(get_active_remote_window(_rd(status="present", partial_leaves=partial_rem), "13:30"))
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", partial_leaves=partial_rem), "14:30"),
            "remote",
        )
        self.assertEqual(
            get_active_remote_window(_rd(status="present", partial_leaves=partial_rem), "14:30"),
            "14:00–16:00",
        )
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", partial_leaves=partial_rem), "16:00"),
            "in_office",
        )
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", open_exit=_open_exit()), "14:15"),
            "out_now",
        )
        self.assertEqual(
            classify_presence_bucket(_rd(status="present", departure_time="17:45"), "18:00"),
            "departed",
        )
        self.assertEqual(
            classify_presence_bucket(_rd(status="remote", departure_time="17:30"), "18:00"),
            "departed",
        )
        for away_st in ("concediu", "medical", "absent", "day_off", "no_data"):
            self.assertEqual(classify_presence_bucket(_rd(status=away_st), "11:00"), "away")

    def test_assistant_team_presence_queries_vs_booking(self) -> None:
        from datetime import date

        today = date(2026, 12, 21)
        cases = [
            ("кто работает удалённо?", "remote"),
            ("кто сейчас в офисе?", "office"),
            ("кто в офисе и кто на удалёнке?", "all"),
            ("список сотрудников", "all"),
            ("who is remote today?", "remote"),
            ("who's in the office?", "office"),
            ("team status", "all"),
            ("cine lucrează remote?", "remote"),
            ("cine e la birou?", "office"),
            ("lista angajaților", "all"),
        ]
        for msg, expected_mode in cases:
            plan = parse_local_command(msg, today=today, lang="ru")
            self.assertEqual(plan["action"], "team_presence", f"Failed for {msg!r}: {plan}")
            self.assertEqual(plan["filter_mode"], expected_mode, f"Bad mode for {msg!r}: {plan}")

        booking = parse_local_command("Завтра работаю удалённо", today=today, lang="ru")
        self.assertEqual(booking["action"], "record_leave")
        self.assertEqual(booking["event_type"], "remote")

        booking_en = parse_local_command("Working remote tomorrow", today=today, lang="en")
        self.assertEqual(booking_en["action"], "record_leave")
        self.assertEqual(booking_en["event_type"], "remote")

    def test_keyboards_expose_team_presence_to_non_admin(self) -> None:
        import keyboards

        try:
            markup = keyboards.main_menu_keyboard(
                is_admin=False,
                lang="ru",
                webapp_url="https://time.crowe.example/app",
            )
            team_kb = keyboards.team_presence_keyboard(
                {"total": 5, "in_office": 3, "remote": 2},
                active_filter="remote",
                lang="ru",
            )
        except Exception as exc:
            if not hasattr(keyboards.InlineKeyboardBuilder, "row"):
                self.skipTest(f"aiogram stub lacks InlineKeyboardBuilder: {exc}")
            raise
        if markup is None or not hasattr(markup, "inline_keyboard"):
            self.skipTest("aiogram stub does not build real InlineKeyboardMarkup")

        all_cbs = [
            getattr(btn, "callback_data", None)
            for row in markup.inline_keyboard
            for btn in row
            if getattr(btn, "callback_data", None)
        ]
        self.assertIn("usr:team:all", all_cbs)

        t_cbs = [
            getattr(btn, "callback_data", None)
            for row in team_kb.inline_keyboard
            for btn in row
            if getattr(btn, "callback_data", None)
        ]
        for expected in ("usr:team:all", "usr:team:office", "usr:team:remote", "usr:home"):
            self.assertIn(expected, t_cbs)


class TeamPresenceIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "team_presence.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.ts_svc = TimesheetService(self.db, self.settings)
        self.report_svc = ReportService(self.db, self.settings)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    async def test_team_presence_text_and_privacy_split(self) -> None:
        tz = self.settings.tz
        now = datetime(2026, 12, 21, 14, 30, tzinfo=tz)
        today_iso = now.date().isoformat()

        admin_u = await self.db.register_user(
            9990001, "Admin One", language="ru", department_key="administrative", position_key="hr_manager"
        )
        emp_office = await self.db.register_user(
            7001001, "Alina Office", language="ru", department_key="legal", position_key="junior_lawyer"
        )
        emp_remote = await self.db.register_user(
            7001002, "Denis Remote", language="ru", department_key="it", position_key="it_specialist"
        )
        emp_rest = await self.db.register_user(
            7001003, "Victor RestRemote", language="ru", department_key="sales_marketing", position_key="project_manager"
        )
        emp_out = await self.db.register_user(
            7001004, "Elena SteppedOut", language="ru", department_key="accounting", position_key="accountant"
        )
        for u in (admin_u, emp_office, emp_remote, emp_rest, emp_out):
            await self.db.conn.execute(
                "UPDATE users SET registered_date = ? WHERE id = ?", ("2026-12-01", u.id)
            )
        await self.db.conn.commit()

        await self.db.record_arrival(emp_office.id, today_iso, arrival_mode="exact", arrival_time="09:05", now=now)
        await self.db.record_leave_or_remote(
            emp_remote.id,
            event_type="remote",
            start_date=today_iso,
            end_date=today_iso,
            actor_telegram_id=emp_remote.telegram_id,
        )
        await self.db.record_leave_or_remote(
            emp_rest.id,
            event_type="remote",
            start_date=today_iso,
            end_date=today_iso,
            actor_telegram_id=emp_rest.telegram_id,
            day_scope="rest_of_day",
            start_time="13:00",
            end_time="18:00",
            duration_minutes=300,
        )
        await self.db.create_office_exit(
            emp_out.id,
            work_date=today_iso,
            reason_type="personal",
            start_time=datetime(2026, 12, 21, 14, 5, tzinfo=tz).isoformat(),
            end_time=None,
            duration_minutes=None,
            comment="визит к стоматологу",
        )

        # Text builder across RU/RO/EN & filters
        for lang in ("ru", "ro", "en"):
            txt_all, counts = await self.ts_svc.build_team_presence_text(
                lang=lang, filter_mode="all", html_format=True, now_dt=now
            )
            self.assertEqual(counts["in_office"], 2)  # admin_u + emp_office
            self.assertEqual(counts["remote"], 2)     # emp_remote + emp_rest
            self.assertEqual(counts["out_now"], 1)    # emp_out
            self.assertNotIn("визит к стоматологу", txt_all)
            self.assertIn("Alina Office", txt_all)
            self.assertIn("Denis Remote", txt_all)
            self.assertIn("Victor RestRemote", txt_all)

            txt_rem, _ = await self.ts_svc.build_team_presence_text(
                lang=lang, filter_mode="remote", html_format=False, now_dt=now
            )
            self.assertNotIn("<b>", txt_rem)
            self.assertIn("Denis Remote", txt_rem)
            self.assertIn("Victor RestRemote", txt_rem)
            self.assertNotIn("Alina Office", txt_rem)

            txt_off, _ = await self.ts_svc.build_team_presence_text(
                lang=lang, filter_mode="office", html_format=False, now_dt=now
            )
            self.assertIn("Alina Office", txt_off)
            self.assertNotIn("Denis Remote", txt_off)

        # Privacy split in roster & _build_state_payload
        pub_roster = await _build_office_roster_payload(
            self.settings, self.report_svc, "ru", include_admin_details=False
        )
        adm_roster = await _build_office_roster_payload(
            self.settings, self.report_svc, "ru", include_admin_details=True
        )
        self.assertNotIn("auto_clear", pub_roster)
        self.assertIn("auto_clear", adm_roster)

        forbidden_pub_keys = {
            "telegram_id",
            "note",
            "open_exit",
            "deducted_minutes",
            "worked_minutes",
            "sessions",
            "arrival_marked_by",
            "departure_marked_by",
        }
        for row in pub_roster["employees"]:
            self.assertFalse(forbidden_pub_keys & set(row.keys()), f"Leaked private keys: {row.keys()}")
        for row in adm_roster["employees"]:
            self.assertIn("telegram_id", row)
            self.assertIn("worked_minutes", row)

        # Non-admin _build_state_payload must include sanitized office_roster
        tg_user = SimpleNamespace(
            id=emp_office.telegram_id,
            username="alina",
            first_name="Alina",
            last_name="Office",
            language_code="ru",
        )
        parsed = SimpleNamespace(user=tg_user)
        state = await _build_state_payload(parsed, self.db, self.settings, self.report_svc)
        self.assertIsNotNone(state["office_roster"])
        self.assertNotIn("auto_clear", state["office_roster"])
        self.assertTrue(all("telegram_id" not in e for e in state["office_roster"]["employees"]))
