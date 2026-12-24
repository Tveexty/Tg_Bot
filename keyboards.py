from __future__ import annotations

import calendar
from datetime import date, datetime, timedelta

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
# Константы текстов Reply-кнопок
# ----------------------------------------------------------------------

BTN_CONCEDIU = t("btn_concediu", "ru")
BTN_MEDICAL = t("btn_medical", "ru")
BTN_REMOTE_MODE = t("btn_remote_mode", "ru")
BTN_EXIT_OFFICE = t("btn_exit_office", "ru")
BTN_EXIT_RETURN = t("btn_exit_return", "ru")

# Обратная совместимость для старых тестов / импортов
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

_MONTH_NAMES: dict[str, tuple[str, ...]] = {
    "ru": (
        "",
        "Январь",
        "Февраль",
        "Март",
        "Апрель",
        "Май",
        "Июнь",
        "Июль",
        "Август",
        "Сентябрь",
        "Октябрь",
        "Ноябрь",
        "Декабрь",
    ),
    "ro": (
        "",
        "Ianuarie",
        "Februarie",
        "Martie",
        "Aprilie",
        "Mai",
        "Iunie",
        "Iulie",
        "August",
        "Septembrie",
        "Octombrie",
        "Noiembrie",
        "Decembrie",
    ),
    "en": (
        "",
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
}

_WEEKDAY_HEADERS: dict[str, tuple[str, ...]] = {
    "ru": ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"),
    "ro": ("Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"),
    "en": ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"),
}


def set_default_webapp_url(url: str | None) -> None:
    """Сохраняет HTTPS-адрес Mini App для автоматического отображения кнопки в главном меню."""
    global _DEFAULT_WEBAPP_URL
    _DEFAULT_WEBAPP_URL = url if (url and url.startswith("https://")) else None


def main_menu_keyboard(
    work_day: WorkDay | None = None,
    *,
    is_admin: bool,
    lang: str = DEFAULT_LANGUAGE,
    webapp_url: str | None = None,
    has_open_exit: bool = False,
    admin_web_url: str | None = None,
    telegram_admin_url: str | None = None,
) -> InlineKeyboardMarkup | None:
    """
    Чистая inline-клавиатура главного экрана без громоздких нижних Reply-кнопок.
    - Для всех сотрудников: кнопка открытия Mini App (с передачей initData).
    - Для администраторов: дополнительно кнопки «Веб-Админка» и «Админ-панель».
    """
    del work_day  # Параметр оставлен для обратной совместимости сигнатуры
    builder = InlineKeyboardBuilder()

    if has_open_exit:
        builder.row(
            InlineKeyboardButton(
                text=t("btn_exit_return", lang),
                callback_data="ex:return",
            )
        )

    effective_app_url = (
        webapp_url if (webapp_url and webapp_url.startswith("https://")) else _DEFAULT_WEBAPP_URL
    )
    if effective_app_url:
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_open_webapp", lang),
                web_app=WebAppInfo(url=effective_app_url),
            )
        )

    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_team_presence", lang),
            callback_data="usr:team:all",
        )
    )

    if is_admin:
        admin_row: list[InlineKeyboardButton] = []
        if admin_web_url and admin_web_url.startswith("https://"):
            admin_row.append(
                InlineKeyboardButton(
                    text=t("ibtn_web_admin_short", lang),
                    url=admin_web_url,
                )
            )
        elif telegram_admin_url and telegram_admin_url.startswith("https://"):
            admin_row.append(
                InlineKeyboardButton(
                    text=t("ibtn_web_admin_short", lang),
                    web_app=WebAppInfo(url=telegram_admin_url),
                )
            )
        admin_row.append(
            InlineKeyboardButton(
                text=t("btn_admin_panel", lang),
                callback_data="adm:menu",
            )
        )
        builder.row(*admin_row)

    markup = builder.as_markup()
    return markup if markup.inline_keyboard else None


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


