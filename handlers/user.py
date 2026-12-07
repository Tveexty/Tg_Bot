from __future__ import annotations

import html

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Settings, format_hm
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
    absence_note_keyboard,
    absence_reasons_keyboard,
    cancel_input_keyboard,
    confirm_finish_day_keyboard,
    custom_personal_duration_keyboard,
    language_selection_keyboard,
    main_menu_keyboard,
    open_webapp_inline_keyboard,
    registration_confirm_name_keyboard,
    registration_enter_name_keyboard,
    skip_comment_keyboard,
)
from services.reports import ReportService

router = Router(name="user")


class UserStates(StatesGroup):
    choosing_language = State()
    waiting_full_name = State()
    confirming_full_name = State()
    waiting_personal_comment = State()
    waiting_absence_note = State()


def _is_valid_full_name(text: str) -> bool:
    cleaned = " ".join(text.split())
    if len(cleaned) < 3 or len(cleaned) > 100:
        return False
    if cleaned.startswith("/"):
        return False
    parts = cleaned.split(" ")
    if len(parts) < 2:
        return False
    # Проверяем, что минимум в двух словах есть буквы (кириллица, латиница, румынские диакритики и др.)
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


async def _get_registered_user(
    telegram_id: int,
    db: Database,
) -> User | None:
    user = await db.get_user_by_telegram_id(telegram_id)
    if user is None:
        return None
    return await db.sync_user_role(user)


