# Crowe TimeTrack — Telegram-бот учёта рабочего времени и корпоративный портал

Асинхронный Telegram-бот и веб-интерфейс в корпоративном стиле **Crowe Portal** на **Python 3.11+ / aiogram 3.x / aiohttp / SQLite (`aiosqlite`) / `openpyxl`** для учёта присутствия сотрудников, частичных дней, выходов из офиса, дополнительных часов (Extra) и автоматической выгрузки табелей в Excel (`.xlsx`) и HTML.

## Основные возможности

### 1. Корпоративный интерфейс (Crowe Portal)
- **Telegram Mini App (`/app`)** и **Веб-Админка HR (`/admin`)** оформлены в едином светлом корпоративном стиле **Crowe Portal** (Crowe Navy `#1B3258`, Crowe Gold `#F59E0B`, светлая канва `#F5F7FA`, с переключением на тёмную тему).
- **Левая колонка навигации** на ПК и выдвижное меню на мобильных устройствах.
- Быстрые статусы присутствия («Присутствую / Я ушёл / Я вернулся / Выход из офиса») доступны сразу на главном экране.
- Встроенный раздел **«Информация / Инструкция»** (в левом меню, верхней панели и команде `/help` в боте) на **русском, румынском и английском** языках.

### 2. Строгая 3-шаговая регистрация (Имя → Департамент → Должность)
- Единый строгий порядок в Telegram-боте (`/start`) и в Mini App:
  1. **Имя и фамилия**
  2. **Департамент** — строго из выпадающего списка / кнопок (свободный ввод текста отключён)
  3. **Должность / функция** — строго привязана к выбранному департаменту
- Полная двуязычность (**RU / RO** + EN) для департаментов, должностей и интерфейса.
- Встроенные отделы: **Администрация / Office Manager**, **Бухгалтерия**, **IT**, **Юридический отдел**, **HR**, **Продажи / Маркетинг** + возможность для HR-админа добавлять новые отделы (например, `Stagiari` / `Стажёры`) и переводить сотрудников между отделами без потери истории.

### 3. Частичные дни, точные часы, сценарий выхода из офиса и Extra
- **Часть дня (`Весь день` / `Часть дня с — до` / `Остаток дня удалённо`)** для отпуска, больничного, удалённой работы и отсутствия.
- **Обновлённый сценарий «Выход из офиса»:**
  - Сначала задаётся вопрос: **«Вернёшься ли ты сегодня на работу?»**
  - **Да** → фиксируется временный выход (служебный или личный), появляется кнопка **«Я вернулся на работу»**.
  - **Нет** → выбор: **«Остаток дня удалённо»** (часы сохраняются с разбивкой офис/удалёнка) или **«Не вернусь (остаток дня отсутствует)»** (оставшиеся рабочие часы автоматически вычитаются).
- **4-я категория — Extra / Доп. часы (переработки):** фиксация по количеству часов или интервалу `с — до` с датой и комментарием; учитывается в статистике, Веб-Админке, API портала и Excel-отчётах.

### 4. Веб-Админка HR (`/admin`), QR-страница (`/invite`) и Crowe Portal API
- **Фильтр-чипы по департаментам** с количеством сотрудников (`Все`, `Администрация`, `Бухгалтерия`, `IT`, `Юристы`, `HR`, `Продажи` и др.).
- Переключатель **«Ежедневно | Помесячно»**, 6 KPI-карточек, таблица с заголовками Crowe Navy и редактированием ячеек.
- **Общая ссылка регистрации + автономный SVG QR-код** на `/invite` и во вкладке «QR и Портал API» в админке (`https://t.me/<BOT_USERNAME>?start=register`, без внешних сервисов — работает полностью оффлайн, можно скачать SVG или распечатать постер).
- **Выгрузка Excel (`.xlsx`):**
  - Краткий табель (`Tabel de pontaj`) + HTML-версия для печати
  - Расширенный почасовой отчёт с колонкой **`Extra (h)`**, частичными днями, департаментом, должностью и отдельным листом **«Departamente / Сводка по отделам»**
- **Read-only REST API для интеграции с Crowe Portal:**
  - `GET /api/portal/employees` — список сотрудников с департаментами и должностями
  - `GET /api/portal/summary?from=YYYY-MM-DD&to=YYYY-MM-DD&department=it` — дневная и месячная сводка, отработанные часы, удалёнка, выходы, Extra и разбивка по отделам
  - Авторизация по заголовку `Authorization: Bearer <PORTAL_API_KEY>`

---

## Структура проекта