def registration_department_keyboard(
    catalog: list[dict],
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    lc = normalize_lang(lang)
    builder = InlineKeyboardBuilder()
    for dept in catalog:
        label = (dept.get("labels") or {}).get(lc) or (dept.get("labels") or {}).get("ru") or dept["key"]
        builder.row(
            InlineKeyboardButton(
                text=f"🏢 {label}"[:64],
                callback_data=f"reg:dept:{dept['key']}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_edit_name", lang),
            callback_data="reg:edit_name",
        ),
        InlineKeyboardButton(
            text=t("ibtn_change_lang", lang),
            callback_data="reg:change_lang",
        ),
    )
    return builder.as_markup()


def registration_position_keyboard(
    catalog: list[dict],
    dept_key: str,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    lc = normalize_lang(lang)
    builder = InlineKeyboardBuilder()
    for dept in catalog:
        if dept.get("key") != dept_key:
            continue
        for pos in dept.get("positions") or []:
            label = (pos.get("labels") or {}).get(lc) or (pos.get("labels") or {}).get("ru") or pos["key"]
            builder.row(
                InlineKeyboardButton(
                    text=f"💼 {label}"[:64],
                    callback_data=f"reg:pos:{pos['key']}",
                )
            )
        break
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_change_dept", lang),
            callback_data="reg:pick_dept",
        ),
        InlineKeyboardButton(
            text=t("ibtn_reg_edit_name", lang),
            callback_data="reg:edit_name",
        ),
    )
    return builder.as_markup()


def registration_confirm_name_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_confirm", lang),
            callback_data="reg:confirm",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_edit_name", lang),
            callback_data="reg:edit_name",
        ),
        InlineKeyboardButton(
            text=t("ibtn_reg_change_dept", lang),
            callback_data="reg:pick_dept",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_change_lang", lang),
            callback_data="reg:change_lang",
        )
    )
    return builder.as_markup()


def registration_claim_profile_keyboard(
    matches: list[User],
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cand in matches:
        btn_label = t("ibtn_reg_claim_yes", lang, name=cand.full_name)
        builder.row(
            InlineKeyboardButton(
                text=btn_label[:64],
                callback_data=f"reg:claim:{cand.id}",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_claim_no", lang),
            callback_data="reg:create_new",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_reg_edit_name", lang),
            callback_data="reg:edit_name",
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
# Inline-календарь и меню новой логики (Concediu / Medical / Remote / Exit)
# ----------------------------------------------------------------------


def leave_scope_keyboard(
    event_type: str,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_scope_one_day", lang),
            callback_data=f"lv_scope:{event_type}:one",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_scope_period", lang),
            callback_data=f"lv_scope:{event_type}:period",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_cancel", lang),
            callback_data="lv:cancel",
        )
    )
    return builder.as_markup()


def inline_calendar_keyboard(
    year: int,
    month: int,
    *,
    prefix: str = "cal",
    lang: str = DEFAULT_LANGUAGE,
    min_date: date | None = None,
    selected_start: date | None = None,
    today_date: date | None = None,
) -> InlineKeyboardMarkup:
    lc = normalize_lang(lang)
    today = today_date or date.today()
    month_label = f"{_MONTH_NAMES[lc][month]} {year}"

    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="◀️",
            callback_data=f"{prefix}:nav:{prev_year:04d}-{prev_month:02d}",
        ),
        InlineKeyboardButton(text=f"📅 {month_label}", callback_data=f"{prefix}:noop"),
        InlineKeyboardButton(
            text="▶️",
            callback_data=f"{prefix}:nav:{next_year:04d}-{next_month:02d}",
        ),
    )

    builder.row(
        *[
            InlineKeyboardButton(text=wd, callback_data=f"{prefix}:noop")
            for wd in _WEEKDAY_HEADERS[lc]
        ]
    )

    cal = calendar.Calendar(firstweekday=0)
    for week in cal.monthdayscalendar(year, month):
        row_btns: list[InlineKeyboardButton] = []
        for day_num in week:
            if day_num == 0:
                row_btns.append(InlineKeyboardButton(text=" ", callback_data=f"{prefix}:noop"))
                continue
            d_obj = date(year, month, day_num)
            if min_date is not None and d_obj < min_date:
                row_btns.append(
                    InlineKeyboardButton(text=f"·{day_num}·", callback_data=f"{prefix}:blocked")
                )
                continue
            if selected_start is not None and d_obj == selected_start:
                label = f"[{day_num}]"
            elif d_obj == today:
                label = f"•{day_num}•"
            else:
                label = str(day_num)
            row_btns.append(
                InlineKeyboardButton(
                    text=label,
                    callback_data=f"{prefix}:pick:{d_obj.isoformat()}",
                )
            )
        builder.row(*row_btns)

    quick_row: list[InlineKeyboardButton] = []
    if min_date is None or today >= min_date:
        quick_row.append(
            InlineKeyboardButton(
                text=t("ibtn_cal_today", lang),
                callback_data=f"{prefix}:pick:{today.isoformat()}",
            )
        )
    tomorrow = today + timedelta(days=1)
    if min_date is None or tomorrow >= min_date:
        quick_row.append(
            InlineKeyboardButton(
                text=t("ibtn_cal_tomorrow", lang),
                callback_data=f"{prefix}:pick:{tomorrow.isoformat()}",
            )
        )
    if quick_row:
        builder.row(*quick_row)

    builder.row(InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="lv:cancel"))
    return builder.as_markup()


