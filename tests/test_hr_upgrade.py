from __future__ import annotations

from datetime import datetime, time
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from zoneinfo import ZoneInfo

# Load stdlib shims so real Database, TimesheetService, and webapp_api run in minimal Python
import tests.test_profile_stats  # noqa: F401
from aiohttp import web

if web.HTTPUnauthorized.__init__ is BaseException.__init__ or web.HTTPUnauthorized.__init__ is Exception.__init__:
    class _ShimHTTPUnauthorized(web.HTTPUnauthorized):
        def __init__(self, *args, **kwargs):
            super().__init__(*args)
            self.kwargs = kwargs
    web.HTTPUnauthorized = _ShimHTTPUnauthorized  # type: ignore[misc]

from config import Settings
from database import Database
from org_structure import (
    DEFAULT_ORG_DEPARTMENTS,
    build_org_catalog,
    get_department_label,
    get_position_label,
    validate_dept_position,
)
from services.activity_log import is_valid_fio, validate_and_normalize_fio
from services.auto_clear_service import run_auto_clear_presence_if_due
from services.timesheet_service import TimesheetService, compute_department_breakdown
from services.webapp_api import _authenticate_portal


def _make_settings(db_path: Path) -> Settings:
    tz = ZoneInfo("Europe/Chisinau")
    return Settings(
        bot_token="123456:TEST_BOT_TOKEN_FOR_HR_UPGRADE",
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
        portal_api_key="portal-super-secret-token-12345",
        extra_departments_json="",
    )


class HrUpgradeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "hr_test.db"
        self.settings = _make_settings(self.db_path)
        self.db = Database(self.settings)
        await self.db.connect()
        self.ts_svc = TimesheetService(self.db, self.settings)

    async def asyncTearDown(self) -> None:
        await self.db.close()
        self._tmp.cleanup()

    async def test_org_catalog_strict_validation_bilingual_and_dynamic_stagiari(self) -> None:
        catalog = await self.db.get_org_catalog()
        keys = {d["key"] for d in catalog}
        for required in ("managing_partner", "legal", "accounting", "sales_marketing", "administrative", "it"):
            self.assertIn(required, keys)

        # Valid pair passes
        ok, d_key, p_key = validate_dept_position(catalog, "legal", "junior_lawyer")
        self.assertTrue(ok)
        self.assertEqual((d_key, p_key), ("legal", "junior_lawyer"))

        # Mismatched department/position fails
        ok_bad, _, _ = validate_dept_position(catalog, "legal", "it_specialist")
        self.assertFalse(ok_bad)
        ok_missing, _, _ = validate_dept_position(catalog, "unknown_dept", "junior_lawyer")
        self.assertFalse(ok_missing)

        # Trilingual labels RU / RO / EN
        self.assertEqual(get_department_label(catalog, "legal", "ro"), "Departamentul Juridic")
        self.assertEqual(get_department_label(catalog, "legal", "ru"), "Юридический отдел")
        self.assertEqual(get_department_label(catalog, "legal", "en"), "Legal Department")
        self.assertEqual(get_position_label(catalog, "legal", "junior_lawyer", "ro"), "Jurist junior")
        self.assertEqual(get_position_label(catalog, "legal", "junior_lawyer", "ru"), "Младший юрист")
        self.assertEqual(get_position_label(catalog, "legal", "junior_lawyer", "en"), "Junior Lawyer")

        # Dynamically add Stagiari / Стажёры department via HR method
        updated = await self.db.add_custom_org_department(
            key="stagiari",
            name_ru="Стажёры",
            name_ro="Stagiari",
            name_en="Interns",
            positions=[
                {"key": "intern_general", "name_ru": "Стажёр", "name_ro": "Stagiar", "name_en": "Intern"},
                {"key": "intern_it", "name_ru": "IT-стажёр", "name_ro": "Stagiar IT", "name_en": "IT Intern"},
            ],
        )
        ok_stag, _, _ = validate_dept_position(updated, "stagiari", "intern_it")
        self.assertTrue(ok_stag)
        self.assertEqual(get_department_label(updated, "stagiari", "ro"), "Stagiari")
        self.assertEqual(get_department_label(updated, "stagiari", "ru"), "Стажёры")

        # Persisted in DB settings
        reloaded = await self.db.get_org_catalog()
        ok_reloaded, _, _ = validate_dept_position(reloaded, "stagiari", "intern_general")
        self.assertTrue(ok_reloaded)

    async def test_registration_and_hr_department_transfer(self) -> None:
        u = await self.db.register_user(
            20001,
            "Alina Degteva",
            language="ro",
            department_key="legal",
            position_key="junior_lawyer",
        )
        self.assertEqual(u.department_key, "legal")
        self.assertEqual(u.position_key, "junior_lawyer")

        # HR transfers employee to IT -> IT Specialist without losing ID/history
        updated = await self.db.update_user_org(u.id, "it", "it_specialist")
        self.assertIsNotNone(updated)
        assert updated is not None
        self.assertEqual(updated.id, u.id)
        self.assertEqual(updated.department_key, "it")
        self.assertEqual(updated.position_key, "it_specialist")

    async def test_partial_day_leave_and_remote_rest_of_day_hours_math(self) -> None:
        u = await self.db.register_user(
            20002,
            "Denis Fullstack",
            language="ru",
            department_key="it",
            position_key="it_specialist",
        )
        # Ensure user start_date covers test dates
        await self.db.conn.execute("UPDATE users SET registered_date = ? WHERE id = ?", ("2026-12-01", u.id))
        await self.db.conn.commit()

        # Partial vacation 14:00-18:00 (240 min) on 2026-12-15
        ev_vac, _ = await self.db.record_leave_or_remote(
            u.id,
            event_type="concediu",
            start_date="2026-12-15",
            end_date="2026-12-15",
            actor_telegram_id=u.telegram_id,
            day_scope="partial",
            start_time="14:00",
            end_time="18:00",
            duration_minutes=240,
            comment="Половина дня в счёт отпуска",
        )
        self.assertEqual(ev_vac.day_scope, "partial")

        # Rest-of-day remote on 2026-12-16 from 13:00 to 18:00 (full 8h preserved)
        ev_rem, _ = await self.db.record_leave_or_remote(
            u.id,
            event_type="remote",
            start_date="2026-12-16",
            end_date="2026-12-16",
            actor_telegram_id=u.telegram_id,
            day_scope="rest_of_day",
            start_time="13:00",
            end_time="18:00",
            duration_minutes=300,
        )
        self.assertEqual(ev_rem.day_scope, "rest_of_day")

        _, dates, matrix, _, _ = await self.ts_svc.resolve_period("2026-12-15", "2026-12-16")
        self.assertEqual(dates, ["2026-12-15", "2026-12-16"])

        rd_vac = matrix[u.id]["2026-12-15"]
        self.assertEqual(rd_vac.partial_leave_minutes, 240)
        self.assertAlmostEqual(rd_vac.worked_hours, 4.0)

        rd_rem = matrix[u.id]["2026-12-16"]
        self.assertEqual(rd_rem.remote_rest_from, "13:00")
        self.assertAlmostEqual(rd_rem.worked_hours, 8.0)

    async def test_exit_will_return_no_remote_rest_and_absent_rest_hours_math(self) -> None:
        tz = self.settings.tz
        u = await self.db.register_user(
            20003,
            "Anna Devciolu",
            language="ru",
            department_key="sales_marketing",
            position_key="project_manager",
        )
        await self.db.conn.execute("UPDATE users SET registered_date = ? WHERE id = ?", ("2026-12-01", u.id))
        await self.db.conn.commit()

        # Day 1: Leaves at 14:00, will NOT return, works remote for rest of day
        now1 = datetime(2026, 12, 15, 14, 0, tzinfo=tz)
        await self.db.record_arrival(u.id, "2026-12-15", arrival_mode="exact", arrival_time="09:00", now=now1)
        ex_remote, lv_remote = await self.db.record_exit_no_return(
            u.id,
            work_date="2026-12-15",
            after_exit_mode="remote_rest",
            comment="Еду домой, продолжу онлайн",
            now=now1,
        )
        self.assertFalse(ex_remote.will_return)
        self.assertEqual(ex_remote.after_exit_mode, "remote_rest")
        self.assertIsNotNone(lv_remote)

        # Day 2: Leaves at 15:00, will NOT return, absent for rest of day (3h remaining -> 180 min)
        now2 = datetime(2026, 12, 16, 15, 0, tzinfo=tz)
        await self.db.record_arrival(u.id, "2026-12-16", arrival_mode="exact", arrival_time="09:00", now=now2)
        ex_abs, lv_abs = await self.db.record_exit_no_return(
            u.id,
            work_date="2026-12-16",
            after_exit_mode="absent_rest",
            comment="Семейные обстоятельства",
            now=now2,
        )
        self.assertFalse(ex_abs.will_return)
        self.assertEqual(ex_abs.after_exit_mode, "absent_rest")
        self.assertEqual(ex_abs.duration_minutes, 180)
        self.assertIsNone(lv_abs)

        _, _, matrix, _, _ = await self.ts_svc.resolve_period("2026-12-15", "2026-12-16")
        rd_day1 = matrix[u.id]["2026-12-15"]
        self.assertEqual(rd_day1.remote_rest_from, "14:00")
        self.assertAlmostEqual(rd_day1.worked_hours, 8.0)

        # Day 2: worked 09:00-15:00 = 6h (no double deduction from exit)
        rd_day2 = matrix[u.id]["2026-12-16"]
        self.assertAlmostEqual(rd_day2.worked_hours, 6.0)

    async def test_extra_hours_crud_and_department_breakdown(self) -> None:
        u1 = await self.db.register_user(
            20004,
            "Dina Statnii",
            language="ro",
            department_key="accounting",
            position_key="accountant",
        )
        u2 = await self.db.register_user(
            20005,
            "Gabriela HR",
            language="ro",
            department_key="administrative",
            position_key="hr_manager",
        )
        await self.db.conn.execute("UPDATE users SET registered_date = ?", ("2026-12-01",))
        await self.db.conn.commit()

        e1 = await self.db.add_extra_hours(
            u1.id,
            work_date="2026-12-15",
            minutes=150,
            comment="Raport trimestrial",
            actor_telegram_id=u1.telegram_id,
        )
        e2 = await self.db.add_extra_hours(
            u1.id,
            work_date="2026-12-15",
            start_time="18:00",
            end_time="20:00",
            comment="Audit",
            actor_telegram_id=u1.telegram_id,
        )
        extras = await self.db.get_extra_hours_range("2026-12-15", "2026-12-15", user_id=u1.id)
        self.assertEqual(len(extras), 2)
        self.assertEqual(sum(x.minutes for x in extras), 270)

        # Delete one extra entry
        deleted = await self.db.delete_extra_hours(e2.id, user_id=u1.id)
        self.assertIsNotNone(deleted)

        users, dates, matrix, _, _ = await self.ts_svc.resolve_period("2026-12-15", "2026-12-15")
        r1 = matrix[u1.id]["2026-12-15"]
        self.assertEqual(r1.extra_minutes, 150)
        self.assertAlmostEqual(r1.extra_hours, 2.5)
        self.assertEqual(e1.minutes, 150)

        catalog = await self.db.get_org_catalog()
        breakdown = compute_department_breakdown(users, dates, matrix, catalog, lang="ru", ref_date="2026-12-15")
        by_key = {row["key"]: row for row in breakdown}
        self.assertEqual(by_key["accounting"]["employees"], 1)
        self.assertAlmostEqual(by_key["accounting"]["extra_hours"], 2.5)
        self.assertEqual(by_key["administrative"]["employees"], 1)

    async def test_portal_bearer_auth(self) -> None:
        good_req = SimpleNamespace(
            headers={"Authorization": "Bearer portal-super-secret-token-12345"},
            query={"lang": "ro"},
        )
        lang = await _authenticate_portal(good_req, self.db, self.settings)
        self.assertEqual(lang, "ro")

        bad_req = SimpleNamespace(
            headers={"Authorization": "Bearer wrong-token"},
            query={},
        )
        with self.assertRaises(web.HTTPUnauthorized):
            await _authenticate_portal(bad_req, self.db, self.settings)

        missing_req = SimpleNamespace(headers={}, query={})
        with self.assertRaises(web.HTTPUnauthorized):
            await _authenticate_portal(missing_req, self.db, self.settings)

    def test_build_org_catalog_with_env_json(self) -> None:
        self.assertGreaterEqual(len(DEFAULT_ORG_DEPARTMENTS), 6)
        extra = '[{"key":"audit","name_ru":"Аудит","name_ro":"Audit","name_en":"Audit","positions":[{"key":"auditor","name_ru":"Аудитор","name_ro":"Auditor","name_en":"Auditor"}]}]'
        merged = build_org_catalog(env_extra_json=extra)
        ok, _, _ = validate_dept_position(merged, "audit", "auditor")
        self.assertTrue(ok)

    async def test_calendar_notes_crud(self) -> None:
        u = await self.db.register_user(
            20010,
            "Elena Note",
            language="ru",
            department_key="legal",
            position_key="junior_lawyer",
        )
        n1 = await self.db.add_calendar_note(u.id, "2026-12-18", "Подготовить договор к 15:00")
        n2 = await self.db.add_calendar_note(u.id, "2026-12-18", "Созвон с клиентом")
        notes = await self.db.get_calendar_notes_range(u.id, "2026-12-01", "2026-12-31")
        self.assertEqual([n.id for n in notes], [n1.id, n2.id])
        self.assertEqual(notes[0].text, "Подготовить договор к 15:00")

        deleted = await self.db.delete_calendar_note(n1.id, user_id=u.id)
        self.assertIsNotNone(deleted)
        after = await self.db.get_calendar_notes_range(u.id, "2026-12-01", "2026-12-31")
        self.assertEqual([n.id for n in after], [n2.id])

    async def test_org_add_position_and_delete_custom_department(self) -> None:
        # Add a position directly to a base department
        updated = await self.db.add_position_to_org_department(
            department_key="legal",
            name_ru="Корпоративный юрист",
            name_ro="Jurist corporativ",
            name_en="Corporate Counsel",
        )
        legal_dept = next(d for d in updated if d["key"] == "legal")
        added_pos = next(p for p in legal_dept["positions"] if p["names"]["ru"] == "Корпоративный юрист")
        self.assertEqual(added_pos["names"]["ro"], "Jurist corporativ")

        # Add and then delete a custom department
        await self.db.add_custom_org_department(
            key="tax_advisory",
            name_ru="Налоговый консалтинг",
            name_ro="Consultanță fiscală",
            name_en="Tax Advisory",
            positions=[{"key": "tax_consultant", "name_ru": "Налоговый консультант", "name_ro": "Consultant fiscal", "name_en": "Tax Consultant"}],
        )
        with_tax = await self.db.get_org_catalog()
        self.assertIn("tax_advisory", {d["key"] for d in with_tax})

        after_delete = await self.db.delete_custom_org_department("tax_advisory")
        self.assertNotIn("tax_advisory", {d["key"] for d in after_delete})

        # Base departments cannot be deleted
        with self.assertRaises(ValueError):
            await self.db.delete_custom_org_department("legal")

    async def test_portal_customization_persistence(self) -> None:
        defaults = await self.db.get_portal_customization()
        self.assertEqual(defaults["sidebar_accent"], "navy")
        self.assertEqual(defaults["brand_accent"], "gold")
        self.assertEqual(defaults["table_density"], "comfortable")
        self.assertEqual(defaults["work_days"], [1, 2, 3, 4, 5])
        self.assertEqual(defaults["pdf_orientation"], "landscape")

        saved = await self.db.save_portal_customization({
            "company_name": "Crowe Moldova",
            "portal_subtitle": "HR · Time Control",
            "sidebar_accent": "cobalt",
            "brand_accent": "emerald",
            "table_density": "spacious",
            "default_sort": "dept",
            "show_extra_col": False,
            "show_partial_col": True,
            "show_kpi_strip": False,
            "lunch_free_minutes": 45,
            "late_grace_minutes": 15,
            "hours_rounding": "15m",
            "work_days": [1, 2, 3, 4, 5, 6],
            "allow_partial_day": True,
            "require_exit_comment": True,
            "morning_reminder_time": "09:20",
            "pdf_orientation": "portrait",
            "report_signer_hr": "Gabriela HR",
            "report_signer_director": "Ion Director",
        })
        self.assertEqual(saved["company_name"], "Crowe Moldova")
        self.assertEqual(saved["sidebar_accent"], "cobalt")
        self.assertEqual(saved["brand_accent"], "emerald")
        self.assertEqual(saved["table_density"], "spacious")
        self.assertEqual(saved["default_sort"], "dept")
        self.assertFalse(saved["show_extra_col"])
        self.assertFalse(saved["show_kpi_strip"])
        self.assertEqual(saved["lunch_free_minutes"], 45)
        self.assertEqual(saved["late_grace_minutes"], 15)
        self.assertEqual(saved["hours_rounding"], "15m")
        self.assertEqual(saved["work_days"], [1, 2, 3, 4, 5, 6])
        self.assertTrue(saved["require_exit_comment"])
        self.assertEqual(saved["morning_reminder_time"], "09:20")
        self.assertEqual(saved["pdf_orientation"], "portrait")
        self.assertEqual(saved["report_signer_hr"], "Gabriela HR")

        reloaded = await self.db.get_portal_customization()
        self.assertEqual(reloaded["company_name"], "Crowe Moldova")
        self.assertEqual(reloaded["sidebar_accent"], "cobalt")
        self.assertEqual(reloaded["brand_accent"], "emerald")
        self.assertEqual(reloaded["table_density"], "spacious")
        self.assertEqual(reloaded["work_days"], [1, 2, 3, 4, 5, 6])
        self.assertEqual(reloaded["pdf_orientation"], "portrait")
        self.assertEqual(reloaded["report_signer_director"], "Ion Director")
        self.assertFalse(reloaded["show_extra_col"])

    def test_strict_fio_validation(self) -> None:
        # Valid RU / RO / EN / hyphenated / 3-part FIOs
        ok1, norm1 = validate_and_normalize_fio("  иван   петров  ")
        self.assertTrue(ok1)
        self.assertEqual(norm1, "Иван Петров")

        ok2, norm2 = validate_and_normalize_fio("ana-maria popescu")
        self.assertTrue(ok2)
        self.assertEqual(norm2, "Ana-Maria Popescu")

        ok3, norm3 = validate_and_normalize_fio("Иванов Иван Иванович")
        self.assertTrue(ok3)
        self.assertEqual(norm3, "Иванов Иван Иванович")

        ok4, norm4 = validate_and_normalize_fio("Ștefan Țurcanu")
        self.assertTrue(ok4)
        self.assertEqual(norm4, "Ștefan Țurcanu")

        # Invalid nicknames, digits, single words, handles, repeated chars, placeholders
        bad_inputs = [
            "vasya",
            "Alina",
            "pro100_dev",
            "@alina_crowe",
            "Иван 123",
            "test user",
            "admin bot",
            "аааа бббб",
            "Иван Иван",
            "user_name",
            "https://t.me/test",
            "😀 Иван Петров",
            "A B",
        ]
        for bad in bad_inputs:
            self.assertFalse(is_valid_fio(bad), f"Expected FIO validator to reject: {bad!r}")

    async def test_per_user_custom_auto_clear_earlier_and_later(self) -> None:
        tz = self.settings.tz
        work_date = "2026-12-18"

        u_early = await self.db.register_user(
            30001, "Иван Ранний", language="ru", department_key="legal", position_key="junior_lawyer"
        )
        u_default = await self.db.register_user(
            30002, "Мария Обычная", language="ru", department_key="accounting", position_key="accountant"
        )
        u_late = await self.db.register_user(
            30003, "Денис Поздний", language="ru", department_key="it", position_key="it_specialist"
        )

        # Configure global auto-clear 22:00, custom earlier 19:00 and later 23:00
        await self.db.set_auto_clear_settings(enabled=True, time_hhmm="22:00")
        await self.db.set_user_auto_clear_time(u_early.id, "19:00")
        await self.db.set_user_auto_clear_time(u_late.id, "23:00")

        # Verify persisted on user records
        u_early_ref = await self.db.get_user_by_id(u_early.id)
        u_default_ref = await self.db.get_user_by_id(u_default.id)
        u_late_ref = await self.db.get_user_by_id(u_late.id)
        assert u_early_ref and u_default_ref and u_late_ref
        self.assertEqual(u_early_ref.auto_clear_time, "19:00")
        self.assertIsNone(u_default_ref.auto_clear_time)
        self.assertEqual(u_late_ref.auto_clear_time, "23:00")

        # All 3 check in at 09:00
        t_arr = datetime(2026, 12, 18, 9, 0, tzinfo=tz)
        for u in (u_early, u_default, u_late):
            await self.db.record_arrival(u.id, work_date, arrival_mode="exact", arrival_time="09:00", now=t_arr)

        # 1) At 19:05 -> ONLY u_early is cleared
        cleared_19 = await run_auto_clear_presence_if_due(
            self.db, self.settings, now=datetime(2026, 12, 18, 19, 5, tzinfo=tz)
        )
        self.assertEqual([u.id for u in cleared_19], [u_early.id])
        s_early = await self.db.get_presence_sessions(u_early.id, work_date)
        s_default = await self.db.get_presence_sessions(u_default.id, work_date)
        s_late = await self.db.get_presence_sessions(u_late.id, work_date)
        self.assertEqual(s_early[-1].end_time, "19:00")
        self.assertEqual(s_early[-1].end_marked_by, "auto")
        self.assertIsNone(s_default[-1].end_time)
        self.assertIsNone(s_late[-1].end_time)

        # 2) At 22:05 -> ONLY u_default is cleared (u_late is NOT prematurely cleared!)
        cleared_22 = await run_auto_clear_presence_if_due(
            self.db, self.settings, now=datetime(2026, 12, 18, 22, 5, tzinfo=tz)
        )
        self.assertEqual([u.id for u in cleared_22], [u_default.id])
        s_default = await self.db.get_presence_sessions(u_default.id, work_date)
        s_late = await self.db.get_presence_sessions(u_late.id, work_date)
        self.assertEqual(s_default[-1].end_time, "22:00")
        self.assertEqual(s_default[-1].end_marked_by, "auto")
        self.assertIsNone(s_late[-1].end_time)

        # 3) At 23:05 -> u_late is cleared
        cleared_23 = await run_auto_clear_presence_if_due(
            self.db, self.settings, now=datetime(2026, 12, 18, 23, 5, tzinfo=tz)
        )
        self.assertEqual([u.id for u in cleared_23], [u_late.id])
        s_late = await self.db.get_presence_sessions(u_late.id, work_date)
        self.assertEqual(s_late[-1].end_time, "23:00")
        self.assertEqual(s_late[-1].end_marked_by, "auto")

        # 4) Calling again at 23:10 does not double-clear anyone
        cleared_again = await run_auto_clear_presence_if_due(
            self.db, self.settings, now=datetime(2026, 12, 18, 23, 10, tzinfo=tz)
        )
        self.assertEqual(cleared_again, [])

    async def test_delete_user_wipes_account_and_fsm_for_reregistration(self) -> None:
        tg_id = 30099
        u = await self.db.register_user(
            tg_id,
            "Алексей Возвратный",
            language="ru",
            department_key="it",
            position_key="it_specialist",
        )
        # Seed a Telegram FSM state for this user
        await self.db.conn.execute(
            "INSERT INTO fsm_states (key, state, data) VALUES (?, ?, ?)",
            (f"12345:{tg_id}:{tg_id}", "SomeState:active", "{}"),
        )
        await self.db.conn.commit()

        deleted = await self.db.delete_user(u.id)
        self.assertTrue(deleted)

        # User and FSM state are completely gone
        self.assertIsNone(await self.db.get_user_by_telegram_id(tg_id))
        cur = await self.db.conn.execute("SELECT key FROM fsm_states WHERE key LIKE ?", (f"%:{tg_id}:%",))
        self.assertIsNone(await cur.fetchone())

        # Returning employee can cleanly register again from scratch
        u_new = await self.db.register_user(
            tg_id,
            "Алексей Возвратный",
            language="ru",
            department_key="legal",
            position_key="junior_lawyer",
        )
        self.assertEqual(u_new.telegram_id, tg_id)
        self.assertEqual(u_new.department_key, "legal")


if __name__ == "__main__":
    unittest.main()
