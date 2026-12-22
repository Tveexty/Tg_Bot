from __future__ import annotations

from typing import Literal

LangCode = Literal["ru", "en", "ro"]

SUPPORTED_LANGUAGES: tuple[LangCode, ...] = ("ru", "en", "ro")
DEFAULT_LANGUAGE: LangCode = "ru"

LANGUAGE_LABELS: dict[LangCode, str] = {
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
    "ro": "🇷🇴 Română",
}


def normalize_lang(lang: str | None) -> LangCode:
    if not lang:
        return DEFAULT_LANGUAGE
    short = lang.strip().lower().split("-", maxsplit=1)[0].split("_", maxsplit=1)[0]
    if short in ("ru", "en", "ro"):
        return short  # type: ignore[return-value]
    return DEFAULT_LANGUAGE


def detect_lang(tg_language_code: str | None) -> LangCode:
    return normalize_lang(tg_language_code)


def format_duration_loc(minutes: int, lang: str = "ru") -> str:
    code = normalize_lang(lang)
    minutes = max(0, int(minutes))
    hours, mins = divmod(minutes, 60)
    if code == "ru":
        if hours and mins:
            return f"{hours} ч {mins} мин"
        if hours:
            return f"{hours} ч 00 мин"
        return f"{mins} мин"
    if hours and mins:
        return f"{hours} h {mins} min"
    if hours:
        return f"{hours} h 00 min"
    return f"{mins} min"