def leave_confirm_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="lv:cancel"),
    )
    return builder.as_markup()


def exit_will_return_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_return_yes", lang),
            callback_data="ex_ret:yes",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_return_no", lang),
            callback_data="ex_ret:no",
        )
    )
    builder.row(InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"))
    return builder.as_markup()


def exit_no_return_mode_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_remote_rest", lang),
            callback_data="ex_noret:remote_rest",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_absent_rest", lang),
            callback_data="ex_noret:absent_rest",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="ex:back_ret"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"),
    )
    return builder.as_markup()


def exit_reason_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_business", lang),
            callback_data="ex_reason:business",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_personal", lang),
            callback_data="ex_reason:personal",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="ex:back_ret"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"),
    )
    return builder.as_markup()


def exit_personal_mode_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_personal_now", lang),
            callback_data="ex_pmode:now",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_personal_hours", lang),
            callback_data="ex_pmode:hours",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="ex:back_reason"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"),
    )
    return builder.as_markup()


def exit_personal_duration_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_exit_dur_30", lang), callback_data="ex_dur:30"),
        InlineKeyboardButton(text=t("ibtn_exit_dur_60", lang), callback_data="ex_dur:60"),
        InlineKeyboardButton(text=t("ibtn_exit_dur_90", lang), callback_data="ex_dur:90"),
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_exit_dur_120", lang), callback_data="ex_dur:120"),
        InlineKeyboardButton(text=t("ibtn_exit_dur_180", lang), callback_data="ex_dur:180"),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_exit_dur_custom", lang),
            callback_data="ex_dur:custom",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="ex:back_pmode"),
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"),
    )
    return builder.as_markup()


def exit_comment_skip_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="ex:cancel"),
    )
    return builder.as_markup()


def morning_broadcast_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("bc_morning_btn_office", lang),
            callback_data="bc:morn:office",
        ),
        InlineKeyboardButton(
            text=t("bc_morning_btn_late", lang),
            callback_data="bc:morn:late",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("bc_morning_btn_remote", lang),
            callback_data="bc:morn:remote",
        ),
        InlineKeyboardButton(
            text=t("ibtn_team_presence", lang),
            callback_data="usr:team:all",
        ),
    )
    return builder.as_markup()


