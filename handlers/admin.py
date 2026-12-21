from __future__ import annotations

import asyncio
import calendar
import contextlib
from datetime import date, datetime, timedelta
import html
import logging
import re

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    MenuButtonWebApp,
    Message,
    WebAppInfo,
)

from config import (
    Settings,
    _normalize_public_url,
    format_hm,
    set_runtime_public_base_url,
)
from database import Database, DomainError, User, normalize_arrival_hhmm
from i18n import (
    DEFAULT_LANGUAGE,
    btn_texts,
    detect_lang,
    language_label,
    status_label,
    t,
    ts_status_label,
)
from keyboards import (
    admin_add_user_date_keyboard,
    admin_autoclear_keyboard,
    admin_autoclear_users_keyboard,
    admin_broadcast_menu_keyboard,
    admin_broadcast_text_keyboard,
    admin_clear_all_confirm_keyboard,
    admin_clear_one_list_keyboard,
    admin_confirm_delete_keyboard,
    admin_export_file_keyboard,
    admin_export_period_keyboard,
    admin_hanging_list_keyboard,
    admin_live_keyboard,
    admin_panel_keyboard,
    admin_report_period_keyboard,
    admin_user_card_keyboard,
    admin_users_list_keyboard,
    cancel_input_keyboard,
    main_menu_keyboard,
    set_default_webapp_url,
)
from services.chat_cleaner import (
    clear_reply_keyboard_quietly,
    cleanup_previous_ui,
    delete_message_quietly,
    replace_ui_message,
)
from services.reports import ReportService, format_date_ru, split_telegram_text

logger = logging.getLogger(__name__)
router = Router(name="admin")


class AdminStates(StatesGroup):
    waiting_report_period = State()
    waiting_new_full_name = State()
    waiting_new_user_name = State()
    waiting_new_user_date = State()
    waiting_autoclear_time = State()
    waiting_broadcast_text = State()


def _err_text(exc: ValueError, lang: str) -> str:
    if isinstance(exc, DomainError):
        return t(exc.code, lang)
    return str(exc)


async def _reply_clean_admin(
    message: Message,
    db: Database,
    text: str,
    *,
    reply_markup=None,
) -> Message:
    """Отправляет одно чистое сервисное сообщение, удаляя предыдущее и триггер-сообщение."""
    bot = message.bot
    if bot is None:
        return await message.answer(text, reply_markup=reply_markup)
    return await replace_ui_message(
        bot,
        db,
        message.chat.id,
        text,
        reply_markup=reply_markup,
        trigger_message=message,
    )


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
    await _reply_clean_admin(message, db, t("adm_only_msg", lang))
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

    # Весь год: "2026"
    m_yr = re.match(r"^(\d{4})$", cleaned)
    if m_yr:
        y = int(m_yr.group(1))
        if 2020 <= y <= 2100:
            return date(y, 1, 1), date(y, 12, 31)

    # Весь месяц: "2026-12" или "12.2026"
    m_ym = re.match(r"^(\d{4})-(\d{2})$", cleaned)
    if m_ym:
        y, mo = int(m_ym.group(1)), int(m_ym.group(2))
        if 1 <= mo <= 12:
            last_day = calendar.monthrange(y, mo)[1]
            return date(y, mo, 1), date(y, mo, last_day)
    m_my = re.match(r"^(\d{2})[./](\d{4})$", cleaned)
    if m_my:
        mo, y = int(m_my.group(1)), int(m_my.group(2))
        if 1 <= mo <= 12:
            last_day = calendar.monthrange(y, mo)[1]
            return date(y, mo, 1), date(y, mo, last_day)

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


