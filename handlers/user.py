from __future__ import annotations

import base64
import contextlib
from datetime import date, datetime
import html
import io
import logging
import re

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

logger = logging.getLogger(__name__)

from config import Settings, calc_minutes, format_hm
from database import Database, DomainError, User
from i18n import (
    DEFAULT_LANGUAGE,
    btn_texts,
    detect_lang,
    format_duration_loc,
    language_label,
    normalize_lang,
    t,
)
from keyboards import (
    cancel_input_keyboard,
    exit_comment_skip_keyboard,
    exit_personal_duration_keyboard,
    exit_personal_mode_keyboard,
    exit_reason_keyboard,
    inline_calendar_keyboard,
    language_selection_keyboard,
    leave_confirm_keyboard,
    leave_scope_keyboard,
    main_menu_keyboard,
    open_webapp_inline_keyboard,
    registration_claim_profile_keyboard,
    registration_confirm_name_keyboard,
    registration_enter_name_keyboard,
    user_status_actions_keyboard,
)
from services.chat_cleaner import (
    clear_reply_keyboard_quietly,
    replace_ui_message,
    sync_chat_menu_button_for_user,
    track_ui_message,
)
from services.reports import ReportService
from services.timesheet_service import format_date_dmy, format_hours_str

router = Router(name="user")


class UserStates(StatesGroup):
    # Регистрация с перепроверкой ФИО и поиском дубликатов
    choosing_language = State()
    waiting_full_name = State()
    confirming_full_name = State()
    confirming_existing_profile = State()

    # Concediu / Concediu medical / Lucru la distanță (календарь)
    choosing_leave_scope = State()
    choosing_single_date = State()
    choosing_period_start = State()
    choosing_period_end = State()
    confirming_leave = State()

    # Ies din oficiu (По рабочим делам / По личным делам)
    waiting_business_exit_comment = State()
    waiting_personal_now_comment = State()
    waiting_personal_custom_duration = State()

    # Ответ сотрудника на сообщение / пинг от HR
    waiting_hr_reply = State()


def _is_valid_full_name(text: str) -> bool:
    cleaned = " ".join(text.split())
    if len(cleaned) < 3 or len(cleaned) > 100:
        return False
    if cleaned.startswith("/"):
        return False
    parts = cleaned.split(" ")
    if len(parts) < 2:
        return False
    alpha_parts = sum(1 for part in parts if any(ch.isalpha() for ch in part))
    return alpha_parts >= 2


def _err_text(exc: ValueError, lang: str) -> str:
    if isinstance(exc, DomainError):
        return t(exc.code, lang)
    return str(exc)


async def _safe_edit(message: Message, text: str, reply_markup=None) -> None:
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def _reply_clean(
    message: Message,
    db: Database,
    text: str,
    *,
    reply_markup=None,
    delete_trigger: bool = True,
) -> Message:
    if message.bot is not None:
        return await replace_ui_message(
            message.bot,
            db,
            message.chat.id,
            text,
            reply_markup=reply_markup,
            trigger_message=message if delete_trigger else None,
        )
    return await message.answer(text, reply_markup=reply_markup)


async def _replace_from_callback(
    callback: CallbackQuery,
    db: Database,
    text: str,
    *,
    reply_markup=None,
) -> None:
    if callback.message is None:
        return
    if callback.bot is not None:
        await replace_ui_message(
            callback.bot,
            db,
            callback.message.chat.id,
            text,
            reply_markup=reply_markup,
            extra_delete_id=callback.message.message_id,
        )
    else:
        await callback.message.answer(text, reply_markup=reply_markup)


async def _get_registered_user(telegram_id: int, db: Database) -> User | None:
    user = await db.get_user_by_telegram_id(telegram_id)
    if user is None:
        return None
    return await db.sync_user_role(user)


async def _build_user_menu(user: User, db: Database):
    settings = db.settings
    is_admin = bool(
        user.is_admin or (user.telegram_id is not None and settings.is_admin_id(user.telegram_id))
    )
    magic_link = (
        settings.build_admin_magic_link(user.telegram_id)
        if (is_admin and user.telegram_id is not None)
        else None
    )
    return main_menu_keyboard(
        is_admin=is_admin,
        lang=user.language,
        webapp_url=settings.telegram_webapp_url,
        admin_web_url=magic_link,
        telegram_admin_url=settings.telegram_admin_panel_url if is_admin else None,
    )


async def _send_unregistered_prompt(
    message: Message,
    state: FSMContext,
    db: Database | None = None,
) -> None:
    await state.clear()
    await state.set_state(UserStates.choosing_language)
    text = t("reg_unregistered_choose_language", DEFAULT_LANGUAGE)
    kb = language_selection_keyboard(prefix="reg_lang")
    if db is not None:
        await _reply_clean(message, db, text, reply_markup=kb)
    else:
        await message.answer(text, reply_markup=kb)


async def _show_name_confirmation(
    message: Message,
    state: FSMContext,
    full_name: str,
    lang: str,
    db: Database | None = None,
) -> None:
    await state.update_data(language=lang, pending_full_name=full_name)
    await state.set_state(UserStates.confirming_full_name)
    text = t(
        "reg_confirm_name",
        lang,
        full_name=html.escape(full_name),
        language_label=language_label(lang),
    )
    kb = registration_confirm_name_keyboard(lang)
    if db is not None:
        await _reply_clean(message, db, text, reply_markup=kb)
    else:
        await message.answer(text, reply_markup=kb)