def morning_late_eta_keyboard(
    now_dt: datetime,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    btns: list[InlineKeyboardButton] = []
    # Round presets gently to next 5-minute mark for neat ETA options, capped at 23:55
    for offset in (15, 30, 45, 60):
        target = now_dt + timedelta(minutes=offset)
        if target.date() > now_dt.date():
            hhmm = "23:55"
        else:
            total_m = target.hour * 60 + target.minute
            rounded_m = min(23 * 60 + 55, ((total_m + 2) // 5) * 5)
            hhmm = f"{rounded_m // 60:02d}:{rounded_m % 60:02d}"
        btns.append(
            InlineKeyboardButton(
                text=f"~{hhmm} (+{offset} мин)" if lang == "ru" else (f"~{hhmm} (+{offset} min)"),
                callback_data=f"bc:late:eta:{hhmm}",
            )
        )
    builder.row(btns[0], btns[1])
    builder.row(btns[2], btns[3])
    builder.row(
        InlineKeyboardButton(text=t("ibtn_cancel", lang), callback_data="cancel_fsm")
    )
    return builder.as_markup()


def morning_late_actions_keyboard(
    lang: str = DEFAULT_LANGUAGE,
    *,
    include_arrived_now: bool = True,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if include_arrived_now:
        builder.row(
            InlineKeyboardButton(
                text=t("bc_late_btn_arrived_now", lang),
                callback_data="bc:late:arrived",
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t("bc_late_btn_adjust_time", lang),
            callback_data="bc:late:adjust",
        )
    )
    return builder.as_markup()


def evening_broadcast_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("bc_evening_btn_finish", lang),
            callback_data="bc:eve:finish",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("bc_evening_btn_extra", lang),
            callback_data="bc:eve:extra",
        )
    )
    return builder.as_markup()


def extra_hourly_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("bc_extra_btn_continue", lang),
            callback_data="bc:ext:continue",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("bc_extra_btn_finish", lang),
            callback_data="bc:ext:finish",
        )
    )
    return builder.as_markup()


def extra_active_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("bc_extra_btn_finish", lang),
            callback_data="bc:ext:finish",
        )
    )
    return builder.as_markup()


# ----------------------------------------------------------------------
# Inline-клавиатуры администратора
# ----------------------------------------------------------------------


def user_status_actions_keyboard(
    *,
    can_checkout: bool = False,
    is_departed: bool = False,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup | None:
    if not can_checkout and not is_departed:
        return None
    builder = InlineKeyboardBuilder()
    if is_departed:
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_user_restore_presence", lang),
                callback_data="usr:restore",
            )
        )
    elif can_checkout:
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_user_checkout", lang),
                callback_data="usr:checkout",
            )
        )
    return builder.as_markup()


def team_presence_keyboard(
    counts: dict[str, int],
    *,
    active_filter: str = "all",
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    """Filter/refresh inline keyboard for viewing who is in office vs remote."""
    eff_filter = active_filter if active_filter in ("all", "office", "remote") else "all"
    n_all = int(counts.get("total", 0) or 0)
    n_office = int(counts.get("in_office", 0) or 0)
    n_remote = int(counts.get("remote", 0) or 0)

    def _lbl(key: str, n: int, mode: str) -> str:
        txt = t(key, lang, n=n)
        return f"• {txt}" if eff_filter == mode else txt

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=_lbl("ibtn_team_filter_all", n_all, "all"),
            callback_data="usr:team:all",
        ),
        InlineKeyboardButton(
            text=_lbl("ibtn_team_filter_office", n_office, "office"),
            callback_data="usr:team:office",
        ),
        InlineKeyboardButton(
            text=_lbl("ibtn_team_filter_remote", n_remote, "remote"),
            callback_data="usr:team:remote",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_team_refresh", lang),
            callback_data=f"usr:team:{eff_filter}",
        ),
        InlineKeyboardButton(
            text=t("ibtn_team_back_menu", lang),
            callback_data="usr:home",
        ),
    )
    return builder.as_markup()