async def _get_callback_lang(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> str:
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    if user is not None:
        return user.language
    data = await state.get_data()
    if data.get("language"):
        return normalize_lang(str(data["language"]))
    return detect_lang(callback.from_user.language_code)


async def _send_unregistered_prompt(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(UserStates.choosing_language)
    await message.answer(
        t("reg_unregistered_choose_language", DEFAULT_LANGUAGE),
        reply_markup=language_selection_keyboard(prefix="reg_lang"),
    )


async def _show_name_confirmation(
    message: Message,
    state: FSMContext,
    full_name: str,
    lang: str,
) -> None:
    await state.update_data(language=lang, pending_full_name=full_name)
    await state.set_state(UserStates.confirming_full_name)
    await message.answer(
        t(
            "reg_confirm_name",
            lang,
            full_name=html.escape(full_name),
            language_label=language_label(lang),
        ),
        reply_markup=registration_confirm_name_keyboard(lang),
    )


# ----------------------------------------------------------------------
# Старт, выбор языка, регистрация с перепроверкой ФИО и отмена ввода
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

    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await state.set_state(UserStates.choosing_language)
        await message.answer(
            t("reg_choose_language", DEFAULT_LANGUAGE),
            reply_markup=language_selection_keyboard(prefix="reg_lang"),
        )
        return

    wd = await db.get_today_work_day(user.id)
    summary = await report_service.build_user_today_summary(user)
    await message.answer(
        summary,
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
    )


@router.message(UserStates.choosing_language, F.text, ~F.text.startswith("/"))
async def msg_choosing_language_reminder(message: Message) -> None:
    await message.answer(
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

    # Если пользователь уже зарегистрирован — просто обновим язык
    existing = await _get_registered_user(callback.from_user.id, db)
    if existing is not None:
        updated = await db.update_user_language(existing.id, lang)
        await state.clear()
        if updated is not None and callback.message is not None:
            wd = await db.get_today_work_day(updated.id)
            await _safe_edit(
                callback.message,
                t("lang_updated", lang, language_label=language_label(lang)),
            )
            await callback.message.answer(
                t("lang_updated", lang, language_label=language_label(lang)),
                reply_markup=main_menu_keyboard(wd, is_admin=updated.is_admin, lang=lang),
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
async def process_registration_name(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None or not message.text:
        return

    data = await state.get_data()
    lang = normalize_lang(data.get("language") or detect_lang(message.from_user.language_code))

    cleaned = " ".join(message.text.split())
    if not _is_valid_full_name(cleaned):
        await message.answer(
            t("reg_invalid_name", lang),
            reply_markup=registration_enter_name_keyboard(lang),
        )
        return

    await _show_name_confirmation(message, state, cleaned, lang)


@router.callback_query(F.data == "reg:edit_name")
async def cb_registration_edit_name(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language") or detect_lang(callback.from_user.language_code))
    await state.update_data(language=lang, pending_full_name=None)
    await state.set_state(UserStates.waiting_full_name)

    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("reg_edit_name_prompt", lang),
            reply_markup=registration_enter_name_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "reg:confirm")
async def cb_registration_confirm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language") or detect_lang(callback.from_user.language_code))
    pending_name = data.get("pending_full_name")

    if not isinstance(pending_name, str) or not _is_valid_full_name(pending_name):
        await state.clear()
        if callback.message is not None:
            await _safe_edit(callback.message, t("reg_session_expired", lang))
        await callback.answer()
        return

    user = await db.register_user(callback.from_user.id, pending_name, language=lang)
    await state.clear()
    wd = await db.get_today_work_day(user.id)

    role_line = (
        t("reg_admin_role_line", user.language, admin_btn=t("btn_admin_panel", user.language))
        if user.is_admin
        else ""
    )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("reg_name_confirmed_short", user.language, full_name=html.escape(user.full_name)),
        )
        await callback.message.answer(
            t(
                "reg_completed",
                user.language,
                full_name=html.escape(user.full_name),
                role_line=role_line,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
            ),
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
        )
    await callback.answer()


@router.message(Command("language", "lang"))
@router.message(F.text.in_(btn_texts("btn_language")))
async def handle_language_menu(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    await message.answer(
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
) -> None:
    await state.clear()
    new_lang = normalize_lang((callback.data or "").split(":", maxsplit=1)[1])
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", new_lang), show_alert=True)
        return

    updated = await db.update_user_language(user.id, new_lang)
    assert updated is not None
    wd = await db.get_today_work_day(updated.id)

    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("lang_updated", new_lang, language_label=language_label(new_lang)),
        )
        await callback.message.answer(
            t("lang_updated", new_lang, language_label=language_label(new_lang)),
            reply_markup=main_menu_keyboard(wd, is_admin=updated.is_admin, lang=new_lang),
        )
    await callback.answer(t("lang_updated_toast", new_lang))


@router.message(Command("cancel"))
async def cmd_cancel(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    data = await state.get_data()
    fallback_lang = normalize_lang(
        data.get("language")
        or (detect_lang(message.from_user.language_code) if message.from_user else DEFAULT_LANGUAGE)
    )
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await message.answer(t("cancel_unregistered", fallback_lang))
        return
    wd = await db.get_today_work_day(user.id)
    await message.answer(
        t("cancel_done", user.language),
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
    )


@router.callback_query(F.data == "cancel_fsm")
async def cb_cancel_fsm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    lang = await _get_callback_lang(callback, state, db)
    await state.clear()
    if callback.message is not None:
        await _safe_edit(callback.message, t("cancel_action", lang))
    await callback.answer()


# ----------------------------------------------------------------------
# Статус за сегодня
# ----------------------------------------------------------------------


@router.message(Command("status"))
@router.message(F.text.in_(btn_texts("btn_my_status")))
async def handle_my_status(
    message: Message,
    state: FSMContext,
    db: Database,
    report_service: ReportService,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    wd = await db.get_today_work_day(user.id)
    summary = await report_service.build_user_today_summary(user)
    await message.answer(
        summary,
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
    )


# ----------------------------------------------------------------------
# Режимы дня: Офис / Удалёнка / Смена режима / Опоздание
# ----------------------------------------------------------------------


@router.message(
    F.text.in_(btn_texts("btn_office_start", "btn_office_switch", "btn_resume_office"))
)
async def handle_start_office(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    now = settings.now()
    result = await db.start_office(user.id, now=now, lang=lang)
    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin, lang=lang)

    if result.already_in_office:
        await message.answer(t("office_already", lang), reply_markup=kb)
        return

    if result.switched_from_remote:
        await message.answer(t("office_switched", lang, hm=hm), reply_markup=kb)
        return

    if result.resumed:
        await message.answer(t("office_resumed", lang, hm=hm), reply_markup=kb)
        return

    if result.closed_late_absence is not None:
        late_dur = result.closed_late_absence.duration_minutes or 0
        await message.answer(
            t(
                "office_after_late",
                lang,
                hm=hm,
                start_hm=format_hm(result.closed_late_absence.start_time, settings.tz),
                late_dur=late_dur,
            ),
            reply_markup=kb,
        )
        return

    if result.late_minutes > 0:
        await message.answer(
            t(
                "office_late",
                lang,
                full_name=html.escape(user.full_name),
                hm=hm,
                late_minutes=result.late_minutes,
                work_start=settings.work_start_str,
            ),
            reply_markup=kb,
        )
        return

    await message.answer(
        t("office_on_time", lang, full_name=html.escape(user.full_name), hm=hm),
        reply_markup=kb,
    )


@router.message(
    F.text.in_(btn_texts("btn_remote_start", "btn_remote_switch", "btn_resume_remote"))
)
async def handle_start_remote(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    now = settings.now()
    result = await db.start_remote(user.id, now=now)
    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin, lang=lang)

    if result.already_remote:
        await message.answer(t("remote_already", lang), reply_markup=kb)
        return

    if result.switched_from_office:
        await message.answer(t("remote_switched", lang, hm=hm), reply_markup=kb)
        return

    if result.resumed:
        await message.answer(t("remote_resumed", lang, hm=hm), reply_markup=kb)
        return

    extra = ""
    if result.closed_late_absence is not None:
        late_dur = result.closed_late_absence.duration_minutes or 0
        extra = t("remote_late_closed", lang, late_dur=late_dur)

    await message.answer(
        t(
            "remote_started",
            lang,
            hm=hm,
            extra=extra,
            office_switch_btn=t("btn_office_switch", lang),
        ),
        reply_markup=kb,
    )


@router.message(F.text.in_(btn_texts("btn_late_15")))
async def handle_late_notice(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    now = settings.now()
    try:
        result = await db.register_late_notice(user.id, expected_minutes=15, now=now, lang=lang)
    except ValueError as exc:
        wd = await db.get_today_work_day(user.id)
        await message.answer(
            f"ℹ️ {_err_text(exc, lang)}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return

    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin, lang=lang)
    await message.answer(
        t(
            "late_accepted",
            lang,
            hm=format_hm(now, settings.tz),
            work_start=settings.work_start_str,
            office_start_btn=t("btn_office_start", lang),
        ),
        reply_markup=kb,
    )


# ----------------------------------------------------------------------
# Отлучки / Выход из офиса / Обед / Возврат
# ----------------------------------------------------------------------


@router.message(F.text.in_(btn_texts("btn_leave")))
async def handle_leave_menu(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    wd = await db.get_today_work_day(user.id)
    if wd is None or wd.current_status not in ("office", "remote"):
        await message.answer(
            t("leave_only_active", lang),
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return

    await message.answer(
        t("leave_choose_reason", lang),
        reply_markup=absence_reasons_keyboard(settings.lunch_free_minutes, lang=lang),
    )


async def _activate_absence_and_notify(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    user: User,
    *,
    absence_type: str,
    reason: str,
    expected_minutes: int | None,
    is_lunch: bool = False,
    offer_note_button: bool = False,
) -> None:
    lang = user.language
    now = settings.now()
    try:
        res = await db.start_absence(
            user.id,
            absence_type=absence_type,
            reason=reason,
            expected_minutes=expected_minutes,
            is_lunch=is_lunch,
            now=now,
        )
    except ValueError as exc:
        if callback.message is not None:
            await _safe_edit(callback.message, f"⚠️ {_err_text(exc, lang)}")
        await callback.answer()
        return

    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin, lang=lang)

    if is_lunch:
        info_line = t(
            "lunch_started",
            lang,
            hm=hm,
            free_minutes=settings.lunch_free_minutes,
        )
    else:
        timer_hint = ""
        if expected_minutes is not None:
            remind_at = expected_minutes + settings.reminder_grace_minutes
            timer_hint = t(
                "absence_timer_hint",
                lang,
                expected_minutes=expected_minutes,
                remind_at=remind_at,
            )
        info_line = t(
            "absence_started",
            lang,
            hm=hm,
            reason=html.escape(reason),
            timer_hint=timer_hint,
        )

    if callback.message is not None:
        if offer_note_button:
            await _safe_edit(
                callback.message,
                info_line,
                reply_markup=absence_note_keyboard(res.absence.id, lang=lang),
            )
        else:
            await _safe_edit(callback.message, info_line)

        return_btn = (
            t("btn_return_remote", lang)
            if res.work_day.current_mode == "remote"
            else t("btn_return_office", lang)
        )
        await callback.message.answer(
            t("absence_return_hint", lang, return_btn=return_btn),
            reply_markup=kb,
        )
    await callback.answer(t("absence_recorded_toast", lang))


@router.callback_query(F.data == "abs:cancel")
async def cb_absence_cancel(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    lang = await _get_callback_lang(callback, state, db)
    await state.clear()
    if callback.message is not None:
        await _safe_edit(callback.message, t("leave_cancelled", lang))
    await callback.answer()


@router.callback_query(F.data == "abs:short_15")
async def cb_abs_short_15(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="short_break",
        reason=t("absence_reason_short_15", user.language),
        expected_minutes=15,
    )


@router.callback_query(F.data == "abs:lunch")
async def cb_abs_lunch(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="lunch",
        reason=t("absence_reason_lunch", user.language),
        expected_minutes=settings.lunch_free_minutes,
        is_lunch=True,
    )


@router.callback_query(F.data == "abs:personal_60")
async def cb_abs_personal_60(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="personal",
        reason=t("absence_reason_personal_60", user.language),
        expected_minutes=60,
        offer_note_button=True,
    )


@router.callback_query(F.data == "abs:work_trip")
async def cb_abs_work_trip(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="work_trip",
        reason=t("absence_reason_work_trip", user.language),
        expected_minutes=None,
        offer_note_button=True,
    )


@router.callback_query(F.data == "abs:personal_custom")
async def cb_abs_personal_custom(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("personal_duration_prompt", user.language),
            reply_markup=custom_personal_duration_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("abs_dur:"))
async def cb_abs_custom_duration(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    lang = await _get_callback_lang(callback, state, db)
    raw = (callback.data or "").split(":", maxsplit=1)[1]
    minutes = int(raw)
    expected = minutes if minutes > 0 else None
    await state.set_state(UserStates.waiting_personal_comment)
    await state.update_data(expected_minutes=expected)

    dur_text = format_duration_loc(minutes, lang) if expected else t("no_timer", lang)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "personal_comment_prompt",
                lang,
                dur_text=dur_text,
                skip_btn=t("ibtn_skip_comment", lang),
            ),
            reply_markup=skip_comment_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "abs_comment:skip", UserStates.waiting_personal_comment)
async def cb_abs_comment_skip(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    data = await state.get_data()
    expected = data.get("expected_minutes")
    await state.clear()

    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return

    reason = (
        t(
            "absence_reason_personal_dur",
            user.language,
            duration=format_duration_loc(expected, user.language),
        )
        if isinstance(expected, int) and expected > 0
        else t("absence_reason_personal", user.language)
    )
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="personal",
        reason=reason,
        expected_minutes=expected if isinstance(expected, int) else None,
    )


@router.message(UserStates.waiting_personal_comment, F.text, ~F.text.startswith("/"))
async def msg_personal_comment(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None or not message.text:
        return
    data = await state.get_data()
    expected = data.get("expected_minutes")
    await state.clear()

    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    comment = " ".join(message.text.split())[:120]
    reason = f"{t('absence_prefix_personal', lang)}: {comment}"
    now = settings.now()
    try:
        res = await db.start_absence(
            user.id,
            absence_type="personal",
            reason=reason,
            expected_minutes=expected if isinstance(expected, int) else None,
            is_lunch=False,
            now=now,
        )
    except ValueError as exc:
        wd = await db.get_today_work_day(user.id)
        await message.answer(
            f"⚠️ {_err_text(exc, lang)}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return

    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin, lang=lang)
    await message.answer(
        t("absence_started_with_comment", lang, hm=hm, reason=html.escape(reason)),
        reply_markup=kb,
    )


@router.callback_query(F.data.startswith("abs_note:"))
async def cb_abs_add_note(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return

    absence_id = int((callback.data or "").split(":", maxsplit=1)[1])
    absence = await db.get_absence_by_id(absence_id)
    if absence is None or absence.user_id != user.id:
        await callback.answer(t("absence_not_found", user.language), show_alert=True)
        return

    await state.set_state(UserStates.waiting_absence_note)
    await state.update_data(absence_id=absence_id)
    if callback.message is not None:
        await callback.message.answer(
            t("absence_note_prompt", user.language),
            reply_markup=cancel_input_keyboard(user.language),
        )
    await callback.answer()


@router.message(UserStates.waiting_absence_note, F.text, ~F.text.startswith("/"))
async def msg_absence_note(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None or not message.text:
        return
    data = await state.get_data()
    absence_id = data.get("absence_id")
    await state.clear()

    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    wd = await db.get_today_work_day(user.id)
    kb = main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang)

    if not isinstance(absence_id, int):
        await message.answer(t("record_not_found", lang), reply_markup=kb)
        return

    absence = await db.get_absence_by_id(absence_id)
    if absence is None or absence.user_id != user.id:
        await message.answer(t("absence_not_found_warn", lang), reply_markup=kb)
        return

    note = " ".join(message.text.split())[:120]
    prefix = (
        t("absence_prefix_work_trip", lang)
        if absence.absence_type == "work_trip"
        else t("absence_prefix_personal", lang)
    )
    new_reason = f"{prefix}: {note}"
    await db.update_absence_reason(absence_id, new_reason)
    await message.answer(
        t("absence_note_saved", lang, reason=html.escape(new_reason)),
        reply_markup=kb,
    )


@router.message(F.text.in_(btn_texts("btn_return_office", "btn_return_remote")))
async def handle_return(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    now = settings.now()
    try:
        res = await db.return_from_absence(user.id, now=now)
    except ValueError as exc:
        wd = await db.get_today_work_day(user.id)
        await message.answer(
            f"ℹ️ {_err_text(exc, lang)}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return

    ab = res.absence
    start_hm = format_hm(ab.start_time, settings.tz)
    end_hm = format_hm(ab.end_time, settings.tz)
    dur = ab.duration_minutes or 0
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin, lang=lang)

    place = (
        t("return_place_office", lang)
        if res.returned_mode == "office"
        else t("return_place_remote", lang)
    )
    if ab.is_lunch:
        free = settings.lunch_free_minutes
        if dur <= free:
            lunch_note = t("return_lunch_within", lang, free=free)
        else:
            excess = dur - free
            lunch_note = t("return_lunch_excess", lang, free=free, excess=excess)
        await message.answer(
            t(
                "return_lunch_msg",
                lang,
                place=place,
                start_hm=start_hm,
                end_hm=end_hm,
                duration=format_duration_loc(dur, lang),
                lunch_note=lunch_note,
            ),
            reply_markup=kb,
        )
        return

    await message.answer(
        t(
            "return_absence_msg",
            lang,
            place=place,
            start_hm=start_hm,
            end_hm=end_hm,
            duration=format_duration_loc(dur, lang),
            reason=html.escape(ab.reason),
        ),
        reply_markup=kb,
    )


# ----------------------------------------------------------------------
# Завершение рабочего дня
# ----------------------------------------------------------------------


@router.message(F.text.in_(btn_texts("btn_finish_day")))
async def handle_finish_day_prompt(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    lang = user.language
    wd = await db.get_today_work_day(user.id)
    if wd is None:
        await message.answer(
            t("finish_not_started", lang),
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return
    if wd.current_status == "finished":
        await message.answer(
            t("finish_already", lang),
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=lang),
        )
        return

    extra = t("finish_open_absence_warn", lang) if wd.current_status == "absent" else ""
    await message.answer(
        t("finish_confirm_prompt", lang, extra=extra),
        reply_markup=confirm_finish_day_keyboard(lang),
    )


@router.callback_query(F.data == "finish:cancel")
async def cb_finish_cancel(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    lang = await _get_callback_lang(callback, state, db)
    if callback.message is not None:
        await _safe_edit(callback.message, t("finish_cancelled", lang))
    await callback.answer()


@router.callback_query(F.data == "finish:confirm")
async def cb_finish_confirm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return

    lang = user.language
    now = settings.now()
    try:
        res = await db.finish_work_day(user.id, now=now)
    except ValueError as exc:
        if callback.message is not None:
            await _safe_edit(callback.message, f"ℹ️ {_err_text(exc, lang)}")
        await callback.answer()
        return

    hm = format_hm(now, settings.tz)
    summary = await report_service.build_user_today_summary(user)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin, lang=lang)

    if callback.message is not None:
        await _safe_edit(callback.message, t("finish_completed", lang, hm=hm))
        await callback.message.answer(summary, reply_markup=kb)
    await callback.answer(t("finish_completed_toast", lang))


# ----------------------------------------------------------------------
# Справка (/help, /commands) и обработка произвольных сообщений
# ----------------------------------------------------------------------


@router.message(Command("app", "webapp"))
async def cmd_open_app(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    lang = user.language if user is not None else detect_lang(message.from_user.language_code)

    webapp_url = settings.telegram_webapp_url
    if not webapp_url:
        await message.answer(t("webapp_not_configured", lang))
        return

    await message.answer(
        t("webapp_open_prompt", lang),
        reply_markup=open_webapp_inline_keyboard(webapp_url, lang=lang),
    )


@router.message(Command("help", "commands"))
async def cmd_help(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    await state.clear()
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    wd = await db.get_today_work_day(user.id)
    await message.answer(
        t("help_text", user.language),
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
    )


@router.message(StateFilter(None))
async def handle_fallback_message(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        await _send_unregistered_prompt(message, state)
        return

    wd = await db.get_today_work_day(user.id)
    await message.answer(
        t(
            "fallback_use_buttons",
            user.language,
            leave_btn=t("btn_leave", user.language),
        ),
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin, lang=user.language),
    )