def _parse_personal_duration_input(
    raw: str,
    settings: Settings,
) -> tuple[int, str | None, str | None]:
    """
    Парсит ручной ввод длительности личного выхода:
    - Интервал времени: '14:00-15:30' / '14:00 - 15:30'
    - Минуты: '45м', '45m', '45 мин', '45 min'
    - Часы (дробные или целые): '1.5', '1,5', '2', '2ч', '2h'
    Возвращает (duration_minutes, optional start_iso, optional end_iso).
    """
    cleaned = raw.strip().lower()
    today_d = settings.today()

    # 1. Интервал HH:MM - HH:MM
    m_range = re.match(
        r"^(\d{1,2}):(\d{2})\s*(?:-|–|—)\s*(\d{1,2}):(\d{2})$",
        cleaned,
    )
    if m_range:
        h1, min1, h2, min2 = map(int, m_range.groups())
        if not (0 <= h1 <= 23 and 0 <= min1 <= 59 and 0 <= h2 <= 23 and 0 <= min2 <= 59):
            raise ValueError("invalid_time")
        dt1 = datetime(today_d.year, today_d.month, today_d.day, h1, min1, tzinfo=settings.tz)
        dt2 = datetime(today_d.year, today_d.month, today_d.day, h2, min2, tzinfo=settings.tz)
        if dt2 <= dt1:
            raise ValueError("end_before_start")
        mins = calc_minutes(dt1, dt2)
        if mins < 5 or mins > 16 * 60:
            raise ValueError("out_of_range")
        return mins, dt1.isoformat(), dt2.isoformat()

    # 2. Минуты
    m_mins = re.match(r"^(\d{1,3})\s*(?:м|мин|m|min)\.?$", cleaned)
    if m_mins:
        mins = int(m_mins.group(1))
        if mins < 5 or mins > 16 * 60:
            raise ValueError("out_of_range")
        return mins, None, None

    # 3. Часы (например, 1.5, 2, 1,5 ч, 2h)
    m_hours = re.match(r"^(\d{1,2}(?:[.,]\d{1,2})?)\s*(?:ч|час|часа|часов|h|hr|hrs|ore|oră)?\.?$", cleaned)
    if m_hours:
        hours_val = float(m_hours.group(1).replace(",", "."))
        mins = int(round(hours_val * 60))
        if mins < 5 or mins > 16 * 60:
            raise ValueError("out_of_range")
        return mins, None, None

    raise ValueError("unrecognized")


# ----------------------------------------------------------------------
# Старт, регистрация с перепроверкой ФИО, /app, /help, /language, /cancel
# ----------------------------------------------------------------------


@router.message(CommandStart())
async def cmd_start(
    message: Message,
    state: FSMContext,
    db: Database,
    report_service: ReportService,
) -> None:
    await state.clear()
    if message.from_user is None:
        return

    if message.bot is not None:
        await clear_reply_keyboard_quietly(message.bot, message.chat.id)
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await state.set_state(UserStates.choosing_language)
        await _reply_clean(
            message,
            db,
            t("reg_choose_language", DEFAULT_LANGUAGE),
            reply_markup=language_selection_keyboard(prefix="reg_lang"),
        )
        return

    summary = await report_service.timesheet.build_user_today_summary(user)
    kb = await _build_user_menu(user, db)
    await _reply_clean(message, db, summary, reply_markup=kb)
    if message.bot is not None and user.telegram_id is not None:
        await sync_chat_menu_button_for_user(
            message.bot, db.settings, user.telegram_id, user.language
        )


@router.message(UserStates.choosing_language, F.text, ~F.text.startswith("/"))
async def msg_choosing_language_reminder(message: Message, db: Database) -> None:
    await _reply_clean(
        message,
        db,
        t("reg_choose_language", DEFAULT_LANGUAGE),
        reply_markup=language_selection_keyboard(prefix="reg_lang"),
    )


@router.callback_query(F.data.startswith("reg_lang:"))
async def cb_registration_choose_language(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    lang = normalize_lang((callback.data or "").split(":", maxsplit=1)[1])

    existing = await _get_registered_user(callback.from_user.id, db)
    if existing is not None:
        updated = await db.update_user_language(existing.id, lang)
        await state.clear()
        if updated is not None and callback.message is not None:
            kb = await _build_user_menu(updated, db)
            await _replace_from_callback(
                callback,
                db,
                t("lang_updated", lang, language_label=language_label(lang)),
                reply_markup=kb,
            )
            if callback.bot is not None:
                await sync_chat_menu_button_for_user(
                    callback.bot, settings, updated.telegram_id, lang
                )
        await callback.answer(t("lang_updated_toast", lang))
        return

    data = await state.get_data()
    pending_name = data.get("pending_full_name")
    await state.update_data(language=lang)

    if isinstance(pending_name, str) and pending_name.strip():
        await state.set_state(UserStates.confirming_full_name)
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                t(
                    "reg_confirm_name",
                    lang,
                    full_name=html.escape(pending_name),
                    language_label=language_label(lang),
                ),
                reply_markup=registration_confirm_name_keyboard(lang),
            )
        await callback.answer()
        return

    await state.set_state(UserStates.waiting_full_name)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "reg_enter_name",
                lang,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
                timezone=settings.timezone_name,
            ),
            reply_markup=registration_enter_name_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "reg:change_lang")
async def cb_registration_change_language(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    current_lang = data.get("language")
    await state.set_state(UserStates.choosing_language)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("reg_choose_language", DEFAULT_LANGUAGE),
            reply_markup=language_selection_keyboard(
                prefix="reg_lang",
                current_lang=str(current_lang) if current_lang else None,
            ),
        )
    await callback.answer()


@router.message(UserStates.waiting_full_name, F.text, ~F.text.startswith("/"))
@router.message(UserStates.confirming_full_name, F.text, ~F.text.startswith("/"))
@router.message(UserStates.confirming_existing_profile, F.text, ~F.text.startswith("/"))
async def process_registration_name(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None or not message.text:
        return
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(message.from_user.language_code)))
    full_name = " ".join(message.text.split())
    if not _is_valid_full_name(full_name):
        await _reply_clean(
            message,
            db,
            t("reg_invalid_name", lang),
            reply_markup=registration_enter_name_keyboard(lang),
        )
        return
    await _show_name_confirmation(message, state, full_name, lang, db=db)


@router.callback_query(F.data == "reg:edit_name")
async def cb_registration_edit_name(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    await state.set_state(UserStates.waiting_full_name)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("reg_edit_name_prompt", lang),
            reply_markup=registration_enter_name_keyboard(lang),
        )
    await callback.answer()


async def _finish_registration(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    user: User,
    *,
    claimed: bool = False,
) -> None:
    await state.clear()
    role_line = (
        t("reg_admin_role_line", user.language, admin_btn=t("btn_admin_panel", user.language))
        if user.is_admin
        else ""
    )
    if claimed:
        reg_dmy = format_date_dmy(user.start_date) if user.start_date else "—"
        done_text = t(
            "reg_claimed_completed",
            user.language,
            full_name=html.escape(user.full_name),
            reg_date=reg_dmy,
            role_line=role_line,
            work_start=settings.work_start_str,
            work_end=settings.work_end_str,
        )
    else:
        done_text = t(
            "reg_completed",
            user.language,
            full_name=html.escape(user.full_name),
            role_line=role_line,
            work_start=settings.work_start_str,
            work_end=settings.work_end_str,
        )

    if callback.message is not None:
        if callback.bot is not None:
            await clear_reply_keyboard_quietly(callback.bot, callback.message.chat.id)
        kb = await _build_user_menu(user, db)
        await _replace_from_callback(
            callback,
            db,
            done_text,
            reply_markup=kb,
        )
        if callback.bot is not None and user.telegram_id is not None:
            await sync_chat_menu_button_for_user(
                callback.bot, settings, user.telegram_id, user.language
            )