```text
├── main.py                      # Точка входа (Webhook / Polling, aiohttp-сервер, напоминания)
├── config.py                    # Конфигурация (.env, PORTAL_API_KEY, COMPANY_NAME, токены админа)
├── org_structure.py             # Двуязычный каталог департаментов и должностей (RU / RO / EN)
├── i18n.py                      # Локализация бота (RU / RO / EN)
├── database.py                  # SQLite (users, daily_timesheets, leave_events, office_exits, extra_hours)
├── keyboards.py                 # Клавиатуры 3-шаговой регистрации, выхода из офиса и админ-меню
├── handlers/
│   ├── user.py                  # FSM-сценарии регистрации, отпусков, выходов из офиса
│   └── admin.py                 # Админ-панель Telegram, ссылки /admin и /invite, Excel-выгрузки
├── services/
│   ├── timesheet_service.py     # Расчёт часов, частичных дней, Extra, сводка по отделам, Excel
│   ├── webapp_api.py            # API для Mini App (/api/webapp/*), Админки (/api/admin/*) и Portal (/api/portal/*)
│   └── assistant_service.py     # Текстовый помощник (без голосового ввода)
├── webapp/
│   ├── index.html / style.css / app.js     # Telegram Mini App в стиле Crowe Portal
│   ├── admin.html / admin.css / admin.js   # HR Веб-Админка в стиле Crowe Portal
│   ├── invite.html                         # Страница QR-кода и общей ссылки регистрации
│   └── qr.js                               # Автономный SVG-генератор QR-кодов (без внешних CDN)
└── .env.example
```

---

## Конфигурация (`.env`)

Скопируйте `.env.example` в `.env` и заполните значения (не коммитьте `.env` в Git):

| Переменная | Обязательна | Описание |
|---|---|---|
| `BOT_TOKEN` | Да | Токен Telegram-бота от `@BotFather` |
| `ADMIN_IDS` | Да | Telegram ID HR-администраторов через запятую |
| `BOT_USERNAME` | Рекомендуется | Username бота без `@` (по умолчанию `CroweTime_bot`, нужен для QR-ссылки) |
| `COMPANY_NAME` | Нет | Название компании в заголовках и отчётах (по умолчанию `Crowe`) |
| `PORTAL_API_KEY` | Для портала | Длинный случайный Bearer-токен для доступа Crowe Portal к `/api/portal/*` |
| `ADMIN_WEB_PASSWORD` | Рекомендуется | Пароль для входа в Веб-Админку `/admin` в браузере |
| `WEBHOOK_BASE_URL` | Для Mini App | Публичный `https://` домен сервера (например, `https://time.crowe.md`) |
| `EXTRA_DEPARTMENTS_JSON` | Нет | Дополнительные отделы/должности в JSON (можно также добавлять из Веб-Админки) |
| `HOST` / `PORT` | Нет | Адрес и порт локального HTTP-сервера (по умолчанию `0.0.0.0:8080`) |
| `BOT_MODE` | Нет | `auto`, `polling` или `webhook` (по умолчанию `auto`) |
| `DB_PATH` | Нет | Путь к файлу SQLite (например, `/var/lib/timetrack/attendance.db`) |
| `WORK_START` / `WORK_END` / `WORK_DAY_HOURS` | Нет | График работы (`09:00`–`18:00`, `8` ч) |
| `TIMEZONE` | Нет | Часовой пояс IANA (по умолчанию `Europe/Chisinau`) |

Сгенерировать надёжный `PORTAL_API_KEY`:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## Развёртывание на локальном офисном сервере (Linux / Windows)

Все данные сотрудников и табель хранятся **локально на вашем офисном сервере** в файле SQLite (`attendance.db`). Для работы Telegram Mini App (`/app`) и Веб-Админки (`/admin`) снаружи требуется только **HTTPS-доступ** (Telegram требует валидный TLS-сертификат для WebApp).

### Вариант 1: Ubuntu / Debian Linux (рекомендуется)

#### 1. Установка зависимостей и окружения
```bash
sudo apt update && sudo apt install -y python3 python3-venv sqlite3 git
sudo mkdir -p /opt/timetrack /var/lib/timetrack /var/backups/timetrack
cd /opt/timetrack
# Скопируйте или склонируйте репозиторий в /opt/timetrack
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r python-requirements.txt
cp .env.example .env
nano .env
```
В `.env` укажите:
```dotenv
BOT_TOKEN=ваш_токен
BOT_USERNAME=CroweTime_bot
ADMIN_IDS=ваш_telegram_id
ADMIN_WEB_PASSWORD=надёжный_пароль_админки
PORTAL_API_KEY=сгенерированный_32_байтный_токен
COMPANY_NAME=Crowe
DB_PATH=/var/lib/timetrack/attendance.db
HOST=127.0.0.1
PORT=8080
BOT_MODE=polling
WEBHOOK_BASE_URL=https://time.ваш-домен.md
```

