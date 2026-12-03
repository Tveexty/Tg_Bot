from __future__ import annotations

from datetime import date, datetime, timedelta
import html
import logging
import re

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from config import Settings, format_hm
from database import Database, DomainError, User
from i18n import (
    DEFAULT_LANGUAGE,
    btn_texts,
    detect_lang,
    language_label,
    status_label,
    t,
)
from keyboards import (
    admin_confirm_delete_keyboard,
    admin_hanging_list_keyboard,
    admin_live_keyboard,
    admin_panel_keyboard,
    admin_report_period_keyboard,
    admin_user_card_keyboard,
    admin_users_list_keyboard,
    cancel_input_keyboard,
    main_menu_keyboard,
)
from services.reports import ReportService, format_date_ru, split_telegram_text

logger = logging.getLogger(__name__)
router = Router(name="admin")


class AdminStates(StatesGroup):
    waiting_report_period = State()
    waiting_new_full_name = State()


def _err_text(exc: ValueError, lang: str) -> str:
    if isinstance(exc, DomainError):
        return t(exc.code, lang)
    return str(exc)


async def _ensure_admin_message(
    message: Message,
    db: Database,
    settings: Settings,
) -> User | None:
    if message.from_user is None:
        return None
    user = await db.get_user_by_telegram_id(message.from_user.id)
    if user is not None:
        user = await db.sync_user_role(user)
    if settings.is_admin_id(message.from_user.id) or (user and user.is_admin):
        if user is None:
            fallback_name = message.from_user.full_name or f"Admin {message.from_user.id}"
            fallback_lang = detect_lang(message.from_user.language_code)
            user = await db.register_user(
                message.from_user.id,
                fallback_name,
                language=fallback_lang,
            )
        return user
    lang = user.language if user is not None else detect_lang(message.from_user.language_code)
    await message.answer(t("adm_only_msg", lang))
    return None