def admin_panel_keyboard(
    lang: str = DEFAULT_LANGUAGE,
    *,
    admin_web_url: str | None = None,
    telegram_admin_url: str | None = None,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if admin_web_url and admin_web_url.startswith("https://"):
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_web_admin_link", lang),
                url=admin_web_url,
            )
        )
    elif telegram_admin_url and telegram_admin_url.startswith("https://"):
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_web_admin_link", lang),
                web_app=WebAppInfo(url=telegram_admin_url),
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_live", lang),
            callback_data="adm:live",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_clear_all", lang),
            callback_data="adm:clear_all_ask",
        ),
        InlineKeyboardButton(
            text=t("ibtn_adm_clear_one", lang),
            callback_data="adm:clear_one_list:0",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_autoclear", lang),
            callback_data="adm:autoclear",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_export_brief", lang),
            callback_data="adm:exp_fmt:brief",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_export_detailed", lang),
            callback_data="adm:exp_fmt:detailed",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_users", lang),
            callback_data="adm:users:0",
        ),
        InlineKeyboardButton(
            text=t("ibtn_adm_add_user", lang),
            callback_data="adm:add_user",
        ),
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_back", lang),
            callback_data="usr:home",
        )
    )
    return builder.as_markup()


def admin_add_user_date_keyboard(
    today_dmy: str,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_add_today", lang, date=today_dmy),
            callback_data="adm:add_user_today",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_cancel", lang),
            callback_data="adm:users:0",
        )
    )
    return builder.as_markup()


def admin_export_file_keyboard(
    report_format: str,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_file_xlsx", lang),
            callback_data=f"adm:exp_file:{report_format}:xlsx",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_file_html", lang),
            callback_data=f"adm:exp_file:{report_format}:html",
        )
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_back", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_export_period_keyboard(
    report_format: str,
    lang: str = DEFAULT_LANGUAGE,
    *,
    file_type: str = "xlsx",
) -> InlineKeyboardMarkup:
    ft = "html" if file_type == "html" else "xlsx"
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_period_day", lang),
            callback_data=f"adm:exp_per:{report_format}:{ft}:today",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_period_month", lang),
            callback_data=f"adm:exp_per:{report_format}:{ft}:month",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_period_year", lang),
            callback_data=f"adm:exp_per:{report_format}:{ft}:year",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_period_range", lang),
            callback_data=f"adm:exp_per:{report_format}:{ft}:custom",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_back", lang),
            callback_data=f"adm:exp_fmt:{report_format}",
        ),
    )
    return builder.as_markup()


def admin_live_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_clear_all", lang),
            callback_data="adm:clear_all_ask",
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_clear_one", lang),
            callback_data="adm:clear_one_list:0",
        ),
        InlineKeyboardButton(
            text=t("ibtn_adm_autoclear", lang),
            callback_data="adm:autoclear",
        ),
    )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_refresh", lang), callback_data="adm:live"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_clear_all_confirm_keyboard(lang: str = DEFAULT_LANGUAGE) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_clear_all_yes", lang),
            callback_data="adm:clear_all_yes",
        ),
        InlineKeyboardButton(
            text=t("ibtn_cancel", lang),
            callback_data="adm:live",
        ),
    )
    return builder.as_markup()


