from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from database import OpenWorkDayInfo, User, WorkDay
from i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_LABELS,
    SUPPORTED_LANGUAGES,
    normalize_lang,
    t,
)

# ----------------------------------------------------------------------
# Константы текстов Reply-кнопок по умолчанию (RU) — для обратной совместимости
# ----------------------------------------------------------------------

BTN_OFFICE_START = t("btn_office_start", "ru")
BTN_OFFICE_SWITCH = t("btn_office_switch", "ru")
BTN_REMOTE_START = t("btn_remote_start", "ru")
BTN_REMOTE_SWITCH = t("btn_remote_switch", "ru")
BTN_LATE_15 = t("btn_late_15", "ru")
BTN_LEAVE = t("btn_leave", "ru")
BTN_RETURN_OFFICE = t("btn_return_office", "ru")
BTN_RETURN_REMOTE = t("btn_return_remote", "ru")
BTN_FINISH_DAY = t("btn_finish_day", "ru")
BTN_RESUME_OFFICE = t("btn_resume_office", "ru")
BTN_RESUME_REMOTE = t("btn_resume_remote", "ru")
BTN_MY_STATUS = t("btn_my_status", "ru")
BTN_LANGUAGE = t("btn_language", "ru")
BTN_ADMIN_PANEL = t("btn_admin_panel", "ru")
BTN_OPEN_WEBAPP = t("btn_open_webapp", "ru")

_DEFAULT_WEBAPP_URL: str | None = None


def set_default_webapp_url(url: str | None) -> None:
    """Сохраняет HTTPS-адрес Mini App для автоматического отображения кнопки в главном меню."""
    global _DEFAULT_WEBAPP_URL
    _DEFAULT_WEBAPP_URL = url if (url and url.startswith("https://")) else None


def main_menu_keyboard(
    work_day: WorkDay | None,
    *,
    is_admin: bool,
    lang: str = DEFAULT_LANGUAGE,
    webapp_url: str | None = None,
) -> ReplyKeyboardMarkup:
    """Динамическая главная клавиатура в зависимости от текущего состояния сотрудника и языка."""
    builder = ReplyKeyboardBuilder()

    resolved_webapp_url = webapp_url if webapp_url is not None else _DEFAULT_WEBAPP_URL
    if resolved_webapp_url and resolved_webapp_url.startswith("https://"):
        builder.row(
            KeyboardButton(
                text=t("btn_open_webapp", lang),
                web_app=WebAppInfo(url=resolved_webapp_url),
            )
        )

    if work_day is None:
        builder.row(
            KeyboardButton(text=t("btn_office_start", lang)),
            KeyboardButton(text=t("btn_remote_start", lang)),
        )
        builder.row(
            KeyboardButton(text=t("btn_late_15", lang)),
            KeyboardButton(text=t("btn_my_status", lang)),
        )
    elif work_day.current_status == "late_notice":
        builder.row(
            KeyboardButton(text=t("btn_office_start", lang)),
            KeyboardButton(text=t("btn_remote_start", lang)),
        )
        builder.row(
            KeyboardButton(text=t("btn_my_status", lang)),
            KeyboardButton(text=t("btn_finish_day", lang)),
        )
    elif work_day.current_status == "office":
        builder.row(KeyboardButton(text=t("btn_leave", lang)))
        builder.row(
            KeyboardButton(text=t("btn_remote_switch", lang)),
            KeyboardButton(text=t("btn_finish_day", lang)),
        )
        builder.row(
            KeyboardButton(text=t("btn_my_status", lang)),
            KeyboardButton(text=t("btn_language", lang)),
        )
    elif work_day.current_status == "remote":
        builder.row(KeyboardButton(text=t("btn_office_switch", lang)))
        builder.row(
            KeyboardButton(text=t("btn_leave", lang)),
            KeyboardButton(text=t("btn_finish_day", lang)),
        )
        builder.row(
            KeyboardButton(text=t("btn_my_status", lang)),
            KeyboardButton(text=t("btn_language", lang)),
        )
    elif work_day.current_status == "absent":
        return_key = (
            "btn_return_remote" if work_day.current_mode == "remote" else "btn_return_office"
        )
        builder.row(KeyboardButton(text=t(return_key, lang)))
        builder.row(
            KeyboardButton(text=t("btn_finish_day", lang)),
            KeyboardButton(text=t("btn_my_status", lang)),
        )
    else:
        # finished
        builder.row(
            KeyboardButton(text=t("btn_resume_office", lang)),
            KeyboardButton(text=t("btn_resume_remote", lang)),
        )
        builder.row(
            KeyboardButton(text=t("btn_my_status", lang)),
            KeyboardButton(text=t("btn_language", lang)),
        )

    # Для состояний, где кнопка языка ещё не добавлена в нижнюю строку
    needs_lang_row = work_day is None or work_day.current_status in ("late_notice", "absent")
    if is_admin and needs_lang_row:
        builder.row(
            KeyboardButton(text=t("btn_admin_panel", lang)),
            KeyboardButton(text=t("btn_language", lang)),
        )
    elif is_admin:
        builder.row(KeyboardButton(text=t("btn_admin_panel", lang)))
    elif needs_lang_row:
        builder.row(KeyboardButton(text=t("btn_language", lang)))

    return builder.as_markup(resize_keyboard=True, is_persistent=True)