async def _ensure_admin_callback(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> User | None:
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    if user is not None:
        user = await db.sync_user_role(user)
    if settings.is_admin_id(callback.from_user.id) or (user and user.is_admin):
        if user is None:
            fallback_name = callback.from_user.full_name or f"Admin {callback.from_user.id}"
            fallback_lang = detect_lang(callback.from_user.language_code)
            user = await db.register_user(
                callback.from_user.id,
                fallback_name,
                language=fallback_lang,
            )
        return user
    lang = user.language if user is not None else detect_lang(callback.from_user.language_code)
    await callback.answer(t("adm_only_alert", lang), show_alert=True)
    return None


def _parse_single_date(raw: str, lang: str = DEFAULT_LANGUAGE) -> date:
    cleaned = raw.strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(t("adm_date_parse_err", lang, raw=raw))


def _parse_date_or_period(raw: str, lang: str = DEFAULT_LANGUAGE) -> tuple[date, date]:
    cleaned = " ".join(raw.strip().split())
    # Поддерживаем форматы:
    # "27.11.2026", "2026-11-27", "01.11.2026 - 27.11.2026", "2026-11-01 — 2026-11-27"
    range_match = re.match(
        r"^(\d{2}[./]\d{2}[./]\d{4}|\d{4}-\d{2}-\d{2})\s*(?:-|–|—|\.\.)\s*"
        r"(\d{2}[./]\d{2}[./]\d{4}|\d{4}-\d{2}-\d{2})$",
        cleaned,
    )
    if range_match:
        d1 = _parse_single_date(range_match.group(1), lang)
        d2 = _parse_single_date(range_match.group(2), lang)
        if d1 > d2:
            raise ValueError(t("adm_date_order_err", lang))
        if (d2 - d1).days > 366:
            raise ValueError(t("adm_date_max_err", lang))
        return d1, d2

    single = _parse_single_date(cleaned, lang)
    return single, single


async def _safe_edit_text(
    message: Message,
    text: str,
    reply_markup=None,
) -> None:
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def _send_report_to_chat(
    chat_message: Message,
    start_date: str,
    end_date: str,
    report_service: ReportService,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> None:
    summary_text, excel_bytes, filename = await report_service.generate_report(
        start_date, end_date, lang=lang
    )
    for chunk in split_telegram_text(summary_text):
        await chat_message.answer(chunk)

    caption = (
        t("adm_report_caption_day", lang, date=format_date_ru(start_date))
        if start_date == end_date
        else t(
            "adm_report_caption_period",
            lang,
            start=format_date_ru(start_date),
            end=format_date_ru(end_date),
        )
    )
    document = BufferedInputFile(excel_bytes, filename=filename)
    await chat_message.answer_document(document=document, caption=caption)


async def _notify_employee_refresh(
    bot: Bot,
    db: Database,
    employee: User,
    text: str,
) -> None:
    try:
        wd = await db.get_today_work_day(employee.id)
        await bot.send_message(
            chat_id=employee.telegram_id,
            text=text,
            reply_markup=main_menu_keyboard(
                wd,
                is_admin=employee.is_admin,
                lang=employee.language,
            ),
        )
    except Exception as exc:
        logger.warning(
            "Не удалось уведомить сотрудника %s (%s): %s",
            employee.full_name,
            employee.telegram_id,
            exc,
        )


# ----------------------------------------------------------------------
# Вход в админ-панель
# ----------------------------------------------------------------------


@router.message(Command("admin"))
@router.message(F.text.in_(btn_texts("btn_admin_panel")))
async def open_admin_panel(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None:
        return

    lang = admin.language
    await message.answer(
        t(
            "adm_panel_text",
            lang,
            work_start=settings.work_start_str,
            work_end=settings.work_end_str,
            timezone=settings.timezone_name,
            lunch_free=settings.lunch_free_minutes,
        ),
        reply_markup=admin_panel_keyboard(lang),
    )


@router.callback_query(F.data == "adm:menu")
async def cb_admin_menu(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t(
                "adm_panel_text",
                lang,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
                timezone=settings.timezone_name,
                lunch_free=settings.lunch_free_minutes,
            ),
            reply_markup=admin_panel_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "adm:noop")
async def cb_admin_noop(callback: CallbackQuery) -> None:
    await callback.answer()


# ----------------------------------------------------------------------
# Live-статус («Кто сейчас где»)
# ----------------------------------------------------------------------


@router.callback_query(F.data == "adm:live")
async def cb_admin_live(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    text, _ = await report_service.build_live_status_text(lang=lang)
    chunks = split_telegram_text(text)
    if callback.message is not None:
        if len(chunks) == 1:
            await _safe_edit_text(
                callback.message,
                chunks[0],
                reply_markup=admin_live_keyboard(lang),
            )
        else:
            await _safe_edit_text(callback.message, chunks[0])
            for idx, chunk in enumerate(chunks[1:], start=1):
                kb = admin_live_keyboard(lang) if idx == len(chunks) - 1 else None
                await callback.message.answer(chunk, reply_markup=kb)
    await callback.answer(t("adm_updated_toast", lang))


# ----------------------------------------------------------------------
# Выгрузка отчётов (сегодня / дата / период)
# ----------------------------------------------------------------------


@router.callback_query(F.data == "adm:report_today")
async def cb_report_today(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    await callback.answer(t("adm_building_report_toast", lang))
    today_str = settings.today_str()
    if callback.message is not None:
        await _send_report_to_chat(
            callback.message, today_str, today_str, report_service, lang=lang
        )


@router.callback_query(F.data == "adm:report_period_menu")
async def cb_report_period_menu(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_report_period_prompt", lang),
            reply_markup=admin_report_period_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:rep:"))
async def cb_report_preset(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    preset = (callback.data or "").split(":", maxsplit=2)[2]
    today = settings.today()

    if preset == "custom":
        await state.set_state(AdminStates.waiting_report_period)
        if callback.message is not None:
            await callback.message.answer(
                t("adm_report_custom_prompt", lang),
                reply_markup=cancel_input_keyboard(lang),
            )
        await callback.answer()
        return

    if preset == "yesterday":
        start_d = end_d = today - timedelta(days=1)
    elif preset == "week":
        start_d = today - timedelta(days=today.weekday())
        end_d = today
    elif preset == "month":
        start_d = today.replace(day=1)
        end_d = today
    else:
        await callback.answer(t("adm_unknown_period", lang), show_alert=True)
        return

    await callback.answer(t("adm_building_report_toast", lang))
    if callback.message is not None:
        await _send_report_to_chat(
            callback.message,
            start_d.isoformat(),
            end_d.isoformat(),
            report_service,
            lang=lang,
        )


@router.message(AdminStates.waiting_report_period, F.text, ~F.text.startswith("/"))
async def msg_custom_report_period(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return

    lang = admin.language
    try:
        start_d, end_d = _parse_date_or_period(message.text, lang)
    except ValueError as exc:
        await message.answer(
            t("adm_date_format_example", lang, error=str(exc)),
            reply_markup=cancel_input_keyboard(lang),
        )
        return

    await state.clear()
    await _send_report_to_chat(
        message,
        start_d.isoformat(),
        end_d.isoformat(),
        report_service,
        lang=lang,
    )


# ----------------------------------------------------------------------
# Управление сотрудниками и принудительное закрытие смен/отлучек
# ----------------------------------------------------------------------


async def _render_user_card(
    target_user: User,
    viewer_telegram_id: int,
    back_page: int,
    db: Database,
    settings: Settings,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> tuple[str, object]:
    open_days = await db.list_open_work_days(user_id=target_user.id)
    today_wd = await db.get_today_work_day(target_user.id)

    role_label = t("adm_role_admin", lang) if target_user.is_admin else t("adm_role_employee", lang)
    lines = [
        t("adm_card_title", lang),
        t("adm_card_name", lang, name=html.escape(target_user.full_name)),
        t("adm_card_tg_id", lang, tg_id=target_user.telegram_id),
        t("adm_card_role", lang, role=role_label),
        t("adm_card_lang", lang, language=language_label(target_user.language)),
        "",
    ]

    if today_wd is None:
        lines.append(t("adm_card_status_none", lang))
    else:
        lines.append(
            t(
                "adm_card_status_today",
                lang,
                status=status_label(today_wd.current_status, lang),
            )
        )

    if open_days:
        lines.append(t("adm_card_open_shifts", lang))
        for info in open_days:
            wd = info.work_day
            date_ru = format_date_ru(wd.work_date)
            mark = t("adm_card_past_mark", lang) if wd.work_date < settings.today_str() else ""
            detail = t(
                "adm_card_shift_line",
                lang,
                date=date_ru,
                mark=mark,
                status=status_label(wd.current_status, lang),
            )
            if info.open_absence is not None:
                ab_hm = format_hm(info.open_absence.start_time, settings.tz)
                detail += t(
                    "adm_card_shift_abs",
                    lang,
                    hm=ab_hm,
                    reason=html.escape(info.open_absence.reason),
                )
            lines.append(detail)
    else:
        lines.append(t("adm_card_no_open", lang))

    can_delete = target_user.telegram_id != viewer_telegram_id
    kb = admin_user_card_keyboard(
        target_user,
        open_days,
        back_page=back_page,
        can_delete=can_delete,
        lang=lang,
    )
    return "\n".join(lines), kb


@router.callback_query(F.data.startswith("adm:users:"))
async def cb_admin_users_list(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    page = int((callback.data or "").split(":", maxsplit=2)[2])
    users = await db.list_users()
    badges = await report_service.get_today_status_badges()

    if not users:
        text = t("adm_users_empty", lang)
    else:
        text = t("adm_users_title", lang, count=len(users))

    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            text,
            reply_markup=admin_users_list_keyboard(users, badges, page=page, lang=lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:user:"))
async def cb_admin_user_card(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3]) if len(parts) > 3 else 0

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return

    text, kb = await _render_user_card(
        target,
        callback.from_user.id,
        back_page,
        db,
        settings,
        lang=lang,
    )
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:force_abs:"))
async def cb_admin_force_close_absence(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    work_day_id = int(parts[2])
    user_id = int(parts[3])
    back_page = int(parts[4])

    try:
        res = await db.force_close_absence(work_day_id)
    except ValueError as exc:
        await callback.answer(_err_text(exc, lang), show_alert=True)
        return

    target = await db.get_user_by_id(user_id)
    if target is not None:
        dur = res.absence.duration_minutes or 0
        await _notify_employee_refresh(
            bot,
            db,
            target,
            t(
                "adm_force_abs_emp_notify",
                target.language,
                reason=html.escape(res.absence.reason),
                dur=dur,
            ),
        )
        text, kb = await _render_user_card(
            target, callback.from_user.id, back_page, db, settings, lang=lang
        )
        if callback.message is not None:
            await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer(t("adm_force_abs_toast", lang), show_alert=True)


@router.callback_query(F.data.startswith("adm:force_day:"))
async def cb_admin_force_close_day(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    work_day_id = int(parts[2])
    user_id = int(parts[3])
    back_page = int(parts[4])

    try:
        res = await db.force_close_work_day(work_day_id)
    except ValueError as exc:
        await callback.answer(_err_text(exc, lang), show_alert=True)
        return

    target = await db.get_user_by_id(user_id)
    if target is not None:
        end_hm = format_hm(res.work_day.end_time, settings.tz)
        await _notify_employee_refresh(
            bot,
            db,
            target,
            t(
                "adm_force_day_emp_notify",
                target.language,
                date=format_date_ru(res.work_day.work_date),
                hm=end_hm,
            ),
        )
        text, kb = await _render_user_card(
            target, callback.from_user.id, back_page, db, settings, lang=lang
        )
        if callback.message is not None:
            await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer(t("adm_force_day_toast", lang), show_alert=True)


@router.callback_query(F.data.startswith("adm:rename:"))
async def cb_admin_rename_prompt(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return

    await state.set_state(AdminStates.waiting_new_full_name)
    await state.update_data(target_user_id=user_id, back_page=back_page)
    if callback.message is not None:
        await callback.message.answer(
            t("adm_rename_prompt", lang, name=html.escape(target.full_name)),
            reply_markup=cancel_input_keyboard(lang),
        )
    await callback.answer()


@router.message(AdminStates.waiting_new_full_name, F.text, ~F.text.startswith("/"))
async def msg_admin_rename_apply(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return

    lang = admin.language
    new_name = " ".join(message.text.split())
    if len(new_name) < 3 or len(new_name) > 100 or new_name.startswith("/"):
        await message.answer(
            t("adm_rename_invalid", lang),
            reply_markup=cancel_input_keyboard(lang),
        )
        return

    data = await state.get_data()
    target_user_id = data.get("target_user_id")
    back_page = int(data.get("back_page", 0))
    await state.clear()

    if not isinstance(target_user_id, int):
        await message.answer(t("adm_user_not_found_warn", lang))
        return

    updated = await db.update_user_full_name(target_user_id, new_name)
    if updated is None:
        await message.answer(t("adm_user_not_found_warn", lang))
        return

    text, kb = await _render_user_card(
        updated,
        admin.telegram_id,
        back_page,
        db,
        settings,
        lang=lang,
    )
    await message.answer(t("adm_rename_done", lang, name=html.escape(updated.full_name)))
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("adm:del_ask:"))
async def cb_admin_delete_ask(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return
    if target.telegram_id == callback.from_user.id:
        await callback.answer(t("adm_cannot_delete_self", lang), show_alert=True)
        return

    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_delete_confirm", lang, name=html.escape(target.full_name)),
            reply_markup=admin_confirm_delete_keyboard(user_id, back_page, lang=lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:del_yes:"))
async def cb_admin_delete_confirm(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return

    lang = admin.language
    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_already_deleted", lang), show_alert=True)
        return
    if target.telegram_id == callback.from_user.id:
        await callback.answer(t("adm_cannot_delete_self", lang), show_alert=True)
        return

    await db.delete_user(user_id)
    users = await db.list_users()
    badges = await report_service.get_today_status_badges()
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            f"{t('adm_user_deleted', lang, name=html.escape(target.full_name))}\n\n"
            f"{t('adm_users_short_title', lang, count=len(users))}",
            reply_markup=admin_users_list_keyboard(users, badges, page=back_page, lang=lang),
        )
    await callback.answer(t("adm_user_deleted_toast", lang))


# ----------------------------------------------------------------------
# Список всех незакрытых смен и отлучек
# ----------------------------------------------------------------------


async def _render_hanging_view(
    db: Database,
    settings: Settings,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> tuple[str, object]:
    open_days = await db.list_open_work_days()
    today_str = settings.today_str()

    lines = [t("adm_hanging_title", lang)]
    if not open_days:
        lines.append(t("adm_hanging_none", lang))
    else:
        for info in open_days:
            wd = info.work_day
            date_ru = format_date_ru(wd.work_date)
            tag = (
                t("adm_hanging_past_tag", lang)
                if wd.work_date < today_str
                else t("adm_hanging_today_tag", lang)
            )
            line = t(
                "adm_hanging_line",
                lang,
                name=html.escape(info.user.full_name),
                date=date_ru,
                tag=tag,
                status=status_label(wd.current_status, lang),
            )
            if info.open_absence is not None:
                ab_hm = format_hm(info.open_absence.start_time, settings.tz)
                line += t(
                    "adm_hanging_abs",
                    lang,
                    hm=ab_hm,
                    reason=html.escape(info.open_absence.reason),
                )
            lines.append(line)
        lines.append(t("adm_hanging_note", lang, work_end=settings.work_end_str))

    return "\n".join(lines), admin_hanging_list_keyboard(open_days, lang=lang)


@router.callback_query(F.data == "adm:hanging")
async def cb_admin_hanging(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    text, kb = await _render_hanging_view(db, settings, lang=lang)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:hang_abs:"))
async def cb_admin_hang_close_abs(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    work_day_id = int((callback.data or "").split(":", maxsplit=2)[2])
    wd_before = await db.get_work_day_by_id(work_day_id)
    try:
        res = await db.force_close_absence(work_day_id)
    except ValueError as exc:
        await callback.answer(_err_text(exc, lang), show_alert=True)
        return

    if wd_before is not None:
        emp = await db.get_user_by_id(wd_before.user_id)
        if emp is not None:
            dur = res.absence.duration_minutes or 0
            await _notify_employee_refresh(
                bot,
                db,
                emp,
                t(
                    "adm_force_abs_emp_notify",
                    emp.language,
                    reason=html.escape(res.absence.reason),
                    dur=dur,
                ),
            )

    text, kb = await _render_hanging_view(db, settings, lang=lang)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer(t("adm_hang_abs_closed_toast", lang))


@router.callback_query(F.data.startswith("adm:hang_day:"))
async def cb_admin_hang_close_day(
    callback: CallbackQuery,
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    work_day_id = int((callback.data or "").split(":", maxsplit=2)[2])
    wd_before = await db.get_work_day_by_id(work_day_id)
    try:
        res = await db.force_close_work_day(work_day_id)
    except ValueError as exc:
        await callback.answer(_err_text(exc, lang), show_alert=True)
        return

    if wd_before is not None:
        emp = await db.get_user_by_id(wd_before.user_id)
        if emp is not None:
            end_hm = format_hm(res.work_day.end_time, settings.tz)
            await _notify_employee_refresh(
                bot,
                db,
                emp,
                t(
                    "adm_force_day_emp_notify",
                    emp.language,
                    date=format_date_ru(res.work_day.work_date),
                    hm=end_hm,
                ),
            )

    text, kb = await _render_hanging_view(db, settings, lang=lang)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer(t("adm_hang_day_closed_toast", lang))