TRANSLATIONS: dict[LangCode, dict[str, str]] = {
    "ru": {
        # --- Reply-кнопки ---
        "btn_office_start": "🏢 В офисе (Начать день)",
        "btn_office_switch": "🏢 Приехал в офис",
        "btn_remote_start": "🏠 Удалённая работа",
        "btn_remote_switch": "🏠 Перейти на дистанционку",
        "btn_late_15": "⏰ Опоздаю на 15 мин",
        "btn_leave": "🚪 Выйти / Отлучиться",
        "btn_return_office": "✅ Вернулся в офис",
        "btn_return_remote": "✅ Вернулся к работе",
        "btn_finish_day": "🏁 Завершить рабочий день",
        "btn_resume_office": "🏢 Возобновить (Офис)",
        "btn_resume_remote": "🏠 Возобновить (Дистанционка)",
        "btn_my_status": "📋 Мой статус",
        "btn_language": "🌐 Язык",
        "btn_admin_panel": "📊 Админ-панель",
        "btn_open_webapp": "✨ Открыть приложение",
        "ibtn_open_webapp": "✨ Открыть приложение",
        "ibtn_team_presence": "👥 Кто в офисе / Remote",
        "ibtn_team_filter_all": "Все ({n})",
        "ibtn_team_filter_office": "🏢 Офис ({n})",
        "ibtn_team_filter_remote": "🏠 Remote ({n})",
        "ibtn_team_refresh": "🔄 Обновить",
        "ibtn_team_back_menu": "⬅️ Меню",
        "team_updated_toast": "Список обновлён",
        "webapp_menu_btn": "📱 Приложение",
        "webapp_open_prompt": (
            "✨ <b>Приложение учёта рабочего времени</b>\n\n"
            "Нажмите кнопку ниже, чтобы открыть интерактивный календарь, отметить "
            "отпуск, больничный, удалённую работу или выход из офиса."
        ),
        "webapp_not_configured": (
            "⚠️ <b>Приложение ещё не привязано к HTTPS-адресу.</b>\n\n"
            "Как подключить за 10 секунд:\n"
            "1️⃣ На <b>Bot-Hosting.net</b> откройте <b>Domains → Activate → Open</b> "
            "(достаточно открыть ссылку один раз — бот сам запомнит домен!).\n"
            "2️⃣ Или администратор может отправить сюда команду:\n"
            "<code>/seturl https://ваш-бот.apps.bot-hosting.cloud</code>"
        ),

        # --- Inline-кнопки: регистрация / язык / общие ---
        "ibtn_reg_confirm": "✅ Подтвердить",
        "ibtn_reg_edit_name": "✏️ Изменить ФИО",
        "ibtn_change_lang": "🌐 Сменить язык",
        "ibtn_cancel": "❌ Отмена",
        "ibtn_back": "⬅️ Назад",

        # --- Inline-кнопки: отлучки и завершение дня ---
        "ibtn_abs_short_15": "⏱ Вышел на 15 мин",
        "ibtn_abs_lunch": "🍽 Обед ({minutes} мин — не в счёт отлучек)",
        "ibtn_abs_personal_60": "👤 По личным делам (1 час)",
        "ibtn_abs_personal_custom": "✏️ По личным делам (произвольно)",
        "ibtn_abs_work_trip": "🚗 Выехал по рабочим делам",
        "ibtn_dur_30": "30 мин",
        "ibtn_dur_60": "1 час",
        "ibtn_dur_120": "2 часа",
        "ibtn_dur_none": "🕒 Без таймера (до возврата)",
        "ibtn_skip_comment": "➡️ Без комментария",
        "ibtn_add_note": "💬 Добавить комментарий / место",
        "ibtn_finish_confirm": "✅ Да, завершить день",

        # --- Inline-кнопки: админка ---
        "ibtn_adm_live": "👀 Кто сейчас где (Live-статус)",
        "ibtn_adm_report_today": "📥 Отчёт за сегодня (Excel + сводка)",
        "ibtn_adm_report_period": "📅 Отчёт за дату / период",
        "ibtn_adm_users": "👥 Управление сотрудниками",
        "ibtn_adm_hanging": "⚠️ Незакрытые смены и отлучки",
        "ibtn_adm_refresh": "🔄 Обновить",
        "ibtn_adm_menu": "⬅️ В админ-панель",
        "ibtn_adm_yesterday": "📆 За вчера",
        "ibtn_adm_week": "📅 Текущая неделя",
        "ibtn_adm_month": "🗓 Текущий месяц",
        "ibtn_adm_custom": "✍️ Ввести дату / период",
        "ibtn_adm_prev": "◀️ Назад",
        "ibtn_adm_next": "Вперёд ▶️",
        "ibtn_adm_close_abs": "🔓 Закрыть отлучку ({date})",
        "ibtn_adm_close_day": "🛑 Закрыть смену ({date})",
        "ibtn_adm_rename": "✏️ Изменить ФИО",
        "ibtn_adm_delete": "🗑 Удалить сотрудника",
        "ibtn_adm_back_users": "⬅️ К списку сотрудников",
        "ibtn_adm_del_yes": "✅ Да, удалить навсегда",
        "ibtn_adm_hang_abs": "🔓 Отлучка: {name} ({date})",
        "ibtn_adm_hang_day": "🛑 Смена: {name} ({date})",

        # --- Регистрация и выбор языка ---
        "reg_choose_language": (
            "👋 Добро пожаловать! / Welcome! / Bine ați venit!\n\n"
            "🌐 Выберите язык / Choose language / Alegeți limba:"
        ),
        "reg_unregistered_choose_language": (
            "👋 Вы ещё не зарегистрированы / You are not registered yet / Nu sunteți înregistrat încă.\n\n"
            "🌐 Выберите язык для регистрации / Choose your language / Alegeți limba:"
        ),
        "reg_enter_name": (
            "👋 Добро пожаловать в бот учёта рабочего времени!\n\n"
            "🕘 Стандартный график: <b>{work_start} – {work_end}</b> ({timezone}).\n\n"
            "Введите ваши <b>настоящие Фамилию и Имя (ФИО)</b> — только буквы, без никнеймов, цифр и @username "
            "(например: <i>Максим Кистол</i>):"
        ),
        "reg_edit_name_prompt": (
            "✏️ Введите исправленные <b>Фамилию и Имя (ФИО)</b> — только буквы, без никнеймов "
            "(например: <i>Максим Кистол</i>):"
        ),
        "reg_invalid_name": (
            "⚠️ Пожалуйста, укажите <b>только настоящие Фамилию и Имя (ФИО)</b> через пробел "
            "— без никнеймов, цифр, символов и @username (например: <i>Максим Кистол</i>):"
        ),
        "reg_confirm_name": (
            "🔎 <b>Проверьте введённые данные:</b>\n\n"
            "👤 ФИО: <b>{full_name}</b>\n"
            "🌐 Язык: <b>{language_label}</b>\n\n"
            "Если допустили опечатку — нажмите «✏️ Изменить ФИО» "
            "или просто отправьте исправленное ФИО сообщением."
        ),
        "reg_name_confirmed_short": "✅ ФИО подтверждено: <b>{full_name}</b>",
        "reg_session_expired": "⚠️ Сессия регистрации устарела. Нажмите /start, чтобы начать заново.",
        "reg_admin_role_line": "\n👑 Вам назначены права <b>администратора</b> (доступна кнопка «{admin_btn}»).",
        "reg_completed": (
            "✅ Регистрация завершена, <b>{full_name}</b>!{role_line}\n\n"
            "🕘 Рабочий график: <b>{work_start} – {work_end}</b>.\n"
            "По умолчанию рабочий день засчитывается автоматически. Используйте кнопки меню ниже, "
            "чтобы отметить отпуск, больничный, удалёнку или выход из офиса."
        ),
        "lang_choose_prompt": "🌐 <b>Выберите язык интерфейса:</b>",
        "lang_updated": "✅ Язык изменён на <b>{language_label}</b>.",
        "lang_updated_toast": "Язык обновлён",

        # --- Отмена и общие ошибки ---
        "cancel_unregistered": "Действие отменено. Нажмите /start для регистрации.",
        "cancel_done": "❌ Ввод отменён.",
        "cancel_action": "❌ Действие отменено.",
        "register_first_alert": "Сначала зарегистрируйтесь через /start.",
        "help_text": (
            "📘 <b>Инструкция · Crowe TimeTrack</b>\n"
            "<i>Каждый рабочий день (Пн–Пт) учитывается автоматически. Отмечайте только события и отклонения:</i>\n\n"
            "🟢 <b>Присутствие и смена</b>\n"
            "• Нажмите «Присутствую», «Я ушёл» или «Я вернулся» на главном экране.\n\n"
            "👥 <b>Кто в офисе / Remote</b>\n"
            "• Нажмите «👥 Кто в офисе / Remote» или отправьте <code>/team</code> — видно, кто в офисе, а кто работает удалённо.\n\n"
            "🚪 <b>Выход из офиса</b>\n"
            "• Бот спросит: <i>«Вернёшься ли ты сегодня на работу?»</i>\n"
            "  💼 <b>По работе (вернусь)</b> — встречи, банк, госорганы. <b>0 ч вычета.</b>\n"
            "  👤 <b>По личным (вернусь)</b> — по возвращении нажмите «Я вернулся».\n"
            "  🏠 <b>Не вернусь → Удалённо</b> — остаток дня из дома, часы сохраняются.\n"
            "  ⏱ <b>Не вернусь → Отсутствую</b> — вычитается остаток рабочего дня.\n\n"
            "🏖 <b>Отпуск</b> · 🏥 <b>Больничный</b> · 🏠 <b>Удалёнка</b>\n"
            "• Выбирайте <b>Несколько дней</b>, <b>Период</b> или <b>Часть дня</b> (с — до).\n\n"
            "⚡ <b>Extra (Доп. часы)</b>\n"
            "• Фиксируйте переработки или выходной: дата, часы (или с — до) и задача.\n\n"
            "📅 <b>Календарь и 📝 Заметки</b>\n"
            "• Нажмите на любой день в календаре, чтобы посмотреть часы и добавить личную заметку.\n\n"
            "🤖 <b>Быстрый ассистент</b>\n"
            "• Просто напишите в чат или на главном экране: <i>«завтра удалёнка»</i>, <i>«вышел на 1 час»</i>, <i>«кто на удалёнке?»</i>.\n\n"
            "⚙️ <b>Команды:</b> /app · /team · /start · /status · /language · /help · /admin"
        ),
        "fallback_use_buttons": (
            "ℹ️ Все действия — отпуск, больничный, удалёнка и выходы из офиса — "
            "доступны в приложении TimeTrack по кнопке ниже, а также текстом прямо здесь (RU / RO / EN)."
        ),
        "assistant_chat_reply": "✨ {reply}",

        # --- Ошибки домена (Database) ---
        "err_day_already_started": "Рабочий день сегодня уже начат.",
        "err_start_day_first": "Сначала начните рабочий день (в офисе или удалённо).",
        "err_already_absent": "У вас уже зафиксирована активная отлучка.",
        "err_not_started_mode": "Вы ещё не отметились в офисе или на удалёнке.",
        "err_day_already_finished": "Рабочий день уже завершён.",
        "err_day_not_started_today": "Сегодня вы ещё не начинали рабочий день.",
        "err_no_active_absence": "Сейчас у вас нет активной отлучки.",
        "err_no_absence_to_close": "Не найдена активная отлучка для закрытия.",
        "err_shift_not_found": "Смена не найдена.",
        "err_shift_already_closed": "Смена уже закрыта.",
        "err_employee_no_open_absence": "У сотрудника нет открытой отлучки.",

        # --- Рабочий день: офис / удалёнка / опоздание ---
        "office_already": "🏢 Вы уже отмечены в офисе.",
        "office_switched": (
            "🏢 <b>Режим обновлён: вы приехали в офис в {hm}.</b>\n"
            "Предыдущий удалённый отрезок закрыт, оба сегмента учтены в рамках одного рабочего дня."
        ),
        "office_resumed": "🔄 <b>Рабочий день возобновлён в офисе с {hm}.</b>",
        "office_after_late": (
            "🏢 <b>Вы прибыли в офис в {hm}.</b>\n"
            "⏰ Интервал опоздания закрыт: <b>{start_hm} – {hm} ({late_dur} мин)</b>."
        ),
        "office_late": (
            "🏢 Доброе утро, <b>{full_name}</b>!\n"
            "Приход в офис зафиксирован в <b>{hm}</b>.\n"
            "⚠️ Зафиксировано опоздание: <b>{late_minutes} мин</b> "
            "(начало рабочего дня — {work_start})."
        ),
        "office_on_time": (
            "🏢 Доброе утро, <b>{full_name}</b>!\n"
            "Вы отметились в офисе в <b>{hm}</b>. Продуктивного дня!"
        ),
        "remote_already": "🏠 Вы уже отмечены на удалённой работе.",
        "remote_switched": (
            "🏠 <b>Режим обновлён: переход на дистанционную работу с {hm}.</b>\n"
            "Офисный отрезок закрыт, оба сегмента учтены в рамках одного рабочего дня."
        ),
        "remote_resumed": "🔄 <b>Рабочий день возобновлён удалённо с {hm}.</b>",
        "remote_late_closed": "\n⏰ Предупреждение об опоздании закрыто ({late_dur} мин).",
        "remote_started": (
            "🏠 <b>Удалённая работа начата в {hm}.</b>{extra}\n"
            "Если позже приедете в офис — просто нажмите «{office_switch_btn}»."
        ),
        "late_accepted": (
            "⏰ <b>Предупреждение об опоздании принято ({hm}).</b>\n"
            "Интервал опоздания отсчитывается от <b>{work_start}</b>.\n"
            "Как только будете в офисе — нажмите «{office_start_btn}»."
        ),

        # --- Отлучки / обед / возврат ---
        "leave_only_active": (
            "⚠️ Отметить отлучку можно только во время активной работы "
            "(когда вы в офисе или на удалёнке)."
        ),
        "leave_choose_reason": "🚪 <b>Выберите причину и формат отлучки:</b>",
        "leave_cancelled": "❌ Выбор отлучки отменён.",
        "lunch_started": (
            "🍽 <b>Обед начат в {hm}.</b>\n"
            "Стандартный перерыв ({free_minutes} мин) "
            "<b>не засчитывается</b> в время отсутствия."
        ),
        "absence_timer_hint": (
            "\n⏱ Планово: {expected_minutes} мин "
            "(напомню через {remind_at} мин, если забудете отметиться)."
        ),
        "absence_started": (
            "🚪 <b>Отлучка зафиксирована в {hm}.</b>\n"
            "Причина: <b>{reason}</b>{timer_hint}"
        ),
        "absence_return_hint": "Когда вернётесь, нажмите «{return_btn}».",
        "absence_recorded_toast": "Отлучка зафиксирована",
        "absence_reason_short_15": "Вышел на 15 мин",
        "absence_reason_lunch": "Обед",
        "absence_reason_personal_60": "Личные дела (1 час)",
        "absence_reason_personal": "Личные дела",
        "absence_reason_personal_dur": "Личные дела ({duration})",
        "absence_reason_work_trip": "Выезд по рабочим делам",
        "absence_prefix_work_trip": "Выезд по работе",
        "absence_prefix_personal": "Личные дела",
        "absence_late_notice_reason": "Опоздание (предупредил в {hm}, ~{expected} мин)",
        "absence_late_arrival_reason": "Опоздание (приход в {hm})",
        "personal_duration_prompt": "⏱ <b>На сколько ориентировочно отходите по личным делам?</b>",
        "no_timer": "без таймера",
        "personal_comment_prompt": (
            "✏️ Плановая длительность: <b>{dur_text}</b>.\n\n"
            "Напишите краткую причину/комментарий (например: <i>банк</i>, <i>врач</i>) "
            "или нажмите «{skip_btn}»:"
        ),
        "absence_started_with_comment": (
            "🚪 <b>Отлучка зафиксирована в {hm}.</b>\n"
            "Причина: <b>{reason}</b>\n\n"
            "Когда вернётесь, нажмите кнопку возврата ниже."
        ),
        "absence_not_found": "Запись об отлучке не найдена.",
        "absence_note_prompt": (
            "💬 Введите краткий комментарий к текущей отлучке "
            "(например: <i>встреча с клиентом</i> или <i>банк</i>):"
        ),
        "record_not_found": "⚠️ Запись не найдена.",
        "absence_not_found_warn": "⚠️ Запись об отлучке не найдена.",
        "absence_note_saved": "✅ Комментарий сохранён: <b>{reason}</b>",
        "return_place_office": "в офис",
        "return_place_remote": "к удалённой работе",
        "return_lunch_within": (
            "🍽 Обед в пределах бесплатного лимита ({free} мин) — "
            "в отсутствие <b>не засчитан</b>."
        ),
        "return_lunch_excess": (
            "🍽 Превышен лимит обеда ({free} мин): "
            "в время отсутствия засчитано <b>{excess} мин</b>."
        ),
        "return_lunch_msg": (
            "✅ <b>С возвращением {place}!</b>\n"
            "Интервал обеда: <b>{start_hm} – {end_hm}</b> ({duration}).\n"
            "{lunch_note}"
        ),
        "return_absence_msg": (
            "✅ <b>С возвращением {place}!</b>\n"
            "Интервал отлучки: <b>{start_hm} – {end_hm}</b> "
            "(<b>{duration}</b>, {reason})."
        ),

        # --- Завершение дня ---
        "finish_not_started": "ℹ️ Вы ещё не начинали рабочий день сегодня.",
        "finish_already": "ℹ️ Рабочий день сегодня уже завершён.",
        "finish_open_absence_warn": "\n⚠️ У вас сейчас открыта отлучка — она также будет закрыта текущим временем.",
        "finish_confirm_prompt": "🏁 <b>Завершить рабочий день сейчас?</b>{extra}",
        "finish_cancelled": "👍 Рабочий день продолжается.",
        "finish_completed": "🏁 <b>Рабочий день завершён в {hm}.</b> Хорошего отдыха!",
        "finish_completed_toast": "Рабочий день завершён",

        # --- Напоминания (main.py) ---
        "reminder_late": (
            "⏰ <b>Мягкое напоминание</b>\n\n"
            "Вы предупреждали об опоздании, с начала рабочего дня ({start_hm}) "
            "прошло уже <b>{elapsed} мин</b>.\n"
            "Если вы уже на месте, нажмите «{office_start_btn}»."
        ),
        "reminder_lunch": (
            "🍽 <b>Мягкое напоминание</b>\n\n"
            "Вы ушли на обед в <b>{start_hm}</b>, прошло уже <b>{elapsed} мин</b> "
            "(стандартный бесплатный лимит — {free} мин).\n"
            "Если вы уже вернулись, не забудьте нажать «{return_btn}»!"
        ),
        "reminder_absence": (
            "⏰ <b>Мягкое напоминание</b>\n\n"
            "Вы отметились «<b>{reason}</b>» в <b>{start_hm}</b>, "
            "прошло уже <b>{elapsed} мин</b>.\n"
            "Если вы уже на рабочем месте, нажмите кнопку «{return_btn}»."
        ),

        # --- Админ-панель ---
        "adm_only_msg": "⛔ Доступ к админ-панели разрешён только администраторам.",
        "adm_only_alert": "⛔ Недостаточно прав.",
        "adm_panel_text": (
            "📊 <b>Админ-панель учёта рабочего времени</b>\n\n"
            "🕘 График офиса: <b>{work_start} – {work_end}</b> ({timezone})\n"
            "🍽 Бесплатный лимит обеда: <b>{lunch_free} мин</b>\n\n"
            "Выберите нужный раздел:"
        ),
        "adm_updated_toast": "Обновлено",
        "adm_building_report_toast": "Формирую отчёт...",
        "adm_report_caption_day": "📊 Отчёт по учёту рабочего времени за {date}",
        "adm_report_caption_period": "📊 Отчёт по учёту рабочего времени за период {start} – {end}",
        "adm_report_period_prompt": (
            "📅 <b>Выгрузка отчёта за дату или период</b>\n\n"
            "Выберите готовый вариант или введите произвольный диапазон дат:"
        ),
        "adm_report_custom_prompt": (
            "✍️ Введите дату или период в одном из форматов:\n"
            "• Одна дата: <code>27.11.2026</code> или <code>2026-11-27</code>\n"
            "• Период: <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_unknown_period": "Неизвестный период.",
        "adm_date_parse_err": "Не удалось распознать дату: '{raw}'",
        "adm_date_order_err": "Дата начала периода не может быть позже даты окончания.",
        "adm_date_max_err": "Максимальный период для одного отчёта — 366 дней.",
        "adm_date_format_example": (
            "⚠️ {error}\n\n"
            "Пример правильного формата:\n"
            "• <code>27.11.2026</code>\n"
            "• <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_role_admin": "👑 Администратор",
        "adm_role_employee": "👤 Сотрудник",
        "adm_card_title": "👤 <b>Карточка сотрудника</b>",
        "adm_card_name": "ФИО: <b>{name}</b>",
        "adm_card_tg_id": "Telegram ID: <code>{tg_id}</code>",
        "adm_card_role": "Роль: {role}",
        "adm_card_lang": "Язык: {language}",
        "adm_card_status_today": "Статус сегодня: <b>{status}</b>",
        "adm_card_status_none": "Статус сегодня: ⚪ Не отмечался",
        "adm_card_open_shifts": "\n⚠️ <b>Открытые (незакрытые) смены:</b>",
        "adm_card_past_mark": " <i>(прошлая дата!)</i>",
        "adm_card_shift_line": "• {date}{mark} — статус: {status}",
        "adm_card_shift_abs": " (отлучка с {hm}: {reason})",
        "adm_card_no_open": "\n✅ Открытых / зависших смен нет.",
        "adm_users_empty": "👥 <b>Сотрудники</b>\n\nСписок пока пуст.",
        "adm_users_title": (
            "👥 <b>Управление сотрудниками (всего: {count})</b>\n\n"
            "Выберите сотрудника для просмотра карточки, редактирования ФИО, "
            "удаления или принудительного закрытия смены/отлучки:"
        ),
        "adm_users_short_title": "👥 <b>Управление сотрудниками (всего: {count})</b>",
        "adm_user_not_found": "Сотрудник не найден.",
        "adm_user_not_found_warn": "⚠️ Сотрудник не найден.",
        "adm_user_already_deleted": "Сотрудник уже удалён.",
        "adm_cannot_delete_self": "Нельзя удалить собственную учётную запись.",
        "adm_force_abs_emp_notify": "ℹ️ Администратор закрыл вашу активную отлучку ({reason}, {dur} мин).",
        "adm_force_abs_toast": "Отлучка принудительно закрыта",
        "adm_force_day_emp_notify": "ℹ️ Администратор закрыл вашу рабочую смену за {date} (время закрытия: {hm}).",
        "adm_force_day_toast": "Смена принудительно закрыта",
        "adm_rename_prompt": "✏️ Введите новые <b>Имя и Фамилию</b> для сотрудника <b>{name}</b>:",
        "adm_rename_invalid": "⚠️ Введите корректные Имя и Фамилию (от 3 до 100 символов):",
        "adm_rename_done": "✅ ФИО обновлено на <b>{name}</b>.",
        "adm_delete_confirm": (
            "🗑 <b>Удалить сотрудника {name}?</b>\n\n"
            "⚠️ Вместе с сотрудником будут безвозвратно удалены все его записи "
            "по рабочим дням и отлучкам."
        ),
        "adm_user_deleted": "✅ Сотрудник <b>{name}</b> удалён.",
        "adm_user_deleted_toast": "Сотрудник удалён",
        "adm_hanging_title": "⚠️ <b>Незакрытые смены и активные отлучки</b>\n",
        "adm_hanging_none": "✅ Зависших или открытых смен сейчас нет.",
        "adm_hanging_past_tag": " <b>[ПРОШЛАЯ ДАТА]</b>",
        "adm_hanging_today_tag": " [сегодня]",
        "adm_hanging_line": "• <b>{name}</b> — {date}{tag} (статус: {status})",
        "adm_hanging_abs": "\n   ↳ открыта отлучка с {hm}: {reason}",
        "adm_hanging_note": (
            "\n<i>При закрытии прошлой даты время окончания автоматически "
            "фиксируется по концу рабочего дня ({work_end}).</i>"
        ),
        "adm_hang_abs_closed_toast": "Отлучка закрыта",
        "adm_hang_day_closed_toast": "Смена закрыта",

        # --- Статусы и отчёты (reports.py) ---
        "status_office": "🏢 В офисе",
        "status_remote": "🏠 На дистанционке",
        "status_absent": "🚪 Отсутствует / Обед",
        "status_late_notice": "⏰ Предупредил об опоздании",
        "status_finished": "🏁 Завершил рабочий день",
        "abs_type_short_break": "Вышел на 15 мин",
        "abs_type_personal": "Личные дела",
        "abs_type_work_trip": "Выезд по работе",
        "abs_type_lunch": "Обед",
        "abs_type_late": "Опоздание",
        "mode_none": "Не отмечался",
        "mode_mixed_ro": "Смешанный (Дистанционка + Офис)",
        "mode_mixed_or": "Смешанный (Офис + Дистанционка)",
        "mode_office": "Офис",
        "mode_remote": "Дистанционная работа",
        "mode_late": "Опоздание (в пути)",
        "mode_not_started": "Не приступил",
        "end_now": "сейчас",
        "end_unclosed": "не закрыто",
        "dep_in_progress": "В процессе",
        "dep_unclosed": "Не закрыто",
        "min_unit": "мин",
        "lunch_over_limit": " [сверх {free} мин: +{excess} мин]",
        "late_short": " (опозд. {minutes} мин)",
        "office_since_short": " [офис с {hm}]",
        "remote_short_tag": "дист.: {duration}",
        "zero_min_remote": "0 мин (дист.: {duration})",
        "today_header": "📋 <b>Мой статус — {date}</b>",
        "today_employee": "👤 Сотрудник: <b>{name}</b>",
        "today_schedule": "🕘 График: {work_start} – {work_end}",
        "today_not_started": "Статус: ⚪ <b>Рабочий день ещё не начат</b>",
        "today_start_hint": "Нажмите «{office_btn}» или «{remote_btn}».",
        "today_cur_state": "Текущее состояние: {state}",
        "today_mode": "Режим дня: <b>{mode}</b>",
        "today_arrival": "Приход / старт: <b>{arrival}</b>",
        "today_departure": "Уход: <b>{departure}</b>",
        "today_lunch": "🍽 Обед: {lunch}",
        "today_lunch_none": "🍽 Обед: не брался",
        "today_absences_header": "\n🚪 <b>Интервалы отсутствия:</b>",
        "today_absences_none": "\n🚪 Отлучек за сегодня: нет",
        "today_total_absence": (
            "\n⏱ Суммарное отсутствие (без {free} мин обеда): "
            "<b>{duration} ({minutes} мин)</b>"
        ),
        "today_office_total": "🏢 Фактически в офисе: <b>{office}</b>",
        "badge_none": "⚪ Не отмечался",
        "badge_office_late": ", опоздание {minutes} мин",
        "badge_office": "🏢 <b>В офисе</b> (с {since}{extra})",
        "badge_remote": "🏠 <b>На дистанционке</b> (с {since})",
        "badge_late_with_reason": "⏰ <b>Опаздывает</b> ({reason})",
        "badge_late": "⏰ <b>Опаздывает</b>",
        "badge_lunch": "🍽 <b>На обеде</b> (вышел в {hm}, {elapsed} мин)",
        "badge_absent_detail": "🚪 <b>Отсутствует</b> (вышел в {hm}, {elapsed} мин — {reason})",
        "badge_absent": "🚪 <b>Отсутствует</b>",
        "badge_finished": "🏁 <b>Завершил день</b> ({start_hm} – {end_hm})",
        "live_header": (
            "👀 <b>Кто сейчас где — {date} ({now_hm})</b>\n"
            "Всего сотрудников: <b>{total}</b> | "
            "🏢 {c_office} | 🏠 {c_remote} | 🍽 {c_lunch} | 🚪 {c_absent} | "
            "⏰ {c_late} | 🏁 {c_finished} | ⚪ {c_none}\n"
        ),
        "live_sec_office": "🏢 В офисе",
        "live_sec_remote": "🏠 На дистанционке",
        "live_sec_lunch": "🍽 На обеде",
        "live_sec_absent": "🚪 Вышли / Отсутствуют",
        "live_sec_late": "⏰ Опаздывают",
        "live_sec_finished": "🏁 Завершили день",
        "live_sec_none": "⚪ Не отмечались",
        "live_no_users": "В базе пока нет зарегистрированных сотрудников.",
        "event_office": "Работа в офисе",
        "event_remote": "Удалённая работа",
        "lunch_within_note": "{comment} (в пределах бесплатного лимита {free} мин)",
        "lunch_over_note": "{comment} (превышение лимита {free} мин на {excess} мин)",
        "rep_title_day": "📊 <b>Сводка за {date}</b>",
        "rep_title_period": "📊 <b>Сводка за период {start} – {end}</b>",
        "rep_empty": "\nЗа выбранный период записей не найдено.",
        "rep_day_counts": (
            "Всего: <b>{total}</b> | Офис/смешанный: <b>{office}</b> | "
            "Дистанционка: <b>{remote}</b> | Не отмечались: <b>{missing}</b>\n"
        ),
        "rep_day_missing_row": "⚪ <b>{name}</b> — не отмечался",
        "rep_abs_some": "отсутствие {duration}",
        "rep_abs_none": "без отлучек",
        "rep_lunch_part": ", обед {minutes} мин",
        "rep_day_row": (
            "{icon} <b>{name}</b> ({mode})\n"
            "   ⏱ {arrival} – {departure} | "
            "В офисе: <b>{office}</b> | "
            "{abs_info}{lunch_info}"
        ),
        "rep_period_counts": (
            "Зафиксировано рабочих смен: <b>{shifts}</b> "
            "(сотрудников: <b>{users}</b>)\n"
        ),
        "rep_period_row": (
            "👤 <b>{name}</b> — смен: {days_total} "
            "(🏢 {days_office}, 🏠 {days_remote}, 🔄 {days_mixed})\n"
            "   В офисе: <b>{tot_office}</b> | "
            "Дист.: <b>{tot_remote}</b> | "
            "Отсутствие: <b>{tot_abs} ({tot_abs_min} мин)</b>"
        ),
        "rep_excel_footer": "\n📎 Полный отчёт прикреплён в Excel-файле ниже.",
        "xls_sheet_day": "Сводка за день",
        "xls_sheet_days": "Сводка по дням",
        "xls_sheet_log": "Детальный лог событий",
        "xls_sheet_totals": "Итоги за период",
        "xls_col_date": "Дата",
        "xls_col_name": "Имя Фамилия",
        "xls_col_mode": "Режим работы (Офис / Дистанционка)",
        "xls_col_arrival": "Время прихода",
        "xls_col_departure": "Время ухода",
        "xls_col_absences": "Интервалы отлучек (с ... до ...)",
        "xls_col_lunch": "Обед",
        "xls_col_total_abs": "Общее время отсутствия (мин)",
        "xls_col_office_total": "Итого в офисе",
        "xls_col_event_type": "Тип события",
        "xls_col_start": "Начало (HH:MM)",
        "xls_col_end": "Конец (HH:MM)",
        "xls_col_duration": "Длительность (мин)",
        "xls_col_comment": "Комментарий/Причина",
        "xls_col_total_shifts": "Всего смен",
        "xls_col_days_office": "Дней в офисе",
        "xls_col_days_remote": "Дней дистанционно",
        "xls_col_days_mixed": "Смешанных дней",
        "xls_col_late_min": "Опозданий (мин)",
        "xls_col_lunch_min": "Суммарный обед (мин)",
        "xls_col_abs_min": "Общее отсутствие (мин)",
        "xls_col_remote_total": "Итого на дистанционке",

        # --- Новая логика: Презумпция присутствия, 4 кнопки, календарь, выходы, Веб-Админка ---
        "btn_concediu": "🏖 Отпуск",
        "btn_medical": "🏥 Больничный",
        "btn_remote_mode": "🏠 Удалёнка",
        "btn_exit_office": "🚪 Выйти из офиса",
        "btn_exit_return": "✅ Вернулся в офис",

        "ibtn_scope_one_day": "📅 Один день",
        "ibtn_scope_period": "🗓 Период (С / По)",
        "ibtn_exit_business": "💼 По рабочим делам (часы не вычитаются)",
        "ibtn_exit_personal": "👤 По личным делам (вычет часов)",
        "ibtn_exit_personal_now": "⏱ Выхожу сейчас (отмечу возврат)",
        "ibtn_exit_personal_hours": "🕒 Указать длительность / часы",
        "ibtn_exit_dur_30": "30 мин",
        "ibtn_exit_dur_60": "1 час",
        "ibtn_exit_dur_90": "1.5 часа",
        "ibtn_exit_dur_120": "2 часа",
        "ibtn_exit_dur_180": "3 часа",
        "ibtn_exit_dur_custom": "✍️ Ввести вручную",
        "ibtn_cal_today": "Сегодня",
        "ibtn_cal_tomorrow": "Завтра",
        "ibtn_confirm_save": "✅ Сохранить",
        "ibtn_web_admin_link": "🌐 Открыть Веб-Админку (редактирование и Excel)",
        "ibtn_web_admin_short": "🌐 Веб-Админка",
        "ibtn_adm_export_brief": "📄 Краткий отчёт (Табель для подписи)",
        "ibtn_adm_export_detailed": "📊 Расширенный отчёт (Почасовой)",
        "ibtn_adm_period_day": "📆 За 1 день (сегодня / дата)",
        "ibtn_adm_period_range": "🗓 За диапазон дат",
        "ibtn_adm_period_month": "📅 За весь месяц",

        "leave_title_concediu": "🏖 Отпуск",
        "leave_title_medical": "🏥 Больничный",
        "leave_title_remote": "🏠 Удалённая работа",
        "leave_choose_scope": "<b>{title}</b>\n\nВыберите формат — один день или период:",
        "leave_pick_single_date": "<b>{title}</b>\n\n📅 Выберите дату в календаре:",
        "leave_pick_start_date": "<b>{title}</b>\n\n📅 Выберите <b>дату начала («С»)</b>:",
        "leave_pick_end_date": (
            "<b>{title}</b>\n\n"
            "Дата начала («С»): <b>{start}</b>\n"
            "📅 Теперь выберите <b>дату окончания («По»)</b>:"
        ),
        "leave_confirm_prompt": (
            "🔎 <b>Подтвердите запись:</b>\n\n"
            "📌 Тип: <b>{title}</b>\n"
            "📅 Даты: <b>{dates_label}</b> ({days_count} дн.)\n\n"
            "Нажмите «✅ Сохранить» или отправьте комментарий сообщением."
        ),
        "leave_saved": (
            "✅ <b>Запись сохранена!</b>\n\n"
            "📌 {title}\n"
            "📅 Период: <b>{dates_label}</b> ({days_count} дн.){comment_line}"
        ),
        "cal_end_before_start": "⚠️ Дата окончания не может быть раньше даты начала ({start}).",
        "err_invalid_date_range": "Дата окончания не может быть раньше даты начала.",
        "err_date_range_too_long": "Слишком большой диапазон дат (максимум 95 дней).",
        "err_already_exit_open": "У вас уже есть открытый выход из офиса. Сначала нажмите «✅ Вернулся в офис».",
        "err_no_open_exit": "Сейчас у вас нет открытого выхода из офиса.",
        "err_comment_required": "Комментарий обязателен — укажите причину или детали (минимум 2 символа).",
        "leave_comment_required_prompt": "\n\n✍️ <b>Обязательно напишите комментарий</b> (причину / детали) сообщением, чтобы сохранить заявку:",
        "exit_comment_required_prompt": "✍️ <b>Обязательно напишите комментарий</b> (причину выхода / куда направляетесь), чтобы сохранить запись:",

        "bc_morning_text": (
            "🕘 <b>Мы начинаем отсчёт с {work_start}.</b>\n"
            "{name}, ты на месте или немного опаздываешь?"
        ),
        "bc_morning_btn_office": "✅ На месте",
        "bc_morning_btn_late": "⏰ Опаздываю",
        "bc_morning_btn_remote": "🏠 Удалённо",
        "bc_morning_office_done": (
            "✅ <b>Статус обновлён: «На месте».</b>\n"
            "Отсчёт рабочего времени продолжается с <b>{hm}</b>. Продуктивного дня!"
        ),
        "bc_morning_remote_done": "🏠 <b>Отлично, отметили удалённую работу на сегодня ({date}).</b>\nПродуктивного дня!",
        "bc_morning_remote_comment": "Утренняя отметка: удалённо",
        "bc_morning_late_eta_prompt": (
            "⏰ <b>Статус зафиксирован: «Немного опаздывает».</b>\n"
            "Напиши, примерно во сколько будешь на месте (например, <code>09:30</code>, <code>9.45</code> или <code>+20</code>), либо выбери вариант ниже:"
        ),
        "bc_morning_late_saved": (
            "⏰ <b>Статус: «Немного опаздывает» (~{eta}).</b>\n"
            "Когда придёшь, нажми «✅ Я уже на месте» или скорректируй фактическое время старта."
        ),
        "bc_late_btn_arrived_now": "✅ Я уже на месте",
        "bc_late_btn_adjust_time": "✏️ Указать фактическое время старта",
        "bc_late_adjust_prompt": (
            "✏️ Введи фактическое время старта работы (например, <code>09:25</code> или <code>9.40</code>):"
        ),
        "bc_late_actual_saved": (
            "✅ <b>Фактическое время старта сохранено: {hm}.</b>\n"
            "Статус в отчёте: «Немного опаздывает»."
        ),
        "bc_late_time_invalid": (
            "⚠️ Не удалось распознать время. Введите в формате <code>09:30</code>, <code>9.45</code> или <code>+20</code>."
        ),
        "checkin_status_auto": "В работе (авто)",
        "checkin_status_on_time": "На месте",
        "checkin_status_late": "Немного опаздывает",

        "bc_evening_text": (
            "🌇 <b>{name}, рабочий день закончился ({work_end}).</b>\n"
            "Вы заканчиваете или хотите взять Extra-часы?"
        ),
        "bc_evening_btn_finish": "🏁 Заканчиваю день",
        "bc_evening_btn_extra": "⚡ Да, беру Extra",
        "bc_evening_finish_done": "🏁 <b>Рабочий день завершён ({hm}).</b>\nХорошего вечера!",
        "bc_evening_extra_started": (
            "⚡ <b>Учёт Extra-часов запущен с {start_hm}.</b>\n"
            "Я буду уточнять каждый час (следующее сообщение около {next_hm}).\n"
            "Когда закончите — нажмите кнопку ниже."
        ),

        "bc_extra_hourly_text": (
            "⏱ <b>Уточнение по Extra-часам ({now_hm})</b>\n"
            "Вы начали Extra в <b>{start_hm}</b> (прошло: <b>{elapsed} ч</b>).\n"
            "Вы ещё продолжаете работать?"
        ),
        "bc_extra_btn_continue": "⚡ Продолжаю (+1 ч)",
        "bc_extra_btn_finish": "🏁 Завершить и сохранить Extra",
        "bc_extra_continued": (
            "⚡ <b>Продолжаем учёт Extra (с {start_hm}).</b>\n"
            "Уточню снова около <b>{next_hm}</b>."
        ),
        "bc_extra_finish_comment_prompt": (
            "🏁 <b>Завершение Extra-часов</b>\n"
            "Интервал: <b>{start_hm} – {end_hm}</b> ({hours} ч)\n\n"
            "✍️ <b>Обязательно напишите комментарий</b> (какую задачу выполняли), чтобы сохранить Extra-часы:"
        ),
        "bc_extra_saved_done": (
            "✅ <b>Extra-часы сохранены!</b>\n"
            "📅 {date} · <b>{start_hm} – {end_hm}</b> ({hours} ч)\n"
            "💬 {comment}\n"
            "🏁 Рабочий день завершён."
        ),
        "bc_extra_already_closed": "Эта сессия Extra-часов уже завершена.",

        "exit_choose_reason": (
            "🚪 <b>Выход из офиса</b>\n\n"
            "Выберите причину:\n"
            "• <b>По рабочим делам</b> — фиксируется в журнале, полный рабочий день ({hours} ч) сохраняется.\n"
            "• <b>По личным делам</b> — время отсутствия вычитается из рабочего дня."
        ),
        "exit_business_prompt": (
            "💼 <b>Выход по рабочим делам</b>\n\n"
            "✍️ <b>Обязательно напишите комментарий</b> (куда / к кому / какая встреча).\n"
            "<i>Часы рабочего дня не вычитаются.</i>"
        ),
        "exit_personal_now_prompt": (
            "👤 <b>Выход по личным делам</b>\n\n"
            "✍️ <b>Обязательно напишите комментарий</b> (например: <i>банк</i>, <i>врач</i>).\n"
            "<i>Время отсутствия будет вычтено из рабочего дня после возврата.</i>"
        ),
        "exit_business_saved": (
            "💼 <b>Выход по рабочим делам зафиксирован ({hm}).</b>{comment_line}\n"
            "✅ Рабочий день остаётся полным ({hours} ч)."
        ),
        "exit_personal_mode_prompt": (
            "👤 <b>Выход по личным делам</b>\n\n"
            "Выберите, как зафиксировать время (эти часы будут вычтены из {hours} ч):"
        ),
        "exit_personal_duration_prompt": (
            "🕒 <b>На сколько вы выходите / отсутствуете по личным делам?</b>\n"
            "Выберите вариант или введите часы вручную (например: <code>1.5</code>, <code>2</code> или <code>14:00-15:30</code>):"
        ),
        "exit_personal_custom_prompt": (
            "✍️ Введите длительность в часах (например: <code>1.5</code> или <code>2</code>), "
            "в минутах (например: <code>45м</code>) или интервал (<code>14:00-15:30</code>):"
        ),
        "exit_personal_invalid_input": (
            "⚠️ Не понял формат. Введите, например: <code>1.5</code> (часа), <code>45м</code> или <code>14:00-15:30</code>:"
        ),
        "exit_personal_now_saved": (
            "👤 <b>Личный выход начат в {hm}.</b>{comment_line}\n"
            "Когда вернётесь — нажмите <b>«✅ Вернулся в офис»</b>, чтобы зафиксировать точный вычет."
        ),
        "exit_personal_logged": (
            "👤 <b>Личный выход зафиксирован ({date}).</b>\n"
            "⏱ Вычет: <b>{deducted}</b>{comment_line}\n"
            "📊 Итого за день: <b>{net_hours} ч</b> (из {std_hours} ч)."
        ),
        "exit_returned_msg": (
            "✅ <b>Возврат в офис зафиксирован ({start_hm} – {end_hm}).</b>\n"
            "⏱ Длительность: <b>{duration}</b>\n"
            "{deduction_note}"
        ),
        "exit_return_deducted": "➖ Вычтено из рабочего дня. Итого сегодня: <b>{net_hours} ч</b>.",
        "exit_return_not_deducted": "💼 По рабочим делам — часы не вычитаются (полный день {std_hours} ч).",
        "exit_reminder_text": (
            "⏰ <b>Напоминание:</b> вы отметили выход из офиса ({reason}) в {start_hm} "
            "(прошло ~{elapsed} мин). Если вы уже вернулись — нажмите «✅ Вернулся в офис»."
        ),

        "ts_status_present": "Присутствует",
        "ts_status_remote": "Удалёнка",
        "ts_status_concediu": "Отпуск",
        "ts_status_medical": "Больничный",
        "ts_status_absent": "Отсутствие",
        "ts_status_day_off": "Выходной",
        "ts_status_no_data": "Нет данных",
        "ts_code_present": "Я",
        "ts_code_remote": "У",
        "ts_code_concediu": "О",
        "ts_code_medical": "Б",
        "ts_code_absent": "Н",
        "ts_code_day_off": "В",
        "ts_code_no_data": "—",

        "reg_duplicate_single": (
            "🔎 <b>Похожий профиль уже есть в базе данных!</b>\n\n"
            "👤 <b>{full_name}</b> (в базе с {reg_date})\n\n"
            "<b>Вы уже есть в базе данных — это вы?</b>\n"
            "• Нажмите <b>«Да, это я»</b>, чтобы войти в уже существующий профиль.\n"
            "• Или нажмите <b>«Нет, создать новый профиль»</b>, чтобы создать отдельную запись с именем <b>{entered_name}</b>."
        ),
        "reg_duplicate_multi": (
            "🔎 <b>В базе данных найдены похожие профили!</b>\n\n"
            "Вы ввели: <b>{entered_name}</b>\n\n"
            "<b>Вы уже есть в базе данных?</b> Выберите свой профиль ниже, чтобы войти в него, "
            "или создайте новый профиль с таким же именем:"
        ),
        "ibtn_reg_claim_yes": "✅ Да, это я — {name}",
        "ibtn_reg_claim_no": "🆕 Нет, создать новый профиль",
        "reg_claimed_completed": (
            "✅ <b>Вы вошли в уже существующий профиль!</b>\n\n"
            "👤 Профиль: <b>{full_name}</b>\n"
            "📅 В учёте с: <b>{reg_date}</b>{role_line}\n"
            "🕒 График: <b>{work_start} – {work_end}</b>.\n\n"
            "Все ваши записи и табель сохранены. Вы можете пользоваться меню ниже."
        ),
        "reg_claim_unavailable": "⚠️ Этот профиль уже занят или удалён. Создайте новый профиль или введите ФИО заново.",

        "ibtn_adm_add_user": "➕ Добавить сотрудника",
        "ibtn_adm_add_today": "📅 С сегодняшнего дня ({date})",
        "adm_add_user_prompt": (
            "➕ <b>Добавление нового сотрудника</b>\n\n"
            "Отправьте <b>Имя и Фамилию</b> сотрудника (например: <code>Иван Попеску</code>).\n\n"
            "<i>Когда сотрудник позже зарегистрируется в боте под этим именем или фамилией, "
            "бот спросит, его ли это профиль, и подключит его к этой карточке.</i>"
        ),
        "adm_add_user_date_prompt": (
            "📅 <b>С какой даты вести учёт и отчёты для «{full_name}»?</b>\n\n"
            "Нажмите кнопку ниже для сегодняшней даты или введите дату в формате <code>ДД.ММ.ГГГГ</code> "
            "(например, <code>12.05.2026</code>):"
        ),
        "adm_add_user_invalid_date": "⚠️ Неверный формат даты. Введите дату в формате <code>ДД.ММ.ГГГГ</code> (например, <code>12.05.2026</code>):",
        "adm_add_user_created": (
            "✅ <b>Сотрудник добавлен в базу данных!</b>\n\n"
            "👤 ФИО: <b>{full_name}</b>\n"
            "📅 В учёте с: <b>{reg_date}</b>\n"
            "📱 Telegram: <i>ожидает входа сотрудника</i>\n\n"
            "Отчёты для него будут строиться с <b>{reg_date}</b>. "
            "Когда сотрудник зайдёт в бот и введёт это имя или фамилию, система предложит войти в этот профиль."
        ),
        "adm_card_unlinked": "⏳ Не привязан (ожидает входа)",
        "adm_card_reg_date": "📅 В учёте с: <b>{date}</b>",

        "ibtn_user_checkout": "🏁 Я ушёл (завершить день)",
        "ibtn_user_restore_presence": "✅ Я ещё на работе (вернуть)",
        "user_checkout_done": "🏁 Уход зафиксирован в <b>{hm}</b>. Хорошего отдыха!",
        "user_presence_restored": "✅ Присутствие на рабочем месте восстановлено.",

        "ibtn_adm_clear_all": "🧹 Убрать присутствие у всех",
        "ibtn_adm_clear_one": "👤 Убрать у сотрудника",
        "ibtn_adm_autoclear": "⏰ Авто-сброс присутствия",
        "ibtn_adm_clear_all_yes": "✅ Да, убрать у всех",
        "adm_clear_all_confirm": (
            "🧹 <b>Убрать присутствие у всех сотрудников?</b>\n\n"
            "Сейчас активных на месте / на связи: <b>{count}</b>.\n"
            "Для всех них будет зафиксирован уход в <b>{hm}</b> (отработанные часы дня сохраняются).\n"
            "Те, кто уже отметил уход ранее, останутся со своим временем."
        ),
        "adm_clear_all_done": "✅ Присутствие снято у <b>{count}</b> сотр. (уход: <b>{hm}</b>).",
        "adm_clear_all_none": "ℹ️ Сейчас никто не числится активным в офисе / на удалёнке.",
        "adm_clear_one_title": (
            "👤 <b>Убрать присутствие у сотрудника</b>\n\n"
            "Выберите сотрудника, который ушёл и забыл отметить уход ({count} активных):"
        ),
        "adm_clear_one_empty": "ℹ️ Сейчас нет сотрудников с активным присутствием.",
        "adm_clear_one_done": "✅ У сотрудника <b>{name}</b> снято присутствие (уход: <b>{hm}</b>).",
        "adm_restore_one_done": "✅ Присутствие сотрудника <b>{name}</b> восстановлено.",
        "ibtn_adm_card_clear_presence": "🚪 Убрать присутствие сегодня",
        "ibtn_adm_card_restore_presence": "↩️ Вернуть в офис сегодня",

        "adm_autoclear_title": (
            "⏰ <b>Автоматическое снятие присутствия</b>\n\n"
            "Статус: <b>{status}</b>\n"
            "Время ежедневного сброса: <b>{time}</b> ({tz})\n\n"
            "Каждый день в <b>{time}</b> система автоматически снимает присутствие у тех, кто забыл отметить уход.\n"
            "<i>Сотрудники, работающие после 18:00 и отметившие уход сами, сохраняют своё точное время.</i>"
        ),
        "adm_autoclear_on": "🟢 Включено",
        "adm_autoclear_off": "⚪ Выключено",
        "ibtn_adm_ac_disable": "⏸ Выключить авто-сброс",
        "ibtn_adm_ac_enable": "▶️ Включить авто-сброс",
        "ibtn_adm_ac_custom": "⌨️ Другое время (ЧЧ:ММ)",
        "adm_autoclear_enter_time": (
            "⌨️ Введите ежедневное время авто-снятия присутствия в формате <b>ЧЧ:ММ</b>\n"
            "Например: <code>21:30</code>, <code>22:00</code> или <code>23:00</code>:"
        ),
        "adm_autoclear_invalid_time": "⚠️ Неверный формат времени. Введите <b>ЧЧ:ММ</b> (например, <code>22:00</code>):",
        "adm_autoclear_saved": "✅ Авто-сброс обновлён: <b>{status}</b> · <b>{time}</b>.",
        "adm_autoclear_scope_all": "👥 Все сотрудники",
        "adm_autoclear_scope_sel": "👤 Выбранные ({count})",
        "adm_autoclear_scope_line": "Охват: <b>{scope}</b>",
        "ibtn_adm_ac_scope_all": "👥 Все сотрудники",
        "ibtn_adm_ac_scope_sel": "👤 Выбранные ({count})",
        "ibtn_adm_ac_pick_users": "📋 Выбрать сотрудников ({count})",
        "adm_autoclear_users_title": "📋 <b>Сотрудники для авто-сброса</b>\nВыбрано: <b>{count}</b>\n\nНажмите на сотрудника, чтобы включить или исключить его:",
        "adm_autoclear_back": "⬅️ Назад к авто-сбросу",

        "summary_presumption_header": "📋 <b>Мой статус за {date}</b>",
        "summary_presumption_body": (
            "👤 <b>{full_name}</b>\n"
            "📌 Статус: <b>{status_label}</b>{default_hint}\n"
            "⏱ Засчитано часов: <b>{worked_hours} ч</b> (норма {std_hours} ч){deducted_line}"
        ),
        "summary_default_hint": " <i>(автоматически по умолчанию)</i>",
        "summary_deducted_line": "\n➖ Вычет (личные выходы): <b>{deducted}</b>",
        "summary_exits_heading": "\n\n<b>Выходы из офиса сегодня:</b>",
        "summary_upcoming_leaves": "\n\n<b>Запланированные / недавние записи:</b>",

        "adm_web_link_msg": (
            "🌐 <b>Веб-Админка табеля и отчётов</b>\n\n"
            "Откройте панель по кнопке ниже (в Telegram или в браузере на ПК) — "
            "там можно вручную редактировать статусы и часы любого сотрудника за любой день "
            "и скачивать Краткий (Табель) и Расширенный (Почасовой) отчёты в Excel.\n\n"
            "🔒 <i>Персональная ссылка действительна 24 часа.</i>"
        ),
        "adm_web_not_configured": (
            "⚠️ <b>Веб-Админка ещё не привязана к HTTPS-адресу.</b>\n\n"
            "На <b>Bot-Hosting.net</b> откройте <b>Domains → Activate → Open</b> (бот сам определит адрес) "
            "или отправьте команду:\n"
            "<code>/seturl https://ваш-бот.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_usage": (
            "🌐 <b>Привязка публичного HTTPS-адреса</b>\n\n"
            "Текущий адрес: <code>{current}</code>\n\n"
            "Чтобы подключить Приложение (/app) и Веб-Админку (/admin), отправьте:\n"
            "<code>/seturl https://ваш-бот.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_invalid": (
            "⚠️ Укажите корректный HTTPS-адрес, например:\n"
            "<code>/seturl https://ваш-бот.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_saved": (
            "✅ <b>Публичный адрес сохранён!</b>\n\n"
            "📱 Приложение: <code>{app_url}</code>\n"
            "📊 Веб-Админка: <code>{admin_url}</code>\n\n"
            "Синяя кнопка меню «📱 Приложение» и /admin теперь активны!"
        ),
        "adm_choose_report_format": "📥 <b>Выберите тип отчёта:</b>\n\n• <b>Краткий (Табель)</b> — матрица по дням со статусами и колонкой подписи для печати.\n• <b>Расширенный</b> — точные часы, приход/уход, выходы, отпуска и постраничные таблицы по месяцам и дням.",
        "adm_choose_file_type": "📥 <b>{format_title}</b>\n\nВыберите формат файла (все отчёты формируются на румынском языке — <b>RO</b>):",
        "ibtn_adm_file_xlsx": "📊 Excel (.xlsx) — RO",
        "ibtn_adm_file_html": "🌐 HTML (.html) — RO",
        "ibtn_adm_period_year": "🗓 За весь год",
        "adm_choose_report_period": "📅 <b>{format_title}</b>\n\nВыберите период выгрузки:",
        "adm_enter_custom_period": (
            "✍️ Введите дату, месяц, год или период:\n"
            "• Один день: <code>2026-12-07</code> или <code>07.12.2026</code>\n"
            "• Диапазон: <code>01.12.2026 - 15.12.2026</code>\n"
            "• Весь месяц: <code>2026-12</code> или <code>12.2026</code>\n"
            "• Весь год: <code>2026</code>"
        ),
        "reg_choose_dept": (
            "🏢 <b>Шаг 2 из 3 — Департамент</b>\n\n"
            "Сотрудник: <b>{full_name}</b>\n"
            "Выберите ваш департамент из списка ниже (ручной ввод отключён):"
        ),
        "reg_choose_pos": (
            "💼 <b>Шаг 3 из 3 — Должность</b>\n\n"
            "Сотрудник: <b>{full_name}</b>\n"
            "Департамент: <b>{department}</b>\n"
            "Выберите вашу должность из списка:"
        ),
        "reg_confirm_full": (
            "📋 <b>Проверьте данные регистрации:</b>\n\n"
            "👤 ФИО: <b>{full_name}</b>\n"
            "🏢 Департамент: <b>{department}</b>\n"
            "💼 Должность: <b>{position}</b>\n"
            "🌐 Язык: <b>{language_label}</b>\n\n"
            "Всё верно?"
        ),
        "reg_pick_from_list_hint": "⚠️ Пожалуйста, выберите значение кнопкой из списка ниже (свободный текст отключён).",
        "ibtn_reg_change_dept": "🏢 Изменить отдел",
        "ibtn_reg_change_pos": "💼 Изменить должность",
        "err_invalid_dept_pos": "Выберите корректный департамент и должность из списка.",
        "exit_will_return_prompt": (
            "🚪 <b>Выход из офиса</b>\n\n"
            "<b>Вернёшься ли ты сегодня на работу?</b>\n"
            "• <b>Да</b> — временный выход (по возвращении нажмёшь «Я вернулся»).\n"
            "• <b>Нет</b> — остаток дня удалённо или отсутствие до конца дня."
        ),
        "ibtn_exit_return_yes": "✅ Да, вернусь сегодня",
        "ibtn_exit_return_no": "🏠 Нет, не вернусь в офис",
        "exit_no_return_choice_prompt": (
            "🚪 <b>Выход без возврата в офис</b>\n\n"
            "Как зафиксировать остаток рабочего дня с <b>{hm}</b> до <b>{work_end}</b>?"
        ),
        "ibtn_exit_remote_rest": "🏠 Остаток дня работаю удалённо",
        "ibtn_exit_absent_rest": "➖ Отсутствую до конца дня (вычет часов)",
        "exit_remote_rest_saved": (
            "🏠 <b>Зафиксировано: с {hm} до {work_end} — удалённо.</b>\n"
            "Полный рабочий день сохранён без вычета часов."
        ),
        "exit_absent_rest_saved": (
            "🚪 <b>Зафиксирован уход в {hm} без возврата.</b>\n"
            "➖ Вычтено до конца дня: <b>{deducted}</b>. Учтено за день: <b>{net_hours} ч</b>."
        ),
        "leave_title_absent": "🚫 Отсутствие",
        "extra_title": "⚡ Доп. часы (Extra)",
    },
    "en": {
        # --- Reply buttons ---
        "btn_office_start": "🏢 In Office (Start Day)",
        "btn_office_switch": "🏢 Arrived at Office",
        "btn_remote_start": "🏠 Remote Work",
        "btn_remote_switch": "🏠 Switch to Remote",
        "btn_late_15": "⏰ Late by 15 min",
        "btn_leave": "🚪 Step Out / Break",
        "btn_return_office": "✅ Back in Office",
        "btn_return_remote": "✅ Back to Work",
        "btn_finish_day": "🏁 Finish Workday",
        "btn_resume_office": "🏢 Resume (Office)",
        "btn_resume_remote": "🏠 Resume (Remote)",
        "btn_my_status": "📋 My Status",
        "btn_language": "🌐 Language",
        "btn_admin_panel": "📊 Admin Panel",
        "btn_open_webapp": "✨ Open App",
        "ibtn_open_webapp": "✨ Open App",
        "ibtn_team_presence": "👥 Who's in Office / Remote",
        "ibtn_team_filter_all": "All ({n})",
        "ibtn_team_filter_office": "🏢 Office ({n})",
        "ibtn_team_filter_remote": "🏠 Remote ({n})",
        "ibtn_team_refresh": "🔄 Refresh",
        "ibtn_team_back_menu": "⬅️ Menu",
        "team_updated_toast": "List updated",
        "webapp_menu_btn": "📱 App",
        "webapp_open_prompt": (
            "✨ <b>Work Time Tracking App</b>\n\n"
            "Tap the button below to open your interactive calendar and log vacation, "
            "sick leave, remote work, or office exits."
        ),
        "webapp_not_configured": (
            "⚠️ <b>The App is not linked to an HTTPS URL yet.</b>\n\n"
            "Enable it in 10 seconds:\n"
            "1️⃣ On <b>Bot-Hosting.net</b>, go to <b>Domains → Activate → Open</b> "
            "(opening it once lets the bot auto-detect your domain!).\n"
            "2️⃣ Or an admin can send right here in chat:\n"
            "<code>/seturl https://your-bot.apps.bot-hosting.cloud</code>"
        ),

        # --- Inline buttons: registration / language / common ---
        "ibtn_reg_confirm": "✅ Confirm",
        "ibtn_reg_edit_name": "✏️ Edit Name",
        "ibtn_change_lang": "🌐 Change Language",
        "ibtn_cancel": "❌ Cancel",
        "ibtn_back": "⬅️ Back",

        # --- Inline buttons: absences & finish ---
        "ibtn_abs_short_15": "⏱ Stepping out for 15 min",
        "ibtn_abs_lunch": "🍽 Lunch ({minutes} min — not counted as absence)",
        "ibtn_abs_personal_60": "👤 Personal errands (1 hour)",
        "ibtn_abs_personal_custom": "✏️ Personal errands (custom)",
        "ibtn_abs_work_trip": "🚗 Work trip / Off-site",
        "ibtn_dur_30": "30 min",
        "ibtn_dur_60": "1 hour",
        "ibtn_dur_120": "2 hours",
        "ibtn_dur_none": "🕒 No timer (until return)",
        "ibtn_skip_comment": "➡️ Skip comment",
        "ibtn_add_note": "💬 Add comment / location",
        "ibtn_finish_confirm": "✅ Yes, finish workday",

        # --- Inline buttons: admin ---
        "ibtn_adm_live": "👀 Who is Where (Live Status)",
        "ibtn_adm_report_today": "📥 Today's Report (Excel + Summary)",
        "ibtn_adm_report_period": "📅 Report by Date / Period",
        "ibtn_adm_users": "👥 Manage Employees",
        "ibtn_adm_hanging": "⚠️ Open Shifts & Absences",
        "ibtn_adm_refresh": "🔄 Refresh",
        "ibtn_adm_menu": "⬅️ Admin Panel",
        "ibtn_adm_yesterday": "📆 Yesterday",
        "ibtn_adm_week": "📅 Current Week",
        "ibtn_adm_month": "🗓 Current Month",
        "ibtn_adm_custom": "✍️ Enter Date / Period",
        "ibtn_adm_prev": "◀️ Prev",
        "ibtn_adm_next": "Next ▶️",
        "ibtn_adm_close_abs": "🔓 Close absence ({date})",
        "ibtn_adm_close_day": "🛑 Close shift ({date})",
        "ibtn_adm_rename": "✏️ Edit Full Name",
        "ibtn_adm_delete": "🗑 Delete Employee",
        "ibtn_adm_back_users": "⬅️ Back to Employees",
        "ibtn_adm_del_yes": "✅ Yes, delete permanently",
        "ibtn_adm_hang_abs": "🔓 Absence: {name} ({date})",
        "ibtn_adm_hang_day": "🛑 Shift: {name} ({date})",

        # --- Registration & language ---
        "reg_choose_language": (
            "👋 Добро пожаловать! / Welcome! / Bine ați venit!\n\n"
            "🌐 Выберите язык / Choose language / Alegeți limba:"
        ),
        "reg_unregistered_choose_language": (
            "👋 Вы ещё не зарегистрированы / You are not registered yet / Nu sunteți înregistrat încă.\n\n"
            "🌐 Выберите язык для регистрации / Choose your language / Alegeți limba:"
        ),
        "reg_enter_name": (
            "👋 Welcome to the Attendance Tracking Bot!\n\n"
            "🕘 Standard schedule: <b>{work_start} – {work_end}</b> ({timezone}).\n\n"
            "Please enter your <b>real First and Last Name</b> only — letters only, no nicknames, digits, or @handles "
            "(e.g.: <i>John Smith</i>):"
        ),
        "reg_edit_name_prompt": (
            "✏️ Enter your corrected <b>real First and Last Name</b> — letters only, no nicknames "
            "(e.g.: <i>John Smith</i>):"
        ),
        "reg_invalid_name": (
            "⚠️ Please enter your <b>real First and Last Name</b> separated by a space — "
            "no nicknames, numbers, symbols, or @handles (e.g.: <i>John Smith</i>):"
        ),
        "reg_confirm_name": (
            "🔎 <b>Please check your details:</b>\n\n"
            "👤 Full Name: <b>{full_name}</b>\n"
            "🌐 Language: <b>{language_label}</b>\n\n"
            "If there is a typo, tap «✏️ Edit Name» "
            "or simply send the corrected name as a message."
        ),
        "reg_name_confirmed_short": "✅ Full name confirmed: <b>{full_name}</b>",
        "reg_session_expired": "⚠️ Registration session expired. Press /start to begin again.",
        "reg_admin_role_line": "\n👑 You have been granted <b>admin</b> rights («{admin_btn}» button is available).",
        "reg_completed": (
            "✅ Registration completed, <b>{full_name}</b>!{role_line}\n\n"
            "🕘 Work schedule: <b>{work_start} – {work_end}</b>.\n"
            "Full workdays are credited automatically by default. Use the buttons below "
            "to log vacation, sick leave, remote work, or office exits."
        ),
        "lang_choose_prompt": "🌐 <b>Choose your interface language:</b>",
        "lang_updated": "✅ Language changed to <b>{language_label}</b>.",
        "lang_updated_toast": "Language updated",

        # --- Cancel & general errors ---
        "cancel_unregistered": "Action cancelled. Press /start to register.",
        "cancel_done": "❌ Input cancelled.",
        "cancel_action": "❌ Action cancelled.",
        "register_first_alert": "Please register first using /start.",
        "help_text": (
            "📘 <b>Guide · Crowe TimeTrack</b>\n"
            "<i>Workdays (Mon–Fri) are tracked automatically. Log only changes or exceptions:</i>\n\n"
            "🟢 <b>Daily Presence</b>\n"
            "• Tap «Present», «Left work», or «Back at work» right on the Home screen.\n\n"
            "👥 <b>Who's in Office / Remote</b>\n"
            "• Tap «👥 Who's in Office / Remote» or send <code>/team</code> to see who is in the office or working remotely.\n\n"
            "🚪 <b>Stepping Out of Office</b>\n"
            "• First answer: <i>«Will you return to work today?»</i>\n"
            "  💼 <b>Business (returning)</b> — client/bank visits. <b>0h deducted.</b>\n"
            "  👤 <b>Personal (returning)</b> — tap «I'm back» upon return.\n"
            "  🏠 <b>Not returning → Remote</b> — rest of day from home, full hours kept.\n"
            "  ⏱ <b>Not returning → Absent</b> — remaining workday hours are deducted.\n\n"
            "🏖 <b>Vacation</b> · 🏥 <b>Sick Leave</b> · 🏠 <b>Remote</b>\n"
            "• Choose <b>Multiple days</b>, <b>Date range</b>, or <b>Part of day</b> (from–to).\n\n"
            "⚡ <b>Extra (Overtime)</b>\n"
            "• Log overtime or weekend work with date, hours (or from–to), and note.\n\n"
            "📅 <b>Calendar & 📝 Notes</b>\n"
            "• Tap any day in the calendar to view hours and save personal notes.\n\n"
            "🤖 <b>Quick Assistant</b>\n"
            "• Send plain text anytime: <i>«remote tomorrow»</i>, <i>«stepped out 1h personal»</i>, <i>«who's remote?»</i>.\n\n"
            "⚙️ <b>Commands:</b> /app · /team · /start · /status · /language · /help · /admin"
        ),
        "fallback_use_buttons": (
            "ℹ️ All actions — vacation, sick leave, remote work, and office exits — "
            "are available in the TimeTrack app below, or simply by text message right here (RU / RO / EN)."
        ),
        "assistant_chat_reply": "✨ {reply}",

        # --- Domain errors (Database) ---
        "err_day_already_started": "Your workday has already started today.",
        "err_start_day_first": "Please start your workday first (in office or remote).",
        "err_already_absent": "You already have an active absence.",
        "err_not_started_mode": "You haven't checked in at the office or remotely yet.",
        "err_day_already_finished": "Your workday is already finished.",
        "err_day_not_started_today": "You haven't started your workday today.",
        "err_no_active_absence": "You don't have an active absence right now.",
        "err_no_absence_to_close": "No active absence found to close.",
        "err_shift_not_found": "Shift not found.",
        "err_shift_already_closed": "Shift is already closed.",
        "err_employee_no_open_absence": "This employee has no open absence.",

        # --- Workday: office / remote / late ---
        "office_already": "🏢 You are already checked in at the office.",
        "office_switched": (
            "🏢 <b>Mode updated: you arrived at the office at {hm}.</b>\n"
            "The previous remote segment is closed; both segments are logged in the same workday."
        ),
        "office_resumed": "🔄 <b>Workday resumed in the office at {hm}.</b>",
        "office_after_late": (
            "🏢 <b>You arrived at the office at {hm}.</b>\n"
            "⏰ Late interval closed: <b>{start_hm} – {hm} ({late_dur} min)</b>."
        ),
        "office_late": (
            "🏢 Good morning, <b>{full_name}</b>!\n"
            "Office arrival logged at <b>{hm}</b>.\n"
            "⚠️ Late arrival recorded: <b>{late_minutes} min</b> "
            "(workday starts at {work_start})."
        ),
        "office_on_time": (
            "🏢 Good morning, <b>{full_name}</b>!\n"
            "Checked in at the office at <b>{hm}</b>. Have a productive day!"
        ),
        "remote_already": "🏠 You are already working remotely.",
        "remote_switched": (
            "🏠 <b>Mode updated: switched to remote work at {hm}.</b>\n"
            "The office segment is closed; both segments are logged in the same workday."
        ),
        "remote_resumed": "🔄 <b>Workday resumed remotely at {hm}.</b>",
        "remote_late_closed": "\n⏰ Late notice closed ({late_dur} min).",
        "remote_started": (
            "🏠 <b>Remote work started at {hm}.</b>{extra}\n"
            "If you come to the office later, just tap «{office_switch_btn}»."
        ),
        "late_accepted": (
            "⏰ <b>Late notice received ({hm}).</b>\n"
            "Late duration is counted from <b>{work_start}</b>.\n"
            "Once you arrive at the office, tap «{office_start_btn}»."
        ),

        # --- Absences / lunch / return ---
        "leave_only_active": (
            "⚠️ You can log an absence only during active work "
            "(while in the office or working remotely)."
        ),
        "leave_choose_reason": "🚪 <b>Select the reason and duration for stepping out:</b>",
        "leave_cancelled": "❌ Absence selection cancelled.",
        "lunch_started": (
            "🍽 <b>Lunch started at {hm}.</b>\n"
            "Standard break ({free_minutes} min) "
            "is <b>not counted</b> towards absence time."
        ),
        "absence_timer_hint": (
            "\n⏱ Planned: {expected_minutes} min "
            "(I will remind you in {remind_at} min if you forget to check back in)."
        ),
        "absence_started": (
            "🚪 <b>Absence logged at {hm}.</b>\n"
            "Reason: <b>{reason}</b>{timer_hint}"
        ),
        "absence_return_hint": "When you return, tap «{return_btn}».",
        "absence_recorded_toast": "Absence logged",
        "absence_reason_short_15": "Stepped out for 15 min",
        "absence_reason_lunch": "Lunch",
        "absence_reason_personal_60": "Personal errands (1 hour)",
        "absence_reason_personal": "Personal errands",
        "absence_reason_personal_dur": "Personal errands ({duration})",
        "absence_reason_work_trip": "Work trip / Off-site",
        "absence_prefix_work_trip": "Work trip",
        "absence_prefix_personal": "Personal errands",
        "absence_late_notice_reason": "Late (notified at {hm}, ~{expected} min)",
        "absence_late_arrival_reason": "Late (arrived at {hm})",
        "personal_duration_prompt": "⏱ <b>Approximately how long will you be away for personal errands?</b>",
        "no_timer": "no timer",
        "personal_comment_prompt": (
            "✏️ Planned duration: <b>{dur_text}</b>.\n\n"
            "Write a short reason/comment (e.g.: <i>bank</i>, <i>doctor</i>) "
            "or tap «{skip_btn}»:"
        ),
        "absence_started_with_comment": (
            "🚪 <b>Absence logged at {hm}.</b>\n"
            "Reason: <b>{reason}</b>\n\n"
            "When you return, tap the return button below."
        ),
        "absence_not_found": "Absence record not found.",
        "absence_note_prompt": (
            "💬 Enter a short comment for the current absence "
            "(e.g.: <i>client meeting</i> or <i>bank</i>):"
        ),
        "record_not_found": "⚠️ Record not found.",
        "absence_not_found_warn": "⚠️ Absence record not found.",
        "absence_note_saved": "✅ Comment saved: <b>{reason}</b>",
        "return_place_office": "to the office",
        "return_place_remote": "to remote work",
        "return_lunch_within": (
            "🍽 Lunch within the free limit ({free} min) — "
            "<b>not counted</b> as absence."
        ),
        "return_lunch_excess": (
            "🍽 Lunch limit exceeded ({free} min): "
            "<b>{excess} min</b> counted as absence."
        ),
        "return_lunch_msg": (
            "✅ <b>Welcome back {place}!</b>\n"
            "Lunch interval: <b>{start_hm} – {end_hm}</b> ({duration}).\n"
            "{lunch_note}"
        ),
        "return_absence_msg": (
            "✅ <b>Welcome back {place}!</b>\n"
            "Absence interval: <b>{start_hm} – {end_hm}</b> "
            "(<b>{duration}</b>, {reason})."
        ),

        # --- Finish workday ---
        "finish_not_started": "ℹ️ You haven't started your workday today.",
        "finish_already": "ℹ️ Your workday is already finished today.",
        "finish_open_absence_warn": "\n⚠️ You currently have an open absence — it will also be closed at the current time.",
        "finish_confirm_prompt": "🏁 <b>Finish your workday now?</b>{extra}",
        "finish_cancelled": "👍 Workday continues.",
        "finish_completed": "🏁 <b>Workday finished at {hm}.</b> Have a great rest!",
        "finish_completed_toast": "Workday finished",

        # --- Reminders (main.py) ---
        "reminder_late": (
            "⏰ <b>Gentle Reminder</b>\n\n"
            "You notified that you would be late; <b>{elapsed} min</b> have passed "
            "since the workday started ({start_hm}).\n"
            "If you have already arrived, tap «{office_start_btn}»."
        ),
        "reminder_lunch": (
            "🍽 <b>Gentle Reminder</b>\n\n"
            "You went to lunch at <b>{start_hm}</b>; <b>{elapsed} min</b> have passed "
            "(standard free limit is {free} min).\n"
            "If you are already back, don't forget to tap «{return_btn}»!"
        ),
        "reminder_absence": (
            "⏰ <b>Gentle Reminder</b>\n\n"
            "You logged «<b>{reason}</b>» at <b>{start_hm}</b>; "
            "<b>{elapsed} min</b> have passed.\n"
            "If you are back at work, tap «{return_btn}»."
        ),

        # --- Admin panel ---
        "adm_only_msg": "⛔ Access to the admin panel is restricted to administrators.",
        "adm_only_alert": "⛔ Insufficient permissions.",
        "adm_panel_text": (
            "📊 <b>Attendance Admin Panel</b>\n\n"
            "🕘 Office schedule: <b>{work_start} – {work_end}</b> ({timezone})\n"
            "🍽 Free lunch limit: <b>{lunch_free} min</b>\n\n"
            "Select an option:"
        ),
        "adm_updated_toast": "Updated",
        "adm_building_report_toast": "Generating report...",
        "adm_report_caption_day": "📊 Attendance report for {date}",
        "adm_report_caption_period": "📊 Attendance report for {start} – {end}",
        "adm_report_period_prompt": (
            "📅 <b>Export Report by Date or Period</b>\n\n"
            "Choose a preset or enter a custom date range:"
        ),
        "adm_report_custom_prompt": (
            "✍️ Enter a date or period in one of these formats:\n"
            "• Single date: <code>27.11.2026</code> or <code>2026-11-27</code>\n"
            "• Period: <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_unknown_period": "Unknown period.",
        "adm_date_parse_err": "Could not parse date: '{raw}'",
        "adm_date_order_err": "Start date cannot be later than end date.",
        "adm_date_max_err": "Maximum period for a single report is 366 days.",
        "adm_date_format_example": (
            "⚠️ {error}\n\n"
            "Valid format examples:\n"
            "• <code>27.11.2026</code>\n"
            "• <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_role_admin": "👑 Administrator",
        "adm_role_employee": "👤 Employee",
        "adm_card_title": "👤 <b>Employee Card</b>",
        "adm_card_name": "Full Name: <b>{name}</b>",
        "adm_card_tg_id": "Telegram ID: <code>{tg_id}</code>",
        "adm_card_role": "Role: {role}",
        "adm_card_lang": "Language: {language}",
        "adm_card_status_today": "Today's status: <b>{status}</b>",
        "adm_card_status_none": "Today's status: ⚪ Not checked in",
        "adm_card_open_shifts": "\n⚠️ <b>Open (unclosed) shifts:</b>",
        "adm_card_past_mark": " <i>(past date!)</i>",
        "adm_card_shift_line": "• {date}{mark} — status: {status}",
        "adm_card_shift_abs": " (absence since {hm}: {reason})",
        "adm_card_no_open": "\n✅ No open / hanging shifts.",
        "adm_users_empty": "👥 <b>Employees</b>\n\nThe list is empty so far.",
        "adm_users_title": (
            "👥 <b>Manage Employees (total: {count})</b>\n\n"
            "Select an employee to view their card, edit their name, "
            "delete them, or force-close a shift/absence:"
        ),
        "adm_users_short_title": "👥 <b>Manage Employees (total: {count})</b>",
        "adm_user_not_found": "Employee not found.",
        "adm_user_not_found_warn": "⚠️ Employee not found.",
        "adm_user_already_deleted": "Employee has already been deleted.",
        "adm_cannot_delete_self": "You cannot delete your own account.",
        "adm_force_abs_emp_notify": "ℹ️ An administrator closed your active absence ({reason}, {dur} min).",
        "adm_force_abs_toast": "Absence force-closed",
        "adm_force_day_emp_notify": "ℹ️ An administrator closed your shift for {date} (closing time: {hm}).",
        "adm_force_day_toast": "Shift force-closed",
        "adm_rename_prompt": "✏️ Enter a new <b>First and Last Name</b> for <b>{name}</b>:",
        "adm_rename_invalid": "⚠️ Please enter a valid Full Name (3 to 100 characters):",
        "adm_rename_done": "✅ Full name updated to <b>{name}</b>.",
        "adm_delete_confirm": (
            "🗑 <b>Delete employee {name}?</b>\n\n"
            "⚠️ All workdays and absence records for this employee will be permanently deleted."
        ),
        "adm_user_deleted": "✅ Employee <b>{name}</b> deleted.",
        "adm_user_deleted_toast": "Employee deleted",
        "adm_hanging_title": "⚠️ <b>Open Shifts & Active Absences</b>\n",
        "adm_hanging_none": "✅ No open or hanging shifts right now.",
        "adm_hanging_past_tag": " <b>[PAST DATE]</b>",
        "adm_hanging_today_tag": " [today]",
        "adm_hanging_line": "• <b>{name}</b> — {date}{tag} (status: {status})",
        "adm_hanging_abs": "\n   ↳ open absence since {hm}: {reason}",
        "adm_hanging_note": (
            "\n<i>When closing a past date, the end time is automatically set "
            "to the end of the workday ({work_end}).</i>"
        ),
        "adm_hang_abs_closed_toast": "Absence closed",
        "adm_hang_day_closed_toast": "Shift closed",

        # --- Statuses & reports (reports.py) ---
        "status_office": "🏢 In office",
        "status_remote": "🏠 Working remotely",
        "status_absent": "🚪 Absent / Lunch",
        "status_late_notice": "⏰ Late notice",
        "status_finished": "🏁 Finished workday",
        "abs_type_short_break": "Stepped out 15 min",
        "abs_type_personal": "Personal errands",
        "abs_type_work_trip": "Work trip",
        "abs_type_lunch": "Lunch",
        "abs_type_late": "Late arrival",
        "mode_none": "Not checked in",
        "mode_mixed_ro": "Mixed (Remote + Office)",
        "mode_mixed_or": "Mixed (Office + Remote)",
        "mode_office": "Office",
        "mode_remote": "Remote work",
        "mode_late": "Late (on the way)",
        "mode_not_started": "Not started",
        "end_now": "now",
        "end_unclosed": "unclosed",
        "dep_in_progress": "In progress",
        "dep_unclosed": "Unclosed",
        "min_unit": "min",
        "lunch_over_limit": " [over {free} min: +{excess} min]",
        "late_short": " (late {minutes} min)",
        "office_since_short": " [office from {hm}]",
        "remote_short_tag": "remote: {duration}",
        "zero_min_remote": "0 min (remote: {duration})",
        "today_header": "📋 <b>My Status — {date}</b>",
        "today_employee": "👤 Employee: <b>{name}</b>",
        "today_schedule": "🕘 Schedule: {work_start} – {work_end}",
        "today_not_started": "Status: ⚪ <b>Workday not started yet</b>",
        "today_start_hint": "Tap «{office_btn}» or «{remote_btn}».",
        "today_cur_state": "Current status: {state}",
        "today_mode": "Work mode: <b>{mode}</b>",
        "today_arrival": "Arrival / start: <b>{arrival}</b>",
        "today_departure": "Departure: <b>{departure}</b>",
        "today_lunch": "🍽 Lunch: {lunch}",
        "today_lunch_none": "🍽 Lunch: none taken",
        "today_absences_header": "\n🚪 <b>Absence intervals:</b>",
        "today_absences_none": "\n🚪 Absences today: none",
        "today_total_absence": (
            "\n⏱ Total absence (excl. {free} min lunch): "
            "<b>{duration} ({minutes} min)</b>"
        ),
        "today_office_total": "🏢 Time in office: <b>{office}</b>",
        "badge_none": "⚪ Not checked in",
        "badge_office_late": ", late {minutes} min",
        "badge_office": "🏢 <b>In office</b> (since {since}{extra})",
        "badge_remote": "🏠 <b>Remote</b> (since {since})",
        "badge_late_with_reason": "⏰ <b>Running late</b> ({reason})",
        "badge_late": "⏰ <b>Running late</b>",
        "badge_lunch": "🍽 <b>At lunch</b> (left at {hm}, {elapsed} min)",
        "badge_absent_detail": "🚪 <b>Away</b> (left at {hm}, {elapsed} min — {reason})",
        "badge_absent": "🚪 <b>Away</b>",
        "badge_finished": "🏁 <b>Finished day</b> ({start_hm} – {end_hm})",
        "live_header": (
            "👀 <b>Who is Where — {date} ({now_hm})</b>\n"
            "Total employees: <b>{total}</b> | "
            "🏢 {c_office} | 🏠 {c_remote} | 🍽 {c_lunch} | 🚪 {c_absent} | "
            "⏰ {c_late} | 🏁 {c_finished} | ⚪ {c_none}\n"
        ),
        "live_sec_office": "🏢 In Office",
        "live_sec_remote": "🏠 Remote",
        "live_sec_lunch": "🍽 At Lunch",
        "live_sec_absent": "🚪 Away / Stepped Out",
        "live_sec_late": "⏰ Running Late",
        "live_sec_finished": "🏁 Finished Day",
        "live_sec_none": "⚪ Not Checked In",
        "live_no_users": "No registered employees in the database yet.",
        "event_office": "Office work",
        "event_remote": "Remote work",
        "lunch_within_note": "{comment} (within {free} min free limit)",
        "lunch_over_note": "{comment} (exceeded {free} min limit by {excess} min)",
        "rep_title_day": "📊 <b>Summary for {date}</b>",
        "rep_title_period": "📊 <b>Summary for {start} – {end}</b>",
        "rep_empty": "\nNo records found for the selected period.",
        "rep_day_counts": (
            "Total: <b>{total}</b> | Office/mixed: <b>{office}</b> | "
            "Remote: <b>{remote}</b> | Not checked in: <b>{missing}</b>\n"
        ),
        "rep_day_missing_row": "⚪ <b>{name}</b> — not checked in",
        "rep_abs_some": "absence {duration}",
        "rep_abs_none": "no absences",
        "rep_lunch_part": ", lunch {minutes} min",
        "rep_day_row": (
            "{icon} <b>{name}</b> ({mode})\n"
            "   ⏱ {arrival} – {departure} | "
            "In office: <b>{office}</b> | "
            "{abs_info}{lunch_info}"
        ),
        "rep_period_counts": (
            "Shifts recorded: <b>{shifts}</b> "
            "(employees: <b>{users}</b>)\n"
        ),
        "rep_period_row": (
            "👤 <b>{name}</b> — shifts: {days_total} "
            "(🏢 {days_office}, 🏠 {days_remote}, 🔄 {days_mixed})\n"
            "   Office: <b>{tot_office}</b> | "
            "Remote: <b>{tot_remote}</b> | "
            "Absence: <b>{tot_abs} ({tot_abs_min} min)</b>"
        ),
        "rep_excel_footer": "\n📎 Full report is attached in the Excel file below.",
        "xls_sheet_day": "Daily Summary",
        "xls_sheet_days": "Summary by Days",
        "xls_sheet_log": "Detailed Event Log",
        "xls_sheet_totals": "Period Totals",
        "xls_col_date": "Date",
        "xls_col_name": "Full Name",
        "xls_col_mode": "Work Mode (Office / Remote)",
        "xls_col_arrival": "Arrival Time",
        "xls_col_departure": "Departure Time",
        "xls_col_absences": "Absence Intervals",
        "xls_col_lunch": "Lunch",
        "xls_col_total_abs": "Total Absence (min)",
        "xls_col_office_total": "Total in Office",
        "xls_col_event_type": "Event Type",
        "xls_col_start": "Start (HH:MM)",
        "xls_col_end": "End (HH:MM)",
        "xls_col_duration": "Duration (min)",
        "xls_col_comment": "Comment / Reason",
        "xls_col_total_shifts": "Total Shifts",
        "xls_col_days_office": "Office Days",
        "xls_col_days_remote": "Remote Days",
        "xls_col_days_mixed": "Mixed Days",
        "xls_col_late_min": "Late (min)",
        "xls_col_lunch_min": "Total Lunch (min)",
        "xls_col_abs_min": "Total Absence (min)",
        "xls_col_remote_total": "Total Remote",

        # --- Presumption of presence, 4-button menu, calendar, exits, Web Admin ---
        "btn_concediu": "🏖 Vacation",
        "btn_medical": "🏥 Sick Leave",
        "btn_remote_mode": "🏠 Remote Work",
        "btn_exit_office": "🚪 Step Out",
        "btn_exit_return": "✅ Back in Office",

        "ibtn_scope_one_day": "📅 One Day",
        "ibtn_scope_period": "🗓 Period (From / To)",
        "ibtn_exit_business": "💼 Work Business (hours not deducted)",
        "ibtn_exit_personal": "👤 Personal Reasons (hours deducted)",
        "ibtn_exit_personal_now": "⏱ Leaving Now (log return later)",
        "ibtn_exit_personal_hours": "🕒 Enter Duration / Hours",
        "ibtn_exit_dur_30": "30 min",
        "ibtn_exit_dur_60": "1 hour",
        "ibtn_exit_dur_90": "1.5 hours",
        "ibtn_exit_dur_120": "2 hours",
        "ibtn_exit_dur_180": "3 hours",
        "ibtn_exit_dur_custom": "✍️ Enter manually",
        "ibtn_cal_today": "Today",
        "ibtn_cal_tomorrow": "Tomorrow",
        "ibtn_confirm_save": "✅ Save",
        "ibtn_web_admin_link": "🌐 Open Web Admin (Edit & Excel)",
        "ibtn_web_admin_short": "🌐 Web Admin",
        "ibtn_adm_export_brief": "📄 Brief Report (Printable Timesheet)",
        "ibtn_adm_export_detailed": "📊 Detailed Report (Hourly)",
        "ibtn_adm_period_day": "📆 1 Day (Today / Date)",
        "ibtn_adm_period_range": "🗓 Date Range",
        "ibtn_adm_period_month": "📅 Full Month",

        "leave_title_concediu": "🏖 Vacation",
        "leave_title_medical": "🏥 Sick Leave",
        "leave_title_remote": "🏠 Remote Work",
        "leave_choose_scope": "<b>{title}</b>\n\nChoose format — single day or date period:",
        "leave_pick_single_date": "<b>{title}</b>\n\n📅 Pick a date from the calendar:",
        "leave_pick_start_date": "<b>{title}</b>\n\n📅 Pick the <b>start date («From»)</b>:",
        "leave_pick_end_date": (
            "<b>{title}</b>\n\n"
            "Start date («From»): <b>{start}</b>\n"
            "📅 Now pick the <b>end date («To»)</b>:"
        ),
        "leave_confirm_prompt": (
            "🔎 <b>Confirm your entry:</b>\n\n"
            "📌 Type: <b>{title}</b>\n"
            "📅 Dates: <b>{dates_label}</b> ({days_count} d.)\n\n"
            "Tap «✅ Save» or reply with an optional comment."
        ),
        "leave_saved": (
            "✅ <b>Entry saved!</b>\n\n"
            "📌 {title}\n"
            "📅 Period: <b>{dates_label}</b> ({days_count} d.){comment_line}"
        ),
        "cal_end_before_start": "⚠️ End date cannot be earlier than start date ({start}).",
        "err_invalid_date_range": "End date cannot be earlier than start date.",
        "err_date_range_too_long": "Date range is too long (maximum 95 days).",
        "err_already_exit_open": "You already have an active office exit. Tap «✅ Back in Office» first.",
        "err_no_open_exit": "You do not have an active office exit right now.",
        "err_comment_required": "A comment is required — please enter a reason or details (at least 2 characters).",
        "leave_comment_required_prompt": "\n\n✍️ <b>Please send a mandatory comment</b> (reason / details) as a message to save this request:",
        "exit_comment_required_prompt": "✍️ <b>Please enter a mandatory comment</b> (reason / details) to save this exit:",

        "bc_morning_text": (
            "🕘 <b>We are starting work tracking from {work_start}.</b>\n"
            "{name}, are you at work or running a bit late?"
        ),
        "bc_morning_btn_office": "✅ At work",
        "bc_morning_btn_late": "⏰ Running late",
        "bc_morning_btn_remote": "🏠 Remote",
        "bc_morning_office_done": (
            "✅ <b>Status updated: \"At work\".</b>\n"
            "Work tracking continues from <b>{hm}</b>. Have a productive day!"
        ),
        "bc_morning_remote_done": "🏠 <b>Marked as working remotely today ({date}).</b>\nHave a productive day!",
        "bc_morning_remote_comment": "Morning check-in: remote",
        "bc_morning_late_eta_prompt": (
            "⏰ <b>Status saved: \"Running late\".</b>\n"
            "Reply with your estimated arrival time (e.g., <code>09:30</code>, <code>9.45</code>, or <code>+20</code>), or pick an option below:"
        ),
        "bc_morning_late_saved": (
            "⏰ <b>Status: \"Running late\" (~{eta}).</b>\n"
            "Once you arrive, tap \"✅ I've arrived\" or adjust your actual start time."
        ),
        "bc_late_btn_arrived_now": "✅ I've arrived",
        "bc_late_btn_adjust_time": "✏️ Set actual start time",
        "bc_late_adjust_prompt": (
            "✏️ Enter your actual start time (e.g., <code>09:25</code> or <code>9.40</code>):"
        ),
        "bc_late_actual_saved": (
            "✅ <b>Actual start time saved: {hm}.</b>\n"
            "Report status: \"Running late\"."
        ),
        "bc_late_time_invalid": (
            "⚠️ Could not parse the time. Please enter it as <code>09:30</code>, <code>9.45</code>, or <code>+20</code>."
        ),
        "checkin_status_auto": "At work (auto)",
        "checkin_status_on_time": "At work",
        "checkin_status_late": "Running late",

        "bc_evening_text": (
            "🌇 <b>{name}, the workday has ended ({work_end}).</b>\n"
            "Are you finishing for today or taking Extra hours?"
        ),
        "bc_evening_btn_finish": "🏁 Finish day",
        "bc_evening_btn_extra": "⚡ Yes, take Extra",
        "bc_evening_finish_done": "🏁 <b>Workday finished ({hm}).</b>\nHave a great evening!",
        "bc_evening_extra_started": (
            "⚡ <b>Extra hours tracking started at {start_hm}.</b>\n"
            "I will check in every hour (next message around {next_hm}).\n"
            "When you finish, tap the button below."
        ),

        "bc_extra_hourly_text": (
            "⏱ <b>Extra Hours Check-in ({now_hm})</b>\n"
            "You started Extra at <b>{start_hm}</b> (elapsed: <b>{elapsed} h</b>).\n"
            "Are you still working?"
        ),
        "bc_extra_btn_continue": "⚡ Still working (+1 h)",
        "bc_extra_btn_finish": "🏁 Finish & save Extra",
        "bc_extra_continued": (
            "⚡ <b>Continuing Extra tracking (since {start_hm}).</b>\n"
            "I will check in again around <b>{next_hm}</b>."
        ),
        "bc_extra_finish_comment_prompt": (
            "🏁 <b>Finishing Extra Hours</b>\n"
            "Interval: <b>{start_hm} – {end_hm}</b> ({hours} h)\n\n"
            "✍️ <b>Please send a mandatory comment</b> (task / project) to save Extra hours:"
        ),
        "bc_extra_saved_done": (
            "✅ <b>Extra hours saved!</b>\n"
            "📅 {date} · <b>{start_hm} – {end_hm}</b> ({hours} h)\n"
            "💬 {comment}\n"
            "🏁 Workday finished."
        ),
        "bc_extra_already_closed": "This Extra hours session is already closed.",

        "exit_choose_reason": (
            "🚪 <b>Step Out of Office</b>\n\n"
            "Choose a reason:\n"
            "• <b>Work Business</b> — logged for visibility; full workday ({hours} h) is preserved.\n"
            "• <b>Personal Reasons</b> — absence hours are deducted from today's workday."
        ),
        "exit_business_prompt": (
            "💼 <b>Work Business Exit</b>\n\n"
            "✍️ <b>Please enter a mandatory comment</b> (client / location / meeting).\n"
            "<i>No hours are deducted.</i>"
        ),
        "exit_personal_now_prompt": (
            "👤 <b>Personal Exit</b>\n\n"
            "✍️ <b>Please enter a mandatory comment</b> (e.g. <i>bank</i>, <i>doctor</i>).\n"
            "<i>Absence time will be deducted once you return.</i>"
        ),
        "exit_business_saved": (
            "💼 <b>Work business exit logged ({hm}).</b>{comment_line}\n"
            "✅ Full workday ({hours} h) remains credited."
        ),
        "exit_personal_mode_prompt": (
            "👤 <b>Personal Exit</b>\n\n"
            "Choose how to record your time (deducted from {hours} h):"
        ),
        "exit_personal_duration_prompt": (
            "🕒 <b>How long will you be out for personal reasons?</b>\n"
            "Choose a preset or enter manually (e.g. <code>1.5</code>, <code>2</code> or <code>14:00-15:30</code>):"
        ),
        "exit_personal_custom_prompt": (
            "✍️ Enter duration in hours (e.g. <code>1.5</code> or <code>2</code>), "
            "minutes (e.g. <code>45m</code>), or time interval (<code>14:00-15:30</code>):"
        ),
        "exit_personal_invalid_input": (
            "⚠️ Could not parse format. Try <code>1.5</code> (hours), <code>45m</code>, or <code>14:00-15:30</code>:"
        ),
        "exit_personal_now_saved": (
            "👤 <b>Personal exit started at {hm}.</b>{comment_line}\n"
            "Tap <b>«✅ Back in Office»</b> when you're back to log the exact deduction."
        ),
        "exit_personal_logged": (
            "👤 <b>Personal exit recorded ({date}).</b>\n"
            "⏱ Deducted: <b>{deducted}</b>{comment_line}\n"
            "📊 Net day total: <b>{net_hours} h</b> (out of {std_hours} h)."
        ),
        "exit_returned_msg": (
            "✅ <b>Return to office logged ({start_hm} – {end_hm}).</b>\n"
            "⏱ Duration: <b>{duration}</b>\n"
            "{deduction_note}"
        ),
        "exit_return_deducted": "➖ Deducted from workday. Today's net total: <b>{net_hours} h</b>.",
        "exit_return_not_deducted": "💼 Work business — no hours deducted (full {std_hours} h).",
        "exit_reminder_text": (
            "⏰ <b>Reminder:</b> you logged an office exit ({reason}) at {start_hm} "
            "(~{elapsed} min ago). If you're back, tap «✅ Back in Office»."
        ),

        "ts_status_present": "Present",
        "ts_status_remote": "Remote",
        "ts_status_concediu": "Vacation",
        "ts_status_medical": "Sick Leave",
        "ts_status_absent": "Absent",
        "ts_status_day_off": "Day Off",
        "ts_status_no_data": "No data",
        "ts_code_present": "P",
        "ts_code_remote": "R",
        "ts_code_concediu": "V",
        "ts_code_medical": "S",
        "ts_code_absent": "A",
        "ts_code_day_off": "L",
        "ts_code_no_data": "—",

        "reg_duplicate_single": (
            "🔎 <b>A matching profile already exists in the database!</b>\n\n"
            "👤 <b>{full_name}</b> (in system since {reg_date})\n\n"
            "<b>You are already in the database — is this you?</b>\n"
            "• Tap <b>«Yes, that's me»</b> to sign into the existing profile.\n"
            "• Or tap <b>«No, create a new profile»</b> to register a separate profile named <b>{entered_name}</b>."
        ),
        "reg_duplicate_multi": (
            "🔎 <b>Matching profiles found in the database!</b>\n\n"
            "You entered: <b>{entered_name}</b>\n\n"
            "<b>Are you already in the database?</b> Select your profile below to sign in, "
            "or create a brand-new profile with this name:"
        ),
        "ibtn_reg_claim_yes": "✅ Yes, that's me — {name}",
        "ibtn_reg_claim_no": "🆕 No, create a new profile",
        "reg_claimed_completed": (
            "✅ <b>You signed into your existing profile!</b>\n\n"
            "👤 Profile: <b>{full_name}</b>\n"
            "📅 Tracked since: <b>{reg_date}</b>{role_line}\n"
            "🕒 Schedule: <b>{work_start} – {work_end}</b>.\n\n"
            "All your existing records and timesheets are preserved. Use the menu below."
        ),
        "reg_claim_unavailable": "⚠️ This profile is already linked or removed. Please create a new profile or re-enter your name.",

        "ibtn_adm_add_user": "➕ Add Employee",
        "ibtn_adm_add_today": "📅 Starting today ({date})",
        "adm_add_user_prompt": (
            "➕ <b>Add New Employee</b>\n\n"
            "Send the employee's <b>Full Name</b> (e.g. <code>John Smith</code>).\n\n"
            "<i>When this employee later registers in the bot using the same first or last name, "
            "the bot will ask if this profile is theirs and link it automatically.</i>"
        ),
        "adm_add_user_date_prompt": (
            "📅 <b>Start tracking & reports for «{full_name}» from which date?</b>\n\n"
            "Tap the button below for today, or type a date in <code>DD.MM.YYYY</code> format "
            "(e.g. <code>12.05.2026</code>):"
        ),
        "adm_add_user_invalid_date": "⚠️ Invalid date format. Enter a date as <code>DD.MM.YYYY</code> (e.g. <code>12.05.2026</code>):",
        "adm_add_user_created": (
            "✅ <b>Employee added to the database!</b>\n\n"
            "👤 Full name: <b>{full_name}</b>\n"
            "📅 Tracked since: <b>{reg_date}</b>\n"
            "📱 Telegram: <i>awaiting employee sign-in</i>\n\n"
            "Reports for this employee will start from <b>{reg_date}</b>. "
            "When they register under this first or last name, the bot will offer to enter this profile."
        ),
        "adm_card_unlinked": "⏳ Not linked (awaiting sign-in)",
        "adm_card_reg_date": "📅 Tracked since: <b>{date}</b>",

        "ibtn_user_checkout": "🏁 I Left Work (Finish Day)",
        "ibtn_user_restore_presence": "✅ Still Working (Restore)",
        "user_checkout_done": "🏁 Departure recorded at <b>{hm}</b>. Have a great evening!",
        "user_presence_restored": "✅ Workplace presence restored.",

        "ibtn_adm_clear_all": "🧹 Clear All Presence",
        "ibtn_adm_clear_one": "👤 Clear Employee",
        "ibtn_adm_autoclear": "⏰ Auto-Clear Schedule",
        "ibtn_adm_clear_all_yes": "✅ Yes, Clear Everyone",
        "adm_clear_all_confirm": (
            "🧹 <b>Clear active presence for all employees?</b>\n\n"
            "Currently active at work: <b>{count}</b>.\n"
            "Departure will be marked at <b>{hm}</b> (today's worked hours remain preserved).\n"
            "Employees who already checked out earlier keep their exact departure time."
        ),
        "adm_clear_all_done": "✅ Presence cleared for <b>{count}</b> employee(s) (departure: <b>{hm}</b>).",
        "adm_clear_all_none": "ℹ️ Nobody is currently active in the office or remote.",
        "adm_clear_one_title": (
            "👤 <b>Clear Employee Presence</b>\n\n"
            "Select an employee who left and forgot to check out ({count} active):"
        ),
        "adm_clear_one_empty": "ℹ️ No employees are currently active.",
        "adm_clear_one_done": "✅ Presence cleared for <b>{name}</b> (departure: <b>{hm}</b>).",
        "adm_restore_one_done": "✅ Presence restored for <b>{name}</b>.",
        "ibtn_adm_card_clear_presence": "🚪 Clear Presence Today",
        "ibtn_adm_card_restore_presence": "↩️ Restore Presence Today",

        "adm_autoclear_title": (
            "⏰ <b>Automated Daily Presence Clear</b>\n\n"
            "Status: <b>{status}</b>\n"
            "Daily clear time: <b>{time}</b> ({tz})\n\n"
            "Every day at <b>{time}</b>, the system automatically clears active presence for anyone who forgot to check out.\n"
            "<i>Employees working after 18:00 who check out themselves keep their exact departure time.</i>"
        ),
        "adm_autoclear_on": "🟢 Enabled",
        "adm_autoclear_off": "⚪ Disabled",
        "ibtn_adm_ac_disable": "⏸ Disable Auto-Clear",
        "ibtn_adm_ac_enable": "▶️ Enable Auto-Clear",
        "ibtn_adm_ac_custom": "⌨️ Custom Time (HH:MM)",
        "adm_autoclear_enter_time": (
            "⌨️ Enter daily auto-clear time in <b>HH:MM</b> format\n"
            "Example: <code>21:30</code>, <code>22:00</code> or <code>23:00</code>:"
        ),
        "adm_autoclear_invalid_time": "⚠️ Invalid time format. Enter <b>HH:MM</b> (e.g. <code>22:00</code>):",
        "adm_autoclear_saved": "✅ Auto-clear updated: <b>{status}</b> · <b>{time}</b>.",
        "adm_autoclear_scope_all": "👥 All employees",
        "adm_autoclear_scope_sel": "👤 Selected ({count})",
        "adm_autoclear_scope_line": "Scope: <b>{scope}</b>",
        "ibtn_adm_ac_scope_all": "👥 All Employees",
        "ibtn_adm_ac_scope_sel": "👤 Selected ({count})",
        "ibtn_adm_ac_pick_users": "📋 Choose Employees ({count})",
        "adm_autoclear_users_title": "📋 <b>Auto-Clear Employees</b>\nSelected: <b>{count}</b>\n\nTap an employee to include or exclude them:",
        "adm_autoclear_back": "⬅️ Back to Auto-Clear",

        "summary_presumption_header": "📋 <b>My Status for {date}</b>",
        "summary_presumption_body": (
            "👤 <b>{full_name}</b>\n"
            "📌 Status: <b>{status_label}</b>{default_hint}\n"
            "⏱ Credited hours: <b>{worked_hours} h</b> (norm {std_hours} h){deducted_line}"
        ),
        "summary_default_hint": " <i>(automatic by default)</i>",
        "summary_deducted_line": "\n➖ Deducted (personal exits): <b>{deducted}</b>",
        "summary_exits_heading": "\n\n<b>Office exits today:</b>",
        "summary_upcoming_leaves": "\n\n<b>Scheduled / recent entries:</b>",

        "adm_web_link_msg": (
            "🌐 <b>Web Admin Panel — Timesheets & Excel Reports</b>\n\n"
            "Open the dashboard below (in Telegram or desktop browser) to edit any employee's "
            "daily status or hours manually and download Brief (Printable) or Detailed (Hourly) Excel reports.\n\n"
            "🔒 <i>Personal signed link valid for 24 hours.</i>"
        ),
        "adm_web_not_configured": (
            "⚠️ <b>Web Admin is not linked to an HTTPS URL yet.</b>\n\n"
            "On <b>Bot-Hosting.net</b>, open <b>Domains → Activate → Open</b> (auto-detected) "
            "or send:\n"
            "<code>/seturl https://your-bot.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_usage": (
            "🌐 <b>Link Public HTTPS Domain</b>\n\n"
            "Current URL: <code>{current}</code>\n\n"
            "To enable the App (/app) and Web Admin (/admin), send:\n"
            "<code>/seturl https://your-bot.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_invalid": (
            "⚠️ Please provide a valid HTTPS URL, for example:\n"
            "<code>/seturl https://your-bot.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_saved": (
            "✅ <b>Public URL saved!</b>\n\n"
            "📱 App: <code>{app_url}</code>\n"
            "📊 Web Admin: <code>{admin_url}</code>\n\n"
            "The blue Telegram menu button «📱 App» and /admin are now active!"
        ),
        "adm_choose_report_format": "📥 <b>Choose Report Type:</b>\n\n• <b>Brief (Timesheet)</b> — daily status matrix with signature column ready for print.\n• <b>Detailed</b> — exact hours, arrival/departure, exits, leaves, and multi-page tables by month & day.",
        "adm_choose_file_type": "📥 <b>{format_title}</b>\n\nChoose file format (all reports are generated in Romanian — <b>RO</b>):",
        "ibtn_adm_file_xlsx": "📊 Excel (.xlsx) — RO",
        "ibtn_adm_file_html": "🌐 HTML (.html) — RO",
        "ibtn_adm_period_year": "🗓 Full Year",
        "adm_choose_report_period": "📅 <b>{format_title}</b>\n\nChoose export period:",
        "adm_enter_custom_period": (
            "✍️ Enter a date, month, year, or range:\n"
            "• Single day: <code>2026-12-07</code> or <code>07.12.2026</code>\n"
            "• Range: <code>01.12.2026 - 15.12.2026</code>\n"
            "• Full month: <code>2026-12</code> or <code>12.2026</code>\n"
            "• Full year: <code>2026</code>"
        ),
        "reg_choose_dept": (
            "🏢 <b>Step 2 of 3 — Department</b>\n\n"
            "Employee: <b>{full_name}</b>\n"
            "Select your department from the list below:"
        ),
        "reg_choose_pos": (
            "💼 <b>Step 3 of 3 — Position</b>\n\n"
            "Employee: <b>{full_name}</b>\n"
            "Department: <b>{department}</b>\n"
            "Select your role from the list:"
        ),
        "reg_confirm_full": (
            "📋 <b>Review your registration details:</b>\n\n"
            "👤 Name: <b>{full_name}</b>\n"
            "🏢 Department: <b>{department}</b>\n"
            "💼 Position: <b>{position}</b>\n"
            "🌐 Language: <b>{language_label}</b>\n\n"
            "Is everything correct?"
        ),
        "reg_pick_from_list_hint": "⚠️ Please select an option using the buttons below.",
        "ibtn_reg_change_dept": "🏢 Change dept",
        "ibtn_reg_change_pos": "💼 Change role",
        "err_invalid_dept_pos": "Please select a valid department and position from the list.",
        "exit_will_return_prompt": (
            "🚪 <b>Stepping Out of the Office</b>\n\n"
            "<b>Will you return to work today?</b>\n"
            "• <b>Yes</b> — temporary exit (tap «I'm back» when you return).\n"
            "• <b>No</b> — work remotely for the rest of the day or leave early."
        ),
        "ibtn_exit_return_yes": "✅ Yes, I will return today",
        "ibtn_exit_return_no": "🏠 No, not returning to office",
        "exit_no_return_choice_prompt": (
            "🚪 <b>Leaving Without Returning</b>\n\n"
            "How should we log the rest of your workday ({hm} – {work_end})?"
        ),
        "ibtn_exit_remote_rest": "🏠 Rest of the day remote",
        "ibtn_exit_absent_rest": "➖ Absent for the rest of the day",
        "exit_remote_rest_saved": (
            "🏠 <b>Logged: {hm} – {work_end} remote.</b>\n"
            "Full working day hours preserved."
        ),
        "exit_absent_rest_saved": (
            "🚪 <b>Departure logged at {hm} (not returning).</b>\n"
            "➖ Deducted: <b>{deducted}</b>. Worked today: <b>{net_hours} h</b>."
        ),
        "leave_title_absent": "🚫 Absence",
        "extra_title": "⚡ Extra Hours",
    },
    "ro": {
        # --- Butoane Reply ---
        "btn_office_start": "🏢 La birou (Începe ziua)",
        "btn_office_switch": "🏢 Am ajuns la birou",
        "btn_remote_start": "🏠 Lucru la distanță",
        "btn_remote_switch": "🏠 Treci la distanță",
        "btn_late_15": "⏰ Întârzii 15 min",
        "btn_leave": "🚪 Ieșire / Absență",
        "btn_return_office": "✅ Am revenit la birou",
        "btn_return_remote": "✅ Am revenit la lucru",
        "btn_finish_day": "🏁 Încheie ziua de lucru",
        "btn_resume_office": "🏢 Reia (Birou)",
        "btn_resume_remote": "🏠 Reia (La distanță)",
        "btn_my_status": "📋 Statusul meu",
        "btn_language": "🌐 Limbă",
        "btn_admin_panel": "📊 Panou admin",
        "btn_open_webapp": "✨ Deschide aplicația",
        "ibtn_open_webapp": "✨ Deschide aplicația",
        "ibtn_team_presence": "👥 Cine e la birou / Remote",
        "ibtn_team_filter_all": "Toți ({n})",
        "ibtn_team_filter_office": "🏢 Birou ({n})",
        "ibtn_team_filter_remote": "🏠 Remote ({n})",
        "ibtn_team_refresh": "🔄 Actualizează",
        "ibtn_team_back_menu": "⬅️ Meniu",
        "team_updated_toast": "Lista a fost actualizată",
        "webapp_menu_btn": "📱 Aplicație",
        "webapp_open_prompt": (
            "✨ <b>Aplicația de evidență a timpului</b>\n\n"
            "Apăsați butonul de mai jos pentru a deschide calendarul interactiv și a marca "
            "concediul, concediul medical, lucrul la distanță sau ieșirile din oficiu."
        ),
        "webapp_not_configured": (
            "⚠️ <b>Aplicația nu este încă conectată la o adresă HTTPS.</b>\n\n"
            "Cum o activați în 10 secunde:\n"
            "1️⃣ Pe <b>Bot-Hosting.net</b>, deschideți <b>Domains → Activate → Open</b> "
            "(deschideți o singură dată — botul va detecta automat domeniul!).\n"
            "2️⃣ Sau administratorul poate trimite direct aici comanda:\n"
            "<code>/seturl https://botul-dvs.apps.bot-hosting.cloud</code>"
        ),

        # --- Butoane Inline: înregistrare / limbă / generale ---
        "ibtn_reg_confirm": "✅ Confirmă",
        "ibtn_reg_edit_name": "✏️ Editează numele",
        "ibtn_change_lang": "🌐 Schimbă limba",
        "ibtn_cancel": "❌ Anulează",
        "ibtn_back": "⬅️ Înapoi",

        # --- Butoane Inline: absențe și încheierea zilei ---
        "ibtn_abs_short_15": "⏱ Am ieșit 15 min",
        "ibtn_abs_lunch": "🍽 Prânz ({minutes} min — nu intră la absențe)",
        "ibtn_abs_personal_60": "👤 Treburi personale (1 oră)",
        "ibtn_abs_personal_custom": "✏️ Treburi personale (altă durată)",
        "ibtn_abs_work_trip": "🚗 Deplasare în interes de serviciu",
        "ibtn_dur_30": "30 min",
        "ibtn_dur_60": "1 oră",
        "ibtn_dur_120": "2 ore",
        "ibtn_dur_none": "🕒 Fără cronometru (până la revenire)",
        "ibtn_skip_comment": "➡️ Fără comentariu",
        "ibtn_add_note": "💬 Adaugă comentariu / locație",
        "ibtn_finish_confirm": "✅ Da, încheie ziua",

        # --- Butoane Inline: panou admin ---
        "ibtn_adm_live": "👀 Cine unde este acum (Live)",
        "ibtn_adm_report_today": "📥 Raport pentru azi (Excel + sumar)",
        "ibtn_adm_report_period": "📅 Raport pe dată / perioadă",
        "ibtn_adm_users": "👥 Gestionare angajați",
        "ibtn_adm_hanging": "⚠️ Ture și absențe neînchise",
        "ibtn_adm_refresh": "🔄 Actualizează",
        "ibtn_adm_menu": "⬅️ Panou admin",
        "ibtn_adm_yesterday": "📆 Ieri",
        "ibtn_adm_week": "📅 Săptămâna curentă",
        "ibtn_adm_month": "🗓 Luna curentă",
        "ibtn_adm_custom": "✍️ Introdu dată / perioadă",
        "ibtn_adm_prev": "◀️ Înapoi",
        "ibtn_adm_next": "Înainte ▶️",
        "ibtn_adm_close_abs": "🔓 Închide absența ({date})",
        "ibtn_adm_close_day": "🛑 Închide tura ({date})",
        "ibtn_adm_rename": "✏️ Editează numele",
        "ibtn_adm_delete": "🗑 Șterge angajatul",
        "ibtn_adm_back_users": "⬅️ La lista de angajați",
        "ibtn_adm_del_yes": "✅ Da, șterge definitiv",
        "ibtn_adm_hang_abs": "🔓 Absență: {name} ({date})",
        "ibtn_adm_hang_day": "🛑 Tură: {name} ({date})",

        # --- Înregistrare și limbă ---
        "reg_choose_language": (
            "👋 Добро пожаловать! / Welcome! / Bine ați venit!\n\n"
            "🌐 Выберите язык / Choose language / Alegeți limba:"
        ),
        "reg_unregistered_choose_language": (
            "👋 Вы ещё не зарегистрированы / You are not registered yet / Nu sunteți înregistrat încă.\n\n"
            "🌐 Выберите язык для регистрации / Choose your language / Alegeți limba:"
        ),
        "reg_enter_name": (
            "👋 Bine ați venit în botul de evidență a timpului de lucru!\n\n"
            "🕘 Program standard: <b>{work_start} – {work_end}</b> ({timezone}).\n\n"
            "Introduceți <b>Numele și Prenumele real</b> — doar litere, fără porecle, cifre sau @username "
            "(de exemplu: <i>Ion Popescu</i>):"
        ),
        "reg_edit_name_prompt": (
            "✏️ Introduceți <b>Numele și Prenumele real</b> corectat — doar litere, fără porecle "
            "(de exemplu: <i>Ion Popescu</i>):"
        ),
        "reg_invalid_name": (
            "⚠️ Vă rugăm să introduceți <b>doar Numele și Prenumele real</b> separate prin spațiu — "
            "fără porecle, cifre, simboluri sau @username (de exemplu: <i>Ion Popescu</i>):"
        ),
        "reg_confirm_name": (
            "🔎 <b>Verificați datele introduse:</b>\n\n"
            "👤 Nume și prenume: <b>{full_name}</b>\n"
            "🌐 Limbă: <b>{language_label}</b>\n\n"
            "Dacă ați făcut o greșeală — apăsați «✏️ Editează numele» "
            "sau trimiteți direct numele corectat prin mesaj."
        ),
        "reg_name_confirmed_short": "✅ Numele a fost confirmat: <b>{full_name}</b>",
        "reg_session_expired": "⚠️ Sesiunea de înregistrare a expirat. Apăsați /start pentru a relua.",
        "reg_admin_role_line": "\n👑 Vi s-au atribuit drepturi de <b>administrator</b> (butonul «{admin_btn}» este disponibil).",
        "reg_completed": (
            "✅ Înregistrare finalizată, <b>{full_name}</b>!{role_line}\n\n"
            "🕘 Program de lucru: <b>{work_start} – {work_end}</b>.\n"
            "Implicit, fiecare zi lucrătoare se calculează automat ca zi completă. "
            "Folosiți butoanele de mai jos pentru concediu, concediu medical, lucru la distanță sau ieșiri din oficiu."
        ),
        "lang_choose_prompt": "🌐 <b>Alegeți limba interfeței:</b>",
        "lang_updated": "✅ Limba a fost schimbată în <b>{language_label}</b>.",
        "lang_updated_toast": "Limba a fost actualizată",

        # --- Anulare și erori generale ---
        "cancel_unregistered": "Acțiunea a fost anulată. Apăsați /start pentru înregistrare.",
        "cancel_done": "❌ Introducerea a fost anulată.",
        "cancel_action": "❌ Acțiunea a fost anulată.",
        "register_first_alert": "Mai întâi înregistrați-vă prin /start.",
        "help_text": (
            "📘 <b>Ghid · Crowe TimeTrack</b>\n"
            "<i>Zilele lucrătoare (Lu–Vi) se calculează automat. Marcați doar excepțiile:</i>\n\n"
            "🟢 <b>Prezență zilnică</b>\n"
            "• Apăsați «Prezent», «Am plecat» sau «Am revenit» pe ecranul principal.\n\n"
            "👥 <b>Cine e la birou / Remote</b>\n"
            "• Apăsați «👥 Cine e la birou / Remote» sau trimiteți <code>/team</code> pentru a vedea cine este la birou sau lucrează la distanță.\n\n"
            "🚪 <b>Ieșire din oficiu</b>\n"
            "• Botul întreabă: <i>«Te întorci astăzi la lucru?»</i>\n"
            "  💼 <b>În serviciu (revin)</b> — clienți, bancă, instituții. <b>0h deduse.</b>\n"
            "  👤 <b>Personal (revin)</b> — apăsați «Am revenit» la întoarcere.\n"
            "  🏠 <b>Nu revin → La distanță</b> — restul zilei de acasă, ore păstrate.\n"
            "  ⏱ <b>Nu revin → Absent</b> — se scad orele rămase din program.\n\n"
            "🏖 <b>Concediu</b> · 🏥 <b>Medical</b> · 🏠 <b>La distanță</b>\n"
            "• Alegeți <b>Mai multe zile</b>, <b>Perioadă</b> sau <b>Parte din zi</b> (de la — până la).\n\n"
            "⚡ <b>Extra (Ore suplimentare)</b>\n"
            "• Adăugați ore suplimentare sau weekend cu dată, ore și comentariu.\n\n"
            "📅 <b>Calendar și 📝 Notițe</b>\n"
            "• Atingeți orice zi din calendar pentru detalii și notițe personale.\n\n"
            "🤖 <b>Asistent rapid</b>\n"
            "• Scrieți simplu în chat: <i>«mâine lucrez de acasă»</i>, <i>«ies 1 oră personal»</i>, <i>«cine lucrează remote?»</i>.\n\n"
            "⚙️ <b>Comenzi:</b> /app · /team · /start · /status · /language · /help · /admin"
        ),
        "fallback_use_buttons": (
            "ℹ️ Toate acțiunile — concediu, medical, lucru de acasă și ieșiri din oficiu — "
            "sunt disponibile în aplicația TimeTrack prin butonul de mai jos, dar și prin mesaj text chiar aici (RO / RU / EN)."
        ),
        "assistant_chat_reply": "✨ {reply}",

        # --- Erori de domeniu (Database) ---
        "err_day_already_started": "Ziua de lucru a început deja astăzi.",
        "err_start_day_first": "Începeți mai întâi ziua de lucru (la birou sau la distanță).",
        "err_already_absent": "Aveți deja o absență activă înregistrată.",
        "err_not_started_mode": "Nu v-ați marcat încă la birou sau la distanță.",
        "err_day_already_finished": "Ziua de lucru este deja încheiată.",
        "err_day_not_started_today": "Nu ați început încă ziua de lucru astăzi.",
        "err_no_active_absence": "Nu aveți nicio absență activă acum.",
        "err_no_absence_to_close": "Nu a fost găsită o absență activă de închis.",
        "err_shift_not_found": "Tura nu a fost găsită.",
        "err_shift_already_closed": "Tura este deja închisă.",
        "err_employee_no_open_absence": "Angajatul nu are o absență deschisă.",

        # --- Ziua de lucru: birou / la distanță / întârziere ---
        "office_already": "🏢 Sunteți deja marcat la birou.",
        "office_switched": (
            "🏢 <b>Regim actualizat: ați ajuns la birou la {hm}.</b>\n"
            "Segmentul anterior la distanță a fost închis; ambele sunt incluse în aceeași zi de lucru."
        ),
        "office_resumed": "🔄 <b>Ziua de lucru a fost reluată la birou de la {hm}.</b>",
        "office_after_late": (
            "🏢 <b>Ați ajuns la birou la {hm}.</b>\n"
            "⏰ Intervalul de întârziere a fost închis: <b>{start_hm} – {hm} ({late_dur} min)</b>."
        ),
        "office_late": (
            "🏢 Bună dimineața, <b>{full_name}</b>!\n"
            "Sosirea la birou a fost înregistrată la <b>{hm}</b>.\n"
            "⚠️ Întârziere înregistrată: <b>{late_minutes} min</b> "
            "(începutul programului — {work_start})."
        ),
        "office_on_time": (
            "🏢 Bună dimineața, <b>{full_name}</b>!\n"
            "V-ați marcat la birou la <b>{hm}</b>. O zi productivă!"
        ),
        "remote_already": "🏠 Sunteți deja marcat în regim de lucru la distanță.",
        "remote_switched": (
            "🏠 <b>Regim actualizat: trecere la lucru la distanță de la {hm}.</b>\n"
            "Segmentul de la birou a fost închis; ambele sunt incluse în aceeași zi de lucru."
        ),
        "remote_resumed": "🔄 <b>Ziua de lucru a fost reluată la distanță de la {hm}.</b>",
        "remote_late_closed": "\n⏰ Avertizarea de întârziere a fost închisă ({late_dur} min).",
        "remote_started": (
            "🏠 <b>Lucrul la distanță a început la {hm}.</b>{extra}\n"
            "Dacă ajungeți mai târziu la birou, apăsați «{office_switch_btn}»."
        ),
        "late_accepted": (
            "⏰ <b>Avertizarea de întârziere a fost acceptată ({hm}).</b>\n"
            "Intervalul de întârziere se calculează de la <b>{work_start}</b>.\n"
            "Imediat ce ajungeți la birou, apăsați «{office_start_btn}»."
        ),

        # --- Absențe / prânz / revenire ---
        "leave_only_active": (
            "⚠️ Puteți marca o absență doar în timpul lucrului activ "
            "(când sunteți la birou sau la distanță)."
        ),
        "leave_choose_reason": "🚪 <b>Alegeți motivul și durata absenței:</b>",
        "leave_cancelled": "❌ Selectarea absenței a fost anulată.",
        "lunch_started": (
            "🍽 <b>Pauza de prânz a început la {hm}.</b>\n"
            "Pauza standard ({free_minutes} min) "
            "<b>nu se include</b> în timpul de absență."
        ),
        "absence_timer_hint": (
            "\n⏱ Planificat: {expected_minutes} min "
            "(vă voi aminti peste {remind_at} min dacă uitați să marcați revenirea)."
        ),
        "absence_started": (
            "🚪 <b>Absență înregistrată la {hm}.</b>\n"
            "Motiv: <b>{reason}</b>{timer_hint}"
        ),
        "absence_return_hint": "Când reveniți, apăsați «{return_btn}».",
        "absence_recorded_toast": "Absență înregistrată",
        "absence_reason_short_15": "Am ieșit 15 min",
        "absence_reason_lunch": "Prânz",
        "absence_reason_personal_60": "Treburi personale (1 oră)",
        "absence_reason_personal": "Treburi personale",
        "absence_reason_personal_dur": "Treburi personale ({duration})",
        "absence_reason_work_trip": "Deplasare în interes de serviciu",
        "absence_prefix_work_trip": "Deplasare de serviciu",
        "absence_prefix_personal": "Treburi personale",
        "absence_late_notice_reason": "Întârziere (anunțat la {hm}, ~{expected} min)",
        "absence_late_arrival_reason": "Întârziere (sosire la {hm})",
        "personal_duration_prompt": "⏱ <b>Cât timp aproximativ veți lipsi în interes personal?</b>",
        "no_timer": "fără cronometru",
        "personal_comment_prompt": (
            "✏️ Durata planificată: <b>{dur_text}</b>.\n\n"
            "Scrieți un scurt motiv/comentariu (de ex.: <i>bancă</i>, <i>medic</i>) "
            "sau apăsați «{skip_btn}»:"
        ),
        "absence_started_with_comment": (
            "🚪 <b>Absență înregistrată la {hm}.</b>\n"
            "Motiv: <b>{reason}</b>\n\n"
            "Când reveniți, apăsați butonul de revenire de mai jos."
        ),
        "absence_not_found": "Înregistrarea absenței nu a fost găsită.",
        "absence_note_prompt": (
            "💬 Introduceți un scurt comentariu pentru absența curentă "
            "(de ex.: <i>întâlnire cu clientul</i> sau <i>bancă</i>):"
        ),
        "record_not_found": "⚠️ Înregistrarea nu a fost găsită.",
        "absence_not_found_warn": "⚠️ Înregistrarea absenței nu a fost găsită.",
        "absence_note_saved": "✅ Comentariul a fost salvat: <b>{reason}</b>",
        "return_place_office": "la birou",
        "return_place_remote": "la lucrul la distanță",
        "return_lunch_within": (
            "🍽 Prânzul se încadrează în limita gratuită ({free} min) — "
            "<b>nu a fost contorizat</b> ca absență."
        ),
        "return_lunch_excess": (
            "🍽 Limita de prânz ({free} min) a fost depășită: "
            "<b>{excess} min</b> au fost incluse în absențe."
        ),
        "return_lunch_msg": (
            "✅ <b>Bine ați revenit {place}!</b>\n"
            "Interval prânz: <b>{start_hm} – {end_hm}</b> ({duration}).\n"
            "{lunch_note}"
        ),
        "return_absence_msg": (
            "✅ <b>Bine ați revenit {place}!</b>\n"
            "Interval absență: <b>{start_hm} – {end_hm}</b> "
            "(<b>{duration}</b>, {reason})."
        ),

        # --- Încheierea zilei ---
        "finish_not_started": "ℹ️ Nu ați început încă ziua de lucru astăzi.",
        "finish_already": "ℹ️ Ziua de lucru de astăzi este deja încheiată.",
        "finish_open_absence_warn": "\n⚠️ Aveți o absență deschisă — aceasta va fi închisă automat cu ora curentă.",
        "finish_confirm_prompt": "🏁 <b>Încheiați ziua de lucru acum?</b>{extra}",
        "finish_cancelled": "👍 Ziua de lucru continuă.",
        "finish_completed": "🏁 <b>Ziua de lucru s-a încheiat la {hm}.</b> Odihnă plăcută!",
        "finish_completed_toast": "Ziua de lucru încheiată",

        # --- Mementouri (main.py) ---
        "reminder_late": (
            "⏰ <b>Memento</b>\n\n"
            "Ați anunțat că întârziați; au trecut deja <b>{elapsed} min</b> "
            "de la începutul programului ({start_hm}).\n"
            "Dacă ați ajuns deja, apăsați «{office_start_btn}»."
        ),
        "reminder_lunch": (
            "🍽 <b>Memento</b>\n\n"
            "Ați plecat la prânz la <b>{start_hm}</b>; au trecut deja <b>{elapsed} min</b> "
            "(limita gratuită standard este {free} min).\n"
            "Dacă ați revenit deja, nu uitați să apăsați «{return_btn}»!"
        ),
        "reminder_absence": (
            "⏰ <b>Memento</b>\n\n"
            "Ați marcat «<b>{reason}</b>» la <b>{start_hm}</b>; "
            "au trecut deja <b>{elapsed} min</b>.\n"
            "Dacă ați revenit la locul de muncă, apăsați «{return_btn}»."
        ),

        # --- Panou admin ---
        "adm_only_msg": "⛔ Accesul la panoul de administrare este permis doar administratorilor.",
        "adm_only_alert": "⛔ Permisiuni insuficiente.",
        "adm_panel_text": (
            "📊 <b>Panou de administrare — evidența timpului</b>\n\n"
            "🕘 Program birou: <b>{work_start} – {work_end}</b> ({timezone})\n"
            "🍽 Limită gratuită prânz: <b>{lunch_free} min</b>\n\n"
            "Alegeți secțiunea dorită:"
        ),
        "adm_updated_toast": "Actualizat",
        "adm_building_report_toast": "Se generează raportul...",
        "adm_report_caption_day": "📊 Raport de prezență pentru {date}",
        "adm_report_caption_period": "📊 Raport de prezență pentru perioada {start} – {end}",
        "adm_report_period_prompt": (
            "📅 <b>Export raport pe dată sau perioadă</b>\n\n"
            "Alegeți o opțiune sau introduceți un interval personalizat:"
        ),
        "adm_report_custom_prompt": (
            "✍️ Introduceți o dată sau o perioadă într-unul din formatele:\n"
            "• O dată: <code>27.11.2026</code> sau <code>2026-11-27</code>\n"
            "• Perioadă: <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_unknown_period": "Perioadă necunoscută.",
        "adm_date_parse_err": "Nu s-a putut recunoaște data: '{raw}'",
        "adm_date_order_err": "Data de început nu poate fi ulterioară datei de sfârșit.",
        "adm_date_max_err": "Perioada maximă pentru un raport este de 366 de zile.",
        "adm_date_format_example": (
            "⚠️ {error}\n\n"
            "Exemple de format corect:\n"
            "• <code>27.11.2026</code>\n"
            "• <code>01.11.2026 - 27.11.2026</code>"
        ),
        "adm_role_admin": "👑 Administrator",
        "adm_role_employee": "👤 Angajat",
        "adm_card_title": "👤 <b>Fișa angajatului</b>",
        "adm_card_name": "Nume și prenume: <b>{name}</b>",
        "adm_card_tg_id": "Telegram ID: <code>{tg_id}</code>",
        "adm_card_role": "Rol: {role}",
        "adm_card_lang": "Limbă: {language}",
        "adm_card_status_today": "Status azi: <b>{status}</b>",
        "adm_card_status_none": "Status azi: ⚪ Nemarcat",
        "adm_card_open_shifts": "\n⚠️ <b>Ture deschise (neînchise):</b>",
        "adm_card_past_mark": " <i>(dată anterioară!)</i>",
        "adm_card_shift_line": "• {date}{mark} — status: {status}",
        "adm_card_shift_abs": " (absență de la {hm}: {reason})",
        "adm_card_no_open": "\n✅ Nu există ture deschise / blocate.",
        "adm_users_empty": "👥 <b>Angajați</b>\n\nLista este goală momentan.",
        "adm_users_title": (
            "👥 <b>Gestionare angajați (total: {count})</b>\n\n"
            "Selectați un angajat pentru a vedea fișa, a edita numele, "
            "a șterge sau a închide forțat tura/absența:"
        ),
        "adm_users_short_title": "👥 <b>Gestionare angajați (total: {count})</b>",
        "adm_user_not_found": "Angajatul nu a fost găsit.",
        "adm_user_not_found_warn": "⚠️ Angajatul nu a fost găsit.",
        "adm_user_already_deleted": "Angajatul a fost deja șters.",
        "adm_cannot_delete_self": "Nu vă puteți șterge propriul cont.",
        "adm_force_abs_emp_notify": "ℹ️ Administratorul a închis absența dvs. activă ({reason}, {dur} min).",
        "adm_force_abs_toast": "Absența a fost închisă forțat",
        "adm_force_day_emp_notify": "ℹ️ Administratorul a închis tura dvs. din {date} (ora închiderii: {hm}).",
        "adm_force_day_toast": "Tura a fost închisă forțat",
        "adm_rename_prompt": "✏️ Introduceți noile <b>Prenume și Nume</b> pentru <b>{name}</b>:",
        "adm_rename_invalid": "⚠️ Introduceți un nume valid (între 3 și 100 de caractere):",
        "adm_rename_done": "✅ Numele a fost actualizat la <b>{name}</b>.",
        "adm_delete_confirm": (
            "🗑 <b>Ștergeți angajatul {name}?</b>\n\n"
            "⚠️ Odată cu angajatul vor fi șterse definitiv toate înregistrările "
            "sale de prezență și absențe."
        ),
        "adm_user_deleted": "✅ Angajatul <b>{name}</b> a fost șters.",
        "adm_user_deleted_toast": "Angajat șters",
        "adm_hanging_title": "⚠️ <b>Ture neînchise și absențe active</b>\n",
        "adm_hanging_none": "✅ Nu există ture deschise sau blocate acum.",
        "adm_hanging_past_tag": " <b>[DATĂ ANTERIOARĂ]</b>",
        "adm_hanging_today_tag": " [azi]",
        "adm_hanging_line": "• <b>{name}</b> — {date}{tag} (status: {status})",
        "adm_hanging_abs": "\n   ↳ absență deschisă de la {hm}: {reason}",
        "adm_hanging_note": (
            "\n<i>La închiderea unei date anterioare, ora de finalizare se fixează "
            "automat la sfârșitul programului ({work_end}).</i>"
        ),
        "adm_hang_abs_closed_toast": "Absență închisă",
        "adm_hang_day_closed_toast": "Tură închisă",

        # --- Statusuri și rapoarte (reports.py) ---
        "status_office": "🏢 La birou",
        "status_remote": "🏠 La distanță",
        "status_absent": "🚪 Absent / Prânz",
        "status_late_notice": "⏰ A anunțat întârziere",
        "status_finished": "🏁 A încheiat ziua",
        "abs_type_short_break": "Ieșit 15 min",
        "abs_type_personal": "Treburi personale",
        "abs_type_work_trip": "Deplasare de serviciu",
        "abs_type_lunch": "Prânz",
        "abs_type_late": "Întârziere",
        "mode_none": "Nemarcat",
        "mode_mixed_ro": "Mixt (La distanță + Birou)",
        "mode_mixed_or": "Mixt (Birou + La distanță)",
        "mode_office": "Birou",
        "mode_remote": "Lucru la distanță",
        "mode_late": "Întârziere (pe drum)",
        "mode_not_started": "Neînceput",
        "end_now": "acum",
        "end_unclosed": "neînchis",
        "dep_in_progress": "În desfășurare",
        "dep_unclosed": "Neînchis",
        "min_unit": "min",
        "lunch_over_limit": " [peste {free} min: +{excess} min]",
        "late_short": " (întârz. {minutes} min)",
        "office_since_short": " [birou de la {hm}]",
        "remote_short_tag": "dist.: {duration}",
        "zero_min_remote": "0 min (dist.: {duration})",
        "today_header": "📋 <b>Statusul meu — {date}</b>",
        "today_employee": "👤 Angajat: <b>{name}</b>",
        "today_schedule": "🕘 Program: {work_start} – {work_end}",
        "today_not_started": "Status: ⚪ <b>Ziua de lucru nu a început încă</b>",
        "today_start_hint": "Apăsați «{office_btn}» sau «{remote_btn}».",
        "today_cur_state": "Stare curentă: {state}",
        "today_mode": "Regim de lucru: <b>{mode}</b>",
        "today_arrival": "Sosire / start: <b>{arrival}</b>",
        "today_departure": "Plecare: <b>{departure}</b>",
        "today_lunch": "🍽 Prânz: {lunch}",
        "today_lunch_none": "🍽 Prânz: nu a fost luat",
        "today_absences_header": "\n🚪 <b>Intervale de absență:</b>",
        "today_absences_none": "\n🚪 Absențe azi: nu există",
        "today_total_absence": (
            "\n⏱ Absență totală (fără {free} min prânz): "
            "<b>{duration} ({minutes} min)</b>"
        ),
        "today_office_total": "🏢 Timp efectiv la birou: <b>{office}</b>",
        "badge_none": "⚪ Nemarcat",
        "badge_office_late": ", întârziere {minutes} min",
        "badge_office": "🏢 <b>La birou</b> (de la {since}{extra})",
        "badge_remote": "🏠 <b>La distanță</b> (de la {since})",
        "badge_late_with_reason": "⏰ <b>Întârzie</b> ({reason})",
        "badge_late": "⏰ <b>Întârzie</b>",
        "badge_lunch": "🍽 <b>La prânz</b> (ieșit la {hm}, {elapsed} min)",
        "badge_absent_detail": "🚪 <b>Absent</b> (ieșit la {hm}, {elapsed} min — {reason})",
        "badge_absent": "🚪 <b>Absent</b>",
        "badge_finished": "🏁 <b>A încheiat ziua</b> ({start_hm} – {end_hm})",
        "live_header": (
            "👀 <b>Cine unde este acum — {date} ({now_hm})</b>\n"
            "Total angajați: <b>{total}</b> | "
            "🏢 {c_office} | 🏠 {c_remote} | 🍽 {c_lunch} | 🚪 {c_absent} | "
            "⏰ {c_late} | 🏁 {c_finished} | ⚪ {c_none}\n"
        ),
        "live_sec_office": "🏢 La birou",
        "live_sec_remote": "🏠 La distanță",
        "live_sec_lunch": "🍽 La prânz",
        "live_sec_absent": "🚪 Ieșiți / Absenți",
        "live_sec_late": "⏰ Întârzie",
        "live_sec_finished": "🏁 Au încheiat ziua",
        "live_sec_none": "⚪ Nemarcați",
        "live_no_users": "Nu există încă angajați înregistrați în baza de date.",
        "event_office": "Lucru la birou",
        "event_remote": "Lucru la distanță",
        "lunch_within_note": "{comment} (în limita gratuită de {free} min)",
        "lunch_over_note": "{comment} (depășire limită {free} min cu {excess} min)",
        "rep_title_day": "📊 <b>Sumar pentru {date}</b>",
        "rep_title_period": "📊 <b>Sumar pentru perioada {start} – {end}</b>",
        "rep_empty": "\nNu au fost găsite înregistrări pentru perioada selectată.",
        "rep_day_counts": (
            "Total: <b>{total}</b> | Birou/mixt: <b>{office}</b> | "
            "La distanță: <b>{remote}</b> | Nemarcați: <b>{missing}</b>\n"
        ),
        "rep_day_missing_row": "⚪ <b>{name}</b> — nemarcat",
        "rep_abs_some": "absență {duration}",
        "rep_abs_none": "fără absențe",
        "rep_lunch_part": ", prânz {minutes} min",
        "rep_day_row": (
            "{icon} <b>{name}</b> ({mode})\n"
            "   ⏱ {arrival} – {departure} | "
            "La birou: <b>{office}</b> | "
            "{abs_info}{lunch_info}"
        ),
        "rep_period_counts": (
            "Ture înregistrate: <b>{shifts}</b> "
            "(angajați: <b>{users}</b>)\n"
        ),
        "rep_period_row": (
            "👤 <b>{name}</b> — ture: {days_total} "
            "(🏢 {days_office}, 🏠 {days_remote}, 🔄 {days_mixed})\n"
            "   Birou: <b>{tot_office}</b> | "
            "La dist.: <b>{tot_remote}</b> | "
            "Absență: <b>{tot_abs} ({tot_abs_min} min)</b>"
        ),
        "rep_excel_footer": "\n📎 Raportul complet este atașat în fișierul Excel de mai jos.",
        "xls_sheet_day": "Sumar zilnic",
        "xls_sheet_days": "Sumar pe zile",
        "xls_sheet_log": "Jurnal detaliat",
        "xls_sheet_totals": "Total pe perioadă",
        "xls_col_date": "Dată",
        "xls_col_name": "Nume Prenume",
        "xls_col_mode": "Regim de lucru (Birou / La distanță)",
        "xls_col_arrival": "Ora sosirii",
        "xls_col_departure": "Ora plecării",
        "xls_col_absences": "Intervale absențe",
        "xls_col_lunch": "Prânz",
        "xls_col_total_abs": "Timp total absență (min)",
        "xls_col_office_total": "Total la birou",
        "xls_col_event_type": "Tip eveniment",
        "xls_col_start": "Început (HH:MM)",
        "xls_col_end": "Sfârșit (HH:MM)",
        "xls_col_duration": "Durată (min)",
        "xls_col_comment": "Comentariu / Motiv",
        "xls_col_total_shifts": "Total ture",
        "xls_col_days_office": "Zile la birou",
        "xls_col_days_remote": "Zile la distanță",
        "xls_col_days_mixed": "Zile mixte",
        "xls_col_late_min": "Întârzieri (min)",
        "xls_col_lunch_min": "Total prânz (min)",
        "xls_col_abs_min": "Total absență (min)",
        "xls_col_remote_total": "Total la distanță",

        # --- Prezumția prezenței, meniu cu 4 butoane, calendar, ieșiri, Web Admin ---
        "btn_concediu": "🏖 Concediu",
        "btn_medical": "🏥 Concediu medical",
        "btn_remote_mode": "🏠 Lucru la distanță",
        "btn_exit_office": "🚪 Ies din oficiu",
        "btn_exit_return": "✅ Am revenit la oficiu",

        "ibtn_scope_one_day": "📅 O zi",
        "ibtn_scope_period": "🗓 Perioadă (De la / Până la)",
        "ibtn_exit_business": "💼 În interes de serviciu (orele nu se scad)",
        "ibtn_exit_personal": "👤 Motive personale (se scad orele)",
        "ibtn_exit_personal_now": "⏱ Ies acum (marchez revenirea)",
        "ibtn_exit_personal_hours": "🕒 Indică durata / orele",
        "ibtn_exit_dur_30": "30 min",
        "ibtn_exit_dur_60": "1 oră",
        "ibtn_exit_dur_90": "1.5 ore",
        "ibtn_exit_dur_120": "2 ore",
        "ibtn_exit_dur_180": "3 ore",
        "ibtn_exit_dur_custom": "✍️ Introdu manual",
        "ibtn_cal_today": "Azi",
        "ibtn_cal_tomorrow": "Mâine",
        "ibtn_confirm_save": "✅ Salvează",
        "ibtn_web_admin_link": "🌐 Deschide Web Admin (editare și Excel)",
        "ibtn_web_admin_short": "🌐 Web Admin",
        "ibtn_adm_export_brief": "📄 Raport scurt (Tabel pontaj pt. semnătură)",
        "ibtn_adm_export_detailed": "📊 Raport extins (Pe ore)",
        "ibtn_adm_period_day": "📆 Pentru 1 zi (azi / dată)",
        "ibtn_adm_period_range": "🗓 Pentru un interval de date",
        "ibtn_adm_period_month": "📅 Pentru toată luna",

        "leave_title_concediu": "🏖 Concediu",
        "leave_title_medical": "🏥 Concediu medical",
        "leave_title_remote": "🏠 Lucru la distanță",
        "leave_choose_scope": "<b>{title}</b>\n\nAlegeți formatul — o zi sau o perioadă:",
        "leave_pick_single_date": "<b>{title}</b>\n\n📅 Alegeți data din calendar:",
        "leave_pick_start_date": "<b>{title}</b>\n\n📅 Alegeți <b>data de început («De la»)</b>:",
        "leave_pick_end_date": (
            "<b>{title}</b>\n\n"
            "Data de început («De la»): <b>{start}</b>\n"
            "📅 Acum alegeți <b>data de sfârșit («Până la»)</b>:"
        ),
        "leave_confirm_prompt": (
            "🔎 <b>Confirmați înregistrarea:</b>\n\n"
            "📌 Tip: <b>{title}</b>\n"
            "📅 Date: <b>{dates_label}</b> ({days_count} zile)\n\n"
            "Apăsați «✅ Salvează» sau trimiteți un comentariu opțional."
        ),
        "leave_saved": (
            "✅ <b>Înregistrare salvată!</b>\n\n"
            "📌 {title}\n"
            "📅 Perioadă: <b>{dates_label}</b> ({days_count} zile){comment_line}"
        ),
        "cal_end_before_start": "⚠️ Data de sfârșit nu poate fi anterioară datei de început ({start}).",
        "err_invalid_date_range": "Data de sfârșit nu poate fi anterioară datei de început.",
        "err_date_range_too_long": "Intervalul de date este prea mare (maxim 95 de zile).",
        "err_already_exit_open": "Aveți deja o ieșire activă din oficiu. Apăsați mai întâi «✅ Am revenit la oficiu».",
        "err_no_open_exit": "Nu aveți nicio ieșire activă din oficiu în acest moment.",
        "err_comment_required": "Comentariul este obligatoriu — indicați motivul sau detaliile (minim 2 caractere).",
        "leave_comment_required_prompt": "\n\n✍️ <b>Scrieți obligatoriu un comentariu</b> (motiv / detalii) ca mesaj pentru a salva cererea:",
        "exit_comment_required_prompt": "✍️ <b>Scrieți obligatoriu un comentariu</b> (motivul ieșirii / detalii) pentru a salva înregistrarea:",

        "bc_morning_text": (
            "🕘 <b>Începem pontajul de la {work_start}.</b>\n"
            "{name}, ești la birou sau întârzii puțin?"
        ),
        "bc_morning_btn_office": "✅ La birou",
        "bc_morning_btn_late": "⏰ Întârzii",
        "bc_morning_btn_remote": "🏠 Remote",
        "bc_morning_office_done": (
            "✅ <b>Status actualizat: «La birou».</b>\n"
            "Pontajul continuă de la <b>{hm}</b>. O zi productivă!"
        ),
        "bc_morning_remote_done": "🏠 <b>V-am marcat lucru la distanță pentru astăzi ({date}).</b>\nO zi productivă!",
        "bc_morning_remote_comment": "Confirmare dimineață: remote",
        "bc_morning_late_eta_prompt": (
            "⏰ <b>Status înregistrat: «Întârzie puțin».</b>\n"
            "Scrie aproximativ la ce oră vei ajunge (de ex. <code>09:30</code>, <code>9.45</code> sau <code>+20</code>), sau alege o opțiune mai jos:"
        ),
        "bc_morning_late_saved": (
            "⏰ <b>Status: «Întârzie puțin» (~{eta}).</b>\n"
            "Când ajungi, apasă «✅ Am ajuns la birou» sau corectează ora reală de start."
        ),
        "bc_late_btn_arrived_now": "✅ Am ajuns la birou",
        "bc_late_btn_adjust_time": "✏️ Indică ora reală de start",
        "bc_late_adjust_prompt": (
            "✏️ Introdu ora reală de începere a lucrului (de ex. <code>09:25</code> sau <code>9.40</code>):"
        ),
        "bc_late_actual_saved": (
            "✅ <b>Ora reală de start a fost salvată: {hm}.</b>\n"
            "Status în raport: «Întârzie puțin»."
        ),
        "bc_late_time_invalid": (
            "⚠️ Nu am putut recunoaște ora. Introduceți în formatul <code>09:30</code>, <code>9.45</code> sau <code>+20</code>."
        ),
        "checkin_status_auto": "În lucru (auto)",
        "checkin_status_on_time": "La birou",
        "checkin_status_late": "Întârzie puțin",

        "bc_evening_text": (
            "🌇 <b>{name}, ziua de lucru s-a încheiat ({work_end}).</b>\n"
            "Încheiați ziua sau doriți să luați ore Extra?"
        ),
        "bc_evening_btn_finish": "🏁 Închei ziua",
        "bc_evening_btn_extra": "⚡ Da, iau Extra",
        "bc_evening_finish_done": "🏁 <b>Ziua de lucru a fost încheiată ({hm}).</b>\nO seară frumoasă!",
        "bc_evening_extra_started": (
            "⚡ <b>Evidența orelor Extra a pornit de la {start_hm}.</b>\n"
            "Vă voi întreba în fiecare oră (următorul mesaj în jur de {next_hm}).\n"
            "Când terminați, apăsați butonul de mai jos."
        ),

        "bc_extra_hourly_text": (
            "⏱ <b>Verificare ore Extra ({now_hm})</b>\n"
            "Ați început Extra la <b>{start_hm}</b> (durată: <b>{elapsed} h</b>).\n"
            "Mai continuați să lucrați?"
        ),
        "bc_extra_btn_continue": "⚡ Continui (+1 h)",
        "bc_extra_btn_finish": "🏁 Încheie și salvează Extra",
        "bc_extra_continued": (
            "⚡ <b>Continuăm evidența Extra (de la {start_hm}).</b>\n"
            "Revin cu o întrebare în jur de <b>{next_hm}</b>."
        ),
        "bc_extra_finish_comment_prompt": (
            "🏁 <b>Finalizarea orelor Extra</b>\n"
            "Interval: <b>{start_hm} – {end_hm}</b> ({hours} h)\n\n"
            "✍️ <b>Scrieți obligatoriu un comentariu</b> (sarcina / proiectul) pentru a salva orele Extra:"
        ),
        "bc_extra_saved_done": (
            "✅ <b>Orele Extra au fost salvate!</b>\n"
            "📅 {date} · <b>{start_hm} – {end_hm}</b> ({hours} h)\n"
            "💬 {comment}\n"
            "🏁 Ziua de lucru a fost încheiată."
        ),
        "bc_extra_already_closed": "Această sesiune Extra a fost deja închisă.",

        "exit_choose_reason": (
            "🚪 <b>Ies din oficiu</b>\n\n"
            "Alegeți motivul:\n"
            "• <b>În interes de serviciu</b> — se înregistrează informativ; ziua de lucru rămâne completă ({hours} h).\n"
            "• <b>Motive personale</b> — orele de absență se scad din ziua de lucru."
        ),
        "exit_business_prompt": (
            "💼 <b>Ieșire în interes de serviciu</b>\n\n"
            "✍️ <b>Scrieți obligatoriu un comentariu</b> (destinație / client / întâlnire).\n"
            "<i>Orele de lucru nu se scad.</i>"
        ),
        "exit_personal_now_prompt": (
            "👤 <b>Ieșire din motive personale</b>\n\n"
            "✍️ <b>Scrieți obligatoriu un comentariu</b> (de ex.: <i>bancă</i>, <i>medic</i>).\n"
            "<i>Timpul de absență se va scădea din ziua de lucru la revenire.</i>"
        ),
        "exit_business_saved": (
            "💼 <b>Ieșirea în interes de serviciu a fost înregistrată ({hm}).</b>{comment_line}\n"
            "✅ Ziua de lucru rămâne completă ({hours} h)."
        ),
        "exit_personal_mode_prompt": (
            "👤 <b>Ieșire din motive personale</b>\n\n"
            "Alegeți cum doriți să înregistrați timpul (se va scădea din {hours} h):"
        ),
        "exit_personal_duration_prompt": (
            "🕒 <b>Cât timp lipsiți din motive personale?</b>\n"
            "Alegeți o opțiune sau introduceți manual (ex.: <code>1.5</code>, <code>2</code> sau <code>14:00-15:30</code>):"
        ),
        "exit_personal_custom_prompt": (
            "✍️ Introduceți durata în ore (ex.: <code>1.5</code> sau <code>2</code>), "
            "minute (ex.: <code>45m</code>) sau interval (<code>14:00-15:30</code>):"
        ),
        "exit_personal_invalid_input": (
            "⚠️ Format nerecunoscut. Încercați <code>1.5</code> (ore), <code>45m</code> sau <code>14:00-15:30</code>:"
        ),
        "exit_personal_now_saved": (
            "👤 <b>Ieșire personală începută la {hm}.</b>{comment_line}\n"
            "Când reveniți — apăsați <b>«✅ Am revenit la oficiu»</b> pentru a calcula exact deducerea."
        ),
        "exit_personal_logged": (
            "👤 <b>Ieșire personală înregistrată ({date}).</b>\n"
            "⏱ Deducere: <b>{deducted}</b>{comment_line}\n"
            "📊 Total net pentru azi: <b>{net_hours} h</b> (din {std_hours} h)."
        ),
        "exit_returned_msg": (
            "✅ <b>Revenirea la oficiu a fost înregistrată ({start_hm} – {end_hm}).</b>\n"
            "⏱ Durată: <b>{duration}</b>\n"
            "{deduction_note}"
        ),
        "exit_return_deducted": "➖ Scăzut din ziua de lucru. Total azi: <b>{net_hours} h</b>.",
        "exit_return_not_deducted": "💼 În interes de serviciu — orele nu se scad ({std_hours} h).",
        "exit_reminder_text": (
            "⏰ <b>Memento:</b> ați marcat o ieșire din oficiu ({reason}) la {start_hm} "
            "(~{elapsed} min în urmă). Dacă ați revenit, apăsați «✅ Am revenit la oficiu»."
        ),

        "ts_status_present": "Prezent",
        "ts_status_remote": "La distanță",
        "ts_status_concediu": "Concediu",
        "ts_status_medical": "Medical",
        "ts_status_absent": "Absent",
        "ts_status_day_off": "Liber",
        "ts_status_no_data": "Fără date",
        "ts_code_present": "P",
        "ts_code_remote": "D",
        "ts_code_concediu": "C",
        "ts_code_medical": "M",
        "ts_code_absent": "A",
        "ts_code_day_off": "L",
        "ts_code_no_data": "—",

        "reg_duplicate_single": (
            "🔎 <b>Un profil similar există deja în baza de date!</b>\n\n"
            "👤 <b>{full_name}</b> (în evidență din {reg_date})\n\n"
            "<b>Sunteți deja în baza de date — sunteți dvs.?</b>\n"
            "• Apăsați <b>«Da, sunt eu»</b> pentru a intra în profilul deja existent.\n"
            "• Sau apăsați <b>«Nu, creează profil nou»</b> pentru a crea un profil separat cu numele <b>{entered_name}</b>."
        ),
        "reg_duplicate_multi": (
            "🔎 <b>În baza de date au fost găsite profiluri similare!</b>\n\n"
            "Ați introdus: <b>{entered_name}</b>\n\n"
            "<b>Sunteți deja în baza de date?</b> Selectați profilul dvs. mai jos pentru a vă conecta, "
            "sau creați un profil nou cu acest nume:"
        ),
        "ibtn_reg_claim_yes": "✅ Da, sunt eu — {name}",
        "ibtn_reg_claim_no": "🆕 Nu, creează profil nou",
        "reg_claimed_completed": (
            "✅ <b>V-ați conectat în profilul existent!</b>\n\n"
            "👤 Profil: <b>{full_name}</b>\n"
            "📅 În evidență din: <b>{reg_date}</b>{role_line}\n"
            "🕒 Program: <b>{work_start} – {work_end}</b>.\n\n"
            "Toate înregistrările și pontajul dvs. sunt păstrate. Folosiți meniul de mai jos."
        ),
        "reg_claim_unavailable": "⚠️ Acest profil este deja asociat sau șters. Creați un profil nou sau reintroduceți numele.",

        "ibtn_adm_add_user": "➕ Adaugă angajat",
        "ibtn_adm_add_today": "📅 Începând de azi ({date})",
        "adm_add_user_prompt": (
            "➕ <b>Adăugare angajat nou</b>\n\n"
            "Trimiteți <b>Numele și Prenumele</b> angajatului (de ex.: <code>Ion Popescu</code>).\n\n"
            "<i>Când angajatul se va înregistra ulterior în bot cu același nume sau prenume, "
            "botul îl va întreba dacă acesta este profilul lui și îl va conecta automat.</i>"
        ),
        "adm_add_user_date_prompt": (
            "📅 <b>Din ce dată încep evidența și rapoartele pentru «{full_name}»?</b>\n\n"
            "Apăsați butonul de mai jos pentru data de azi sau introduceți data în format <code>ZZ.LL.AAAA</code> "
            "(de ex.: <code>12.05.2026</code>):"
        ),
        "adm_add_user_invalid_date": "⚠️ Format de dată invalid. Introduceți data în format <code>ZZ.LL.AAAA</code> (de ex.: <code>12.05.2026</code>):",
        "adm_add_user_created": (
            "✅ <b>Angajatul a fost adăugat în baza de date!</b>\n\n"
            "👤 Nume și prenume: <b>{full_name}</b>\n"
            "📅 În evidență din: <b>{reg_date}</b>\n"
            "📱 Telegram: <i>așteaptă conectarea angajatului</i>\n\n"
            "Rapoartele pentru acest angajat vor începe din <b>{reg_date}</b>. "
            "Când se va înregistra cu acest nume sau prenume, botul îi va propune intrarea în acest profil."
        ),
        "adm_card_unlinked": "⏳ Neasociat (așteaptă autentificare)",
        "adm_card_reg_date": "📅 În evidență din: <b>{date}</b>",

        "ibtn_user_checkout": "🏁 Am plecat (încheie ziua)",
        "ibtn_user_restore_presence": "✅ Încă lucrez (revino)",
        "user_checkout_done": "🏁 Plecarea a fost înregistrată la <b>{hm}</b>. Seară frumoasă!",
        "user_presence_restored": "✅ Prezența la locul de muncă a fost restabilită.",

        "ibtn_adm_clear_all": "🧹 Elimină prezența tuturor",
        "ibtn_adm_clear_one": "👤 Elimină la un angajat",
        "ibtn_adm_autoclear": "⏰ Auto-eliminare zilnică",
        "ibtn_adm_clear_all_yes": "✅ Da, elimină la toți",
        "adm_clear_all_confirm": (
            "🧹 <b>Eliminați prezența activă pentru toți angajații?</b>\n\n"
            "Activi acum la serviciu: <b>{count}</b>.\n"
            "Plecarea va fi marcată la <b>{hm}</b> (orele lucrate ale zilei se păstrează).\n"
            "Cei care au marcat deja plecarea își păstrează ora exactă."
        ),
        "adm_clear_all_done": "✅ Prezența a fost eliminată pentru <b>{count}</b> angajați (plecare: <b>{hm}</b>).",
        "adm_clear_all_none": "ℹ️ Nimeni nu este activ acum în oficiu sau la distanță.",
        "adm_clear_one_title": (
            "👤 <b>Elimină prezența unui angajat</b>\n\n"
            "Alegeți angajatul care a plecat și a uitat să marcheze ({count} activi):"
        ),
        "adm_clear_one_empty": "ℹ️ Nu există angajați activi acum.",
        "adm_clear_one_done": "✅ Prezența pentru <b>{name}</b> a fost eliminată (plecare: <b>{hm}</b>).",
        "adm_restore_one_done": "✅ Prezența pentru <b>{name}</b> a fost restabilită.",
        "ibtn_adm_card_clear_presence": "🚪 Elimină prezența azi",
        "ibtn_adm_card_restore_presence": "↩️ Restabilește prezența azi",

        "adm_autoclear_title": (
            "⏰ <b>Eliminare automată zilnică a prezenței</b>\n\n"
            "Status: <b>{status}</b>\n"
            "Ora zilnică de resetare: <b>{time}</b> ({tz})\n\n"
            "În fiecare zi la <b>{time}</b>, sistemul elimină automat prezența celor care au uitat să marcheze plecarea.\n"
            "<i>Angajații care lucrează după 18:00 și își marchează singuri plecarea își păstrează ora exactă.</i>"
        ),
        "adm_autoclear_on": "🟢 Activată",
        "adm_autoclear_off": "⚪ Dezactivată",
        "ibtn_adm_ac_disable": "⏸ Dezactivează auto-eliminarea",
        "ibtn_adm_ac_enable": "▶️ Activează auto-eliminarea",
        "ibtn_adm_ac_custom": "⌨️ Altă oră (HH:MM)",
        "adm_autoclear_enter_time": (
            "⌨️ Introduceți ora zilnică de auto-eliminare în format <b>HH:MM</b>\n"
            "Exemplu: <code>21:30</code>, <code>22:00</code> sau <code>23:00</code>:"
        ),
        "adm_autoclear_invalid_time": "⚠️ Format invalid. Introduceți <b>HH:MM</b> (ex: <code>22:00</code>):",
        "adm_autoclear_saved": "✅ Auto-eliminarea actualizată: <b>{status}</b> · <b>{time}</b>.",
        "adm_autoclear_scope_all": "👥 Toți angajații",
        "adm_autoclear_scope_sel": "👤 Selectați ({count})",
        "adm_autoclear_scope_line": "Aplicare: <b>{scope}</b>",
        "ibtn_adm_ac_scope_all": "👥 Toți angajații",
        "ibtn_adm_ac_scope_sel": "👤 Selectați ({count})",
        "ibtn_adm_ac_pick_users": "📋 Alege angajații ({count})",
        "adm_autoclear_users_title": "📋 <b>Angajați pentru auto-eliminare</b>\nSelectați: <b>{count}</b>\n\nApăsați pe angajat pentru a-l include sau exclude:",
        "adm_autoclear_back": "⬅️ Înapoi la auto-eliminare",

        "summary_presumption_header": "📋 <b>Statusul meu pentru {date}</b>",
        "summary_presumption_body": (
            "👤 <b>{full_name}</b>\n"
            "📌 Status: <b>{status_label}</b>{default_hint}\n"
            "⏱ Ore calculate: <b>{worked_hours} h</b> (normă {std_hours} h){deducted_line}"
        ),
        "summary_default_hint": " <i>(automat implicit)</i>",
        "summary_deducted_line": "\n➖ Deducere (ieșiri personale): <b>{deducted}</b>",
        "summary_exits_heading": "\n\n<b>Ieșiri din oficiu azi:</b>",
        "summary_upcoming_leaves": "\n\n<b>Înregistrări planificate / recente:</b>",

        "adm_web_link_msg": (
            "🌐 <b>Web Admin — Tabel pontaj și Rapoarte Excel</b>\n\n"
            "Deschideți panoul de mai jos (în Telegram sau browser pe PC) pentru a edita manual "
            "statusul sau orele oricărui angajat și a descărca rapoartele Excel (Scurt și Extins pe ore).\n\n"
            "🔒 <i>Link personal semnat, valabil 24 de ore.</i>"
        ),
        "adm_web_not_configured": (
            "⚠️ <b>Web Admin nu este conectat încă la o adresă HTTPS.</b>\n\n"
            "Pe <b>Bot-Hosting.net</b>, deschideți <b>Domains → Activate → Open</b> (detecție automată) "
            "sau trimiteți comanda:\n"
            "<code>/seturl https://botul-dvs.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_usage": (
            "🌐 <b>Conectare domeniu HTTPS public</b>\n\n"
            "Adresă curentă: <code>{current}</code>\n\n"
            "Pentru a activa Aplicația (/app) și Web Admin (/admin), trimiteți:\n"
            "<code>/seturl https://botul-dvs.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_invalid": (
            "⚠️ Introduceți o adresă HTTPS validă, de exemplu:\n"
            "<code>/seturl https://botul-dvs.apps.bot-hosting.cloud</code>"
        ),
        "adm_seturl_saved": (
            "✅ <b>Adresa publică a fost salvată!</b>\n\n"
            "📱 Aplicație: <code>{app_url}</code>\n"
            "📊 Web Admin: <code>{admin_url}</code>\n\n"
            "Butonul albastru din meniul Telegram «📱 Aplicație» și /admin sunt acum active!"
        ),
        "adm_choose_report_format": "📥 <b>Alegeți tipul raportului:</b>\n\n• <b>Scurt (Tabel pontaj)</b> — matrice pe zile cu statusuri și coloană de semnătură pentru tipărire.\n• <b>Extins</b> — ore exacte, sosire/plecare, ieșiri, concedii și pagini pe luni și zile.",
        "adm_choose_file_type": "📥 <b>{format_title}</b>\n\nAlegeți formatul fișierului (toate rapoartele sunt în limba română — <b>RO</b>):",
        "ibtn_adm_file_xlsx": "📊 Excel (.xlsx) — RO",
        "ibtn_adm_file_html": "🌐 HTML (.html) — RO",
        "ibtn_adm_period_year": "🗓 Pentru tot anul",
        "adm_choose_report_period": "📅 <b>{format_title}</b>\n\nAlegeți perioada de export:",
        "adm_enter_custom_period": (
            "✍️ Introduceți data, luna, anul sau intervalul:\n"
            "• O zi: <code>2026-12-07</code> sau <code>07.12.2026</code>\n"
            "• Interval: <code>01.12.2026 - 15.12.2026</code>\n"
            "• Toată luna: <code>2026-12</code> sau <code>12.2026</code>\n"
            "• Tot anul: <code>2026</code>"
        ),
        "reg_choose_dept": (
            "🏢 <b>Pasul 2 din 3 — Departament</b>\n\n"
            "Angajat: <b>{full_name}</b>\n"
            "Selectați departamentul din lista de mai jos:"
        ),
        "reg_choose_pos": (
            "💼 <b>Pasul 3 din 3 — Funcție</b>\n\n"
            "Angajat: <b>{full_name}</b>\n"
            "Departament: <b>{department}</b>\n"
            "Selectați funcția din listă:"
        ),
        "reg_confirm_full": (
            "📋 <b>Verificați datele de înregistrare:</b>\n\n"
            "👤 Nume și prenume: <b>{full_name}</b>\n"
            "🏢 Departament: <b>{department}</b>\n"
            "💼 Funcție: <b>{position}</b>\n"
            "🌐 Limbă: <b>{language_label}</b>\n\n"
            "Totul este corect?"
        ),
        "reg_pick_from_list_hint": "⚠️ Vă rugăm să selectați din butoanele de mai jos (introducerea liberă este dezactivată).",
        "ibtn_reg_change_dept": "🏢 Schimbă depart.",
        "ibtn_reg_change_pos": "💼 Schimbă funcția",
        "err_invalid_dept_pos": "Selectați un departament și o funcție valide din listă.",
        "exit_will_return_prompt": (
            "🚪 <b>Ieșire din oficiu</b>\n\n"
            "<b>Te întorci astăzi la lucru?</b>\n"
            "• <b>Da</b> — ieșire temporară (la revenire apasă «Am revenit la lucru»).\n"
            "• <b>Nu</b> — restul zilei la distanță sau absență până la finalul zilei."
        ),
        "ibtn_exit_return_yes": "✅ Da, revin astăzi",
        "ibtn_exit_return_no": "🏠 Nu, nu mai revin la birou",
        "exit_no_return_choice_prompt": (
            "🚪 <b>Ieșire fără revenire la birou</b>\n\n"
            "Cum înregistrăm restul zilei de lucru ({hm} – {work_end})?"
        ),
        "ibtn_exit_remote_rest": "🏠 Restul zilei lucrez la distanță",
        "ibtn_exit_absent_rest": "➖ Absent până la finalul zilei",
        "exit_remote_rest_saved": (
            "🏠 <b>Înregistrat: {hm} – {work_end} la distanță.</b>\n"
            "Orele zilei de lucru rămân integrale."
        ),
        "exit_absent_rest_saved": (
            "🚪 <b>Plecare înregistrată la {hm} (fără revenire).</b>\n"
            "➖ Reținut: <b>{deducted}</b>. Lucrat astăzi: <b>{net_hours} h</b>."
        ),
        "leave_title_absent": "🚫 Absență",
        "extra_title": "⚡ Ore suplimentare (Extra)",
    },
}


def t(key: str, lang: str = DEFAULT_LANGUAGE, **kwargs: object) -> str:
    code = normalize_lang(lang)
    table = TRANSLATIONS.get(code, TRANSLATIONS[DEFAULT_LANGUAGE])
    template = table.get(key) or TRANSLATIONS[DEFAULT_LANGUAGE][key]
    if kwargs:
        return template.format(**kwargs)
    return template


def btn_texts(*keys: str) -> frozenset[str]:
    values: set[str] = set()
    for key in keys:
        for code in SUPPORTED_LANGUAGES:
            values.add(TRANSLATIONS[code][key])
    return frozenset(values)


def language_label(lang: str) -> str:
    return LANGUAGE_LABELS[normalize_lang(lang)]


def absence_type_label(absence_type: str, lang: str = DEFAULT_LANGUAGE) -> str:
    key = f"abs_type_{absence_type}"
    code = normalize_lang(lang)
    if key in TRANSLATIONS[code]:
        return TRANSLATIONS[code][key]
    return absence_type


def status_label(status: str, lang: str = DEFAULT_LANGUAGE) -> str:
    key = f"status_{status}"
    code = normalize_lang(lang)
    if key in TRANSLATIONS[code]:
        return TRANSLATIONS[code][key]
    return status


def ts_status_label(status: str, lang: str = DEFAULT_LANGUAGE) -> str:
    key = f"ts_status_{status}"
    code = normalize_lang(lang)
    if key in TRANSLATIONS[code]:
        return TRANSLATIONS[code][key]
    return status


def ts_status_code(status: str, lang: str = DEFAULT_LANGUAGE) -> str:
    key = f"ts_code_{status}"
    code = normalize_lang(lang)
    if key in TRANSLATIONS[code]:
        return TRANSLATIONS[code][key]
    return status[:1].upper()