@router.callback_query(F.data == "reg:confirm")
async def cb_registration_confirm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()

    if not _is_valid_full_name(full_name):
        await state.set_state(UserStates.waiting_full_name)
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                t("reg_session_expired", lang),
                reply_markup=registration_enter_name_keyboard(lang),
            )
        await callback.answer()
        return

    # Проверяем, нет ли в БД предварительно добавленного профиля с таким же именем или фамилией
    matches = await db.find_matching_unlinked_users(full_name)
    if matches:
        await state.set_state(UserStates.confirming_existing_profile)
        await state.update_data(language=lang, pending_full_name=full_name)
        if len(matches) == 1:
            cand = matches[0]
            reg_dmy = format_date_dmy(cand.start_date) if cand.start_date else "—"
            prompt_text = t(
                "reg_duplicate_single",
                lang,
                full_name=html.escape(cand.full_name),
                reg_date=reg_dmy,
                entered_name=html.escape(full_name),
            )
        else:
            prompt_text = t(
                "reg_duplicate_multi",
                lang,
                entered_name=html.escape(full_name),
            )
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                prompt_text,
                reply_markup=registration_claim_profile_keyboard(matches, lang),
            )
        await callback.answer()
        return

    user = await db.register_user(callback.from_user.id, full_name, language=lang)
    await _finish_registration(callback, state, db, settings, user, claimed=False)
    await callback.answer()


