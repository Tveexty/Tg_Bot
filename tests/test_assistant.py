from __future__ import annotations

from datetime import date
import importlib.util
from pathlib import Path
import unittest

_MOD_PATH = Path(__file__).resolve().parent.parent / "services" / "assistant_service.py"
_SPEC = importlib.util.spec_from_file_location("assistant_service", _MOD_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)

parse_local_command = _MOD.parse_local_command
resolve_weekday_date = _MOD.resolve_weekday_date
validate_assistant_plan = _MOD.validate_assistant_plan


class AssistantParserTests(unittest.TestCase):
    def test_user_exact_phrase_thursday_to_next_monday(self) -> None:
        # Thursday 2026-12-10 -> tomorrow is Fri 2026-12-11, next Monday is 2026-12-14
        plan = parse_local_command(
            "я ухожу в отпуск с завтрешнего дня до следующего понедельника",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(plan["action"], "record_leave")
        self.assertEqual(plan["event_type"], "concediu")
        self.assertEqual(plan["start_date"], "2026-12-11")
        self.assertEqual(plan["end_date"], "2026-12-14")

    def test_vacation_from_tomorrow_until_next_monday_when_today_is_sunday(self) -> None:
        # Sunday 2026-12-13 -> tomorrow is Mon 2026-12-14, next Monday strictly after start is 2026-12-21
        plan = parse_local_command(
            "ухожу в отпуск с завтрашнего дня до следующего понедельника",
            today=date(2026, 12, 13),
            lang="ru",
        )
        self.assertEqual(plan["action"], "record_leave")
        self.assertEqual(plan["start_date"], "2026-12-14")
        self.assertEqual(plan["end_date"], "2026-12-21")

    def test_romanian_vacation_range(self) -> None:
        plan = parse_local_command(
            "Merg în concediu de mâine până lunea viitoare",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(plan["action"], "record_leave")
        self.assertEqual(plan["event_type"], "concediu")
        self.assertEqual(plan["start_date"], "2026-12-11")
        self.assertEqual(plan["end_date"], "2026-12-14")

    def test_english_vacation_and_remote(self) -> None:
        p1 = parse_local_command(
            "I'm taking vacation from tomorrow until next Monday",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(p1["action"], "record_leave")
        self.assertEqual(p1["event_type"], "concediu")
        self.assertEqual(p1["start_date"], "2026-12-11")
        self.assertEqual(p1["end_date"], "2026-12-14")

        p2 = parse_local_command(
            "Working remote tomorrow",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(p2["action"], "record_leave")
        self.assertEqual(p2["event_type"], "remote")
        self.assertEqual(p2["start_date"], "2026-12-11")
        self.assertEqual(p2["end_date"], "2026-12-11")

    def test_explicit_dates_and_duration(self) -> None:
        p1 = parse_local_command(
            "больничный с 15.12 по 18.12",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p1["action"], "record_leave")
        self.assertEqual(p1["event_type"], "medical")
        self.assertEqual(p1["start_date"], "2026-12-15")
        self.assertEqual(p1["end_date"], "2026-12-18")

        p2 = parse_local_command(
            "удаленка на 3 дня с завтра",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p2["action"], "record_leave")
        self.assertEqual(p2["event_type"], "remote")
        self.assertEqual(p2["start_date"], "2026-12-11")
        self.assertEqual(p2["end_date"], "2026-12-13")

    def test_office_exits_and_return(self) -> None:
        p_med = parse_local_command(
            "вышел из офиса по мед причинам",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_med["action"], "create_exit")
        self.assertEqual(p_med["reason_type"], "personal")
        self.assertEqual(p_med["mode"], "now")

        p_dur = parse_local_command(
            "выхожу к врачу на 1.5 часа",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_dur["action"], "create_exit")
        self.assertEqual(p_dur["reason_type"], "personal")
        self.assertEqual(p_dur["mode"], "hours")
        self.assertEqual(p_dur["duration_minutes"], 90)

        p_int = parse_local_command(
            "отошёл по личным делам с 14:00 до 15:30",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_int["action"], "create_exit")
        self.assertEqual(p_int["mode"], "interval")
        self.assertEqual(p_int["start_hm"], "14:00")
        self.assertEqual(p_int["end_hm"], "15:30")

        p_bus = parse_local_command(
            "вышел по рабочим делам к клиенту",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_bus["action"], "create_exit")
        self.assertEqual(p_bus["reason_type"], "business")

        p_ret = parse_local_command(
            "я вернулся в офис",
            today=date(2026, 12, 10),
            lang="ru",
            has_open_exit=True,
        )
        self.assertEqual(p_ret["action"], "return_exit")

    def test_presence_and_cancel_actions(self) -> None:
        self.assertEqual(
            parse_local_command("я пришёл на работу", today=date(2026, 12, 10))["action"],
            "check_in",
        )
        self.assertEqual(
            parse_local_command("я ушёл домой", today=date(2026, 12, 10))["action"],
            "check_out",
        )
        p_cancel = parse_local_command("отмени отпуск", today=date(2026, 12, 10))
        self.assertEqual(p_cancel["action"], "cancel_leave")
        self.assertEqual(p_cancel["event_type"], "concediu")

    def test_validate_assistant_plan_guardrails(self) -> None:
        # Disallowed action falls back to clarify
        bad = validate_assistant_plan({"action": "delete_all_users"}, today=date(2026, 12, 10))
        self.assertEqual(bad["action"], "clarify")

        # Reversed dates get normalized and clamped to <= 90 days
        clamped = validate_assistant_plan(
            {
                "action": "record_leave",
                "event_type": "concediu",
                "start_date": "2026-12-20",
                "end_date": "2026-12-10",
            },
            today=date(2026, 12, 10),
        )
        self.assertEqual(clamped["start_date"], "2026-12-10")
        self.assertEqual(clamped["end_date"], "2026-12-20")

        # Weekday helper
        self.assertEqual(
            resolve_weekday_date(date(2026, 12, 14), 0, strictly_after=True),
            date(2026, 12, 21),
        )

    def test_language_switch_clarify_and_signature(self) -> None:
        import inspect

        ro_msg = _MOD.format_clarify_reply("ro")
        ru_msg = _MOD.format_clarify_reply("ru")
        en_msg = _MOD.format_clarify_reply("en")

        self.assertIn("concediu", ro_msg.lower())
        self.assertIn("отпуск", ru_msg.lower())
        self.assertIn("vacation", en_msg.lower())
        self.assertEqual(len({ro_msg, ru_msg, en_msg}), 3)

        sig = inspect.signature(_MOD.handle_assistant_message)
        self.assertIn("lang", sig.parameters)
        self.assertIn("history", sig.parameters)

    def test_multi_turn_history_followup(self) -> None:
        # Turn 1 had ambiguous leave request; Turn 2 provides dates
        history = [
            {"role": "user", "text": "хочу взять отпуск"},
            {"role": "bot", "text": "Укажите даты"},
        ]
        plan = parse_local_command(
            "с 15.12 по 18.12",
            today=date(2026, 12, 10),
            lang="ru",
            history=history,
        )
        self.assertEqual(plan["action"], "record_leave")
        self.assertEqual(plan["event_type"], "concediu")
        self.assertEqual(plan["start_date"], "2026-12-15")
        self.assertEqual(plan["end_date"], "2026-12-18")

    def test_gemini_source_omits_deprecated_temperature_and_voice(self) -> None:
        src = _MOD_PATH.read_text(encoding="utf-8")
        self.assertNotIn('"temperature"', src)
        self.assertNotIn("transcribe_voice_command", src)
        self.assertNotIn("diagnose_gemini_voice", src)
        self.assertEqual(_MOD.GEMINI_FAST_MODEL, "gemini-3.5-flash-lite")

        root = _MOD_PATH.resolve().parents[1]
        html = (root / "webapp" / "index.html").read_text(encoding="utf-8")
        app_js = (root / "webapp" / "app.js").read_text(encoding="utf-8")
        api_py = (root / "services" / "webapp_api.py").read_text(encoding="utf-8")
        user_py = (root / "handlers" / "user.py").read_text(encoding="utf-8")
        self.assertNotIn("btnAssistantVoice", html)
        self.assertNotIn("assistantVoiceStatus", html)
        self.assertNotIn("assistant/transcribe", app_js)
        self.assertNotIn("assistant/transcribe", api_py)
        self.assertNotIn("F.voice", user_py)

    def test_natural_romanian_english_russian_commands(self) -> None:
        # Romanian natural spoken phrases (with diacritics)
        ro_remote = parse_local_command(
            "Mâine lucrez de acasă",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(ro_remote["action"], "record_leave")
        self.assertEqual(ro_remote["event_type"], "remote")
        self.assertEqual(ro_remote["start_date"], "2026-12-11")

        self.assertEqual(
            parse_local_command("Sunt la birou", today=date(2026, 12, 10), lang="ro")["action"],
            "check_in",
        )
        self.assertEqual(
            parse_local_command("Am ajuns la muncă", today=date(2026, 12, 10), lang="ro")["action"],
            "check_in",
        )
        self.assertEqual(
            parse_local_command("Plec acasă", today=date(2026, 12, 10), lang="ro")["action"],
            "check_out",
        )
        ro_exit = parse_local_command(
            "Ies puțin la medic pentru 1 oră",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(ro_exit["action"], "create_exit")
        self.assertEqual(ro_exit["reason_type"], "personal")

        ro_sick = parse_local_command(
            "Sunt bolnav astăzi",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(ro_sick["action"], "record_leave")
        self.assertEqual(ro_sick["event_type"], "medical")

        # English natural spoken phrases
        en_wfh = parse_local_command(
            "I'm working from home tomorrow",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(en_wfh["action"], "record_leave")
        self.assertEqual(en_wfh["event_type"], "remote")
        self.assertEqual(en_wfh["start_date"], "2026-12-11")

        self.assertEqual(
            parse_local_command("What's my status?", today=date(2026, 12, 10), lang="en")["action"],
            "status_info",
        )
        self.assertEqual(
            parse_local_command("Going home now", today=date(2026, 12, 10), lang="en")["action"],
            "check_out",
        )
        en_exit = parse_local_command(
            "I need to step away for 1 hour",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(en_exit["action"], "create_exit")
        self.assertEqual(en_exit["duration_minutes"], 60)

        # Russian natural spoken phrases (even if UI lang is ro/en)
        ru_remote = parse_local_command(
            "Я сегодня на удалёнке",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(ru_remote["action"], "record_leave")
        self.assertEqual(ru_remote["event_type"], "remote")
        self.assertEqual(ru_remote["start_date"], "2026-12-10")

    def test_memory_followup_cancel_and_modify(self) -> None:
        history_remote = [
            {"role": "user", "text": "Завтра работаю на удалёнке"},
            {"role": "bot", "text": "Готово! Оформил Удалёнку.", "summary": "Удалёнка · 11.12.2026"},
        ]
        cancel_ru = parse_local_command(
            "отмени это",
            today=date(2026, 12, 10),
            lang="ru",
            history=history_remote,
        )
        self.assertEqual(cancel_ru["action"], "cancel_leave")
        self.assertEqual(cancel_ru["event_type"], "remote")

        history_vac_ro = [
            {"role": "user", "text": "Merg în concediu mâine"},
            {"role": "bot", "text": "Gata!", "summary": "Concediu · 11.12.2026"},
        ]
        cancel_ro = parse_local_command(
            "anulează asta",
            today=date(2026, 12, 10),
            lang="ro",
            history=history_vac_ro,
        )
        self.assertEqual(cancel_ro["action"], "cancel_leave")
        self.assertEqual(cancel_ro["event_type"], "concediu")

        cancel_en = parse_local_command(
            "cancel that",
            today=date(2026, 12, 10),
            lang="en",
            history=history_remote,
        )
        self.assertEqual(cancel_en["action"], "cancel_leave")
        self.assertEqual(cancel_en["event_type"], "remote")

    def test_word_numbers_in_ru_ro_en(self) -> None:

        # Russian spoken word numbers
        p_ru_dur = parse_local_command(
            "выхожу к врачу на два часа",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_ru_dur["action"], "create_exit")
        self.assertEqual(p_ru_dur["mode"], "hours")
        self.assertEqual(p_ru_dur["duration_minutes"], 120)

        p_ru_half = parse_local_command(
            "отойду к врачу на полтора часа",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_ru_half["action"], "create_exit")
        self.assertEqual(p_ru_half["duration_minutes"], 90)

        p_ru_one_hr = parse_local_command(
            "выхожу в банк на час",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_ru_one_hr["action"], "create_exit")
        self.assertEqual(p_ru_one_hr["duration_minutes"], 60)

        p_ru_days = parse_local_command(
            "ухожу в отпуск на три дня с завтра",
            today=date(2026, 12, 10),
            lang="ru",
        )
        self.assertEqual(p_ru_days["action"], "record_leave")
        self.assertEqual(p_ru_days["start_date"], "2026-12-11")
        self.assertEqual(p_ru_days["end_date"], "2026-12-13")

        # Romanian spoken word numbers
        p_ro_dur = parse_local_command(
            "Ies la medic pentru două ore",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(p_ro_dur["action"], "create_exit")
        self.assertEqual(p_ro_dur["duration_minutes"], 120)

        p_ro_half = parse_local_command(
            "Ies la medic pentru o oră și jumătate",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(p_ro_half["action"], "create_exit")
        self.assertEqual(p_ro_half["duration_minutes"], 90)

        p_ro_days = parse_local_command(
            "Merg în concediu pentru trei zile de mâine",
            today=date(2026, 12, 10),
            lang="ro",
        )
        self.assertEqual(p_ro_days["action"], "record_leave")
        self.assertEqual(p_ro_days["start_date"], "2026-12-11")
        self.assertEqual(p_ro_days["end_date"], "2026-12-13")

        # English spoken word numbers
        p_en_dur = parse_local_command(
            "Stepping out to the doctor for two hours",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(p_en_dur["action"], "create_exit")
        self.assertEqual(p_en_dur["duration_minutes"], 120)

        p_en_half = parse_local_command(
            "Stepping out for an hour and a half",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(p_en_half["action"], "create_exit")
        self.assertEqual(p_en_half["duration_minutes"], 90)

        p_en_days = parse_local_command(
            "Taking vacation for three days starting tomorrow",
            today=date(2026, 12, 10),
            lang="en",
        )
        self.assertEqual(p_en_days["action"], "record_leave")
        self.assertEqual(p_en_days["start_date"], "2026-12-11")
        self.assertEqual(p_en_days["end_date"], "2026-12-13")


class AssistantIntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        import os
        import tempfile
        import tests.test_database_fixes  # noqa: F401
        from config import load_settings
        from database import Database
        from services.timesheet_service import TimesheetService

        self._tmpdir = tempfile.TemporaryDirectory()
        self._old_env = {
            k: os.environ.get(k)
            for k in ("DB_PATH", "GEMINI_API_KEY", "BOT_USERNAME", "ADMIN_IDS")
        }
        os.environ["DB_PATH"] = str(Path(self._tmpdir.name) / "voice_test.db")
        os.environ["GEMINI_API_KEY"] = "test-placeholder-key"
        os.environ["BOT_USERNAME"] = "CroweTime_bot"
        os.environ["ADMIN_IDS"] = "9213284184,9211827631"

        self.settings = load_settings(require_token=False)
        self.db = Database(self.settings)
        await self.db.connect()
        self.timesheet = TimesheetService(self.db, self.settings)

    async def asyncTearDown(self) -> None:
        import os

        await self.db.close()
        for k, v in self._old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self._tmpdir.cleanup()

    async def test_handle_assistant_resilient_fallback_on_gemini_error(self) -> None:
        from types import SimpleNamespace
        from unittest.mock import AsyncMock, patch
        import services.assistant_service as asst_svc

        user = await self.db.register_user(777002, "Ana Popescu", language="ro")
        report_stub = SimpleNamespace(timesheet=self.timesheet)

        with patch.object(
            asst_svc,
            "call_gemini_assistant",
            AsyncMock(side_effect=asst_svc.AssistantApiError("HTTP 503")),
        ):
            res = await asst_svc.handle_assistant_message(
                message="Ies la medic pentru două ore",
                user=user,
                db=self.db,
                settings=self.settings,
                report_service=report_stub,
                lang="ro",
            )

        self.assertEqual(res["action_taken"], "create_exit")
        self.assertIn("2 h", res["reply"])


if __name__ == "__main__":
    unittest.main()
