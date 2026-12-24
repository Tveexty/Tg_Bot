from __future__ import annotations

import contextlib
from datetime import date, datetime, timedelta
import html
import logging
import re

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

logger = logging.getLogger(__name__)

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from database import Database, DomainError, User, normalize_arrival_hhmm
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
    evening_broadcast_keyboard,
    exit_comment_skip_keyboard,
    exit_no_return_mode_keyboard,
    exit_personal_duration_keyboard,
    exit_personal_mode_keyboard,
    exit_reason_keyboard,
    exit_will_return_keyboard,
    extra_active_keyboard,
    inline_calendar_keyboard,
    language_selection_keyboard,
    leave_confirm_keyboard,
    leave_scope_keyboard,
    main_menu_keyboard,
    morning_broadcast_keyboard,
    morning_late_actions_keyboard,
    morning_late_eta_keyboard,
    open_webapp_inline_keyboard,
    registration_claim_profile_keyboard,
    registration_confirm_name_keyboard,
    registration_department_keyboard,
    registration_enter_name_keyboard,
    registration_position_keyboard,
    team_presence_keyboard,
    user_status_actions_keyboard,
)
from org_structure import (
    get_department_label,
    get_position_label,
    validate_dept_position,
)
from services.activity_log import is_valid_fio, log_activity, validate_and_normalize_fio
from services.chat_cleaner import (
    clear_reply_keyboard_quietly,
    replace_ui_message,
    sync_chat_menu_button_for_user,
    track_ui_message,
)
from services.reports import ReportService, split_telegram_text
from services.timesheet_service import build_workday_timeline, format_date_dmy, format_hours_str

router = Router(name="user")


class UserStates(StatesGroup):
    # Регистрация: ФИО -> Департамент (список) -> Должность (список) -> Подтверждение
    choosing_language = State()
    waiting_full_name = State()
    choosing_department = State()
    choosing_position = State()
    confirming_full_name = State()
    confirming_existing_profile = State()

    # Concediu / Concediu medical / Lucru la distanță (календарь)
    choosing_leave_scope = State()
    choosing_single_date = State()
    choosing_period_start = State()
    choosing_period_end = State()
    confirming_leave = State()

    # Ies din oficiu (Вернёшься ли сегодня? -> По рабочим / По личным / Остаток дня)
    waiting_business_exit_comment = State()
    waiting_personal_now_comment = State()
    waiting_personal_custom_duration = State()
    waiting_noret_exit_comment = State()
    waiting_personal_dur_comment = State()
    waiting_extra_finish_comment = State()
    waiting_late_eta = State()
    waiting_late_actual_time = State()


