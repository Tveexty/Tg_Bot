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
from database import Database, User
from keyboards import (
    BTN_ADMIN_PANEL,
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
            user = await db.register_user(message.from_user.id, fallback_name)
        return user
    await message.answer("⛔ Доступ к админ-панели разрешён только администраторам.")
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
            user = await db.register_user(callback.from_user.id, fallback_name)
        return user
    await callback.answer("⛔ Недостаточно прав.", show_alert=True)
    return None


def _parse_single_date(raw: str) -> date:
    cleaned = raw.strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Не удалось распознать дату: '{raw}'")


def _parse_date_or_period(raw: str) -> tuple[date, date]:
    cleaned = " ".join(raw.strip().split())
    # Поддерживаем форматы:
    # "27.11.2026", "2026-11-27", "01.11.2026 - 27.11.2026", "2026-11-01 — 2026-11-27"
    range_match = re.match(
        r"^(\d{2}[./]\d{2}[./]\d{4}|\d{4}-\d{2}-\d{2})\s*(?:-|–|—|\.\.)\s*"
        r"(\d{2}[./]\d{2}[./]\d{4}|\d{4}-\d{2}-\d{2})$",
        cleaned,
    )
    if range_match:
        d1 = _parse_single_date(range_match.group(1))
        d2 = _parse_single_date(range_match.group(2))
        if d1 > d2:
            raise ValueError("Дата начала периода не может быть позже даты окончания.")
        if (d2 - d1).days > 366:
            raise ValueError("Максимальный период для одного отчёта — 366 дней.")
        return d1, d2

    single = _parse_single_date(cleaned)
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
) -> None:
    summary_text, excel_bytes, filename = await report_service.generate_report(
        start_date, end_date
    )
    for chunk in split_telegram_text(summary_text):
        await chat_message.answer(chunk)

    caption = (
        f"📊 Отчёт по учёту рабочего времени за {format_date_ru(start_date)}"
        if start_date == end_date
        else (
            f"📊 Отчёт по учёту рабочего времени за период "
            f"{format_date_ru(start_date)} – {format_date_ru(end_date)}"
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
            reply_markup=main_menu_keyboard(wd, is_admin=employee.is_admin),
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
@router.message(F.text == BTN_ADMIN_PANEL)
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

    await message.answer(
        "📊 <b>Админ-панель учёта рабочего времени</b>\n\n"
        f"🕘 График офиса: <b>{settings.work_start_str} – {settings.work_end_str}</b> "
        f"({settings.timezone_name})\n"
        f"🍽 Бесплатный лимит обеда: <b>{settings.lunch_free_minutes} мин</b>\n\n"
        "Выберите нужный раздел:",
        reply_markup=admin_panel_keyboard(),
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
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            "📊 <b>Админ-панель учёта рабочего времени</b>\n\n"
            f"🕘 График офиса: <b>{settings.work_start_str} – {settings.work_end_str}</b> "
            f"({settings.timezone_name})\n"
            f"🍽 Бесплатный лимит обеда: <b>{settings.lunch_free_minutes} мин</b>\n\n"
            "Выберите нужный раздел:",
            reply_markup=admin_panel_keyboard(),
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

    text, _ = await report_service.build_live_status_text()
    chunks = split_telegram_text(text)
    if callback.message is not None:
        if len(chunks) == 1:
            await _safe_edit_text(
                callback.message,
                chunks[0],
                reply_markup=admin_live_keyboard(),
            )
        else:
            await _safe_edit_text(callback.message, chunks[0])
            for idx, chunk in enumerate(chunks[1:], start=1):
                kb = admin_live_keyboard() if idx == len(chunks) - 1 else None
                await callback.message.answer(chunk, reply_markup=kb)
    await callback.answer("Обновлено")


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

    await callback.answer("Формирую отчёт...")
    today_str = settings.today_str()
    if callback.message is not None:
        await _send_report_to_chat(callback.message, today_str, today_str, report_service)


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
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            "📅 <b>Выгрузка отчёта за дату или период</b>\n\n"
            "Выберите готовый вариант или введите произвольный диапазон дат:",
            reply_markup=admin_report_period_keyboard(),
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

    preset = (callback.data or "").split(":", maxsplit=2)[2]
    today = settings.today()

    if preset == "custom":
        await state.set_state(AdminStates.waiting_report_period)
        if callback.message is not None:
            await callback.message.answer(
                "✍️ Введите дату или период в одном из форматов:\n"
                "• Одна дата: <code>27.11.2026</code> или <code>2026-11-27</code>\n"
                "• Период: <code>01.11.2026 - 27.11.2026</code>",
                reply_markup=cancel_input_keyboard(),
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
        await callback.answer("Неизвестный период.", show_alert=True)
        return

    await callback.answer("Формирую отчёт...")
    if callback.message is not None:
        await _send_report_to_chat(
            callback.message,
            start_d.isoformat(),
            end_d.isoformat(),
            report_service,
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

    try:
        start_d, end_d = _parse_date_or_period(message.text)
    except ValueError as exc:
        await message.answer(
            f"⚠️ {exc}\n\n"
            "Пример правильного формата:\n"
            "• <code>27.11.2026</code>\n"
            "• <code>01.11.2026 - 27.11.2026</code>",
            reply_markup=cancel_input_keyboard(),
        )
        return

    await state.clear()
    await _send_report_to_chat(
        message,
        start_d.isoformat(),
        end_d.isoformat(),
        report_service,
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
) -> tuple[str, object]:
    open_days = await db.list_open_work_days(user_id=target_user.id)
    today_wd = await db.get_today_work_day(target_user.id)

    role_label = "👑 Администратор" if target_user.is_admin else "👤 Сотрудник"
    lines = [
        f"👤 <b>Карточка сотрудника</b>",
        f"ФИО: <b>{html.escape(target_user.full_name)}</b>",
        f"Telegram ID: <code>{target_user.telegram_id}</code>",
        f"Роль: {role_label}",
        "",
    ]

    if today_wd is None:
        lines.append("Статус сегодня: ⚪ Не отмечался")
    else:
        status_map = {
            "office": "🏢 В офисе",
            "remote": "🏠 На дистанционке",
            "absent": "🚪 Отсутствует / Обед",
            "late_notice": "⏰ Предупредил об опоздании",
            "finished": "🏁 Завершил рабочий день",
        }
        lines.append(
            f"Статус сегодня: <b>{status_map.get(today_wd.current_status, today_wd.current_status)}</b>"
        )

    if open_days:
        lines.append("\n⚠️ <b>Открытые (незакрытые) смены:</b>")
        for info in open_days:
            wd = info.work_day
            date_ru = format_date_ru(wd.work_date)
            mark = " <i>(прошлая дата!)</i>" if wd.work_date < settings.today_str() else ""
            detail = f"• {date_ru}{mark} — статус: {wd.current_status}"
            if info.open_absence is not None:
                ab_hm = format_hm(info.open_absence.start_time, settings.tz)
                detail += f" (отлучка с {ab_hm}: {html.escape(info.open_absence.reason)})"
            lines.append(detail)
    else:
        lines.append("\n✅ Открытых / зависших смен нет.")

    can_delete = target_user.telegram_id != viewer_telegram_id
    kb = admin_user_card_keyboard(
        target_user,
        open_days,
        back_page=back_page,
        can_delete=can_delete,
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

    page = int((callback.data or "").split(":", maxsplit=2)[2])
    users = await db.list_users()
    badges = await report_service.get_today_status_badges()

    if not users:
        text = "👥 <b>Сотрудники</b>\n\nСписок пока пуст."
    else:
        text = (
            f"👥 <b>Управление сотрудниками (всего: {len(users)})</b>\n\n"
            "Выберите сотрудника для просмотра карточки, редактирования ФИО, "
            "удаления или принудительного закрытия смены/отлучки:"
        )

    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            text,
            reply_markup=admin_users_list_keyboard(users, badges, page=page),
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

    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3]) if len(parts) > 3 else 0

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer("Сотрудник не найден.", show_alert=True)
        return

    text, kb = await _render_user_card(
        target,
        callback.from_user.id,
        back_page,
        db,
        settings,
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

    parts = (callback.data or "").split(":")
    work_day_id = int(parts[2])
    user_id = int(parts[3])
    back_page = int(parts[4])

    try:
        res = await db.force_close_absence(work_day_id)
    except ValueError as exc:
        await callback.answer(str(exc), show_alert=True)
        return

    target = await db.get_user_by_id(user_id)
    if target is not None:
        dur = res.absence.duration_minutes or 0
        await _notify_employee_refresh(
            bot,
            db,
            target,
            f"ℹ️ Администратор закрыл вашу активную отлучку ({html.escape(res.absence.reason)}, {dur} мин).",
        )
        text, kb = await _render_user_card(
            target, callback.from_user.id, back_page, db, settings
        )
        if callback.message is not None:
            await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer("Отлучка принудительно закрыта", show_alert=True)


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

    parts = (callback.data or "").split(":")
    work_day_id = int(parts[2])
    user_id = int(parts[3])
    back_page = int(parts[4])

    try:
        res = await db.force_close_work_day(work_day_id)
    except ValueError as exc:
        await callback.answer(str(exc), show_alert=True)
        return

    target = await db.get_user_by_id(user_id)
    if target is not None:
        end_hm = format_hm(res.work_day.end_time, settings.tz)
        await _notify_employee_refresh(
            bot,
            db,
            target,
            f"ℹ️ Администратор закрыл вашу рабочую смену за "
            f"{format_date_ru(res.work_day.work_date)} (время закрытия: {end_hm}).",
        )
        text, kb = await _render_user_card(
            target, callback.from_user.id, back_page, db, settings
        )
        if callback.message is not None:
            await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer("Смена принудительно закрыта", show_alert=True)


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

    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer("Сотрудник не найден.", show_alert=True)
        return

    await state.set_state(AdminStates.waiting_new_full_name)
    await state.update_data(target_user_id=user_id, back_page=back_page)
    if callback.message is not None:
        await callback.message.answer(
            f"✏️ Введите новые <b>Имя и Фамилию</b> для сотрудника "
            f"<b>{html.escape(target.full_name)}</b>:",
            reply_markup=cancel_input_keyboard(),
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

    new_name = " ".join(message.text.split())
    if len(new_name) < 3 or len(new_name) > 100 or new_name.startswith("/"):
        await message.answer(
            "⚠️ Введите корректные Имя и Фамилию (от 3 до 100 символов):",
            reply_markup=cancel_input_keyboard(),
        )
        return

    data = await state.get_data()
    target_user_id = data.get("target_user_id")
    back_page = int(data.get("back_page", 0))
    await state.clear()

    if not isinstance(target_user_id, int):
        await message.answer("⚠️ Сотрудник не найден.")
        return

    updated = await db.update_user_full_name(target_user_id, new_name)
    if updated is None:
        await message.answer("⚠️ Сотрудник не найден.")
        return

    text, kb = await _render_user_card(
        updated,
        admin.telegram_id,
        back_page,
        db,
        settings,
    )
    await message.answer(f"✅ ФИО обновлено на <b>{html.escape(updated.full_name)}</b>.")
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

    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer("Сотрудник не найден.", show_alert=True)
        return
    if target.telegram_id == callback.from_user.id:
        await callback.answer("Нельзя удалить собственную учётную запись.", show_alert=True)
        return

    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            f"🗑 <b>Удалить сотрудника {html.escape(target.full_name)}?</b>\n\n"
            "⚠️ Вместе с сотрудником будут безвозвратно удалены все его записи "
            "по рабочим дням и отлучкам.",
            reply_markup=admin_confirm_delete_keyboard(user_id, back_page),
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

    parts = (callback.data or "").split(":")
    user_id = int(parts[2])
    back_page = int(parts[3])

    target = await db.get_user_by_id(user_id)
    if target is None:
        await callback.answer("Сотрудник уже удалён.", show_alert=True)
        return
    if target.telegram_id == callback.from_user.id:
        await callback.answer("Нельзя удалить собственную учётную запись.", show_alert=True)
        return

    await db.delete_user(user_id)
    users = await db.list_users()
    badges = await report_service.get_today_status_badges()
    if callback.message is not None:
        await _safe_edit_text(
            callback.message,
            f"✅ Сотрудник <b>{html.escape(target.full_name)}</b> удалён.\n\n"
            f"👥 <b>Управление сотрудниками (всего: {len(users)})</b>",
            reply_markup=admin_users_list_keyboard(users, badges, page=back_page),
        )
    await callback.answer("Сотрудник удалён")


# ----------------------------------------------------------------------
# Список всех незакрытых смен и отлучек
# ----------------------------------------------------------------------


async def _render_hanging_view(
    db: Database,
    settings: Settings,
) -> tuple[str, object]:
    open_days = await db.list_open_work_days()
    today_str = settings.today_str()

    lines = ["⚠️ <b>Незакрытые смены и активные отлучки</b>\n"]
    if not open_days:
        lines.append("✅ Зависших или открытых смен сейчас нет.")
    else:
        for info in open_days:
            wd = info.work_day
            date_ru = format_date_ru(wd.work_date)
            past_tag = " <b>[ПРОШЛАЯ ДАТА]</b>" if wd.work_date < today_str else " [сегодня]"
            line = (
                f"• <b>{html.escape(info.user.full_name)}</b> — {date_ru}{past_tag} "
                f"(статус: {wd.current_status})"
            )
            if info.open_absence is not None:
                ab_hm = format_hm(info.open_absence.start_time, settings.tz)
                line += (
                    f"\n   ↳ открыта отлучка с {ab_hm}: "
                    f"{html.escape(info.open_absence.reason)}"
                )
            lines.append(line)
        lines.append(
            "\n<i>При закрытии прошлой даты время окончания автоматически "
            f"фиксируется по концу рабочего дня ({settings.work_end_str}).</i>"
        )

    return "\n".join(lines), admin_hanging_list_keyboard(open_days)


@router.callback_query(F.data == "adm:hanging")
async def cb_admin_hanging(
    callback: CallbackQuery,
    db: Database,
    settings: Settings,
) -> None:
    admin = await _ensure_admin_callback(callback, db, settings)
    if admin is None:
        return
    text, kb = await _render_hanging_view(db, settings)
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
    work_day_id = int((callback.data or "").split(":", maxsplit=2)[2])
    wd_before = await db.get_work_day_by_id(work_day_id)
    try:
        res = await db.force_close_absence(work_day_id)
    except ValueError as exc:
        await callback.answer(str(exc), show_alert=True)
        return

    if wd_before is not None:
        emp = await db.get_user_by_id(wd_before.user_id)
        if emp is not None:
            dur = res.absence.duration_minutes or 0
            await _notify_employee_refresh(
                bot,
                db,
                emp,
                f"ℹ️ Администратор закрыл вашу активную отлучку ({html.escape(res.absence.reason)}, {dur} мин).",
            )

    text, kb = await _render_hanging_view(db, settings)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer("Отлучка закрыта")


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
    work_day_id = int((callback.data or "").split(":", maxsplit=2)[2])
    wd_before = await db.get_work_day_by_id(work_day_id)
    try:
        res = await db.force_close_work_day(work_day_id)
    except ValueError as exc:
        await callback.answer(str(exc), show_alert=True)
        return

    if wd_before is not None:
        emp = await db.get_user_by_id(wd_before.user_id)
        if emp is not None:
            end_hm = format_hm(res.work_day.end_time, settings.tz)
            await _notify_employee_refresh(
                bot,
                db,
                emp,
                f"ℹ️ Администратор закрыл вашу смену за "
                f"{format_date_ru(res.work_day.work_date)} (время закрытия: {end_hm}).",
            )

    text, kb = await _render_hanging_view(db, settings)
    if callback.message is not None:
        await _safe_edit_text(callback.message, text, reply_markup=kb)
    await callback.answer("Смена закрыта")