async def _send_timesheet_excel(
    chat_message: Message,
    start_date: str,
    end_date: str,
    report_format: str,
    report_service: ReportService,
    *,
    lang: str = DEFAULT_LANGUAGE,
    file_type: str = "xlsx",
) -> None:
    ft = "html" if file_type == "html" else "xlsx"
    # Все выгружаемые отчёты (Excel и HTML) строго на румынском языке
    report_lang = "ro"
    is_full_year = (
        start_date.endswith("-01-01")
        and end_date.endswith("-12-31")
        and start_date[:4] == end_date[:4]
    )
    suffix = (
        f"anual_{start_date[:4]}"
        if is_full_year
        else (start_date if start_date == end_date else f"{start_date}_{end_date}")
    )

    if ft == "html":
        file_bytes = await report_service.timesheet.generate_html_report(
            start_date, end_date, report_format=report_format
        )
        prefix = "tabel_pontaj" if report_format == "brief" else "raport_pontaj_detaliat"
        fmt_badge = "🌐 HTML (RO)"
    elif report_format == "brief":
        file_bytes = await report_service.timesheet.generate_brief_timesheet_excel(
            start_date, end_date, lang=report_lang
        )
        prefix = "tabel_pontaj"
        fmt_badge = "📊 Excel (RO)"
    else:
        file_bytes = await report_service.timesheet.generate_detailed_hourly_excel(
            start_date, end_date, lang=report_lang
        )
        prefix = "raport_ore_detaliat"
        fmt_badge = "📊 Excel (RO)"

    label = (
        t("ibtn_adm_export_brief", lang)
        if report_format == "brief"
        else t("ibtn_adm_export_detailed", lang)
    )
    filename = f"{prefix}_{suffix}.{ft}"
    period_disp = (
        f"Anul {start_date[:4]}"
        if is_full_year
        else (
            format_date_ru(start_date)
            if start_date == end_date
            else f"{format_date_ru(start_date)} – {format_date_ru(end_date)}"
        )
    )
    caption = f"{label}\n{fmt_badge} · 📅 {period_disp}"
    document = BufferedInputFile(file_bytes, filename=filename)
    await chat_message.answer_document(document=document, caption=caption)


async def _notify_employee_refresh(
    bot: Bot,
    db: Database,
    employee: User,
    text: str,
) -> None:
    if employee.telegram_id is None:
        return
    try:
        settings = db.settings
        is_emp_admin = bool(
            employee.is_admin or settings.is_admin_id(employee.telegram_id)
        )
        magic_link = (
            settings.build_admin_magic_link(employee.telegram_id)
            if is_emp_admin
            else None
        )
        await replace_ui_message(
            bot,
            db,
            employee.telegram_id,
            text,
            reply_markup=main_menu_keyboard(
                is_admin=is_emp_admin,
                lang=employee.language,
                webapp_url=settings.telegram_webapp_url,
                admin_web_url=magic_link,
                telegram_admin_url=settings.telegram_admin_panel_url if is_emp_admin else None,
            ),
        )
    except Exception as exc:
        logger.warning(
            "Не удалось уведомить сотрудника %s (%s): %s",
            employee.full_name,
            employee.telegram_id,
            exc,
        )


def _admin_kb_for(admin: User, settings: Settings):
    magic_link = settings.build_admin_magic_link(admin.telegram_id)
    return admin_panel_keyboard(
        admin.language,
        admin_web_url=magic_link,
        telegram_admin_url=settings.telegram_admin_panel_url,
    )


# ----------------------------------------------------------------------
# Вход в админ-панель и /webadmin
# ----------------------------------------------------------------------


@router.message(Command("admin", "webadmin"))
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

    if message.bot is not None:
        await clear_reply_keyboard_quietly(message.bot, message.chat.id)
    lang = admin.language
    magic_link = settings.build_admin_magic_link(admin.telegram_id)
    header = (
        t("adm_web_link_msg", lang)
        if magic_link
        else t("adm_web_not_configured", lang)
    )
    await _reply_clean_admin(
        message,
        db,
        header,
        reply_markup=_admin_kb_for(admin, settings),
    )