def open_webapp_inline_keyboard(
    webapp_url: str,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_open_webapp", lang),
            web_app=WebAppInfo(url=webapp_url),
        )
    )
    return builder.as_markup()


# ----------------------------------------------------------------------
# Inline-клавиатуры выбора языка и регистрации
# ----------------------------------------------------------------------


def language_selection_keyboard(
    *,
    prefix: str = "set_lang",
    current_lang: str | None = None,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    active = normalize_lang(current_lang) if current_lang else None
    for code in SUPPORTED_LANGUAGES:
        label = LANGUAGE_LABELS[code]
        if active == code:
            label = f"{label} ✓"
        builder.row(
            InlineKeyboardButton(
                text=label,
                callback_data=f"{prefix}:{code}",
            )
        )
    return builder.as_markup()


def registration_enter_name_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_change_lang", lang),
            callback_data="reg:change_lang",
        )
    )
    return builder.as_markup()


def registration_confirm_name_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_confirm", lang),
            callback_data="reg:confirm",
        ),
        InlineKeyboardButton(
            text=t("ibtn_reg_edit_name", lang),
            callback_data="reg:edit_name",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_change_lang", lang),
            callback_data="reg:change_lang",
        )
    )
    return builder.as_markup()


# ----------------------------------------------------------------------
# Inline-клавиатуры сотрудника
# ----------------------------------------------------------------------


def absence_reasons_keyboard(
    lunch_free_minutes: int = 30,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_abs_short_15", lang),
            callback_data="abs:short_15",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_abs_lunch", lang, minutes=lunch_free_minutes),
            callback_data="abs:lunch",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_abs_personal_60", lang),
            callback_data="abs:personal_60",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_abs_personal_custom", lang),
            callback_data="abs:personal_custom",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_abs_work_trip", lang),
            callback_data="abs:work_trip",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_cancel", lang),
            callback_data="abs:cancel",
        )
    )
    return builder.as_markup()


def custom_personal_duration_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_dur_30", lang), callback_data="abs_dur:30"),
        InlineKeyboardButton(text=t("ibtn_dur_60", lang), callback_data="abs_dur:60"),
        InlineKeyboardButton(text=t("ibtn_dur_120", lang), callback_data="abs_dur:120"),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_dur_none", lang),
            callback_data="abs_dur:0",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="abs:cancel")
    )
    return builder.as_markup()


def skip_comment_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_skip_comment", lang), callback_data="abs_comment:skip"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="abs:cancel"),
    )
    return builder.as_markup()


