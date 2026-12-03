from __future__ import annotations

import html
import re

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Settings, format_duration, format_hm
from database import Database, User
from keyboards import (
    BTN_FINISH_DAY,
    BTN_LATE_15,
    BTN_LEAVE,
    BTN_MY_STATUS,
    BTN_OFFICE_START,
    BTN_OFFICE_SWITCH,
    BTN_REMOTE_START,
    BTN_REMOTE_SWITCH,
    BTN_RESUME_OFFICE,
    BTN_RESUME_REMOTE,
    BTN_RETURN_OFFICE,
    BTN_RETURN_REMOTE,
    absence_note_keyboard,
    absence_reasons_keyboard,
    cancel_input_keyboard,
    confirm_finish_day_keyboard,
    custom_personal_duration_keyboard,
    main_menu_keyboard,
    skip_comment_keyboard,
)
from services.reports import ReportService

router = Router(name="user")


class UserStates(StatesGroup):
    waiting_full_name = State()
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
    # Проверяем, что присутствуют буквы (кириллица или латиница)
    return bool(re.search(r"[A-Za-zА-Яа-яЁё]", cleaned))


async def _get_registered_user(
    telegram_id: int,
    db: Database,
) -> User | None:
    user = await db.get_user_by_telegram_id(telegram_id)
    if user is None:
        return None
    return await db.sync_user_role(user)


async def _send_unregistered_prompt(message: Message, state: FSMContext) -> None:
    await state.set_state(UserStates.waiting_full_name)
    await message.answer(
        "👋 Вы ещё не зарегистрированы в системе учёта времени.\n\n"
        "Пожалуйста, введите ваши <b>Имя и Фамилию</b> "
        "(например: <i>Максим Кистол</i>):"
    )


# ----------------------------------------------------------------------
# Старт, регистрация и отмена ввода
# ----------------------------------------------------------------------


@router.message(CommandStart())
async def cmd_start(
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
        await state.set_state(UserStates.waiting_full_name)
        await message.answer(
            "👋 Добро пожаловать в бот учёта рабочего времени!\n\n"
            f"🕘 Стандартный график: <b>{settings.work_start_str} – {settings.work_end_str}</b> "
            f"({settings.timezone_name}).\n\n"
            "Для начала работы введите ваши <b>Имя и Фамилию</b> "
            "(например: <i>Максим Кистол</i>):"
        )
        return

    wd = await db.get_today_work_day(user.id)
    summary = await report_service.build_user_today_summary(user)
    await message.answer(
        summary,
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
    )


@router.message(UserStates.waiting_full_name, F.text, ~F.text.startswith("/"))
async def process_registration_name(
    message: Message,
    state: FSMContext,
    db: Database,
    settings: Settings,
) -> None:
    if message.from_user is None or not message.text:
        return

    cleaned = " ".join(message.text.split())
    if not _is_valid_full_name(cleaned):
        await message.answer(
            "⚠️ Пожалуйста, введите корректные <b>Имя и Фамилию</b> через пробел "
            "(например: <i>Максим Кистол</i>):"
        )
        return

    user = await db.register_user(message.from_user.id, cleaned)
    await state.clear()
    wd = await db.get_today_work_day(user.id)

    role_line = (
        "\n👑 Вам назначены права <b>администратора</b> (доступна кнопка «📊 Админ-панель»)."
        if user.is_admin
        else ""
    )
    await message.answer(
        f"✅ Регистрация завершена, <b>{html.escape(user.full_name)}</b>!{role_line}\n\n"
        f"🕘 Рабочий график: <b>{settings.work_start_str} – {settings.work_end_str}</b>.\n"
        "Используйте кнопки меню ниже, чтобы отмечать приход, отлучки и завершение дня.",
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
    )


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
        await message.answer("Действие отменено. Нажмите /start для регистрации.")
        return
    wd = await db.get_today_work_day(user.id)
    await message.answer(
        "❌ Ввод отменён.",
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
    )


@router.callback_query(F.data == "cancel_fsm")
async def cb_cancel_fsm(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    await state.clear()
    if callback.message is not None:
        await callback.message.edit_text("❌ Действие отменено.")
    await callback.answer()


# ----------------------------------------------------------------------
# Статус за сегодня
# ----------------------------------------------------------------------


@router.message(Command("status"))
@router.message(F.text == BTN_MY_STATUS)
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
        reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
    )


# ----------------------------------------------------------------------
# Режимы дня: Офис / Удалёнка / Смена режима / Опоздание
# ----------------------------------------------------------------------


@router.message(F.text.in_({BTN_OFFICE_START, BTN_OFFICE_SWITCH, BTN_RESUME_OFFICE}))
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

    now = settings.now()
    result = await db.start_office(user.id, now=now)
    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin)

    if result.already_in_office:
        await message.answer("🏢 Вы уже отмечены в офисе.", reply_markup=kb)
        return

    if result.switched_from_remote:
        await message.answer(
            f"🏢 <b>Режим обновлён: вы приехали в офис в {hm}.</b>\n"
            "Предыдущий удалённый отрезок закрыт, оба сегмента учтены в рамках одного рабочего дня.",
            reply_markup=kb,
        )
        return

    if result.resumed:
        await message.answer(
            f"🔄 <b>Рабочий день возобновлён в офисе с {hm}.</b>",
            reply_markup=kb,
        )
        return

    if result.closed_late_absence is not None:
        late_dur = result.closed_late_absence.duration_minutes or 0
        await message.answer(
            f"🏢 <b>Вы прибыли в офис в {hm}.</b>\n"
            f"⏰ Интервал опоздания закрыт: <b>{format_hm(result.closed_late_absence.start_time, settings.tz)} – {hm} "
            f"({late_dur} мин)</b>.",
            reply_markup=kb,
        )
        return

    if result.late_minutes > 0:
        await message.answer(
            f"🏢 Доброе утро, <b>{html.escape(user.full_name)}</b>!\n"
            f"Приход в офис зафиксирован в <b>{hm}</b>.\n"
            f"⚠️ Зафиксировано опоздание: <b>{result.late_minutes} мин</b> "
            f"(начало рабочего дня — {settings.work_start_str}).",
            reply_markup=kb,
        )
        return

    await message.answer(
        f"🏢 Доброе утро, <b>{html.escape(user.full_name)}</b>!\n"
        f"Вы отметились в офисе в <b>{hm}</b>. Продуктивного дня!",
        reply_markup=kb,
    )