@router.callback_query(F.data.startswith("reg:claim:"))
async def cb_registration_claim_profile(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    try:
        target_uid = int((callback.data or "").split(":", maxsplit=2)[2])
    except (IndexError, ValueError):
        await callback.answer(t("reg_claim_unavailable", lang), show_alert=True)
        return

    claimed_user = await db.claim_unlinked_user(target_uid, callback.from_user.id, language=lang)
    if claimed_user is None:
        await callback.answer(t("reg_claim_unavailable", lang), show_alert=True)
        return

    await _finish_registration(callback, state, db, settings, claimed_user, claimed=True)
    await callback.answer()


@router.callback_query(F.data == "reg:create_new")
async def cb_registration_create_new(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()

    if not _is_valid_full_name(full_name):
        await state.set_state(UserStates.waiting_full_name)
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                t("reg_session_expired", lang),
                reply_markup=registration_enter_name_keyboard(lang),
            )
        await callback.answer()
        return

    user = await db.register_user(callback.from_user.id, full_name, language=lang)
    await _finish_registration(callback, state, db, settings, user, claimed=False)
    await callback.answer()


@router.message(Command("app", "webapp"))
async def cmd_open_app(
    message: Message,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    if message.bot is not None:
        await clear_reply_keyboard_quietly(message.bot, message.chat.id)
    user = await _get_registered_user(message.from_user.id, db)
    lang = user.language if user is not None else detect_lang(message.from_user.language_code)
    webapp_url = settings.telegram_webapp_url
    if not webapp_url:
        await _reply_clean(message, db, t("webapp_not_configured", lang))
        return
    kb = (
        await _build_user_menu(user, db)
        if user is not None
        else open_webapp_inline_keyboard(webapp_url, lang=lang)
    )
    await _reply_clean(
        message,
        db,
        t("webapp_open_prompt", lang),
        reply_markup=kb,
    )


@router.message(Command("language", "lang"))
@router.message(F.text.in_(btn_texts("btn_language")))
async def cmd_language(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    await _reply_clean(
        message,
        db,
        t("lang_choose_prompt", user.language),
        reply_markup=language_selection_keyboard(
            prefix="set_lang",
            current_lang=user.language,
        ),
    )


@router.callback_query(F.data.startswith("set_lang:"))
async def cb_set_language(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    new_lang = normalize_lang((callback.data or "").split(":", maxsplit=1)[1])
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", new_lang), show_alert=True)
        return
    updated = await db.update_user_language(user.id, new_lang)
    if updated is None:
        await callback.answer()
        return
    if callback.message is not None:
        kb = await _build_user_menu(updated, db)
        await _replace_from_callback(
            callback,
            db,
            t("lang_updated", new_lang, language_label=language_label(new_lang)),
            reply_markup=kb,
        )
        if callback.bot is not None:
            await sync_chat_menu_button_for_user(
                callback.bot, settings, updated.telegram_id, new_lang
            )
    await callback.answer(t("lang_updated_toast", new_lang))


@router.message(Command("cancel"))
async def cmd_cancel(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        lang = detect_lang(message.from_user.language_code)
        await _reply_clean(message, db, t("cancel_unregistered", lang))
        return
    kb = await _build_user_menu(user, db)
    await _reply_clean(message, db, t("cancel_done", user.language), reply_markup=kb)


@router.callback_query(F.data == "cancel_fsm")
async def cb_cancel_fsm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    lang = user.language if user is not None else detect_lang(callback.from_user.language_code)
    if callback.message is not None:
        await _safe_edit(callback.message, t("cancel_action", lang))
        await track_ui_message(db, callback.message.chat.id, callback.message.message_id)
    await callback.answer()


@router.message(Command("help", "commands"))
async def cmd_help(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        lang = detect_lang(message.from_user.language_code)
        await _reply_clean(message, db, t("help_text", lang))
        return
    kb = await _build_user_menu(user, db)
    await _reply_clean(message, db, t("help_text", user.language), reply_markup=kb)


# ----------------------------------------------------------------------
# Кнопки 1–3: Concediu / Concediu medical / Lucru la distanță (Календарь)
# ----------------------------------------------------------------------


async def _start_leave_flow(
    message: Message,
    state: FSMContext,
    db: Database,
    event_type: str,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    lang = user.language
    title = t(f"leave_title_{event_type}", lang)
    await state.set_state(UserStates.choosing_leave_scope)
    await state.update_data(leave_type=event_type)
    await _reply_clean(
        message,
        db,
        t("leave_choose_scope", lang, title=title),
        reply_markup=leave_scope_keyboard(event_type, lang=lang),
    )


_LEGACY_CONCEDIU_BTNS = frozenset({"🏖 Concediu (Отпуск)", "🏖 Concediu (Vacation)"})
_LEGACY_MEDICAL_BTNS = frozenset({"🏥 Concediu medical (Больничный)", "🏥 Concediu medical (Sick Leave)"})
_LEGACY_REMOTE_BTNS = frozenset({"🏠 Lucru la distanță (Удалёнка)", "🏠 Lucru la distanță (Remote)"})
_LEGACY_EXIT_BTNS = frozenset({"🚪 Ies din oficiu (Выход)", "🚪 Ies din oficiu (Step Out)"})
_LEGACY_STATUS_BTNS = frozenset({"📋 Мой статус за сегодня", "📋 My Status Today", "📋 Statusul meu azi"})


@router.message(F.text.in_(btn_texts("btn_concediu") | _LEGACY_CONCEDIU_BTNS))
async def handle_btn_concediu(message: Message, state: FSMContext, db: Database) -> None:
    await _start_leave_flow(message, state, db, "concediu")


@router.message(F.text.in_(btn_texts("btn_medical") | _LEGACY_MEDICAL_BTNS))
async def handle_btn_medical(message: Message, state: FSMContext, db: Database) -> None:
    await _start_leave_flow(message, state, db, "medical")


@router.message(
    F.text.in_(btn_texts("btn_remote_mode", "btn_remote_start", "btn_remote_switch") | _LEGACY_REMOTE_BTNS)
)
async def handle_btn_remote(message: Message, state: FSMContext, db: Database) -> None:
    await _start_leave_flow(message, state, db, "remote")


@router.callback_query(F.data == "lv:cancel")
async def cb_leave_cancel(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    lang = user.language if user else detect_lang(callback.from_user.language_code)
    if callback.message is not None:
        await _safe_edit(callback.message, t("cancel_action", lang))
    await callback.answer()


@router.callback_query(F.data.startswith("lv_scope:"))
async def cb_leave_scope(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    parts = (callback.data or "").split(":")
    if len(parts) != 3:
        await callback.answer()
        return
    _, event_type, scope = parts
    lang = user.language
    today = settings.today()
    title = t(f"leave_title_{event_type}", lang)

    await state.update_data(leave_type=event_type, leave_scope=scope, start_date=None, end_date=None)

    if scope == "one":
        await state.set_state(UserStates.choosing_single_date)
        prompt = t("leave_pick_single_date", lang, title=title)
    else:
        await state.set_state(UserStates.choosing_period_start)
        prompt = t("leave_pick_start_date", lang, title=title)

    if callback.message is not None:
        await _safe_edit(
            callback.message,
            prompt,
            reply_markup=inline_calendar_keyboard(
                today.year,
                today.month,
                prefix="lvcal",
                lang=lang,
                today_date=today,
            ),
        )
    await callback.answer()


@router.callback_query(F.data == "lvcal:noop")
async def cb_cal_noop(callback: CallbackQuery) -> None:
    await callback.answer()


@router.callback_query(F.data == "lvcal:blocked")
async def cb_cal_blocked(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    lang = user.language if user else DEFAULT_LANGUAGE
    data = await state.get_data()
    start_iso = data.get("start_date")
    msg = (
        t("cal_end_before_start", lang, start=format_date_dmy(str(start_iso)))
        if start_iso
        else t("err_invalid_date_range", lang)
    )
    await callback.answer(msg, show_alert=True)


@router.callback_query(F.data.startswith("lvcal:nav:"))
async def cb_cal_nav(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    raw_ym = (callback.data or "").split(":", maxsplit=2)[2]
    try:
        year_str, month_str = raw_ym.split("-")
        year, month = int(year_str), int(month_str)
    except ValueError:
        await callback.answer()
        return

    cur_state = await state.get_state()
    data = await state.get_data()
    start_iso = data.get("start_date")
    min_d = (
        date.fromisoformat(str(start_iso))
        if cur_state == UserStates.choosing_period_end.state and start_iso
        else None
    )
    sel_start = min_d
    today = settings.today()

    if callback.message is not None:
        await callback.message.edit_reply_markup(
            reply_markup=inline_calendar_keyboard(
                year,
                month,
                prefix="lvcal",
                lang=user.language,
                min_date=min_d,
                selected_start=sel_start,
                today_date=today,
            )
        )
    await callback.answer()


@router.callback_query(F.data.startswith("lvcal:pick:"))
async def cb_cal_pick(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return

    picked_iso = (callback.data or "").split(":", maxsplit=2)[2]
    try:
        picked_d = date.fromisoformat(picked_iso)
    except ValueError:
        await callback.answer()
        return

    lang = user.language
    cur_state = await state.get_state()
    data = await state.get_data()
    event_type = str(data.get("leave_type") or "concediu")
    title = t(f"leave_title_{event_type}", lang)

    if cur_state == UserStates.choosing_period_start.state:
        await state.update_data(start_date=picked_iso)
        await state.set_state(UserStates.choosing_period_end)
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                t("leave_pick_end_date", lang, title=title, start=format_date_dmy(picked_iso)),
                reply_markup=inline_calendar_keyboard(
                    picked_d.year,
                    picked_d.month,
                    prefix="lvcal",
                    lang=lang,
                    min_date=picked_d,
                    selected_start=picked_d,
                    today_date=settings.today(),
                ),
            )
        await callback.answer()
        return

    if cur_state == UserStates.choosing_period_end.state:
        start_iso = str(data.get("start_date") or picked_iso)
        start_d = date.fromisoformat(start_iso)
        if picked_d < start_d:
            await callback.answer(
                t("cal_end_before_start", lang, start=format_date_dmy(start_iso)),
                show_alert=True,
            )
            return
        end_iso = picked_iso
    else:
        start_iso = picked_iso
        end_iso = picked_iso

    try:
        target_dates = db._expand_dates(start_iso, end_iso)
    except ValueError as exc:
        await callback.answer(_err_text(exc, lang), show_alert=True)
        return

    dates_label = (
        format_date_dmy(start_iso)
        if start_iso == end_iso
        else f"{format_date_dmy(start_iso)} – {format_date_dmy(end_iso)}"
    )
    await state.update_data(start_date=start_iso, end_date=end_iso)
    await state.set_state(UserStates.confirming_leave)

    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "leave_confirm_prompt",
                lang,
                title=title,
                dates_label=dates_label,
                days_count=len(target_dates),
            ),
            reply_markup=leave_confirm_keyboard(lang),
        )
    await callback.answer()


async def _finalize_leave_entry(
    target_message: Message,
    user: User,
    state: FSMContext,
    db: Database,
    *,
    comment: str = "",
    edit_message: bool = False,
) -> None:
    data = await state.get_data()
    event_type = str(data.get("leave_type") or "concediu")
    start_iso = str(data.get("start_date") or "")
    end_iso = str(data.get("end_date") or start_iso)
    lang = user.language

    if not start_iso:
        await state.clear()
        return

    try:
        ev, target_dates = await db.record_leave_or_remote(
            user.id,
            event_type=event_type,
            start_date=start_iso,
            end_date=end_iso,
            comment=comment,
            actor_telegram_id=user.telegram_id,
        )
    except ValueError as exc:
        await state.clear()
        await target_message.answer(f"⚠️ {_err_text(exc, lang)}")
        return

    await state.clear()
    title = t(f"leave_title_{ev.event_type}", lang)
    dates_label = (
        format_date_dmy(ev.start_date)
        if ev.start_date == ev.end_date
        else f"{format_date_dmy(ev.start_date)} – {format_date_dmy(ev.end_date)}"
    )
    comment_line = f"\n💬 {html.escape(ev.comment)}" if ev.comment else ""
    text = t(
        "leave_saved",
        lang,
        title=title,
        dates_label=dates_label,
        days_count=len(target_dates),
        comment_line=comment_line,
    )
    kb = await _build_user_menu(user, db)
    if edit_message and target_message.bot is not None:
        await replace_ui_message(
            target_message.bot,
            db,
            target_message.chat.id,
            text,
            reply_markup=kb,
            extra_delete_id=target_message.message_id,
        )
    else:
        await _reply_clean(target_message, db, text, reply_markup=kb)


@router.callback_query(F.data == "lv:save")
async def cb_leave_save(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    if callback.message is not None:
        await _finalize_leave_entry(
            callback.message, user, state, db, comment="", edit_message=True
        )
    await callback.answer()


@router.message(UserStates.confirming_leave, F.text, ~F.text.startswith("/"))
async def msg_leave_comment_and_save(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    await _finalize_leave_entry(
        message, user, state, db, comment=message.text.strip(), edit_message=False
    )


# ----------------------------------------------------------------------
# Кнопка 4: Ies din oficiu (По рабочим делам / По личным делам) + Возврат
# ----------------------------------------------------------------------


@router.message(F.text.in_(btn_texts("btn_exit_office", "btn_leave") | _LEGACY_EXIT_BTNS))
async def handle_btn_exit_office(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    std_hours = format_hours_str(settings.standard_work_minutes)
    await _reply_clean(
        message,
        db,
        t("exit_choose_reason", user.language, hours=std_hours),
        reply_markup=exit_reason_keyboard(user.language),
    )


@router.callback_query(F.data == "ex:cancel")
async def cb_exit_cancel(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    lang = user.language if user else detect_lang(callback.from_user.language_code)
    if callback.message is not None:
        await _safe_edit(callback.message, t("cancel_action", lang))
    await callback.answer()


@router.callback_query(F.data == "ex:back_reason")
async def cb_exit_back_reason(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_choose_reason", user.language, hours=format_hours_str(settings.standard_work_minutes)),
            reply_markup=exit_reason_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex:back_pmode")
async def cb_exit_back_pmode(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_personal_mode_prompt", user.language, hours=format_hours_str(settings.standard_work_minutes)),
            reply_markup=exit_personal_mode_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_reason:business")
async def cb_exit_reason_business(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    await state.set_state(UserStates.waiting_business_exit_comment)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_business_prompt", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_reason:personal")
async def cb_exit_reason_personal(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    await state.clear()
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "exit_personal_mode_prompt",
                user.language,
                hours=format_hours_str(settings.standard_work_minutes),
            ),
            reply_markup=exit_personal_mode_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_pmode:now")
async def cb_exit_personal_now(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    await state.set_state(UserStates.waiting_personal_now_comment)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_personal_now_prompt", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_pmode:hours")
async def cb_exit_personal_hours(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    await state.clear()
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_personal_duration_prompt", user.language),
            reply_markup=exit_personal_duration_keyboard(user.language),
        )
    await callback.answer()


async def _save_business_exit(
    target_message: Message,
    user: User,
    state: FSMContext,
    db: Database,
    settings: Settings,
    comment: str,
    *,
    edit_message: bool = False,
) -> None:
    await state.clear()
    now = settings.now()
    ex = await db.create_office_exit(
        user.id,
        work_date=now.date().isoformat(),
        reason_type="business",
        start_time=now.isoformat(),
        end_time=None,
        duration_minutes=None,
        comment=comment,
        now=now,
    )
    comment_line = f"\n💬 {html.escape(ex.comment)}" if ex.comment else ""
    text = t(
        "exit_business_saved",
        user.language,
        hm=format_hm(now, settings.tz),
        comment_line=comment_line,
        hours=format_hours_str(settings.standard_work_minutes),
    )
    kb = await _build_user_menu(user, db)
    if edit_message and target_message.bot is not None:
        await replace_ui_message(
            target_message.bot,
            db,
            target_message.chat.id,
            text,
            reply_markup=kb,
            extra_delete_id=target_message.message_id,
        )
    else:
        await _reply_clean(target_message, db, text, reply_markup=kb)


async def _save_personal_now_exit(
    target_message: Message,
    user: User,
    state: FSMContext,
    db: Database,
    settings: Settings,
    comment: str,
    *,
    edit_message: bool = False,
) -> None:
    await state.clear()
    now = settings.now()
    try:
        ex = await db.create_office_exit(
            user.id,
            work_date=now.date().isoformat(),
            reason_type="personal",
            start_time=now.isoformat(),
            end_time=None,
            duration_minutes=None,
            expected_minutes=60,
            comment=comment,
            now=now,
        )
    except ValueError as exc:
        err = f"⚠️ {_err_text(exc, user.language)}"
        if edit_message:
            await _safe_edit(target_message, err)
        else:
            await _reply_clean(target_message, db, err)
        return

    comment_line = f"\n💬 {html.escape(ex.comment)}" if ex.comment else ""
    text = t(
        "exit_personal_now_saved",
        user.language,
        hm=format_hm(now, settings.tz),
        comment_line=comment_line,
    )
    kb = await _build_user_menu(user, db)
    if edit_message and target_message.bot is not None:
        await replace_ui_message(
            target_message.bot,
            db,
            target_message.chat.id,
            text,
            reply_markup=kb,
            extra_delete_id=target_message.message_id,
        )
    else:
        await _reply_clean(target_message, db, text, reply_markup=kb)


@router.callback_query(F.data == "ex_comment:skip")
async def cb_exit_comment_skip(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    cur_state = await state.get_state()
    if callback.message is not None:
        if cur_state == UserStates.waiting_business_exit_comment.state:
            await _save_business_exit(
                callback.message, user, state, db, settings, "", edit_message=True
            )
        elif cur_state == UserStates.waiting_personal_now_comment.state:
            await _save_personal_now_exit(
                callback.message, user, state, db, settings, "", edit_message=True
            )
        else:
            await state.clear()
    await callback.answer()


@router.message(UserStates.waiting_business_exit_comment, F.text, ~F.text.startswith("/"))
async def msg_business_exit_comment(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    await _save_business_exit(message, user, state, db, settings, message.text.strip())


@router.message(UserStates.waiting_personal_now_comment, F.text, ~F.text.startswith("/"))
async def msg_personal_now_comment(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    await _save_personal_now_exit(message, user, state, db, settings, message.text.strip())


async def _log_personal_duration_exit(
    target_message: Message,
    user: User,
    db: Database,
    settings: Settings,
    report_service: ReportService,
    *,
    duration_minutes: int,
    start_iso: str | None = None,
    end_iso: str | None = None,
    comment: str = "",
    edit_message: bool = False,
) -> None:
    now = settings.now()
    today_str = now.date().isoformat()
    ex = await db.create_office_exit(
        user.id,
        work_date=today_str,
        reason_type="personal",
        start_time=start_iso or now.isoformat(),
        end_time=end_iso,
        duration_minutes=duration_minutes,
        comment=comment,
        now=now,
    )
    resolved = await report_service.timesheet.resolve_user_day(user.id, today_str)
    comment_line = f"\n💬 {html.escape(ex.comment)}" if ex.comment else ""
    text = t(
        "exit_personal_logged",
        user.language,
        date=format_date_dmy(today_str),
        deducted=format_duration_loc(duration_minutes, user.language),
        comment_line=comment_line,
        net_hours=format_hours_str(resolved.worked_minutes),
        std_hours=format_hours_str(settings.standard_work_minutes),
    )
    kb = await _build_user_menu(user, db)
    if edit_message and target_message.bot is not None:
        await replace_ui_message(
            target_message.bot,
            db,
            target_message.chat.id,
            text,
            reply_markup=kb,
            extra_delete_id=target_message.message_id,
        )
    else:
        await _reply_clean(target_message, db, text, reply_markup=kb)


@router.callback_query(F.data.startswith("ex_dur:"))
async def cb_exit_personal_duration(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    raw_val = (callback.data or "").split(":", maxsplit=1)[1]
    if raw_val == "custom":
        await state.set_state(UserStates.waiting_personal_custom_duration)
        if callback.message is not None:
            await _safe_edit(
                callback.message,
                t("exit_personal_custom_prompt", user.language),
                reply_markup=cancel_input_keyboard(user.language),
            )
        await callback.answer()
        return

    try:
        minutes = int(raw_val)
    except ValueError:
        await callback.answer()
        return

    await state.clear()
    if callback.message is not None:
        await _log_personal_duration_exit(
            callback.message,
            user,
            db,
            settings,
            report_service,
            duration_minutes=minutes,
            edit_message=True,
        )
    await callback.answer()


@router.message(UserStates.waiting_personal_custom_duration, F.text, ~F.text.startswith("/"))
async def msg_personal_custom_duration(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    try:
        mins, start_iso, end_iso = _parse_personal_duration_input(message.text, settings)
    except ValueError:
        await _reply_clean(
            message,
            db,
            t("exit_personal_invalid_input", user.language),
            reply_markup=cancel_input_keyboard(user.language),
        )
        return
    await state.clear()
    await _log_personal_duration_exit(
        message,
        user,
        db,
        settings,
        report_service,
        duration_minutes=mins,
        start_iso=start_iso,
        end_iso=end_iso,
    )


@router.message(F.text.in_(btn_texts("btn_exit_return", "btn_return_office", "btn_return_remote")))
async def handle_return_to_office(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return

    try:
        ex = await db.close_open_office_exit(user.id)
    except ValueError as exc:
        kb = await _build_user_menu(user, db)
        await _reply_clean(message, db, f"ℹ️ {_err_text(exc, user.language)}", reply_markup=kb)
        return

    resolved = await report_service.timesheet.resolve_user_day(user.id, ex.work_date)
    dur_str = format_duration_loc(ex.duration_minutes or 0, user.language)
    if ex.is_deductible:
        deduction_note = t(
            "exit_return_deducted",
            user.language,
            net_hours=format_hours_str(resolved.worked_minutes),
        )
    else:
        deduction_note = t(
            "exit_return_not_deducted",
            user.language,
            std_hours=format_hours_str(settings.standard_work_minutes),
        )

    kb = await _build_user_menu(user, db)
    await _reply_clean(
        message,
        db,
        t(
            "exit_returned_msg",
            user.language,
            start_hm=format_hm(ex.start_time, settings.tz),
            end_hm=format_hm(ex.end_time, settings.tz),
            duration=dur_str,
            deduction_note=deduction_note,
        ),
        reply_markup=kb,
    )


# ----------------------------------------------------------------------
# Статус за сегодня + Fallback для произвольного текста
# ----------------------------------------------------------------------


@router.message(Command("status"))
@router.message(F.text.in_(btn_texts("btn_my_status") | _LEGACY_STATUS_BTNS))
async def handle_my_status(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    today_str = settings.today_str()
    resolved = await report_service.timesheet.resolve_user_day(user.id, today_str)
    summary = await report_service.timesheet.build_user_today_summary(user)
    inline_kb = user_status_actions_keyboard(
        can_checkout=(resolved.status in ("present", "remote") and not resolved.departure_time),
        is_departed=bool(resolved.departure_time),
        lang=user.language,
    )
    kb = inline_kb if inline_kb is not None else await _build_user_menu(user, db)
    await _reply_clean(message, db, summary, reply_markup=kb)


@router.callback_query(F.data == "usr:checkout")
async def cb_user_checkout(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    now = settings.now()
    now_hm = now.strftime("%H:%M")
    await db.record_departure(
        user.id,
        now.date().isoformat(),
        departure_time=now_hm,
        marked_by="self",
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    summary = await report_service.timesheet.build_user_today_summary(user)
    banner = t("user_checkout_done", user.language, hm=now_hm)
    kb = user_status_actions_keyboard(is_departed=True, lang=user.language)
    if callback.message is not None:
        await _safe_edit(callback.message, f"{banner}\n\n{summary}", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "usr:restore")
async def cb_user_restore_presence(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    now = settings.now()
    await db.clear_departure(user.id, now.date().isoformat(), now=now)
    summary = await report_service.timesheet.build_user_today_summary(user)
    banner = t("user_presence_restored", user.language)
    kb = user_status_actions_keyboard(can_checkout=True, lang=user.language)
    if callback.message is not None:
        await _safe_edit(callback.message, f"{banner}\n\n{summary}", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "usr:home")
async def cb_user_home(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    report_service: ReportService,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    summary = await report_service.timesheet.build_user_today_summary(user)
    kb = await _build_user_menu(user, db)
    if callback.message is not None:
        await _safe_edit(callback.message, summary, reply_markup=kb)
    await callback.answer()


_MAX_VOICE_BYTES = 4_000_000
_MAX_VOICE_DURATION_SEC = 120


async def _run_chat_assistant_command(
    text: str,
    *,
    user: User,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> dict:
    """Execute a natural-language (text or transcribed voice) assistant command and persist history."""
    from services.assistant_service import handle_assistant_message

    cleaned = text.strip()[:500]
    persisted_history = await db.get_assistant_messages(user.id, limit=12)
    history = [
        {
            "role": item["role"],
            "text": item["text"],
            "summary": item.get("summary", ""),
        }
        for item in persisted_history
    ]
    result = await handle_assistant_message(
        message=cleaned,
        user=user,
        db=db,
        settings=settings,
        report_service=report_service,
        lang=user.language,
        history=history,
    )
    if result.get("action_taken") != "clarify" or settings.gemini_api_key:
        await db.add_assistant_message(user.id, "user", cleaned)
        await db.add_assistant_message(
            user.id,
            "bot",
            result["reply"],
            summary=result.get("summary", ""),
            action_taken=result.get("action_taken", ""),
        )
    return result


@router.message(F.voice | F.audio)
async def handle_voice_assistant_command(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    """
    Голосовой ввод команд помощнику прямо в Telegram-чате (RU / RO / EN):
    работает из любого состояния, скачивает аудио -> переводит речь в текст -> передаёт текст помощнику и выполняет действие.
    """
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return
    await state.clear()

    kb = await _build_user_menu(user, db)
    media = message.voice or message.audio
    if media is None or message.bot is None:
        return

    file_size = getattr(media, "file_size", None) or 0
    duration = getattr(media, "duration", None) or 0
    if file_size > _MAX_VOICE_BYTES or duration > _MAX_VOICE_DURATION_SEC:
        await _reply_clean(
            message,
            db,
            t("voice_too_large", user.language),
            reply_markup=kb,
        )
        return

    if not settings.gemini_api_key:
        await _reply_clean(
            message,
            db,
            t("voice_requires_api_key", user.language),
            reply_markup=kb,
        )
        return

    with contextlib.suppress(Exception):
        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    from services.assistant_service import AssistantApiError, transcribe_voice_command

    buf = io.BytesIO()
    try:
        await message.bot.download(media.file_id, destination=buf)
        raw_bytes = buf.getvalue()
        if len(raw_bytes) > _MAX_VOICE_BYTES:
            await _reply_clean(
                message,
                db,
                t("voice_too_large", user.language),
                reply_markup=kb,
            )
            return
        audio_b64 = base64.b64encode(raw_bytes).decode("ascii")
        raw_mime = getattr(media, "mime_type", None) or "audio/ogg"
        mime_type = str(raw_mime).split(";", 1)[0].strip().lower() or "audio/ogg"
        transcript = await transcribe_voice_command(
            audio_base64=audio_b64,
            mime_type=mime_type,
            api_key=settings.gemini_api_key,
            lang=user.language,
        )
    except (ValueError, AssistantApiError) as exc:
        logger.warning("Telegram voice transcription failed for user %s: %s", user.id, exc)
        err_text = t("voice_error", user.language)
        if user.is_admin or (user.telegram_id is not None and settings.is_admin_id(user.telegram_id)):
            err_text = f"{err_text}\n<code>{html.escape(str(exc)[:160])}</code>"
        await _reply_clean(
            message,
            db,
            err_text,
            reply_markup=kb,
        )
        return
    except Exception as exc:
        logger.exception("Unexpected error downloading/transcribing voice for user %s", user.id)
        err_text = t("voice_error", user.language)
        if user.is_admin or (user.telegram_id is not None and settings.is_admin_id(user.telegram_id)):
            err_text = f"{err_text}\n<code>{html.escape(type(exc).__name__)}: {html.escape(str(exc)[:120])}</code>"
        await _reply_clean(
            message,
            db,
            err_text,
            reply_markup=kb,
        )
        return

    transcript = (transcript or "").strip()
    if not transcript:
        await _reply_clean(
            message,
            db,
            t("voice_no_speech", user.language),
            reply_markup=kb,
        )
        return

    try:
        result = await _run_chat_assistant_command(
            transcript,
            user=user,
            db=db,
            settings=settings,
            report_service=report_service,
        )
    except (ValueError, AssistantApiError) as exc:
        logger.warning("Assistant execution failed for voice transcript (user %s): %s", user.id, exc)
        await _reply_clean(
            message,
            db,
            t(
                "voice_recognized_reply",
                user.language,
                transcript=html.escape(transcript),
                reply=html.escape(t("voice_error", user.language)),
            ),
            reply_markup=kb,
        )
        return

    await _reply_clean(
        message,
        db,
        t(
            "voice_recognized_reply",
            user.language,
            transcript=html.escape(transcript),
            reply=html.escape(result["reply"]),
        ),
        reply_markup=kb,
    )


async def _notify_hr_sender(
    bot,
    db: Database,
    settings: Settings,
    sender_telegram_id: int | None,
    html_text: str,
) -> None:
    if bot is None:
        return
    recipients: set[int] = set()
    if sender_telegram_id:
        recipients.add(int(sender_telegram_id))
    else:
        recipients.update(int(aid) for aid in settings.admin_ids)
    for chat_id in recipients:
        with contextlib.suppress(Exception):
            await bot.send_message(chat_id=chat_id, text=html_text)


@router.callback_query(F.data.startswith("hr_ack:"))
async def cb_hr_ack(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    if callback.from_user is None:
        return
    try:
        delivery_id = int((callback.data or "").split(":", 1)[1])
    except (IndexError, ValueError):
        await callback.answer("Invalid", show_alert=True)
        return
    deliv = await db.get_hr_delivery_by_id(delivery_id)
    user = await _get_registered_user(callback.from_user.id, db)
    if deliv is None or user is None or int(deliv["user_id"]) != user.id:
        lang = user.language if user else detect_lang(callback.from_user.language_code)
        await callback.answer(t("hr_delivery_not_found", lang), show_alert=True)
        return
    now_hm = settings.now().strftime("%H:%M")
    await db.record_hr_delivery_response(
        delivery_id,
        status="acked",
        response_action="ack",
        response_text="",
    )
    badge = t("hr_acked_badge", user.language, time=now_hm)
    if callback.message is not None:
        orig_text = callback.message.html_text or callback.message.text or ""
        with contextlib.suppress(Exception):
            await callback.message.edit_text(f"{orig_text}\n\n{badge}")
    await _notify_hr_sender(
        callback.bot,
        db,
        settings,
        deliv.get("sender_telegram_id"),
        t(
            "hr_admin_action_fwd",
            "ru",
            name=html.escape(user.full_name),
            action=f"✅ Подтвердил(а) сообщение в {now_hm}",
        ),
    )
    await callback.answer("✅")


@router.callback_query(F.data.startswith("hr_act:"))
async def cb_hr_action(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    if callback.from_user is None:
        return
    parts = (callback.data or "").split(":")
    if len(parts) < 3:
        await callback.answer("Invalid", show_alert=True)
        return
    try:
        delivery_id = int(parts[1])
    except ValueError:
        await callback.answer("Invalid", show_alert=True)
        return
    action = parts[2].strip().lower()
    deliv = await db.get_hr_delivery_by_id(delivery_id)
    user = await _get_registered_user(callback.from_user.id, db)
    if deliv is None or user is None or int(deliv["user_id"]) != user.id:
        lang = user.language if user else detect_lang(callback.from_user.language_code)
        await callback.answer(t("hr_delivery_not_found", lang), show_alert=True)
        return

    now_dt = settings.now()
    today_str = now_dt.date().isoformat()
    now_hm = now_dt.strftime("%H:%M")
    status_line = ""
    admin_action_text = ""

    try:
        if action == "checkin":
            await db.record_arrival(
                user.id,
                today_str,
                arrival_time=now_hm,
                marked_by="self",
                actor_telegram_id=user.telegram_id,
                now=now_dt,
            )
            status_line = t("hr_act_checkin_done", user.language, time=now_hm)
            admin_action_text = f"отметился(лась) в офисе ({now_hm})"
        elif action == "remote":
            await db.record_leave_or_remote(
                user.id,
                event_type="remote",
                start_date=today_str,
                end_date=today_str,
                comment="HR ping",
                actor_telegram_id=user.telegram_id,
            )
            status_line = t("hr_act_remote_done", user.language)
            admin_action_text = f"работает удалённо ({now_hm})"
        elif action == "checkout":
            await db.record_departure(
                user.id,
                today_str,
                departure_time=now_hm,
                marked_by="self",
                actor_telegram_id=user.telegram_id,
                now=now_dt,
            )
            status_line = t("hr_act_checkout_done", user.language, time=now_hm)
            admin_action_text = f"завершил(а) день ({now_hm})"
        elif action == "return_office":
            open_ex = await db.get_open_office_exit(user.id)
            if open_ex is not None:
                await db.close_open_office_exit(user.id, exit_id=open_ex.id, now=now_dt)
            status_line = t("hr_act_return_done", user.language, time=now_hm)
            admin_action_text = f"вернулся(лась) в офис ({now_hm})"
        else:
            action = "still_working"
            status_line = t("hr_act_still_working_done", user.language, time=now_hm)
            admin_action_text = f"подтвердил(а), что ещё работает ({now_hm})"
    except Exception as exc:
        logger.warning("HR action '%s' failed for user %s: %s", action, user.id, exc)
        await callback.answer(str(exc)[:180], show_alert=True)
        return

    await db.record_hr_delivery_response(
        delivery_id,
        status="acked",
        response_action=action,
        response_text=status_line,
    )
    if callback.message is not None:
        orig_text = callback.message.html_text or callback.message.text or ""
        with contextlib.suppress(Exception):
            await callback.message.edit_text(f"{orig_text}\n\n<b>{html.escape(status_line)}</b>")
    await _notify_hr_sender(
        callback.bot,
        db,
        settings,
        deliv.get("sender_telegram_id"),
        t(
            "hr_admin_action_fwd",
            "ru",
            name=html.escape(user.full_name),
            action=html.escape(admin_action_text),
        ),
    )
    await callback.answer(status_line[:180])


@router.callback_query(F.data.startswith("hr_reply:"))
async def cb_hr_reply_start(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    if callback.from_user is None:
        return
    try:
        delivery_id = int((callback.data or "").split(":", 1)[1])
    except (IndexError, ValueError):
        await callback.answer("Invalid", show_alert=True)
        return
    deliv = await db.get_hr_delivery_by_id(delivery_id)
    user = await _get_registered_user(callback.from_user.id, db)
    if deliv is None or user is None or int(deliv["user_id"]) != user.id:
        lang = user.language if user else detect_lang(callback.from_user.language_code)
        await callback.answer(t("hr_delivery_not_found", lang), show_alert=True)
        return
    await state.set_state(UserStates.waiting_hr_reply)
    await state.update_data(hr_reply_delivery_id=delivery_id)
    if callback.message is not None:
        await callback.message.answer(
            t("hr_reply_prompt", user.language),
            reply_markup=cancel_input_keyboard(user.language, callback_data="usr:home"),
        )
    await callback.answer()


@router.message(UserStates.waiting_hr_reply, F.text, ~F.text.startswith("/"))
async def handle_hr_reply_text(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await state.clear()
        await _send_unregistered_prompt(message, state, db)
        return
    data = await state.get_data()
    delivery_id = int(data.get("hr_reply_delivery_id") or 0)
    await state.clear()

    reply_text = message.text.strip()[:1000]
    deliv = await db.record_hr_delivery_response(
        delivery_id,
        status="replied",
        response_action="reply",
        response_text=reply_text,
    ) if delivery_id > 0 else None

    await _notify_hr_sender(
        message.bot,
        db,
        settings,
        deliv.get("sender_telegram_id") if deliv else None,
        t(
            "hr_admin_reply_fwd",
            "ru",
            name=html.escape(user.full_name),
            text=html.escape(reply_text),
        ),
    )
    kb = await _build_user_menu(user, db)
    await _reply_clean(
        message,
        db,
        t("hr_reply_sent", user.language),
        reply_markup=kb,
    )


@router.message(StateFilter(None), F.text, ~F.text.startswith("/"))
async def fallback_unmatched_text(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    if message.from_user is None or not message.text:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state, db)
        return

    kb = await _build_user_menu(user, db)
    from services.assistant_service import AssistantApiError

    try:
        result = await _run_chat_assistant_command(
            message.text,
            user=user,
            db=db,
            settings=settings,
            report_service=report_service,
        )
    except (ValueError, AssistantApiError) as exc:
        logger.warning("Assistant text execution failed for user %s: %s", user.id, exc)
        result = None

    if result and (result.get("action_taken") != "clarify" or settings.gemini_api_key):
        await _reply_clean(
            message,
            db,
            t(
                "assistant_chat_reply",
                user.language,
                reply=html.escape(result["reply"]),
            ),
            reply_markup=kb,
        )
        return

    await _reply_clean(
        message,
        db,
        t(
            "fallback_use_buttons",
            user.language,
            leave_btn=t("btn_exit_office", user.language),
        ),
        reply_markup=kb,
    )