#### 2. Автозапуск через `systemd`
Создайте файл `/etc/systemd/system/timetrack.service`:
```ini
[Unit]
Description=Crowe TimeTrack Bot & Web Portal
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/opt/timetrack
EnvironmentFile=/opt/timetrack/.env
ExecStart=/opt/timetrack/.venv/bin/python /opt/timetrack/main.py
Restart=always
RestartSec=5
User=www-data
Group=www-data

[Install]
WantedBy=multi-user.target
```
Активируйте службу:
```bash
sudo chown -R www-data:www-data /opt/timetrack /var/lib/timetrack
sudo systemctl daemon-reload
sudo systemctl enable --now timetrack
sudo systemctl status timetrack
```

#### 3. HTTPS-прокси (Caddy — автоматический Let's Encrypt за 1 минуту)
Установите Caddy (`sudo apt install -y caddy`) и пропишите в `/etc/caddy/Caddyfile`:
```caddyfile
time.ваш-домен.md {
    reverse_proxy 127.0.0.1:8080
}
```
Перезапустите Caddy: `sudo systemctl reload caddy`.
*(Если у офиса нет внешнего статического IP или открытых портов 80/443, можно использовать **Cloudflare Tunnel (`cloudflared`)** к `http://127.0.0.1:8080` — он выдаст HTTPS без проброса портов на роутере.)*

> Альтернатива с **Nginx + Certbot**: проксируйте `location /` на `http://127.0.0.1:8080` с заголовками `Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto $scheme` и выпустите сертификат командой `sudo certbot --nginx -d time.ваш-домен.md`.

#### 4. Ежедневное резервное копирование SQLite (cron)
Добавьте в `crontab -e` (бэкап каждый день в 02:00 с хранением 30 дней):
```cron
0 2 * * * sqlite3 /var/lib/timetrack/attendance.db ".backup '/var/backups/timetrack/attendance-$(date +\%F).db'" && find /var/backups/timetrack -name 'attendance-*.db' -mtime +30 -delete
```

### Вариант 2: Локальный сервер Windows (PowerShell + NSSM)
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r python-requirements.txt
Copy-Item .env.example .env
# Заполните .env (BOT_TOKEN, ADMIN_IDS, DB_PATH, WEBHOOK_BASE_URL, PORTAL_API_KEY)
.\.venv\Scripts\python.exe main.py
```
Для работы в фоне как службы Windows установите службу через **NSSM** (`nssm install TimeTrack C:\timetrack\.venv\Scripts\python.exe C:\timetrack\main.py`) и проксируйте порт `8080` наружу через Caddy / IIS ARR / Cloudflare Tunnel.

---

## Интеграция с внутренним Crowe Portal (API)

```bash
# Список сотрудников и отделов
curl -H "Authorization: Bearer $PORTAL_API_KEY" \
  "https://time.ваш-домен.md/api/portal/employees"

# Сводка по часам, удалёнке, Extra и отделам за период
curl -H "Authorization: Bearer $PORTAL_API_KEY" \
  "https://time.ваш-домен.md/api/portal/summary?from=2026-12-01&to=2026-12-31&lang=ru"
```

---

## Страница регистрации сотрудников и QR-код

- Откройте `https://time.ваш-домен.md/invite` (или вкладку **«QR и Портал API»** в `/admin`).
- Страница генерирует **автономный SVG QR-код** прямо в браузере без сторонних сервисов.
- Кнопки **«Копировать ссылку»**, **«Скачать SVG»** и **«Распечатать постер»** позволяют быстро разместить QR в офисе.

---

## Деплой на Bot-Hosting.net (альтернатива локальному серверу)
1. В панели **Bot-Hosting.net** создайте Deployment (`Python 3.12`), подключите репозиторий и задайте `BOT_TOKEN`, `ADMIN_IDS`, `ADMIN_WEB_PASSWORD`, `PORTAL_API_KEY` во вкладке **Environment**.
2. Активируйте домен во вкладке **Domains** и откройте ссылку либо выполните `/seturl https://<ваш-домен>` в Telegram.
3. Не запускайте одновременно два инстанса с одним `BOT_TOKEN` (иначе возникнет `TelegramConflictError`).

---

## Локальные тесты

```bash
# Python unit-тесты (регистрация, часы, частичные дни, выходы, Extra, Excel, Portal API)
python3 -m unittest discover -s tests -p "test_*.py" -v

# Тесты превью-сервера и генератора QR-кодов
node --test tests/server.test.mjs
```