@router.message(F.text.in_({BTN_REMOTE_START, BTN_REMOTE_SWITCH, BTN_RESUME_REMOTE}))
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

    now = settings.now()
    result = await db.start_remote(user.id, now=now)
    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin)

    if result.already_remote:
        await message.answer("🏠 Вы уже отмечены на удалённой работе.", reply_markup=kb)
        return

    if result.switched_from_office:
        await message.answer(
            f"🏠 <b>Режим обновлён: переход на дистанционную работу с {hm}.</b>\n"
            "Офисный отрезок закрыт, оба сегмента учтены в рамках одного рабочего дня.",
            reply_markup=kb,
        )
        return

    if result.resumed:
        await message.answer(
            f"🔄 <b>Рабочий день возобновлён удалённо с {hm}.</b>",
            reply_markup=kb,
        )
        return

    extra = ""
    if result.closed_late_absence is not None:
        late_dur = result.closed_late_absence.duration_minutes or 0
        extra = f"\n⏰ Предупреждение об опоздании закрыто ({late_dur} мин)."

    await message.answer(
        f"🏠 <b>Удалённая работа начата в {hm}.</b>{extra}\n"
        "Если позже приедете в офис — просто нажмите «🏢 Приехал в офис».",
        reply_markup=kb,
    )