def _is_valid_full_name(text: str) -> bool:
    return is_valid_fio(text)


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
    open_exit = await db.get_open_office_exit(user.id)
    return main_menu_keyboard(
        is_admin=is_admin,
        lang=user.language,
        webapp_url=settings.telegram_webapp_url,
        has_open_exit=open_exit is not None,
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


async def _show_department_selection(
    target_message: Message,
    state: FSMContext,
    full_name: str,
    lang: str,
    db: Database,
    *,
    edit_message: bool = False,
) -> None:
    catalog = await db.get_org_catalog()
    await state.update_data(language=lang, pending_full_name=full_name)
    await state.set_state(UserStates.choosing_department)
    text = t("reg_choose_dept", lang, full_name=html.escape(full_name))
    kb = registration_department_keyboard(catalog, lang)
    if edit_message:
        await _safe_edit(target_message, text, reply_markup=kb)
    else:
        await _reply_clean(target_message, db, text, reply_markup=kb)


async def _show_name_confirmation(
    message: Message,
    state: FSMContext,
    full_name: str,
    lang: str,
    db: Database | None = None,
    *,
    department_key: str = "",
    position_key: str = "",
    edit_message: bool = False,
) -> None:
    await state.update_data(
        language=lang,
        pending_full_name=full_name,
        pending_department_key=department_key,
        pending_position_key=position_key,
    )
    await state.set_state(UserStates.confirming_full_name)
    catalog = await db.get_org_catalog() if db is not None else []
    dept_label = get_department_label(catalog, department_key, lang) or "—"
    pos_label = get_position_label(catalog, department_key, position_key, lang) or "—"
    text = t(
        "reg_confirm_full",
        lang,
        full_name=html.escape(full_name),
        department=html.escape(dept_label),
        position=html.escape(pos_label),
        language_label=language_label(lang),
    )
    kb = registration_confirm_name_keyboard(lang)
    if edit_message:
        await _safe_edit(message, text, reply_markup=kb)
    elif db is not None:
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
    pending_dept = str(data.get("pending_department_key") or "")
    pending_pos = str(data.get("pending_position_key") or "")
    await state.update_data(language=lang)

    if isinstance(pending_name, str) and pending_name.strip():
        if pending_dept and pending_pos and callback.message is not None:
            await _show_name_confirmation(
                callback.message,
                state,
                pending_name,
                lang,
                db=db,
                department_key=pending_dept,
                position_key=pending_pos,
                edit_message=True,
            )
        elif callback.message is not None:
            await _show_department_selection(
                callback.message, state, pending_name, lang, db, edit_message=True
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
    ok_fio, full_name = validate_and_normalize_fio(message.text)
    if not ok_fio:
        await _reply_clean(
            message,
            db,
            t("reg_invalid_name", lang),
            reply_markup=registration_enter_name_keyboard(lang),
        )
        return
    # Строго переходим к шагу 2: выбор департамента из списка
    await _show_department_selection(message, state, full_name, lang, db, edit_message=False)


@router.message(UserStates.choosing_department, F.text, ~F.text.startswith("/"))
async def msg_choosing_department_reminder(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(message.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()
    catalog = await db.get_org_catalog()
    text = f"{t('reg_pick_from_list_hint', lang)}\n\n{t('reg_choose_dept', lang, full_name=html.escape(full_name))}"
    await _reply_clean(
        message, db, text, reply_markup=registration_department_keyboard(catalog, lang)
    )


@router.message(UserStates.choosing_position, F.text, ~F.text.startswith("/"))
async def msg_choosing_position_reminder(
    message: Message,
    state: FSMContext,
    db: Database,
) -> None:
    if message.from_user is None:
        return
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(message.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()
    dept_key = str(data.get("pending_department_key") or "").strip()
    catalog = await db.get_org_catalog()
    dept_label = get_department_label(catalog, dept_key, lang) or dept_key
    text = (
        f"{t('reg_pick_from_list_hint', lang)}\n\n"
        f"{t('reg_choose_pos', lang, full_name=html.escape(full_name), department=html.escape(dept_label))}"
    )
    await _reply_clean(
        message, db, text, reply_markup=registration_position_keyboard(catalog, dept_key, lang)
    )


@router.callback_query(F.data == "reg:pick_dept")
async def cb_registration_pick_dept(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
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
    if callback.message is not None:
        await _show_department_selection(
            callback.message, state, full_name, lang, db, edit_message=True
        )
    await callback.answer()


@router.callback_query(F.data.startswith("reg:dept:"))
async def cb_registration_choose_dept(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()
    dept_key = (callback.data or "").split(":", maxsplit=2)[2].strip()
    catalog = await db.get_org_catalog()
    dept_label = get_department_label(catalog, dept_key, lang)
    if not dept_label:
        await callback.answer(t("err_invalid_dept_pos", lang), show_alert=True)
        return
    await state.update_data(pending_department_key=dept_key, pending_position_key="")
    await state.set_state(UserStates.choosing_position)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "reg_choose_pos",
                lang,
                full_name=html.escape(full_name),
                department=html.escape(dept_label),
            ),
            reply_markup=registration_position_keyboard(catalog, dept_key, lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("reg:pos:"))
async def cb_registration_choose_pos(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    data = await state.get_data()
    lang = normalize_lang(str(data.get("language") or detect_lang(callback.from_user.language_code)))
    full_name = str(data.get("pending_full_name") or "").strip()
    dept_key = str(data.get("pending_department_key") or "").strip()
    pos_key = (callback.data or "").split(":", maxsplit=2)[2].strip()
    catalog = await db.get_org_catalog()
    if not validate_dept_position(catalog, dept_key, pos_key):
        await callback.answer(t("err_invalid_dept_pos", lang), show_alert=True)
        return
    if callback.message is not None:
        await _show_name_confirmation(
            callback.message,
            state,
            full_name,
            lang,
            db=db,
            department_key=dept_key,
            position_key=pos_key,
            edit_message=True,
        )
    await callback.answer()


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
    log_activity(
        "BOT",
        "РЕГИСТРАЦИЯ (привязка профиля)" if claimed else "РЕГИСТРАЦИЯ",
        user=user,
        details=f"отдел={user.department_key or '—'}, должность={user.position_key or '—'}",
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
    dept_key = str(data.get("pending_department_key") or "").strip()
    pos_key = str(data.get("pending_position_key") or "").strip()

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

    catalog = await db.get_org_catalog()
    if not validate_dept_position(catalog, dept_key, pos_key):
        if callback.message is not None:
            await _show_department_selection(
                callback.message, state, full_name, lang, db, edit_message=True
            )
        await callback.answer(t("err_invalid_dept_pos", lang), show_alert=True)
        return

    # Проверяем, нет ли в БД предварительно добавленного профиля с таким же именем или фамилией
    matches = await db.find_matching_unlinked_users(full_name)
    if matches:
        await state.set_state(UserStates.confirming_existing_profile)
        await state.update_data(
            language=lang,
            pending_full_name=full_name,
            pending_department_key=dept_key,
            pending_position_key=pos_key,
        )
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

    user = await db.register_user(
        callback.from_user.id,
        full_name,
        language=lang,
        department_key=dept_key,
        position_key=pos_key,
    )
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
    dept_key = str(data.get("pending_department_key") or "").strip() or None
    pos_key = str(data.get("pending_position_key") or "").strip() or None
    try:
        target_uid = int((callback.data or "").split(":", maxsplit=2)[2])
    except (IndexError, ValueError):
        await callback.answer(t("reg_claim_unavailable", lang), show_alert=True)
        return

    claimed_user = await db.claim_unlinked_user(
        target_uid,
        callback.from_user.id,
        language=lang,
        department_key=dept_key,
        position_key=pos_key,
    )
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
    dept_key = str(data.get("pending_department_key") or "").strip()
    pos_key = str(data.get("pending_position_key") or "").strip()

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

    catalog = await db.get_org_catalog()
    if not validate_dept_position(catalog, dept_key, pos_key):
        if callback.message is not None:
            await _show_department_selection(
                callback.message, state, full_name, lang, db, edit_message=True
            )
        await callback.answer(t("err_invalid_dept_pos", lang), show_alert=True)
        return

    user = await db.register_user(
        callback.from_user.id,
        full_name,
        language=lang,
        department_key=dept_key,
        position_key=pos_key,
    )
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
    settings: Settings,
) -> None:
    cur_state = await state.get_state()
    data = await state.get_data()
    await state.clear()
    if message.from_user is None:
        return
    user = await _get_registered_user(message.from_user.id, db)
    if user is None:
        lang = detect_lang(message.from_user.language_code)
        await _reply_clean(message, db, t("cancel_unregistered", lang))
        return
    if cur_state == UserStates.waiting_extra_finish_comment.state:
        extra_work_date = str(data.get("extra_work_date") or settings.today_str())
        await db.close_active_extra_sessions_for_users(
            {user.id},
            extra_work_date,
            ended_at=settings.now(),
            status="auto_closed",
        )
    kb = await _build_user_menu(user, db)
    await _reply_clean(message, db, t("cancel_done", user.language), reply_markup=kb)


@router.callback_query(F.data == "cancel_fsm")
async def cb_cancel_fsm(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    cur_state = await state.get_state()
    data = await state.get_data()
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is not None and cur_state == UserStates.waiting_extra_finish_comment.state:
        extra_work_date = str(data.get("extra_work_date") or settings.today_str())
        await db.close_active_extra_sessions_for_users(
            {user.id},
            extra_work_date,
            ended_at=settings.now(),
            status="auto_closed",
        )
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
            )
            + t("leave_comment_required_prompt", lang),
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
    await callback.answer(t("err_comment_required", user.language), show_alert=True)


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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=leave_confirm_keyboard(user.language),
        )
        return
    await _finalize_leave_entry(
        message, user, state, db, comment=comment, edit_message=False
    )


# ----------------------------------------------------------------------
# Кнопка 4: Ies din oficiu (По рабочим делам / По личным делам) + Возврат
# ----------------------------------------------------------------------


@router.message(Command("exit"))
@router.message(F.text.in_(btn_texts("btn_exit_office", "btn_leave") | _LEGACY_EXIT_BTNS))
async def handle_btn_exit_office(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    del settings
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
        t("exit_will_return_prompt", user.language),
        reply_markup=exit_will_return_keyboard(user.language),
    )


@router.callback_query(F.data == "ex:back_ret")
async def cb_exit_back_ret(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer()
        return
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_will_return_prompt", user.language),
            reply_markup=exit_will_return_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_ret:yes")
async def cb_exit_return_yes(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_choose_reason", user.language, hours=format_hours_str(settings.standard_work_minutes)),
            reply_markup=exit_reason_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data == "ex_ret:no")
async def cb_exit_return_no(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    now = settings.now()
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "exit_no_return_choice_prompt",
                user.language,
                hm=format_hm(now, settings.tz),
                work_end=settings.work_end_str,
            ),
            reply_markup=exit_no_return_mode_keyboard(user.language),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("ex_noret:"))
async def cb_exit_no_return_mode(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    mode = (callback.data or "").split(":", maxsplit=1)[1].strip()
    if mode not in ("remote_rest", "absent_rest"):
        await callback.answer()
        return
    await state.set_state(UserStates.waiting_noret_exit_comment)
    await state.update_data(noret_mode=mode)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_comment_required_prompt", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
    await callback.answer()


@router.message(UserStates.waiting_noret_exit_comment, F.text, ~F.text.startswith("/"))
async def msg_noret_exit_comment(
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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
        return
    data = await state.get_data()
    mode = str(data.get("noret_mode") or "remote_rest")
    if mode not in ("remote_rest", "absent_rest"):
        mode = "remote_rest"
    await state.clear()
    now = settings.now()
    ex, _ = await db.record_exit_no_return(
        user.id,
        work_date=now.date().isoformat(),
        after_exit_mode=mode,
        comment=comment,
        now=now,
        actor_telegram_id=user.telegram_id,
    )
    hm = format_hm(now, settings.tz)
    if mode == "remote_rest":
        text = t("exit_remote_rest_saved", user.language, hm=hm, work_end=settings.work_end_str)
    else:
        ded_min = int(ex.duration_minutes or 0)
        ts_row = await db.get_timesheet(user.id, now.date().isoformat())
        total_ded = ts_row.deducted_minutes if ts_row else ded_min
        net_min = max(0, settings.standard_work_minutes - total_ded)
        text = t(
            "exit_absent_rest_saved",
            user.language,
            hm=hm,
            deducted=format_duration_loc(ded_min, user.language),
            net_hours=format_hours_str(net_min),
        )
    kb = await _build_user_menu(user, db)
    await _reply_clean(message, db, f"{text}\n💬 {html.escape(comment)}", reply_markup=kb)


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
        await callback.answer(t("register_first_alert", DEFAULT_LANGUAGE), show_alert=True)
        return
    await callback.answer(t("err_comment_required", user.language), show_alert=True)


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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
        return
    await _save_business_exit(message, user, state, db, settings, comment)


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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
        return
    await _save_personal_now_exit(message, user, state, db, settings, comment)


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

    await state.set_state(UserStates.waiting_personal_dur_comment)
    await state.update_data(dur_minutes=minutes, dur_start_iso=None, dur_end_iso=None)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("exit_comment_required_prompt", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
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
    await state.set_state(UserStates.waiting_personal_dur_comment)
    await state.update_data(dur_minutes=mins, dur_start_iso=start_iso, dur_end_iso=end_iso)
    await _reply_clean(
        message,
        db,
        t("exit_comment_required_prompt", user.language),
        reply_markup=exit_comment_skip_keyboard(user.language),
    )


@router.message(UserStates.waiting_personal_dur_comment, F.text, ~F.text.startswith("/"))
async def msg_personal_dur_comment(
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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=exit_comment_skip_keyboard(user.language),
        )
        return
    data = await state.get_data()
    mins = int(data.get("dur_minutes") or 60)
    start_iso = data.get("dur_start_iso")
    end_iso = data.get("dur_end_iso")
    await state.clear()
    await _log_personal_duration_exit(
        message,
        user,
        db,
        settings,
        report_service,
        duration_minutes=mins,
        start_iso=str(start_iso) if start_iso else None,
        end_iso=str(end_iso) if end_iso else None,
        comment=comment,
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
    log_activity("BOT", "ВЕРНУЛСЯ В ОФИС", user=user, details=f"дата={ex.work_date}, {ex.duration_minutes or 0} мин")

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

    tl = build_workday_timeline(resolved, settings, lang=user.language)
    tl_line = f"\n🕒 <b>{html.escape(tl['timeline_display'])}</b>" if tl["timeline_display"] else ""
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
        )
        + tl_line,
        reply_markup=kb,
    )


@router.callback_query(F.data == "ex:return")
async def cb_return_to_office(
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
    try:
        ex = await db.close_open_office_exit(user.id)
    except ValueError as exc:
        await callback.answer(_err_text(exc, user.language), show_alert=True)
        return
    log_activity("BOT", "ВЕРНУЛСЯ В ОФИС (inline)", user=user, details=f"дата={ex.work_date}, {ex.duration_minutes or 0} мин")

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
    tl = build_workday_timeline(resolved, settings, lang=user.language)
    tl_line = f"\n🕒 <b>{html.escape(tl['timeline_display'])}</b>" if tl["timeline_display"] else ""
    kb = await _build_user_menu(user, db)
    await _replace_callback_ui(
        callback,
        db,
        t(
            "exit_returned_msg",
            user.language,
            start_hm=format_hm(ex.start_time, settings.tz),
            end_hm=format_hm(ex.end_time, settings.tz),
            duration=dur_str,
            deduction_note=deduction_note,
        )
        + tl_line,
        reply_markup=kb,
    )
    await callback.answer()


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
    await db.close_active_extra_sessions_for_users(
        {user.id},
        now.date().isoformat(),
        ended_at=now,
        status="finished",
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


@router.message(Command("team", "who", "office"))
async def handle_team_presence(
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
        await _send_unregistered_prompt(message, state, db)
        return
    text, counts = await report_service.timesheet.build_team_presence_text(
        lang=user.language,
        filter_mode="all",
    )
    kb = team_presence_keyboard(counts, active_filter="all", lang=user.language)
    chunks = split_telegram_text(text)
    if len(chunks) == 1:
        await _reply_clean(message, db, chunks[0], reply_markup=kb)
    else:
        await _reply_clean(message, db, chunks[0])
        for idx, chunk in enumerate(chunks[1:], start=1):
            await message.answer(chunk, reply_markup=kb if idx == len(chunks) - 1 else None)
    log_activity("BOT", "КТО В ОФИСЕ / REMOTE", user=user, details="фильтр=all")


@router.callback_query(F.data.startswith("usr:team:"))
async def cb_user_team_presence(
    callback: CallbackQuery,
    db: Database,
    report_service: ReportService,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    parts = (callback.data or "usr:team:all").split(":", 2)
    raw_mode = parts[2] if len(parts) > 2 else "all"
    filter_mode = raw_mode if raw_mode in ("all", "office", "remote") else "all"
    text, counts = await report_service.timesheet.build_team_presence_text(
        lang=user.language,
        filter_mode=filter_mode,
    )
    kb = team_presence_keyboard(counts, active_filter=filter_mode, lang=user.language)
    chunks = split_telegram_text(text)
    if callback.message is not None:
        if len(chunks) == 1:
            await _safe_edit(callback.message, chunks[0], reply_markup=kb)
        else:
            await _safe_edit(callback.message, chunks[0])
            for idx, chunk in enumerate(chunks[1:], start=1):
                await callback.message.answer(
                    chunk,
                    reply_markup=kb if idx == len(chunks) - 1 else None,
                )
    await callback.answer(t("team_updated_toast", user.language))
    log_activity("BOT", "КТО В ОФИСЕ / REMOTE", user=user, details=f"фильтр={filter_mode}")


# ----------------------------------------------------------------------
# Автоматические рассылки (утро / вечер / почасовое уточнение Extra)
# ----------------------------------------------------------------------
def _parse_user_hhmm_or_offset(raw: str, ref_dt: datetime) -> str | None:
    """Parse '09:30', '9.45', '10', '+20', '20 мин', '30 min', '1 час', or '1h' into 'HH:MM'."""
    cleaned = str(raw or "").strip().lower()
    if not cleaned:
        return None
    m_off = re.match(r"^\+?\s*(\d{1,3})\s*(?:мин|min|m)\b", cleaned)
    if not m_off:
        m_off = re.match(r"^\+\s*(\d{1,3})$", cleaned)
    if m_off:
        delta = max(1, min(600, int(m_off.group(1))))
        target = ref_dt + timedelta(minutes=delta)
        if target.date() > ref_dt.date():
            return "23:55"
        return target.strftime("%H:%M")
    m_hr = re.match(r"^\+?\s*(\d{1,2})\s*(?:ч|час|часа|часов|h|hr|hrs|ora|ore)\b", cleaned)
    if m_hr:
        delta = max(1, min(10, int(m_hr.group(1)))) * 60
        target = ref_dt + timedelta(minutes=delta)
        if target.date() > ref_dt.date():
            return "23:55"
        return target.strftime("%H:%M")
    try:
        return normalize_arrival_hhmm(cleaned)
    except ValueError:
        return None


@router.callback_query(F.data == "bc:morn:office")
async def cb_bc_morning_office(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await state.clear()
    now = settings.now()
    today_str = now.date().isoformat()
    cust = await db.get_portal_customization()
    start_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)
    ts = await db.confirm_morning_on_time(
        user.id,
        today_str,
        default_start_time=start_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    eff_hm = ts.arrival_time or start_hm
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_morning_office_done", user.language, hm=eff_hm),
        )
    await callback.answer()
    log_activity("BOT", "УТРЕННЯЯ ОТМЕТКА: НА МЕСТЕ", user=user, details=f"старт={eff_hm}")


@router.callback_query(F.data == "bc:morn:late")
async def cb_bc_morning_late(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    cust = await db.get_portal_customization()
    start_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)
    await db.mark_morning_late(
        user.id,
        today_str,
        default_start_time=start_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    await state.set_state(UserStates.waiting_late_eta)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_morning_late_eta_prompt", user.language),
            reply_markup=morning_late_eta_keyboard(now, user.language),
        )
    await callback.answer()
    log_activity("BOT", "УТРЕННЯЯ ОТМЕТКА: ОПАЗДЫВАЮ", user=user, details="ожидаем время прибытия")


@router.callback_query(F.data.startswith("bc:late:eta:"))
async def cb_bc_late_eta_preset(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    raw_hm = (callback.data or "").split("bc:late:eta:", 1)[-1].strip()
    try:
        eta_hm = normalize_arrival_hhmm(raw_hm)
    except ValueError:
        await callback.answer(t("bc_late_time_invalid", user.language), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    await db.mark_morning_late(
        user.id,
        today_str,
        expected_arrival_time=eta_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    await state.clear()
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_morning_late_saved", user.language, eta=eta_hm),
            reply_markup=morning_late_actions_keyboard(user.language),
        )
    await callback.answer()
    log_activity("BOT", "ОПОЗДАНИЕ: ОЖИДАЕМОЕ ВРЕМЯ", user=user, details=f"eta=~{eta_hm}")


@router.message(UserStates.waiting_late_eta, F.text, ~F.text.startswith("/"))
async def msg_late_eta(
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
    now = settings.now()
    eta_hm = _parse_user_hhmm_or_offset(message.text, now)
    if not eta_hm:
        await _reply_clean(
            message,
            db,
            t("bc_late_time_invalid", user.language),
            reply_markup=morning_late_eta_keyboard(now, user.language),
        )
        return
    today_str = now.date().isoformat()
    await db.mark_morning_late(
        user.id,
        today_str,
        expected_arrival_time=eta_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    await state.clear()
    await _reply_clean(
        message,
        db,
        t("bc_morning_late_saved", user.language, eta=eta_hm),
        reply_markup=morning_late_actions_keyboard(user.language),
    )
    log_activity("BOT", "ОПОЗДАНИЕ: ОЖИДАЕМОЕ ВРЕМЯ", user=user, details=f"eta=~{eta_hm}")


@router.callback_query(F.data == "bc:late:arrived")
async def cb_bc_late_arrived_now(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await state.clear()
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    await db.mark_morning_late(
        user.id,
        today_str,
        actual_arrival_time=now_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_late_actual_saved", user.language, hm=now_hm),
            reply_markup=morning_late_actions_keyboard(user.language, include_arrived_now=False),
        )
    await callback.answer()
    log_activity("BOT", "ОПОЗДАНИЕ: ПРИБЫЛ НА МЕСТО", user=user, details=f"факт={now_hm}")


@router.callback_query(F.data == "bc:late:adjust")
async def cb_bc_late_adjust(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await state.set_state(UserStates.waiting_late_actual_time)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_late_adjust_prompt", user.language),
            reply_markup=cancel_input_keyboard(user.language),
        )
    await callback.answer()


@router.message(UserStates.waiting_late_actual_time, F.text, ~F.text.startswith("/"))
async def msg_late_actual_time(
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
    now = settings.now()
    actual_hm = _parse_user_hhmm_or_offset(message.text, now)
    if not actual_hm:
        await _reply_clean(
            message,
            db,
            t("bc_late_time_invalid", user.language),
            reply_markup=cancel_input_keyboard(user.language),
        )
        return
    today_str = now.date().isoformat()
    await db.mark_morning_late(
        user.id,
        today_str,
        actual_arrival_time=actual_hm,
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    await state.clear()
    kb = await _build_user_menu(user, db)
    await _reply_clean(
        message,
        db,
        t("bc_late_actual_saved", user.language, hm=actual_hm),
        reply_markup=kb,
    )
    log_activity("BOT", "ОПОЗДАНИЕ: СКОРРЕКТИРОВАН СТАРТ", user=user, details=f"факт={actual_hm}")


@router.callback_query(F.data == "bc:morn:remote")
async def cb_bc_morning_remote(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    await state.clear()
    now = settings.now()
    today_str = now.date().isoformat()
    await db.record_leave_or_remote(
        user.id,
        event_type="remote",
        start_date=today_str,
        end_date=today_str,
        comment=t("bc_morning_remote_comment", user.language),
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_morning_remote_done", user.language, date=format_date_dmy(today_str)),
        )
    await callback.answer()
    log_activity("BOT", "УТРЕННЯЯ ОТМЕТКА: REMOTE", user=user, details=f"дата={today_str}")


@router.callback_query(F.data == "bc:eve:finish")
async def cb_bc_evening_finish(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    await db.close_active_extra_sessions_for_users(
        {user.id},
        today_str,
        ended_at=now,
        status="finished",
    )
    await db.record_departure(
        user.id,
        today_str,
        departure_time=now_hm,
        marked_by="self",
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t("bc_evening_finish_done", user.language, hm=now_hm),
        )
    await callback.answer()
    log_activity("BOT", "ВЕЧЕРНЯЯ ОТМЕТКА: ЗАВЕРШИЛ ДЕНЬ", user=user, details=f"время={now_hm}")


@router.callback_query(F.data == "bc:eve:extra")
async def cb_bc_evening_extra(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    next_dt = now + timedelta(hours=1)
    await db.start_extra_tracking_session(
        user.id,
        today_str,
        started_at=now,
        start_hm=now_hm,
        next_prompt_at=next_dt,
    )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "bc_evening_extra_started",
                user.language,
                start_hm=now_hm,
                next_hm=next_dt.strftime("%H:%M"),
            ),
            reply_markup=extra_active_keyboard(user.language),
        )
    await callback.answer()
    log_activity("BOT", "ЗАПУСК EXTRA (ВЕЧЕРНЯЯ РАССЫЛКА)", user=user, details=f"старт={now_hm}")


@router.callback_query(F.data == "bc:ext:continue")
async def cb_bc_extra_continue(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    next_dt = now + timedelta(hours=1)
    sess = await db.reschedule_extra_tracking_session(
        user.id,
        today_str,
        next_prompt_at=next_dt,
    )
    if sess is None:
        sess = await db.start_extra_tracking_session(
            user.id,
            today_str,
            started_at=now,
            start_hm=now_hm,
            next_prompt_at=next_dt,
        )
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "bc_extra_continued",
                user.language,
                start_hm=sess["start_hm"],
                next_hm=next_dt.strftime("%H:%M"),
            ),
            reply_markup=extra_active_keyboard(user.language),
        )
    await callback.answer()
    log_activity("BOT", "ПРОДОЛЖЕНИЕ EXTRA (+1 Ч)", user=user, details=f"следующий пинг={next_dt.strftime('%H:%M')}")


@router.callback_query(F.data == "bc:ext:finish")
async def cb_bc_extra_finish(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    user = await _get_registered_user(callback.from_user.id, db)
    if user is None:
        lang = detect_lang(callback.from_user.language_code)
        await callback.answer(t("register_first_alert", lang), show_alert=True)
        return
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    sess = await db.get_extra_tracking_session(user.id, today_str)
    if sess is None or sess["status"] not in ("active", "finishing"):
        await callback.answer(t("bc_extra_already_closed", user.language), show_alert=True)
        return
    start_hm = str(sess["start_hm"])
    end_hm = now_hm
    started_dt = parse_iso_dt(sess["started_at"], settings.tz)
    mins = max(15, calc_minutes(started_dt, now))
    await db.set_extra_tracking_status(user.id, today_str, status="finishing")
    await state.update_data(
        extra_work_date=today_str,
        extra_start_hm=start_hm,
        extra_end_hm=end_hm,
        extra_minutes=mins,
    )
    await state.set_state(UserStates.waiting_extra_finish_comment)
    if callback.message is not None:
        await _safe_edit(
            callback.message,
            t(
                "bc_extra_finish_comment_prompt",
                user.language,
                start_hm=start_hm,
                end_hm=end_hm,
                hours=format_hours_str(mins),
            ),
            reply_markup=cancel_input_keyboard(user.language),
        )
    await callback.answer()


@router.message(UserStates.waiting_extra_finish_comment, F.text, ~F.text.startswith("/"))
async def msg_extra_finish_comment(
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
    comment = message.text.strip()
    if len(comment) < 2:
        await _reply_clean(
            message,
            db,
            t("err_comment_required", user.language),
            reply_markup=cancel_input_keyboard(user.language),
        )
        return
    data = await state.get_data()
    now = settings.now()
    work_date = str(data.get("extra_work_date") or now.date().isoformat())
    start_hm = str(data.get("extra_start_hm") or now.strftime("%H:%M"))
    end_hm = str(data.get("extra_end_hm") or now.strftime("%H:%M"))
    mins = int(data.get("extra_minutes") or 15)
    try:
        s_m = int(start_hm[:2]) * 60 + int(start_hm[3:5])
        e_m = int(end_hm[:2]) * 60 + int(end_hm[3:5])
    except (ValueError, IndexError):
        s_m, e_m = 0, 0
    if e_m - s_m >= 15:
        entry = await db.add_extra_hours(
            user.id,
            work_date,
            minutes=None,
            start_time=start_hm,
            end_time=end_hm,
            comment=comment,
            actor_telegram_id=user.telegram_id,
            now=now,
        )
    else:
        entry = await db.add_extra_hours(
            user.id,
            work_date,
            minutes=max(15, mins),
            start_time=start_hm,
            end_time=None,
            comment=comment,
            actor_telegram_id=user.telegram_id,
            now=now,
        )
    await db.set_extra_tracking_status(
        user.id,
        work_date,
        status="finished",
        ended_at=now,
        saved_extra_id=entry.id,
    )
    await db.record_departure(
        user.id,
        work_date,
        departure_time=end_hm,
        marked_by="self",
        actor_telegram_id=user.telegram_id,
        now=now,
    )
    await state.clear()
    kb = await _build_user_menu(user, db)
    await _reply_clean(
        message,
        db,
        t(
            "bc_extra_saved_done",
            user.language,
            date=format_date_dmy(work_date),
            start_hm=start_hm,
            end_hm=end_hm,
            hours=format_hours_str(entry.minutes),
            comment=html.escape(entry.comment),
        ),
        reply_markup=kb,
    )
    log_activity(
        "BOT",
        "EXTRA СОХРАНЕН (ПОЧАСОВОЙ ТРЕКЕР)",
        user=user,
        details=f"{start_hm}-{end_hm} ({format_hours_str(entry.minutes)} ч)",
    )


async def _run_chat_assistant_command(
    text: str,
    *,
    user: User,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> dict:
    """Execute a natural-language text assistant command and persist history."""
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
    log_activity(
        "BOT",
        f"АССИСТЕНТ ({result.get('action_taken') or 'reply'})",
        user=user,
        details=f"запрос: «{cleaned[:80]}»",
    )
    return result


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
