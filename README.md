# Telegram-бот учёта рабочего времени

Локальный асинхронный Telegram-бот на **Python 3.11+ / aiogram 3.x / SQLite (`aiosqlite`) / `openpyxl`** для учёта присутствия сотрудников в офисе, удалённой работы, отлучек, обеденных перерывов и автоматической выгрузки отчётов в Excel (`.xlsx`).

## Возможности

### Бизнес-логика: Презумпция присутствия
- Кнопки «Я пришёл на работу / В офисе» нет — в каждый рабочий день (Пн–Пт) каждому зарегистрированному сотруднику **автоматически засчитывается полный рабочий день (`8 ч`, настраивается через `WORK_DAY_HOURS`)**.
- Отсутствия, дистанционная работа и выходы из офиса фиксируются **только по инициативе сотрудника** (в боте или в Telegram Mini App) либо **вручную администратором** в Веб-Админке.

### Для сотрудников (Telegram-бот + Mini App `/app`)
- **4 основные кнопки с Inline-календарём (и визуальным календарём в Mini App):**
  1. **🏖 Concediu (Отпуск)** — выбор «Один день» или «Период (С / По)».
  2. **🏥 Concediu medical (Больничный)** — выбор «Один день» или «Период (С / По)».
  3. **🏠 Lucru la distanță (Удалённая работа)** — выбор «Один день» или «Период (С / По)» (полный день `8 ч` сохраняется).
  4. **🚪 Ies din oficiu (Выход из офиса):**
     - **💼 По рабочим делам** — фиксируется в журнале информативно, рабочий день остаётся полным (`0 ч` вычета).
     - **👤 По личным делам** — «Выхожу сейчас» (с кнопкой «✅ Вернулся в офис») либо выбор часов/интервала (`1.5 ч`, `14:00-15:30` и т.д.) с автоматическим вычетом из `8 ч`.
- **✨ Telegram Mini App (`/app`)** в фирменном тёплом стиле с дугообразной золотистой шапкой, карточкой статуса, календарём и личной статистикой за месяц.
- **Многоязычность (🇷🇴 Română / 🇷🇺 Русский / 🇬🇧 English)** и регистрация с перепроверкой/редактированием ФИО.

### Для администратора (`/admin` + Веб-Админка `/admin`)
- **🌐 Веб-Админка табеля** (открывается по персональной подписанной ссылке из `/admin` в браузере на ПК или прямо в Telegram):
  - Фильтр по периодам: **1 день**, **Диапазон дат**, **Весь месяц**.
  - Интерактивная таблица **Сотрудники × Дни** с **ручным редактированием** статуса (`Prezent`, `Distanță`, `Concediu`, `Medical`, `Absent`, `Liber`), вычетов и точных отработанных часов до выгрузки отчёта.
  - Журнал выходов из офиса и заявок с возможностью удаления ошибочных записей и управления сотрудниками.
- **Два формата выгрузки Excel (`.xlsx`)** (в Веб-Админке и прямо в Telegram):
  1. **📄 Краткий отчёт (Табель / Tabel de pontaj):** матрица по дням со статусами (`Prezent`, `Concediu`, `Medical`, `Distanță`, `Liber`) и колонкой **«Подпись / Semnătura»**, готовая к печати A4 Landscape.
  2. **📊 Расширенный отчёт (Почасовой):** лист с точными отработанными часами за каждый день (с учётом личных вычетов и ручных правок админа) + лист **«Журнал событий»** со всеми отпусками, выходами и правками.

## Структура проекта

```text
├── main.py                      # Точка входа (Webhook / Polling, aiohttp-сервер, напоминания)
├── config.py                    # Настройки (.env / WORK_DAY_HOURS / подписанные токены админа)
├── i18n.py                      # Локализация (RO / RU / EN)
├── database.py                  # SQLite (users, daily_timesheets, leave_events, office_exits)
├── keyboards.py                 # 4-кнопочное меню, Inline-календарь и клавиатуры админа
├── handlers/
│   ├── user.py                  # FSM-сценарии календаря, выходов из офиса и регистрации
│   └── admin.py                 # Админ-панель, ссылка в Веб-Админку и выгрузка 2 Excel-отчётов
├── services/
│   ├── timesheet_service.py     # Презумпция присутствия и генератор Краткого / Почасового .xlsx
│   ├── webapp_api.py            # API для Mini App (/api/webapp/*) и Веб-Админки (/api/admin/*)
│   └── reports.py               # Фасад отчётов
├── webapp/
│   ├── index.html / style.css / app.js     # Telegram Mini App сотрудника
│   └── admin.html / admin.css / admin.js   # Веб-Админка табеля и отчётов
├── render.yaml
├── .python-version
├── requirements.txt
└── .env.example
```

## Быстрый запуск

### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
Copy-Item .env.example .env
# Укажите BOT_TOKEN и ADMIN_IDS в файле .env
.\.venv\Scripts\python.exe main.py
```

### Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Укажите BOT_TOKEN и ADMIN_IDS в файле .env
python main.py
```

## Конфигурация (`.env`)

Смотрите шаблон в [.env.example](.env.example):
- `BOT_TOKEN` — токен бота от `@BotFather`
- `ADMIN_IDS` — Telegram ID администраторов через запятую
- `WORK_START` / `WORK_END` — график рабочего дня (по умолчанию `09:00` – `18:00`)
- `TIMEZONE` — часовой пояс IANA (по умолчанию `Europe/Chisinau`)
- `LUNCH_FREE_MINUTES` — бесплатный лимит обеда в минутах (по умолчанию `30`)
- `REMINDER_GRACE_MINUTES` — запас минут до напоминания (по умолчанию `5`)
- `BASE_URL` / `WEBAPP_URL` — публичный `https://` адрес для включения Telegram Mini App (`/app`) и Webhook

## Деплой на Bot-Hosting.net (рекомендуется для 24/7 + SQLite + Mini App)

На **Bot-Hosting.net** контейнер работает **24/7 без засыпания**, а диск **постоянный** — файл SQLite (`attendance.db`) сохраняется между перезапусками и попадает в бэкапы.

### Вариант 1: С Telegram Mini App + Webhook (рекомендуется)
1. В панели **Bot-Hosting.net** создайте/откройте Deployment (`Application` → `Python 3.12`), подключите GitHub-репозиторий и укажите `BOT_TOKEN` и `ADMIN_IDS` во вкладке **Environment**.
2. Во вкладке **Domains** активируйте бесплатный HTTPS-поддомен вида `https://<имя>.apps.bot-hosting.cloud`.
3. Во вкладке **Environment** добавьте переменную:
   - `BASE_URL` = `https://<имя>.apps.bot-hosting.cloud`
4. Перезапустите контейнер — бот сам привяжется к системному порту `SERVER_PORT` на `0.0.0.0`, поднимет Mini App по адресу `/app`, добавит кнопку **«📱 Приложение»** в меню бота и кнопку **«✨ Открыть мини-приложение»** в клавиатуре, а также включит защищённый Webhook (`/webhook`).

### Вариант 2: Только Long Polling (без домена и без Mini App)
1. Во вкладке **Startup** проверьте:
   - **Entry file (`STARTUP_FILE`):** `main.py`
   - **Start command:** оставьте `Default`
2. Во вкладке **Environment** добавьте `BOT_TOKEN` и `ADMIN_IDS` (без `BASE_URL`).
3. Нажмите **Save / Start** — бот запустится в лёгком режиме `polling`.

> **Важно:** если раньше бот был запущен на Render или на вашем ПК с тем же `BOT_TOKEN`, остановите старый инстанс, чтобы избежать `TelegramConflictError`.

## Деплой на Render (Dashboard → Web Service)

Бот готов к деплою на **Render** как **Web Service** (работает и на бесплатном тарифе Free):
- На Render бот автоматически определяет переменную `RENDER_EXTERNAL_URL`, поднимает HTTP-сервер на `0.0.0.0:$PORT`, регистрирует Telegram Webhook (`/webhook`) и отдаёт health-check на `/health` и `/`.
- Локально (без `RENDER_EXTERNAL_URL`) бот по-прежнему запускается в режиме `polling`.

### Поля в Render Dashboard (New → Web Service)
- **Language / Runtime:** `Python 3` (версия `3.12` зафиксирована в `.python-version`)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python main.py`
- **Health Check Path (в Advanced / Settings):** `/health`

### Environment Variables на Render
Обязательно добавьте:
- `BOT_TOKEN` — токен бота от `@BotFather`
- `ADMIN_IDS` — ваш Telegram ID (или несколько ID через запятую)

Опционально (уже есть значения по умолчанию):
- `WORK_START=09:00`
- `WORK_END=18:00`
- `TIMEZONE=Europe/Chisinau`
- `LUNCH_FREE_MINUTES=30`
- `REMINDER_GRACE_MINUTES=5`

> **Важно про тариф Free на Render:**
> 1. **Сон сервиса:** бесплатный Web Service засыпает после 15 минут без HTTP-запросов. В режиме Webhook бот сам проснётся при новом сообщении от Telegram (~30–50 сек на первый ответ). Чтобы бот отвечал мгновенно и вовремя слал фоновые напоминания, можно настроить бесплатный пинг на `https://<ваш-сервис>.onrender.com/health` каждые 5–10 минут (например, через UptimeRobot или cron-job.org).
> 2. **Хранение SQLite (`attendance.db`):** на бесплатном тарифе Render файловая система временная — при перезапуске/передеплое файл БД сбрасывается. Для постоянного хранения на платном тарифе Starter подключите Render Persistent Disk (например, `/var/data`) и укажите `DB_PATH=/var/data/attendance.db`.
