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

    def test_gemini_source_omits_deprecated_temperature(self) -> None:
        src = _MOD_PATH.read_text(encoding="utf-8")
        self.assertNotIn('"temperature"', src)
        self.assertEqual(_MOD.GEMINI_TRANSCRIBE_MODEL, "gemini-transcribe-1")
        self.assertEqual(_MOD.GEMINI_FAST_MODEL, "gemini-3.5-flash-lite")
        self.assertIn("/v1beta/interactions", _MOD.GEMINI_INTERACTIONS_ENDPOINT)

    def test_audio_payload_validation_and_extraction(self) -> None:
        import base64

        raw_bytes = b"RIFF" + b"\x00" * 64
        sample_b64 = base64.b64encode(raw_bytes).decode("ascii")

        clean_b64, clean_mime = _MOD.validate_audio_payload(
            f"data:audio/webm;codecs=opus;base64,{sample_b64}",
            "audio/webm;codecs=opus",
        )
        self.assertEqual(clean_b64, sample_b64)
        self.assertEqual(clean_mime, "audio/webm")

        _, m4a_mime = _MOD.validate_audio_payload(sample_b64, "audio/x-m4a")
        self.assertEqual(m4a_mime, "audio/mp4")
        _, vmp4_mime = _MOD.validate_audio_payload(sample_b64, "video/mp4; codecs=mp4a.40.2")
        self.assertEqual(vmp4_mime, "audio/mp4")
        _, vwebm_mime = _MOD.validate_audio_payload(sample_b64, "video/webm")
        self.assertEqual(vwebm_mime, "audio/webm")

        with self.assertRaises(ValueError):
            _MOD.validate_audio_payload("", "audio/webm")
        with self.assertRaises(ValueError):
            _MOD.validate_audio_payload(sample_b64, "application/javascript")
        with self.assertRaises(ValueError):
            _MOD.validate_audio_payload("not-valid-b64!!!", "audio/webm")

        self.assertEqual(
            _MOD._extract_interaction_text({"output_text": "Завтра работаю на удалёнке"}),
            "Завтра работаю на удалёнке",
        )
        self.assertEqual(
            _MOD._extract_interaction_text(
                {"outputs": [{"type": "text", "text": "Ухожу в отпуск завтра"}]}
            ),
            "Ухожу в отпуск завтра",
        )
        self.assertEqual(
            _MOD._extract_generate_content_text(
                {
                    "candidates": [
                        {
                            "content": {
                                "parts": [
                                    {"thought": True, "text": "Internal reasoning"},
                                    {"text": "Mâine lucrez de acasă"},
                                ]
                            }
                        }
                    ]
                }
            ),
            "Mâine lucrez de acasă",
        )
        self.assertEqual(_MOD._sanitize_transcript(' "Plec acasă" '), "Plec acasă")
        self.assertEqual(_MOD._sanitize_transcript("[silence]"), "")
        self.assertEqual(_MOD._sanitize_transcript("  (inaudible) "), "")

    def test_spoken_romanian_english_russian_voice_commands(self) -> None:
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

    def test_spoken_word_numbers_and_telegram_voice_formats(self) -> None:
        import base64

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

        # Interactions steps[*].content[*].text extraction
        self.assertEqual(
            _MOD._extract_interaction_text(
                {"steps": [{"content": [{"text": "Ies la medic pentru două ore"}]}]}
            ),
            "Ies la medic pentru două ore",
        )

        # Telegram OGG/Opus audio validation
        sample_b64 = base64.b64encode(b"OggS" + b"\x00" * 64).decode("ascii")
        _, ogg_mime = _MOD.validate_audio_payload(sample_b64, "audio/ogg; codecs=opus")
        self.assertEqual(ogg_mime, "audio/ogg")
        _, opus_mime = _MOD.validate_audio_payload(sample_b64, "audio/opus")
        self.assertEqual(opus_mime, "audio/opus")


