from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from database import OpenWorkDayInfo, User, WorkDay

# ----------------------------------------------------------------------
# Константы текстов Reply-кнопок (единый источник правды для хендлеров)
# ----------------------------------------------------------------------

BTN_OFFICE_START = "🏢 В офисе (Начать день)"
BTN_OFFICE_SWITCH = "🏢 Приехал в офис"
BTN_REMOTE_START = "🏠 Удалённая работа"
BTN_REMOTE_SWITCH = "🏠 Перейти на дистанционку"
BTN_LATE_15 = "⏰ Опоздаю на 15 мин"
BTN_LEAVE = "🚪 Выйти / Отлучиться"
BTN_RETURN_OFFICE = "✅ Вернулся в офис"
BTN_RETURN_REMOTE = "✅ Вернулся к работе"
BTN_FINISH_DAY = "🏁 Завершить рабочий день"
BTN_RESUME_OFFICE = "🏢 Возобновить (Офис)"
BTN_RESUME_REMOTE = "🏠 Возобновить (Дистанционка)"
BTN_MY_STATUS = "📋 Мой статус за сегодня"
BTN_ADMIN_PANEL = "📊 Админ-панель"


def main_menu_keyboard(work_day: WorkDay | None, *, is_admin: bool) -> ReplyKeyboardMarkup:
    """Динамическая главная клавиатура в зависимости от текущего состояния сотрудника."""
    builder = ReplyKeyboardBuilder()

    if work_day is None:
        builder.row(
            KeyboardButton(text=BTN_OFFICE_START),
            KeyboardButton(text=BTN_REMOTE_START),
        )
        builder.row(
            KeyboardButton(text=BTN_LATE_15),
            KeyboardButton(text=BTN_MY_STATUS),
        )
    elif work_day.current_status == "late_notice":
        builder.row(
            KeyboardButton(text=BTN_OFFICE_START),
            KeyboardButton(text=BTN_REMOTE_START),
        )
        builder.row(
            KeyboardButton(text=BTN_MY_STATUS),
            KeyboardButton(text=BTN_FINISH_DAY),
        )
    elif work_day.current_status == "office":
        builder.row(KeyboardButton(text=BTN_LEAVE))
        builder.row(
            KeyboardButton(text=BTN_REMOTE_SWITCH),
            KeyboardButton(text=BTN_FINISH_DAY),
        )
        builder.row(KeyboardButton(text=BTN_MY_STATUS))
    elif work_day.current_status == "remote":
        builder.row(KeyboardButton(text=BTN_OFFICE_SWITCH))
        builder.row(
            KeyboardButton(text=BTN_LEAVE),
            KeyboardButton(text=BTN_FINISH_DAY),
        )
        builder.row(KeyboardButton(text=BTN_MY_STATUS))
    elif work_day.current_status == "absent":
        return_btn = (
            BTN_RETURN_REMOTE if work_day.current_mode == "remote" else BTN_RETURN_OFFICE
        )
        builder.row(KeyboardButton(text=return_btn))
        builder.row(
            KeyboardButton(text=BTN_FINISH_DAY),
            KeyboardButton(text=BTN_MY_STATUS),
        )
    else:
        # finished
        builder.row(
            KeyboardButton(text=BTN_RESUME_OFFICE),
            KeyboardButton(text=BTN_RESUME_REMOTE),
        )
        builder.row(KeyboardButton(text=BTN_MY_STATUS))

    if is_admin:
        builder.row(KeyboardButton(text=BTN_ADMIN_PANEL))

    return builder.as_markup(resize_keyboard=True, is_persistent=True)


# ----------------------------------------------------------------------
# Inline-клавиатуры сотрудника
# ----------------------------------------------------------------------

def absence_reasons_keyboard(lunch_free_minutes: int = 30) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⏱ Вышел на 15 мин",
            callback_data="abs:short_15",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"🍽 Обед ({lunch_free_minutes} мин — не в счёт отлучек)",
            callback_data="abs:lunch",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="👤 По личным делам (1 час)",
            callback_data="abs:personal_60",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✏️ По личным делам (произвольно)",
            callback_data="abs:personal_custom",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🚗 Выехал по рабочим делам",
            callback_data="abs:work_trip",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data="abs:cancel",
        )
    )
    return builder.as_markup()


def custom_personal_duration_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="30 мин", callback_data="abs_dur:30"),
        InlineKeyboardButton(text="1 час", callback_data="abs_dur:60"),
        InlineKeyboardButton(text="2 часа", callback_data="abs_dur:120"),
    )
    builder.row(
        InlineKeyboardButton(
            text="🕒 Без таймера (до возврата)",
            callback_data="abs_dur:0",
        )
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="abs:cancel")
    )
    return builder.as_markup()


def skip_comment_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="➡️ Без комментария", callback_data="abs_comment:skip"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="abs:cancel"),
    )
    return builder.as_markup()