def absence_note_keyboard(
    absence_id: int,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_add_note", lang),
            callback_data=f"abs_note:{absence_id}",
        )
    )
    return builder.as_markup()


def cancel_input_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="cancel_fsm"))
    return builder.as_markup()


def confirm_finish_day_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_finish_confirm", lang), callback_data="finish:confirm"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="finish:cancel"),
    )
    return builder.as_markup()


# ----------------------------------------------------------------------
# Inline-клавиатуры администратора
# ----------------------------------------------------------------------


def admin_panel_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_live", lang),
            callback_data="adm:live",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_report_today", lang),
            callback_data="adm:report_today",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_report_period", lang),
            callback_data="adm:report_period_menu",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_users", lang),
            callback_data="adm:users:0",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_hanging", lang),
            callback_data="adm:hanging",
        )
    )
    return builder.as_markup()


def admin_live_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_refresh", lang), callback_data="adm:live"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_report_period_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_yesterday", lang), callback_data="adm:rep:yesterday"),
        InlineKeyboardButton(text=t("ibtn_adm_week", lang), callback_data="adm:rep:week"),
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_month", lang), callback_data="adm:rep:month"),
        InlineKeyboardButton(text=t("ibtn_adm_custom", lang), callback_data="adm:rep:custom"),
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_users_list_keyboard(
    users: list[User],
    status_badges: dict[int, str],
    page: int = 0,
    page_size: int = 8,
    *,
    lang: str = DEFAULT_LANGUAGE,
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
            InlineKeyboardButton(
                text=t("ibtn_adm_prev", lang),
                callback_data=f"adm:users:{page - 1}",
            )
        )
    if total_pages > 1:
        nav_buttons.append(
            InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop")
        )
    if page + 1 < total_pages:
        nav_buttons.append(
            InlineKeyboardButton(
                text=t("ibtn_adm_next", lang),
                callback_data=f"adm:users:{page + 1}",
            )
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"))
    return builder.as_markup()


def admin_user_card_keyboard(
    user: User,
    open_days: list[OpenWorkDayInfo],
    back_page: int = 0,
    *,
    can_delete: bool = True,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for info in open_days:
        wd = info.work_day
        if info.open_absence is not None:
            builder.row(
                InlineKeyboardButton(
                    text=t("ibtn_adm_close_abs", lang, date=wd.work_date),
                    callback_data=f"adm:force_abs:{wd.id}:{user.id}:{back_page}",
                )
            )
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_close_day", lang, date=wd.work_date),
                callback_data=f"adm:force_day:{wd.id}:{user.id}:{back_page}",
            )
        )

    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_rename", lang),
            callback_data=f"adm:rename:{user.id}:{back_page}",
        )
    )
    if can_delete:
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_delete", lang),
                callback_data=f"adm:del_ask:{user.id}:{back_page}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_back_users", lang),
            callback_data=f"adm:users:{back_page}",
        )
    )
    return builder.as_markup()


def admin_confirm_delete_keyboard(
    user_id: int,
    back_page: int = 0,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_del_yes", lang),
            callback_data=f"adm:del_yes:{user_id}:{back_page}",
        ),
        InlineKeyboardButton(
            text=t("ibtn_cancel", lang),
            callback_data=f"adm:user:{user_id}:{back_page}",
        ),
    )
    return builder.as_markup()


def admin_hanging_list_keyboard(
    open_days: list[OpenWorkDayInfo],
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for info in open_days:
        wd = info.work_day
        if info.open_absence is not None:
            builder.row(
                InlineKeyboardButton(
                    text=t("ibtn_adm_hang_abs", lang, name=info.user.full_name, date=wd.work_date),
                    callback_data=f"adm:hang_abs:{wd.id}",
                )
            )
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_hang_day", lang, name=info.user.full_name, date=wd.work_date),
                callback_data=f"adm:hang_day:{wd.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_refresh", lang), callback_data="adm:hanging"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()