def admin_clear_one_list_keyboard(
    active_users: list[tuple[User, str]],
    page: int = 0,
    page_size: int = 8,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    total_pages = max(1, (len(active_users) + page_size - 1) // page_size)
    page = max(0, min(page, total_pages - 1))
    chunk = active_users[page * page_size : (page + 1) * page_size]

    for u, icon in chunk:
        builder.row(
            InlineKeyboardButton(
                text=f"🚪 {icon} {u.full_name}",
                callback_data=f"adm:clear_one:{u.id}:{page}",
            )
        )

    nav: list[InlineKeyboardButton] = []
    if page > 0:
        nav.append(
            InlineKeyboardButton(
                text=t("ibtn_adm_prev", lang),
                callback_data=f"adm:clear_one_list:{page - 1}",
            )
        )
    if total_pages > 1:
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page + 1 < total_pages:
        nav.append(
            InlineKeyboardButton(
                text=t("ibtn_adm_next", lang),
                callback_data=f"adm:clear_one_list:{page + 1}",
            )
        )
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_live", lang), callback_data="adm:live"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_autoclear_keyboard(
    enabled: bool,
    current_time: str,
    lang: str = DEFAULT_LANGUAGE,
    *,
    scope: str = "all",
    selected_count: int = 0,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_ac_disable" if enabled else "ibtn_adm_ac_enable", lang),
            callback_data="adm:ac_toggle",
        )
    )
    presets = ("19:00", "20:00", "21:00", "22:00", "23:00", "23:55")
    row1 = [
        InlineKeyboardButton(
            text=f"{'✓ ' if p == current_time else ''}{p}",
            callback_data=f"adm:ac_time:{p.replace(':', '')}",
        )
        for p in presets[:3]
    ]
    row2 = [
        InlineKeyboardButton(
            text=f"{'✓ ' if p == current_time else ''}{p}",
            callback_data=f"adm:ac_time:{p.replace(':', '')}",
        )
        for p in presets[3:]
    ]
    builder.row(*row1)
    builder.row(*row2)
    builder.row(
        InlineKeyboardButton(
            text=t("ibtn_adm_ac_custom", lang),
            callback_data="adm:ac_custom",
        )
    )
    is_sel = scope == "selected"
    builder.row(
        InlineKeyboardButton(
            text=f"{'✓ ' if not is_sel else ''}{t('ibtn_adm_ac_scope_all', lang)}",
            callback_data="adm:ac_scope:all",
        ),
        InlineKeyboardButton(
            text=f"{'✓ ' if is_sel else ''}{t('ibtn_adm_ac_scope_sel', lang, count=selected_count)}",
            callback_data="adm:ac_scope:selected",
        ),
    )
    if is_sel:
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_ac_pick_users", lang, count=selected_count),
                callback_data="adm:ac_users:0",
            )
        )
    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_live", lang), callback_data="adm:live"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_autoclear_users_keyboard(
    users: list[User],
    selected_ids: set[int],
    page: int = 0,
    page_size: int = 8,
    *,
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    total_pages = max(1, (len(users) + page_size - 1) // page_size)
    page = max(0, min(page, total_pages - 1))
    chunk = users[page * page_size : (page + 1) * page_size]

    for u in chunk:
        mark = "☑️" if u.id in selected_ids else "⬜"
        builder.row(
            InlineKeyboardButton(
                text=f"{mark} {u.full_name}",
                callback_data=f"adm:ac_utoggle:{u.id}:{page}",
            )
        )

    nav: list[InlineKeyboardButton] = []
    if page > 0:
        nav.append(InlineKeyboardButton(text=t("ibtn_adm_prev", lang), callback_data=f"adm:ac_users:{page - 1}"))
    if total_pages > 1:
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
    if page + 1 < total_pages:
        nav.append(InlineKeyboardButton(text=t("ibtn_adm_next", lang), callback_data=f"adm:ac_users:{page + 1}"))
    if nav:
        builder.row(*nav)

    builder.row(
        InlineKeyboardButton(text=t("adm_autoclear_back", lang), callback_data="adm:autoclear")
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
        badge = "⏳" if not user.is_linked else status_badges.get(user.id, "⚪")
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

    builder.row(
        InlineKeyboardButton(text=t("ibtn_adm_add_user", lang), callback_data="adm:add_user"),
        InlineKeyboardButton(text=t("ibtn_adm_menu", lang), callback_data="adm:menu"),
    )
    return builder.as_markup()


def admin_user_card_keyboard(
    user: User,
    open_days: list[OpenWorkDayInfo],
    back_page: int = 0,
    *,
    can_delete: bool = True,
    today_presence_state: str = "none",  # active | departed | none
    lang: str = DEFAULT_LANGUAGE,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if today_presence_state == "active":
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_card_clear_presence", lang),
                callback_data=f"adm:card_clear:{user.id}:{back_page}",
            )
        )
    elif today_presence_state == "departed":
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_adm_card_restore_presence", lang),
                callback_data=f"adm:card_restore:{user.id}:{back_page}",
            )
        )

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