def absence_note_keyboard(absence_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="💬 Добавить комментарий / место",
            callback_data=f"abs_note:{absence_id}",
        )
    )
    return builder.as_markup()


def cancel_input_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_fsm"))
    return builder.as_markup()


def confirm_finish_day_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Да, завершить день", callback_data="finish:confirm"),
        InlineKeyboardButton(text="❌ Отмена", callback_data="finish:cancel"),
    )
    return builder.as_markup()


# ----------------------------------------------------------------------
# Inline-клавиатуры администратора
# ----------------------------------------------------------------------

def admin_panel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="👀 Кто сейчас где (Live-статус)",
            callback_data="adm:live",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📥 Отчёт за сегодня (Excel + сводка)",
            callback_data="adm:report_today",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📅 Отчёт за дату / период",
            callback_data="adm:report_period_menu",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="👥 Управление сотрудниками",
            callback_data="adm:users:0",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="⚠️ Незакрытые смены и отлучки",
            callback_data="adm:hanging",
        )
    )
    return builder.as_markup()


def admin_live_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔄 Обновить", callback_data="adm:live"),
        InlineKeyboardButton(text="⬅️ В админ-панель", callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_report_period_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📆 За вчера", callback_data="adm:rep:yesterday"),
        InlineKeyboardButton(text="📅 Текущая неделя", callback_data="adm:rep:week"),
    )
    builder.row(
        InlineKeyboardButton(text="🗓 Текущий месяц", callback_data="adm:rep:month"),
        InlineKeyboardButton(text="✍️ Ввести дату / период", callback_data="adm:rep:custom"),
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_users_list_keyboard(
    users: list[User],
    status_badges: dict[int, str],
    page: int = 0,
    page_size: int = 8,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    total_pages = max(1, (len(users) + page_size - 1) // page_size)
    page = max(0, min(page, total_pages - 1))
    start = page * page_size
    chunk = users[start : start + page_size]

    for user in chunk:
        badge = status_badges.get(user.id, "⚪")
        role_mark = " 👑" if user.is_admin else ""
        builder.row(
            InlineKeyboardButton(
                text=f"{badge} {user.full_name}{role_mark}",
                callback_data=f"adm:user:{user.id}:{page}",
            )
        )

    nav_buttons: list[InlineKeyboardButton] = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️ Назад", callback_data=f"adm:users:{page - 1}")
        )
    if total_pages > 1:
        nav_buttons.append(
            InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop")
        )
    if page + 1 < total_pages:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶️", callback_data=f"adm:users:{page + 1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(InlineKeyboardButton(text="⬅️ В админ-панель", callback_data="adm:menu"))
    return builder.as_markup()


def admin_user_card_keyboard(
    user: User,
    open_days: list[OpenWorkDayInfo],
    back_page: int = 0,
    *,
    can_delete: bool = True,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for info in open_days:
        wd = info.work_day
        if info.open_absence is not None:
            builder.row(
                InlineKeyboardButton(
                    text=f"🔓 Закрыть отлучку ({wd.work_date})",
                    callback_data=f"adm:force_abs:{wd.id}:{user.id}:{back_page}",
                )
            )
        builder.row(
            InlineKeyboardButton(
                text=f"🛑 Закрыть смену ({wd.work_date})",
                callback_data=f"adm:force_day:{wd.id}:{user.id}:{back_page}",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text="✏️ Изменить ФИО",
            callback_data=f"adm:rename:{user.id}:{back_page}",
        )
    )
    if can_delete:
        builder.row(
            InlineKeyboardButton(
                text="🗑 Удалить сотрудника",
                callback_data=f"adm:del_ask:{user.id}:{back_page}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ К списку сотрудников",
            callback_data=f"adm:users:{back_page}",
        )
    )
    return builder.as_markup()


def admin_confirm_delete_keyboard(user_id: int, back_page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Да, удалить навсегда",
            callback_data=f"adm:del_yes:{user_id}:{back_page}",
        ),
        InlineKeyboardButton(
            text="❌ Отмена",
            callback_data=f"adm:user:{user_id}:{back_page}",
        ),
    )
    return builder.as_markup()


def admin_hanging_list_keyboard(open_days: list[OpenWorkDayInfo]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for info in open_days:
        wd = info.work_day
        if info.open_absence is not None:
            builder.row(
                InlineKeyboardButton(
                    text=f"🔓 Отлучка: {info.user.full_name} ({wd.work_date})",
                    callback_data=f"adm:hang_abs:{wd.id}",
                )
            )
        builder.row(
            InlineKeyboardButton(
                text=f"🛑 Смена: {info.user.full_name} ({wd.work_date})",
                callback_data=f"adm:hang_day:{wd.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text="🔄 Обновить", callback_data="adm:hanging"),
        InlineKeyboardButton(text="⬅️ В админ-панель", callback_data="adm:menu"),
    )
    return builder.as_markup()