@router.message(Command("testvoice"))
async def cmd_test_voice(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None:
        return
    from services.assistant_service import diagnose_gemini_voice

    diag = await diagnose_gemini_voice(settings.gemini_api_key)
    lines = ["🎙 <b>Voice / Gemini API Check</b>"]
    for k, v in diag.items():
        lines.append(f"• <code>{html.escape(k)}</code>: {html.escape(v)}")
    await _reply_clean_admin(
        message,
        db,
        "\n".join(lines),
        reply_markup=_admin_kb_for(admin, settings),
    )


@router.message(Command("seturl"))
async def cmd_set_public_url(
    message: Message,
    state: FSMContext,
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None:
        return

    lang = admin.language
    raw_text = (message.text or "").strip()
    parts = raw_text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        await _reply_clean_admin(
            message,
            db,
            t(
                "adm_seturl_usage",
                lang,
                current=html.escape(settings.effective_public_base_url or "—"),
            ),
        )
        return

    raw_url = parts[1].strip()
    try:
        normalized = _normalize_public_url(raw_url)
    except ValueError:
        normalized = None

    if not normalized or not normalized.startswith("https://"):
        await _reply_clean_admin(message, db, t("adm_seturl_invalid", lang))
        return

    for suffix in ("/app", "/admin"):
        if normalized.endswith(suffix):
            normalized = normalized[: -len(suffix)].rstrip("/")

    await db.set_app_setting("public_base_url", normalized)
    set_runtime_public_base_url(normalized)
    webapp_url = settings.telegram_webapp_url
    set_default_webapp_url(webapp_url)

    if webapp_url:
        with contextlib.suppress(Exception):
            await asyncio.wait_for(
                bot.set_chat_menu_button(
                    menu_button=MenuButtonWebApp(
                        text=t("webapp_menu_btn", lang),
                        web_app=WebAppInfo(url=webapp_url),
                    )
                ),
                timeout=10.0,
            )

    is_adm = bool(
        admin.is_admin or (admin.telegram_id is not None and settings.is_admin_id(admin.telegram_id))
    )
    magic_link = (
        settings.build_admin_magic_link(admin.telegram_id)
        if (is_adm and admin.telegram_id is not None)
        else None
    )
    kb = main_menu_keyboard(
        is_admin=is_adm,
        lang=lang,
        webapp_url=webapp_url,
        admin_web_url=magic_link,
        telegram_admin_url=settings.telegram_admin_panel_url if is_adm else None,
    )
    await _reply_clean_admin(
        message,
        db,
        t(
            "adm_seturl_saved",
            lang,
            app_url=html.escape(webapp_url or f"{normalized}/app"),
            admin_url=html.escape(settings.telegram_admin_panel_url or f"{normalized}/admin"),
        ),
        reply_markup=kb,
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
    magic_link = settings.build_admin_magic_link(admin.telegram_id)
    header = (
        t("adm_web_link_msg", lang)
        if magic_link
        else t("adm_web_not_configured", lang)
    )
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            header,
            reply_markup=_admin_kb_for(admin, settings),
        )
    await callback.answer()


@router.callback_query(F.data == "adm:noop")
async def cb_admin_noop(callback: CallbackQuery) -> None:
    await callback.answer()


# ----------------------------------------------------------------------
# Live-статус («Кто сейчас где» по модели презумпции присутствия)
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
    text = await report_service.timesheet.build_live_status_text(lang=lang)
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


async def _get_active_today_users(
    report_service: ReportService,
    settings: Settings,
) -> list[tuple[User, str]]:
    """Возвращает сотрудников, которые сейчас активны на месте (офис / удалёнка / открытый выход)."""
    today_str = settings.today_str()
    users, _, matrix, _, _ = await report_service.timesheet.resolve_period(today_str, today_str)
    active: list[tuple[User, str]] = []
    for u in users:
        rd = matrix[u.id][today_str]
        if rd.open_exit is not None:
            active.append((u, "🚪"))
        elif rd.status == "present" and not rd.departure_time:
            active.append((u, "🏢"))
        elif rd.status == "remote" and not rd.departure_time:
            active.append((u, "🏠"))
    return active


@router.callback_query(F.data == "adm:clear_all_ask")
async def cb_admin_clear_all_ask(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    active = await _get_active_today_users(report_service, settings)
    if not active:
        await callback.answer(t("adm_clear_all_none", lang), show_alert=True)
        return
    now_hm = settings.now().strftime("%H:%M")
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_clear_all_confirm", lang, count=len(active), hm=now_hm),
            reply_markup=admin_clear_all_confirm_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data == "adm:clear_all_yes")
async def cb_admin_clear_all_yes(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    now = settings.now()
    now_hm = now.strftime("%H:%M")
    cleared = await db.clear_all_active_presence(
        work_date=now.date().isoformat(),
        departure_time=now_hm,
        marked_by="admin",
        actor_telegram_id=admin.telegram_id,
        now=now,
    )
    banner = (
        t("adm_clear_all_done", lang, count=len(cleared), hm=now_hm)
        if cleared
        else t("adm_clear_all_none", lang)
    )
    live_text = await report_service.timesheet.build_live_status_text(lang=lang)
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            f"{banner}\n\n{live_text}",
            reply_markup=admin_live_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:clear_one_list:"))
async def cb_admin_clear_one_list(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    page = int((callback.data or "adm:clear_one_list:0").split(":")[2])
    active = await _get_active_today_users(report_service, settings)
    if not active:
        live_text = await report_service.timesheet.build_live_status_text(lang=lang)
        if callback.message is not None:
            await _safe_edit_text(
                callback.message,
                f"{t('adm_clear_one_empty', lang)}\n\n{live_text}",
                reply_markup=admin_live_keyboard(lang),
            )
        await callback.answer()
        return
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_clear_one_title", lang, count=len(active)),
            reply_markup=admin_clear_one_list_keyboard(active, page=page, lang=lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:clear_one:"))
async def cb_admin_clear_one_exec(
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
    target_id = int(parts[2])
    page = int(parts[3]) if len(parts) > 3 else 0
    target = await db.get_user_by_id(target_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return
    now = settings.now()
    now_hm = now.strftime("%H:%M")
    await db.record_departure(
        target.id,
        now.date().isoformat(),
        departure_time=now_hm,
        marked_by="admin",
        actor_telegram_id=admin.telegram_id,
        now=now,
    )
    banner = t("adm_clear_one_done", lang, name=html.escape(target.full_name), hm=now_hm)
    active = await _get_active_today_users(report_service, settings)
    if callback.message is not None:
        if active:
            await _safe_edit_text(
                callback.message,
                f"{banner}\n\n{t('adm_clear_one_title', lang, count=len(active))}",
                reply_markup=admin_clear_one_list_keyboard(active, page=page, lang=lang),
            )
        else:
            live_text = await report_service.timesheet.build_live_status_text(lang=lang)
            await _safe_edit_text(
                callback.message,
                f"{banner}\n\n{live_text}",
                reply_markup=admin_live_keyboard(lang),
            )
    await callback.answer()


async def _render_autoclear_screen(
    db: Database,
    settings: Settings,
    lang: str,
) -> tuple[str, object]:
    cfg = await db.get_auto_clear_settings()
    enabled = bool(cfg.get("enabled", True))
    time_val = str(cfg.get("time") or "22:00")
    scope = str(cfg.get("scope") or "all")
    user_ids = list(cfg.get("user_ids") or [])
    st_lbl = t("adm_autoclear_on" if enabled else "adm_autoclear_off", lang)
    scope_lbl = (
        t("adm_autoclear_scope_sel", lang, count=len(user_ids))
        if scope == "selected"
        else t("adm_autoclear_scope_all", lang)
    )
    text = (
        t(
            "adm_autoclear_title",
            lang,
            status=st_lbl,
            time=time_val,
            tz=settings.timezone_name,
        )
        + "\n"
        + t("adm_autoclear_scope_line", lang, scope=scope_lbl)
    )
    kb = admin_autoclear_keyboard(
        enabled,
        time_val,
        lang,
        scope=scope,
        selected_count=len(user_ids),
    )
    return text, kb


@router.callback_query(F.data == "adm:autoclear")
async def cb_admin_autoclear(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    text, kb = await _render_autoclear_screen(db, settings, admin.language)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "adm:ac_toggle")
async def cb_admin_autoclear_toggle(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    cfg = await db.get_auto_clear_settings()
    await db.set_auto_clear_settings(enabled=not bool(cfg.get("enabled", True)))
    text, kb = await _render_autoclear_screen(db, settings, admin.language)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:ac_time:"))
async def cb_admin_autoclear_time(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    raw_hhmm = (callback.data or "").split(":")[2]
    hhmm = f"{raw_hhmm[:2]}:{raw_hhmm[2:4]}" if len(raw_hhmm) == 4 else raw_hhmm
    try:
        await db.set_auto_clear_settings(enabled=True, time_hhmm=hhmm)
    except ValueError:
        await callback.answer(t("adm_autoclear_invalid_time", admin.language), show_alert=True)
        return
    text, kb = await _render_autoclear_screen(db, settings, admin.language)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "adm:ac_custom")
async def cb_admin_autoclear_custom(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    await state.set_state(AdminStates.waiting_autoclear_time)
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_autoclear_enter_time", admin.language),
            reply_markup=cancel_input_keyboard(admin.language),
        )
    await callback.answer()


@router.message(AdminStates.waiting_autoclear_time, F.text, ~F.text.startswith("/"))
async def msg_admin_autoclear_time(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return
    lang = admin.language
    try:
        norm = normalize_arrival_hhmm(message.text)
    except ValueError:
        await _reply_clean_admin(
            message,
            db,
            t("adm_autoclear_invalid_time", lang),
            reply_markup=cancel_input_keyboard(lang),
        )
        return
    await state.clear()
    await db.set_auto_clear_settings(enabled=True, time_hhmm=norm)
    text, kb = await _render_autoclear_screen(db, settings, lang)
    st_lbl = t("adm_autoclear_on", lang)
    banner = t("adm_autoclear_saved", lang, status=st_lbl, time=norm)
    await _reply_clean_admin(message, db, f"{banner}\n\n{text}", reply_markup=kb)


@router.callback_query(F.data.startswith("adm:ac_scope:"))
async def cb_admin_autoclear_scope(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    scope = (callback.data or "adm:ac_scope:all").split(":")[2]
    if scope not in ("all", "selected"):
        scope = "all"
    await db.set_auto_clear_settings(scope=scope)
    if scope == "selected":
        cfg = await db.get_auto_clear_settings()
        users = await db.list_users()
        selected_ids = set(cfg.get("user_ids") or [])
        if callback.message is not None:
            await _safe_edit_text(
                callback.message,
                t("adm_autoclear_users_title", admin.language, count=len(selected_ids)),
                reply_markup=admin_autoclear_users_keyboard(users, selected_ids, page=0, lang=admin.language),
            )
    else:
        text, kb = await _render_autoclear_screen(db, settings, admin.language)
        if callback.message is not None:
            await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:ac_users:"))
async def cb_admin_autoclear_users_page(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    page = int((callback.data or "adm:ac_users:0").split(":")[2])
    cfg = await db.get_auto_clear_settings()
    users = await db.list_users()
    selected_ids = set(cfg.get("user_ids") or [])
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_autoclear_users_title", admin.language, count=len(selected_ids)),
            reply_markup=admin_autoclear_users_keyboard(users, selected_ids, page=page, lang=admin.language),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:ac_utoggle:"))
async def cb_admin_autoclear_user_toggle(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    parts = (callback.data or "").split(":")
    uid = int(parts[2])
    page = int(parts[3]) if len(parts) > 3 else 0
    cfg = await db.get_auto_clear_settings()
    selected_ids = set(cfg.get("user_ids") or [])
    if uid in selected_ids:
        selected_ids.remove(uid)
    else:
        selected_ids.add(uid)
    await db.set_auto_clear_settings(scope="selected", user_ids=sorted(selected_ids))
    users = await db.list_users()
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_autoclear_users_title", admin.language, count=len(selected_ids)),
            reply_markup=admin_autoclear_users_keyboard(users, selected_ids, page=page, lang=admin.language),
        )
    await callback.answer()


# ----------------------------------------------------------------------
# Выгрузка Excel-отчётов в 2 форматах (Краткий Табель / Расширенный Почасовой)
# ----------------------------------------------------------------------


@router.callback_query(F.data.startswith("adm:exp_fmt:"))
async def cb_admin_export_format(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    report_format = (callback.data or "").split(":", maxsplit=2)[2]
    if report_format not in ("brief", "detailed"):
        await callback.answer()
        return
    lang = admin.language
    format_title = (
        t("ibtn_adm_export_brief", lang)
        if report_format == "brief"
        else t("ibtn_adm_export_detailed", lang)
    )
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_choose_file_type", lang, format_title=format_title),
            reply_markup=admin_export_file_keyboard(report_format, lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:exp_file:"))
async def cb_admin_export_file(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    parts = (callback.data or "").split(":")
    if len(parts) != 4:
        await callback.answer()
        return
    _, _, report_format, file_type = parts
    if report_format not in ("brief", "detailed") or file_type not in ("xlsx", "html"):
        await callback.answer()
        return
    lang = admin.language
    base_title = (
        t("ibtn_adm_export_brief", lang)
        if report_format == "brief"
        else t("ibtn_adm_export_detailed", lang)
    )
    ft_tag = "HTML (.html) — RO" if file_type == "html" else "Excel (.xlsx) — RO"
    format_title = f"{base_title} · {ft_tag}"
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_choose_report_period", lang, format_title=format_title),
            reply_markup=admin_export_period_keyboard(
                report_format, lang, file_type=file_type
            ),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:exp_per:"))
async def cb_admin_export_period(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    parts = (callback.data or "").split(":")
    if len(parts) == 5:
        _, _, report_format, file_type, period_kind = parts
    elif len(parts) == 4:
        _, _, report_format, period_kind = parts
        file_type = "xlsx"
    else:
        await callback.answer()
        return
    if file_type not in ("xlsx", "html"):
        file_type = "xlsx"
    lang = admin.language
    today = settings.today()

    if period_kind == "custom":
        await state.set_state(AdminStates.waiting_report_period)
        await state.update_data(export_format=report_format, export_file_type=file_type)
        if callback.message is not None and callback.message.bot is not None:
            await replace_ui_message(
                callback.message.bot,
                db,
                callback.message.chat.id,
                t("adm_enter_custom_period", lang),
                reply_markup=cancel_input_keyboard(lang),
                extra_delete_id=callback.message.message_id,
            )
        await callback.answer()
        return

    if period_kind == "today":
        start_d = end_d = today
    elif period_kind == "month":
        last_day = calendar.monthrange(today.year, today.month)[1]
        start_d = today.replace(day=1)
        end_d = today.replace(day=last_day)
    elif period_kind == "year":
        start_d = date(today.year, 1, 1)
        end_d = date(today.year, 12, 31)
    else:
        await callback.answer(t("adm_unknown_period", lang), show_alert=True)
        return

    await callback.answer(t("adm_building_report_toast", lang))
    if callback.message is not None:
        await _send_timesheet_excel(
            callback.message,
            start_d.isoformat(),
            end_d.isoformat(),
            report_format,
            report_service,
            lang=lang,
            file_type=file_type,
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
        await _reply_clean_admin(
            message,
            db,
            t("adm_date_format_example", lang, error=str(exc)),
            reply_markup=cancel_input_keyboard(lang),
        )
        return

    data = await state.get_data()
    report_format = str(data.get("export_format") or "detailed")
    file_type = str(data.get("export_file_type") or "xlsx")
    await state.clear()
    await _send_timesheet_excel(
        message,
        start_d.isoformat(),
        end_d.isoformat(),
        report_format,
        report_service,
        lang=lang,
        file_type=file_type,
    )
    # Удаляем только текстовый запрос периода и сообщение пользователя — сам файл отчёта остаётся в чате
    if message.bot is not None:
        await cleanup_previous_ui(message.bot, db, message.chat.id)
        await delete_message_quietly(message.bot, message.chat.id, message.message_id)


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
    tg_display = (
        str(target_user.telegram_id)
        if target_user.telegram_id is not None
        else t("adm_card_unlinked", lang)
    )
    reg_display = format_date_ru(target_user.start_date) if target_user.start_date else "—"
    lines = [
        t("adm_card_title", lang),
        t("adm_card_name", lang, name=html.escape(target_user.full_name)),
        t("adm_card_tg_id", lang, tg_id=tg_display),
        t("adm_card_reg_date", lang, date=reg_display),
        t("adm_card_role", lang, role=role_label),
        t("adm_card_lang", lang, language=language_label(target_user.language)),
        "",
    ]

    today_str = settings.today_str()
    today_ts = await db.get_timesheet(target_user.id, today_str)
    today_sessions = await db.get_presence_sessions(target_user.id, today_str)
    today_open_exit = await db.get_open_office_exit(target_user.id, work_date=today_str)
    today_leaves = await db.get_leave_events_range(today_str, today_str, user_id=target_user.id)
    is_weekend = date.fromisoformat(today_str).weekday() >= 5
    before_start = bool(target_user.start_date and today_str < target_user.start_date)

    eff_status: str | None = None
    if today_ts is not None:
        eff_status = today_ts.status
    elif today_leaves:
        eff_status = today_leaves[-1].event_type
    elif not is_weekend and not before_start:
        eff_status = "present"
    elif is_weekend:
        eff_status = "day_off"

    if eff_status is None:
        lines.append(t("adm_card_status_none", lang))
    else:
        st_text = ts_status_label(eff_status, lang)
        if today_open_exit is not None:
            ex_hm = format_hm(today_open_exit.start_time, settings.tz)
            st_text = f"{st_text} · 🚪 {ex_hm}–..."
        elif today_sessions:
            sess_parts = [f"{s.start_time}–{s.end_time or '...'}" for s in today_sessions]
            st_text = f"{st_text} ({', '.join(sess_parts)})"
        elif today_ts is not None and today_ts.departure_time:
            st_text = f"{st_text} (🏁 {today_ts.departure_time})"
        lines.append(t("adm_card_status_today", lang, status=st_text))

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

    today_presence_state = "none"
    if today_open_exit is not None:
        today_presence_state = "active"
    elif eff_status in ("present", "remote"):
        has_dep = bool(today_ts and today_ts.departure_time)
        today_presence_state = "departed" if has_dep else "active"

    can_delete = (
        target_user.telegram_id != viewer_telegram_id
        and not target_user.is_admin
        and not (target_user.telegram_id is not None and settings.is_admin_id(target_user.telegram_id))
    )
    kb = admin_user_card_keyboard(
        target_user,
        open_days,
        back_page=back_page,
        can_delete=can_delete,
        today_presence_state=today_presence_state,
        lang=lang,
    )
    return "\n".join(lines), kb


@router.callback_query(F.data.startswith("adm:card_clear:"))
async def cb_admin_card_clear_presence(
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
    back_page = int(parts[3]) if len(parts) > 3 else 0
    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return
    now = settings.now()
    now_hm = now.strftime("%H:%M")
    await db.record_departure(
        target.id,
        now.date().isoformat(),
        departure_time=now_hm,
        marked_by="admin",
        actor_telegram_id=admin.telegram_id,
        now=now,
    )
    banner = t("adm_clear_one_done", lang, name=html.escape(target.full_name), hm=now_hm)
    text, kb = await _render_user_card(
        target,
        callback.from_user.id,
        back_page,
        db,
        settings,
        lang=lang,
    )
    if callback.message is not None:
        await _safe_edit_text(callback.message, f"{banner}\n\n{text}", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("adm:card_restore:"))
async def cb_admin_card_restore_presence(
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
    back_page = int(parts[3]) if len(parts) > 3 else 0
    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return
    now = settings.now()
    await db.clear_departure(target.id, now.date().isoformat(), now=now, reopen_last=True)
    banner = t("adm_restore_one_done", lang, name=html.escape(target.full_name))
    text, kb = await _render_user_card(
        target,
        callback.from_user.id,
        back_page,
        db,
        settings,
        lang=lang,
    )
    if callback.message is not None:
        await _safe_edit_text(callback.message, f"{banner}\n\n{text}", reply_markup=kb)
    await callback.answer()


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


@router.callback_query(F.data == "adm:add_user")
async def cb_admin_add_user(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    await state.set_state(AdminStates.waiting_new_user_name)
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_add_user_prompt", lang),
            reply_markup=cancel_input_keyboard(lang),
        )
    await callback.answer()


@router.message(AdminStates.waiting_new_user_name, F.text, ~F.text.startswith("/"))
async def msg_admin_add_user_name(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return

    lang = admin.language
    full_name = " ".join(message.text.split())
    parts = full_name.split(" ")
    alpha_parts = sum(1 for p in parts if any(ch.isalpha() for ch in p))
    if len(full_name) < 3 or len(full_name) > 100 or len(parts) < 2 or alpha_parts < 2:
        await _reply_clean_admin(
            message,
            db,
            t("reg_invalid_name", lang),
            reply_markup=cancel_input_keyboard(lang),
        )
        return

    today_dmy = format_date_ru(settings.today_str())
    await state.update_data(new_user_full_name=full_name)
    await state.set_state(AdminStates.waiting_new_user_date)
    await _reply_clean_admin(
        message,
        db,
        t("adm_add_user_date_prompt", lang, full_name=html.escape(full_name)),
        reply_markup=admin_add_user_date_keyboard(today_dmy, lang),
    )


@router.callback_query(F.data == "adm:add_user_today")
async def cb_admin_add_user_today(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    lang = admin.language
    data = await state.get_data()
    full_name = str(data.get("new_user_full_name") or "").strip()
    await state.clear()
    if not full_name:
        await callback.answer(t("adm_user_not_found", lang), show_alert=True)
        return

    today_iso = settings.today_str()
    created = await db.admin_create_user(full_name, language=lang, registered_date=today_iso)
    card_text, kb = await _render_user_card(
        created,
        callback.from_user.id,
        0,
        db,
        settings,
        lang=lang,
    )
    banner = t(
        "adm_add_user_created",
        lang,
        full_name=html.escape(created.full_name),
        reg_date=format_date_ru(created.start_date),
    )
    if callback.message is not None:
        await _safe_edit_text(callback.message, f"{banner}\n\n{card_text}", reply_markup=kb)
    await callback.answer()


@router.message(AdminStates.waiting_new_user_date, F.text, ~F.text.startswith("/"))
async def msg_admin_add_user_date(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return
    lang = admin.language
    data = await state.get_data()
    full_name = str(data.get("new_user_full_name") or "").strip()
    if not full_name:
        await state.clear()
        await _reply_clean_admin(message, db, t("adm_user_not_found_warn", lang))
        return

    try:
        parsed_d = _parse_single_date(message.text, lang)
    except ValueError:
        today_dmy = format_date_ru(settings.today_str())
        await _reply_clean_admin(
            message,
            db,
            t("adm_add_user_invalid_date", lang),
            reply_markup=admin_add_user_date_keyboard(today_dmy, lang),
        )
        return

    await state.clear()
    created = await db.admin_create_user(
        full_name, language=lang, registered_date=parsed_d.isoformat()
    )
    card_text, kb = await _render_user_card(
        created,
        admin.telegram_id or 0,
        0,
        db,
        settings,
        lang=lang,
    )
    banner = t(
        "adm_add_user_created",
        lang,
        full_name=html.escape(created.full_name),
        reg_date=format_date_ru(created.start_date),
    )
    await _reply_clean_admin(message, db, f"{banner}\n\n{card_text}", reply_markup=kb)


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
    if callback.message is not None and callback.message.bot is not None:
        await replace_ui_message(
            callback.message.bot,
            db,
            callback.message.chat.id,
            t("adm_rename_prompt", lang, name=html.escape(target.full_name)),
            reply_markup=cancel_input_keyboard(lang),
            extra_delete_id=callback.message.message_id,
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
        await _reply_clean_admin(
            message,
            db,
            t("adm_rename_invalid", lang),
            reply_markup=cancel_input_keyboard(lang),
        )
        return

    data = await state.get_data()
    target_user_id = data.get("target_user_id")
    back_page = int(data.get("back_page", 0))
    await state.clear()

    if not isinstance(target_user_id, int):
        await _reply_clean_admin(message, db, t("adm_user_not_found_warn", lang))
        return

    updated = await db.update_user_full_name(target_user_id, new_name)
    if updated is None:
        await _reply_clean_admin(message, db, t("adm_user_not_found_warn", lang))
        return

    text, kb = await _render_user_card(
        updated,
        admin.telegram_id,
        back_page,
        db,
        settings,
        lang=lang,
    )
    await _reply_clean_admin(
        message,
        db,
        f"{t('adm_rename_done', lang, name=html.escape(updated.full_name))}\n\n{text}",
        reply_markup=kb,
    )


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


# ----------------------------------------------------------------------
# HR рассылка и пинги сотрудникам из админ-панели Telegram
# ----------------------------------------------------------------------


@router.callback_query(F.data == "adm:broadcast")
async def cb_admin_broadcast_menu(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    await state.clear()
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_broadcast_menu", admin.language),
            reply_markup=admin_broadcast_menu_keyboard(admin.language),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("adm:bc_pick:"))
async def cb_admin_broadcast_pick(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    parts = (callback.data or "").split(":")
    kind = parts[2] if len(parts) > 2 else "message"
    audience = parts[3] if len(parts) > 3 else "all"
    aud_labels = {
        "all": t("adm_bc_all", admin.language),
        "not_checked_in": t("adm_bc_not_checked", admin.language),
        "in_office": t("adm_bc_in_office", admin.language),
    }
    await state.set_state(AdminStates.waiting_broadcast_text)
    await state.update_data(bc_kind=kind, bc_audience=audience)
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            t("adm_bc_enter_text", admin.language, aud=aud_labels.get(audience, audience)),
            reply_markup=admin_broadcast_text_keyboard(admin.language),
        )
    await callback.answer()


@router.callback_query(F.data == "adm:bc_send_default")
async def cb_admin_broadcast_send_default(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    data = await state.get_data()
    kind = str(data.get("bc_kind") or "ping_checkin")
    audience = str(data.get("bc_audience") or "all")
    await state.clear()

    from services.hr_comms import send_hr_broadcast

    res = await send_hr_broadcast(
        bot,
        db,
        report_service,
        settings,
        sender_telegram_id=admin.telegram_id,
        sender_name=admin.full_name,
        kind=kind,
        audience=audience,
        message_text="",
        device_label="Telegram Bot (Admin)",
    )
    msg_out = (
        t("adm_bc_no_targets", admin.language)
        if res["total_targets"] == 0
        else t(
            "adm_bc_done",
            admin.language,
            sent=res["sent_count"],
            total=res["total_targets"],
            failed=res["failed_count"],
            skipped=res["unlinked_skipped"],
        )
    )
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            msg_out,
            reply_markup=_admin_kb_for(admin, settings),
        )
    await callback.answer("✅")


@router.message(AdminStates.waiting_broadcast_text, F.text, ~F.text.startswith("/"))
async def handle_admin_broadcast_text(
    message: Message,
    state: FSMContext,
    bot: Bot,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    admin = await _ensure_admin_message(message, db, settings)
    if admin is None or not message.text:
        return
    data = await state.get_data()
    kind = str(data.get("bc_kind") or "message")
    audience = str(data.get("bc_audience") or "all")
    await state.clear()

    from services.hr_comms import send_hr_broadcast

    res = await send_hr_broadcast(
        bot,
        db,
        report_service,
        settings,
        sender_telegram_id=admin.telegram_id,
        sender_name=admin.full_name,
        kind=kind,
        audience=audience,
        message_text=message.text.strip(),
        device_label="Telegram Bot (Admin)",
    )
    msg_out = (
        t("adm_bc_no_targets", admin.language)
        if res["total_targets"] == 0
        else t(
            "adm_bc_done",
            admin.language,
            sent=res["sent_count"],
            total=res["total_targets"],
            failed=res["failed_count"],
            skipped=res["unlinked_skipped"],
        )
    )
    await _reply_clean_admin(
        message,
        db,
        msg_out,
        reply_markup=_admin_kb_for(admin, settings),
    )