class TelegramVoiceAssistantTests(unittest.IsolatedAsyncioTestCase):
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

    async def test_telegram_voice_transcribe_to_text_and_execute_ru_ro_en(self) -> None:
        from types import SimpleNamespace
        from unittest.mock import AsyncMock, patch
        import services.assistant_service as asst_svc

        try:
            import aiogram
            if not hasattr(aiogram, "F"):
                self.skipTest("Requires full aiogram environment")
            import handlers.user as user_handlers
            from services.reports import ReportService
        except Exception as exc:
            self.skipTest(f"Requires full aiogram environment: {exc}")

        user = await self.db.register_user(
            777001,
            "Test Employee",
            language="ru",
        )
        report_service = ReportService(self.db, self.settings)

        sent_texts: list[str] = []

        class _FakeBot:
            async def send_chat_action(self, **_kwargs) -> None:
                return None

            async def download(self, _file_id, destination) -> None:
                destination.write(b"OggS" + b"\x00" * 128)

            async def send_message(self, chat_id, text, **_kwargs):
                sent_texts.append(text)
                return SimpleNamespace(message_id=len(sent_texts) + 10, chat=SimpleNamespace(id=chat_id))

            async def delete_message(self, **_kwargs) -> None:
                return None

        fake_bot = _FakeBot()
        fake_state = SimpleNamespace(clear=AsyncMock(), set_state=AsyncMock())

        # Voice command in Romanian even when UI is Russian; Gemini intent fails -> resilient local fallback succeeds!
        fake_msg = SimpleNamespace(
            from_user=SimpleNamespace(id=user.telegram_id),
            chat=SimpleNamespace(id=user.telegram_id),
            message_id=101,
            voice=SimpleNamespace(file_id="voice_file_1", file_size=256, duration=3, mime_type="audio/ogg"),
            audio=None,
            bot=fake_bot,
        )

        with (
            patch.object(asst_svc, "transcribe_voice_command", AsyncMock(return_value="Mâine lucrez de acasă")),
            patch.object(asst_svc, "call_gemini_assistant", AsyncMock(side_effect=asst_svc.AssistantApiError("HTTP 503"))),
        ):
            await user_handlers.handle_voice_assistant_command(
                fake_msg,
                fake_state,
                self.db,
                self.settings,
                report_service,
            )

        self.assertEqual(len(sent_texts), 1)
        self.assertIn("Mâine lucrez de acasă", sent_texts[0])
        self.assertIn("🎙", sent_texts[0])
        fake_state.clear.assert_awaited_once()

        # Verify DB leave event was created and history was persisted
        leaves = await self.db.list_user_leave_events(user.id, limit=10)
        self.assertTrue(any(lv.event_type == "remote" for lv in leaves))
        hist = await self.db.get_assistant_messages(user.id, limit=10)
        self.assertGreaterEqual(len(hist), 2)
        self.assertEqual(hist[0]["role"], "user")
        self.assertEqual(hist[0]["text"], "Mâine lucrez de acasă")
        self.assertEqual(hist[1]["role"], "bot")

    async def test_transcribe_3tier_fallback_to_flash_lite(self) -> None:
        import base64
        import json
        from unittest.mock import patch
        import services.assistant_service as asst_svc

        try:
            import aiohttp  # noqa: F401
        except Exception as exc:
            self.skipTest(f"Requires aiohttp: {exc}")
        if not hasattr(aiohttp, "ClientSession"):
            self.skipTest("Requires real aiohttp")

        called_urls: list[str] = []
        sent_payloads: list[dict] = []

        class _FakeResp:
            def __init__(self, status: int, body: dict):
                self.status = status
                self._body = body

            async def text(self) -> str:
                return json.dumps(self._body)

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_a):
                return False

        class _FakeSession:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_a):
                return False

            def post(self, url: str, json: dict, headers: dict):
                called_urls.append(url)
                sent_payloads.append(json)
                if "interactions" in url:
                    return _FakeResp(400, {"error": {"message": "simulated interactions error"}})
                return _FakeResp(
                    200,
                    {
                        "candidates": [
                            {
                                "content": {
                                    "parts": [
                                        {"thought": True, "text": "thinking..."},
                                        {"text": "Завтра работаю из дома"},
                                    ]
                                }
                            }
                        ]
                    },
                )

        sample_b64 = base64.b64encode(b"OggS" + b"\x00" * 64).decode("ascii")
        with patch.object(aiohttp, "ClientSession", _FakeSession):
            transcript = await asst_svc.transcribe_voice_command(
                audio_base64=sample_b64,
                mime_type="video/mp4; codecs=mp4a.40.2",
                api_key="test-key",
                lang="ru",
            )

        self.assertEqual(transcript, "Завтра работаю из дома")
        self.assertGreaterEqual(len(called_urls), 2)
        self.assertIn("/v1beta/interactions", called_urls[0])
        # Verify Tier 1 sends audio-only verbatim input with audio/m4a (official Gemini Transcribe 1 MIME)
        self.assertEqual(len(sent_payloads[0]["input"]), 1)
        self.assertEqual(sent_payloads[0]["input"][0]["type"], "audio")
        self.assertEqual(sent_payloads[0]["input"][0]["mime_type"], "audio/m4a")
        self.assertNotIn("generation_config", sent_payloads[0])
        # Verify Tier 2 hits fast gemini-3.5-flash-lite without risky thinkingConfig
        self.assertIn("gemini-3.5-flash-lite", called_urls[1])
        self.assertNotIn("generationConfig", sent_payloads[1])

    async def test_transcribe_403_falls_through_to_compat_flash_lite(self) -> None:
        """HTTP 403 on preview endpoints must fall through to gemini-2.5-flash-lite instead of aborting."""
        import base64
        import json
        from unittest.mock import patch
        import services.assistant_service as asst_svc

        try:
            import aiohttp
        except ImportError:
            self.skipTest("Requires aiohttp")
        if not hasattr(aiohttp, "ClientSession"):
            self.skipTest("Requires real aiohttp")

        called_urls: list[str] = []

        class _FakeResp:
            def __init__(self, status: int, body: dict):
                self.status = status
                self._body = body

            async def text(self) -> str:
                return json.dumps(self._body)

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_a):
                return False

        class _FakeSession:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_a):
                return False

            def post(self, url: str, json: dict, headers: dict):
                called_urls.append(url)
                if "interactions" in url or "gemini-3.5-flash-lite" in url:
                    return _FakeResp(403, {"error": {"message": "model not enabled for project"}})
                return _FakeResp(
                    200,
                    {
                        "candidates": [
                            {"content": {"parts": [{"text": "Mâine lucrez de acasă"}]}}
                        ]
                    },
                )

        sample_b64 = base64.b64encode(b"RIFF" + b"\x00" * 64).decode("ascii")
        with patch.object(aiohttp, "ClientSession", _FakeSession):
            transcript = await asst_svc.transcribe_voice_command(
                audio_base64=sample_b64,
                mime_type="audio/wav",
                api_key="test-key",
                lang="ro",
            )

        self.assertEqual(transcript, "Mâine lucrez de acasă")
        self.assertEqual(len(called_urls), 3)
        self.assertIn("/v1beta/interactions", called_urls[0])
        self.assertIn("gemini-3.5-flash-lite", called_urls[1])
        self.assertIn("gemini-2.5-flash-lite", called_urls[2])

    async def test_diagnose_gemini_voice_missing_key(self) -> None:
        import services.assistant_service as asst_svc

        res = await asst_svc.diagnose_gemini_voice("")
        self.assertIn("MISSING", res["key"])


if __name__ == "__main__":
    unittest.main()