@router.message(F.text == BTN_LATE_15)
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

    now = settings.now()
    try:
        result = await db.register_late_notice(user.id, expected_minutes=15, now=now)
    except ValueError as exc:
        wd = await db.get_today_work_day(user.id)
        await message.answer(
            f"ℹ️ {exc}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return

    kb = main_menu_keyboard(result.work_day, is_admin=user.is_admin)
    await message.answer(
        f"⏰ <b>Предупреждение об опоздании принято ({format_hm(now, settings.tz)}).</b>\n"
        f"Интервал опоздания отсчитывается от <b>{settings.work_start_str}</b>.\n"
        "Как только будете в офисе — нажмите «🏢 В офисе (Начать день)».",
        reply_markup=kb,
    )


# ----------------------------------------------------------------------
# Отлучки / Выход из офиса / Обед / Возврат
# ----------------------------------------------------------------------


@router.message(F.text == BTN_LEAVE)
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

    wd = await db.get_today_work_day(user.id)
    if wd is None or wd.current_status not in ("office", "remote"):
        await message.answer(
            "⚠️ Отметить отлучку можно только во время активной работы "
            "(когда вы в офисе или на удалёнке).",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return

    await message.answer(
        "🚪 <b>Выберите причину и формат отлучки:</b>",
        reply_markup=absence_reasons_keyboard(settings.lunch_free_minutes),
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
            await callback.message.edit_text(f"⚠️ {exc}")
        await callback.answer()
        return

    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin)

    if is_lunch:
        info_line = (
            f"🍽 <b>Обед начат в {hm}.</b>\n"
            f"Стандартный перерыв ({settings.lunch_free_minutes} мин) "
            "<b>не засчитывается</b> в время отсутствия."
        )
    else:
        timer_hint = ""
        if expected_minutes is not None:
            remind_at = expected_minutes + settings.reminder_grace_minutes
            timer_hint = (
                f"\n⏱ Планово: {expected_minutes} мин "
                f"(напомню через {remind_at} мин, если забудете отметиться)."
            )
        info_line = (
            f"🚪 <b>Отлучка зафиксирована в {hm}.</b>\n"
            f"Причина: <b>{html.escape(reason)}</b>{timer_hint}"
        )

    if callback.message is not None:
        if offer_note_button:
            await callback.message.edit_text(
                info_line,
                reply_markup=absence_note_keyboard(res.absence.id),
            )
        else:
            await callback.message.edit_text(info_line)

        return_hint = (
            "«✅ Вернулся к работе»"
            if res.work_day.current_mode == "remote"
            else "«✅ Вернулся в офис»"
        )
        await callback.message.answer(
            f"Когда вернётесь, нажмите {return_hint}.",
            reply_markup=kb,
        )
    await callback.answer("Отлучка зафиксирована")


@router.callback_query(F.data == "abs:cancel")
async def cb_absence_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if callback.message is not None:
        await callback.message.edit_text("❌ Выбор отлучки отменён.")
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="short_break",
        reason="Вышел на 15 мин",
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="lunch",
        reason="Обед",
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="personal",
        reason="Личные дела (1 час)",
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return
    await _activate_absence_and_notify(
        callback,
        db,
        settings,
        user,
        absence_type="work_trip",
        reason="Выезд по рабочим делам",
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return
    if callback.message is not None:
        await callback.message.edit_text(
            "⏱ <b>На сколько ориентировочно отходите по личным делам?</b>",
            reply_markup=custom_personal_duration_keyboard(),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("abs_dur:"))
async def cb_abs_custom_duration(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    raw = (callback.data or "").split(":", maxsplit=1)[1]
    minutes = int(raw)
    expected = minutes if minutes > 0 else None
    await state.set_state(UserStates.waiting_personal_comment)
    await state.update_data(expected_minutes=expected)

    dur_text = format_duration(minutes) if expected else "без таймера"
    if callback.message is not None:
        await callback.message.edit_text(
            f"✏️ Плановая длительность: <b>{dur_text}</b>.\n\n"
            "Напишите краткую причину/комментарий (например: <i>банк</i>, <i>врач</i>) "
            "или нажмите «➡️ Без комментария»:",
            reply_markup=skip_comment_keyboard(),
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return

    reason = (
        f"Личные дела ({format_duration(expected)})"
        if isinstance(expected, int) and expected > 0
        else "Личные дела"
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

    comment = " ".join(message.text.split())[:120]
    reason = f"Личные дела: {comment}"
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
            f"⚠️ {exc}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return

    hm = format_hm(now, settings.tz)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin)
    await message.answer(
        f"🚪 <b>Отлучка зафиксирована в {hm}.</b>\n"
        f"Причина: <b>{html.escape(reason)}</b>\n\n"
        "Когда вернётесь, нажмите кнопку возврата ниже.",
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return

    absence_id = int((callback.data or "").split(":", maxsplit=1)[1])
    absence = await db.get_absence_by_id(absence_id)
    if absence is None or absence.user_id != user.id:
        await callback.answer("Запись об отлучке не найдена.", show_alert=True)
        return

    await state.set_state(UserStates.waiting_absence_note)
    await state.update_data(absence_id=absence_id)
    if callback.message is not None:
        await callback.message.answer(
            "💬 Введите краткий комментарий к текущей отлучке "
            "(например: <i>встреча с клиентом</i> или <i>банк</i>):",
            reply_markup=cancel_input_keyboard(),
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

    wd = await db.get_today_work_day(user.id)
    kb = main_menu_keyboard(wd, is_admin=user.is_admin)

    if not isinstance(absence_id, int):
        await message.answer("⚠️ Запись не найдена.", reply_markup=kb)
        return

    absence = await db.get_absence_by_id(absence_id)
    if absence is None or absence.user_id != user.id:
        await message.answer("⚠️ Запись об отлучке не найдена.", reply_markup=kb)
        return

    note = " ".join(message.text.split())[:120]
    prefix = "Выезд по работе" if absence.absence_type == "work_trip" else "Личные дела"
    new_reason = f"{prefix}: {note}"
    await db.update_absence_reason(absence_id, new_reason)
    await message.answer(
        f"✅ Комментарий сохранён: <b>{html.escape(new_reason)}</b>",
        reply_markup=kb,
    )


@router.message(F.text.in_({BTN_RETURN_OFFICE, BTN_RETURN_REMOTE}))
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

    now = settings.now()
    try:
        res = await db.return_from_absence(user.id, now=now)
    except ValueError as exc:
        wd = await db.get_today_work_day(user.id)
        await message.answer(
            f"ℹ️ {exc}",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return

    ab = res.absence
    start_hm = format_hm(ab.start_time, settings.tz)
    end_hm = format_hm(ab.end_time, settings.tz)
    dur = ab.duration_minutes or 0
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin)

    place = "в офис" if res.returned_mode == "office" else "к удалённой работе"
    if ab.is_lunch:
        free = settings.lunch_free_minutes
        if dur <= free:
            lunch_note = (
                f"🍽 Обед в пределах бесплатного лимита ({free} мин) — "
                "в отсутствие <b>не засчитан</b>."
            )
        else:
            excess = dur - free
            lunch_note = (
                f"🍽 Превышен лимит обеда ({free} мин): "
                f"в время отсутствия засчитано <b>{excess} мин</b>."
            )
        await message.answer(
            f"✅ <b>С возвращением {place}!</b>\n"
            f"Интервал обеда: <b>{start_hm} – {end_hm}</b> ({format_duration(dur)}).\n"
            f"{lunch_note}",
            reply_markup=kb,
        )
        return

    await message.answer(
        f"✅ <b>С возвращением {place}!</b>\n"
        f"Интервал отлучки: <b>{start_hm} – {end_hm}</b> "
        f"(<b>{format_duration(dur)}</b>, {html.escape(ab.reason)}).",
        reply_markup=kb,
    )


# ----------------------------------------------------------------------
# Завершение рабочего дня
# ----------------------------------------------------------------------


@router.message(F.text == BTN_FINISH_DAY)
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

    wd = await db.get_today_work_day(user.id)
    if wd is None:
        await message.answer(
            "ℹ️ Вы ещё не начинали рабочий день сегодня.",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return
    if wd.current_status == "finished":
        await message.answer(
            "ℹ️ Рабочий день сегодня уже завершён.",
            reply_markup=main_menu_keyboard(wd, is_admin=user.is_admin),
        )
        return

    extra = ""
    if wd.current_status == "absent":
        extra = "\n⚠️ У вас сейчас открыта отлучка — она также будет закрыта текущим временем."

    await message.answer(
        f"🏁 <b>Завершить рабочий день сейчас?</b>{extra}",
        reply_markup=confirm_finish_day_keyboard(),
    )


@router.callback_query(F.data == "finish:cancel")
async def cb_finish_cancel(callback: CallbackQuery) -> None:
    if callback.message is not None:
        await callback.message.edit_text("👍 Рабочий день продолжается.")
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
        await callback.answer("Сначала зарегистрируйтесь через /start.", show_alert=True)
        return

    now = settings.now()
    try:
        res = await db.finish_work_day(user.id, now=now)
    except ValueError as exc:
        if callback.message is not None:
            await callback.message.edit_text(f"ℹ️ {exc}")
        await callback.answer()
        return

    hm = format_hm(now, settings.tz)
    summary = await report_service.build_user_today_summary(user)
    kb = main_menu_keyboard(res.work_day, is_admin=user.is_admin)

    if callback.message is not None:
        await callback.message.edit_text(
            f"🏁 <b>Рабочий день завершён в {hm}.</b> Хорошего отдыха!"
        )
        await callback.message.answer(summary, reply_markup=kb)
    await callback.answer("Рабочий день завершён")
