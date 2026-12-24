# Техническая документация по API и БД (`@CroweTime_bot` ↔ Admin Panel ↔ Crowe Portal)

> Версия документации актуализирована по состоянию исходного кода репозитория (`main`): [`main.py`](file:///home/antigravity/Tveexty/Tg_Bot/main.py), [`config.py`](file:///home/antigravity/Tveexty/Tg_Bot/config.py), [`database.py`](file:///home/antigravity/Tveexty/Tg_Bot/database.py), [`services/webapp_api.py`](file:///home/antigravity/Tveexty/Tg_Bot/services/webapp_api.py), [`services/timesheet_service.py`](file:///home/antigravity/Tveexty/Tg_Bot/services/timesheet_service.py), [`services/html_report.py`](file:///home/antigravity/Tveexty/Tg_Bot/services/html_report.py).

> **Примечание о полноте данных:** все эндпоинты, таблицы SQLite, схемы JSON, правила авторизации и валидации извлечены напрямую из кодовой базы. Для развёртывания на конкретном стенде уточнить нужно только значения переменных окружения (`<BOT_HOST>`, `BOT_TOKEN`, `ADMIN_WEB_PASSWORD`, `PORTAL_API_KEY`, `WEBHOOK_SECRET`, `DB_PATH`, `TIMEZONE`).

---

## 1. Общая архитектура и схема взаимодействия

Система построена как единый асинхронный Python-сервис на базе **`aiogram 3`** + **`aiohttp`** + **`aiosqlite` (SQLite в режиме WAL)**. Бот, HTTP API, статика Mini App (`/app`), HR Админ-панель (`/admin`), страница QR-приглашения (`/invite`) и read-only интеграционный API (`/api/portal/*`) работают в одном процессе и делят общий экземпляр `Database` и `ReportService`.

```mermaid
flowchart LR
    TG["Telegram Bot (@CroweTime_bot)"] -->|"polling / webhook"| AIO["aiogram 3 Dispatcher"]
    MA["Mini App (/app)"] -->|"HTTPS POST /api/webapp/*"| HTTP["aiohttp Web Server"]
    ADM["HR Admin Panel (/admin)"] -->|"HTTPS GET/POST /api/admin/*"| HTTP
    PORTAL["Crowe Portal (внешняя система)"] -->|"HTTPS GET /api/portal/*"| HTTP

    AIO --> SVC["Сервисы: TimesheetService, ReportService, DailyBroadcastService"]
    HTTP --> SVC
    SVC --> DB[("SQLite (aiosqlite, WAL)")]
    AIO --> DB
    HTTP --> DB
    SVC --> EXP["Excel (.xlsx) / HTML (.html, RO)"]
```

### Ключевые особенности runtime

| Параметр | Значение |
|---|---|
| Режимы запуска бота (`BOT_MODE`) | `auto` (webhook при наличии `WEBHOOK_BASE_URL`, иначе polling), `webhook`, `polling` |
| Лимит тела HTTP-запроса (`client_max_size`) | `6 MiB` (`6 * 1024 * 1024` байт) |
| Заголовки кеширования API-ответов | `Cache-Control: no-store, no-cache, must-revalidate, max-age=0`, `Pragma: no-cache` |
| Версионирование статики | Автоматическая подстановка `?v=<mtime>` для `/app/*`, `/admin/*`, `/invite/*` |
| Часовой пояс по умолчанию | Настраивается через `TIMEZONE` (например, `Europe/Chisinau`) |
| Норма рабочего дня | `STANDARD_WORK_HOURS` (по умолчанию `8.0` ч = `480` мин), график `09:00–18:00` |
| Формат ошибок | `{ "ok": false, "error": "<сообщение>" }` |
| Предупреждение о CORS | Сервер не выставляет CORS-заголовки; запросы браузера ожидаются с того же origin (или через reverse-proxy). |

### HTML-страницы (статика)

| Метод | URL | Файл | Назначение |
|---|---|---|---|
| `GET` | `/` | — | Редирект `302 -> /app` для `Accept: text/html`, иначе JSON health-check |
| `GET` | `/app`, `/app/` | `webapp/index.html` | Telegram Mini App сотрудника |
| `GET` | `/admin`, `/admin/` | `webapp/admin.html` | HR Админ-панель |
| `GET` | `/invite`, `/invite/` | `webapp/invite.html` | Страница QR-приглашения |
| `GET` | `/app/{style.css,app.js,qr.js}`, `/admin/{style.css,app.js,qr.js}`, `/invite/qr.js` | `webapp/*` | Статические ресурсы |

---

## 2. Авторизация и безопасность запросов

В API применяются **3 независимых контура аутентификации**. Все секреты передаются **только через переменные окружения** (`BOT_TOKEN`, `ADMIN_WEB_PASSWORD`, `PORTAL_API_KEY`, `GEMINI_API_KEY`, `ADMIN_IDS`) и никогда не хранятся в коде.

### 2.1. Админ-панель (`/api/admin/*`) — функция `_authenticate_admin`

Проверка выполняется в строгом приоритете:

1. **Подписанный Admin Web Token (HMAC-SHA256)**
   - Формат: `<telegram_id>.<expires_at_unix>.<sig32>`
   - Алгоритм подписи: `HMAC-SHA256(key=BOT_TOKEN, msg="admin-panel:<telegram_id>.<expires_at_unix>")[:32]` (hex).
   - TTL по умолчанию: `86400` секунд (24 часа), минимум `300` секунд.
   - Способы передачи:
     - заголовок `Authorization: Bearer <ADMIN_TOKEN>`;
     - заголовок `X-Admin-Token: <ADMIN_TOKEN>`;
     - query-параметр `?token=<ADMIN_TOKEN>`;
     - поле JSON-тела `{"token": "<ADMIN_TOKEN>"}`.
   - Дополнительно проверяется, что `telegram_id` входит в `ADMIN_IDS` **или** имеет `users.role = 'admin'` в БД.

2. **Telegram WebApp `initData`**
   - Передача: заголовок `X-Telegram-Init-Data` или поле тела `initData`.
   - Валидация через `aiogram.utils.web_app.safe_parse_webapp_init_data(bot_token, raw_init_data)` (HMAC-SHA256 по спецификации Telegram `WebAppData`).
   - Максимальный возраст `auth_date`: **`86400` секунд (24 часа)**.
   - Проверка роли: пользователь должен входить в `ADMIN_IDS` или иметь `users.role = 'admin'`, иначе возвращается **`403 Forbidden`**.

3. **Веб-пароль `ADMIN_WEB_PASSWORD` (опциональный)**
   - Передача: заголовок `X-Admin-Password` или поле JSON-тела `password`.
   - Сравнение через `hmac.compare_digest` (защита от timing-атак).
   - **Rate-limit:** максимум `10` неудачных попыток за `300` секунд с одного IP (`X-Forwarded-For` / `request.remote`). При превышении — **`429 Too Many Requests`**.

### 2.2. Mini App (`/api/webapp/*`) — функции `_get_authenticated_context`, `_require_registered`

- Все эндпоинты требуют валидный **Telegram WebApp `initData`** (`X-Telegram-Init-Data` или `body.initData`).
- Все эндпоинты, кроме `/api/webapp/state`, `/api/webapp/register` и `/api/webapp/language`, требуют, чтобы пользователь был зарегистрирован в таблице `users` (иначе `400 Bad Request`).
- Эндпоинты `/api/webapp/admin/*` дополнительно проверяют `user.is_admin or settings.is_admin_id(user.telegram_id)` (иначе `403 Forbidden`).

### 2.3. Интеграционный API Crowe Portal (`/api/portal/*`) — функция `_authenticate_portal`

- Заголовок `Authorization: Bearer <PORTAL_API_KEY>` или `X-Portal-Api-Key: <PORTAL_API_KEY>` (`hmac.compare_digest`).
- Либо (fallback) любой валидный способ авторизации администратора из п. 2.1.

### 2.4. Роли и ограничения доступа

| Роль | Описание | Доступные маршруты |
|---|---|---|
| `employee` | Обычный зарегистрированный сотрудник | `/api/webapp/*` (только свои данные + безопасный публичный срез команды в `/api/webapp/roster`) |
| `admin` | Администратор (`ADMIN_IDS`: `{9213284184, 9211827631}` по умолчанию + `users.role = 'admin'`) | `/api/webapp/*`, `/api/webapp/admin/*`, `/api/admin/*`, `/api/portal/*` |
| `portal` | Внешняя интеграция с ключом `PORTAL_API_KEY` | Только read-only `GET /api/portal/employees`, `GET /api/portal/summary` |

**Дополнительные меры защиты:**
- Запрещено удалять собственную учётную запись администратора или любого другого администратора (`403`).
- В публичном ответе `/api/webapp/roster` для `employee` скрыты `telegram_id`, `note`, `deducted_minutes`, `worked_minutes`, `sessions`, `arrival_marked_by`, `departure_marked_by`.
- Встроенная защита от XSS: все пользовательские строки экранируются перед вставкой в HTML-отчёты и сообщения Telegram.

---

## 3. Справочник эндпоинтов

Все защищённые `/api/admin/*` эндпоинты при отсутствии/невалидности авторизации возвращают:
```json
{ "ok": false, "error": "Admin authorization required. Open the link from /admin in Telegram." }
```
*(HTTP `401 Unauthorized`)*

При передаче валидного `initData` от обычного сотрудника:
```json
{ "ok": false, "error": "Admin access required" }
```
*(HTTP `403 Forbidden`)*

При необработанной ошибке сервера aiohttp возвращает `500 Internal Server Error` (стандартный ответ сервера; рекомендуется перехватывать и логировать на уровне reverse-proxy / клиента).

---

### 3.1. Служебные эндпоинты

#### `GET /health` · `GET /healthz`
- **Назначение:** проверка доступности сервиса и БД SQLite.
- **Авторизация:** не требуется.
- **Ответ `200 OK` (`503` если БД недоступна):**
```json
{
  "status": "ok",
  "service": "tg-attendance-bot",
  "mode": "webhook",
  "webapp": true,
  "voice_server_enabled": false,
  "public_url": "https://<BOT_HOST>"
}
```

---

### 3.2. Табель, статистика и экспорт отчётов (`/api/admin/*`)

#### `GET /api/admin/timesheet`
- **Назначение:** основной эндпоинт HR-панели. Запускает утренний автостарт (`auto_start_workday_if_due`), рассчитывает табель за период, KPI, сводку по департаментам, журналы заявок/выходов/Extra, а также возвращает оргструктуру и настройки кастомизации.
- **Headers:** `Authorization: Bearer <ADMIN_TOKEN>` (или иной способ из п. 2.1).
- **Query-параметры:**
  - `start` (optional, `YYYY-MM-DD`) — начало периода (по умолчанию 1-е число текущего месяца).
  - `end` (optional, `YYYY-MM-DD`) — конец периода (по умолчанию последний день текущего месяца; максимум **366 дней**). Если `end < start`, сервер автоматически меняет их местами.
  - `lang` (optional, `ru | ro | en`) — язык локализации лейблов.
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "language": "ru",
  "company_name": "Crowe",
  "customization": { "work_start": "09:00", "work_end": "18:00", "...": "..." },
  "bot_username": "CroweTime_bot",
  "bot_register_link": "https://t.me/CroweTime_bot?start=register",
  "invite_url": "/invite",
  "org_catalog": [
    {
      "key": "legal",
      "name": "Юридический отдел",
      "short_name": "Legal",
      "is_custom": false,
      "positions": [{ "key": "lawyer", "name": "Юрист" }]
    }
  ],
  "departments_summary": [
    {
      "department_key": "legal",
      "department_label": "Юридический отдел",
      "employees": 4,
      "present": 3,
      "remote": 1,
      "out_now": 0,
      "leave": 0,
      "worked_minutes": 1920,
      "worked_hours": 32.0,
      "extra_hours": 2.0,
      "deducted_hours": 0.0
    }
  ],
  "period": {
    "start": "2026-12-01",
    "end": "2026-12-31",
    "today": "2026-12-24",
    "now_hm": "14:20",
    "timezone": "Europe/Chisinau",
    "standard_work_hours": 8.0,
    "standard_work_minutes": 480
  },
  "auto_clear": {
    "enabled": true,
    "time": "22:00",
    "scope": "all",
    "user_ids": [],
    "last_run_date": "2026-12-23"
  },
  "kpi": {
    "employees": 12,
    "present_today": 8,
    "remote_today": 2,
    "active_now": 11,
    "departed_today": 0,
    "concediu_today": 1,
    "medical_today": 0,
    "deducted_hours_period": 4.5,
    "extra_hours_period": 14.0,
    "manual_edits": 2
  },
  "dates": [
    { "iso": "2026-12-01", "day": 1, "weekday": 1, "is_weekend": false }
  ],
  "rows": [
    {
      "user": {
        "id": 101,
        "telegram_id": 9211827631,
        "is_linked": true,
        "registered_date": "2026-01-05",
        "registered_dmy": "05.01.2026",
        "full_name": "Alina Degteva",
        "department_key": "legal",
        "position_key": "junior_lawyer",
        "department_label": "Юридический отдел",
        "position_label": "Младший юрист",
        "role": "admin",
        "is_admin": true,
        "language": "ru",
        "today_bucket": "in_office",
        "today_status": "present",
        "today_checkin_status": "on_time",
        "today_expected_arrival": null,
        "today_display_status": "На месте",
        "today_departure": null,
        "today_departure_by": null,
        "auto_clear_time": null
      },
      "total_worked_hours": 144.0,
      "total_deducted_hours": 0.0,
      "total_extra_hours": 2.0,
      "cells": {
        "2026-12-24": {
          "status": "present",
          "has_data": true,
          "code": "P",
          "label": "Присутствует",
          "display_status_label": "На месте",
          "checkin_status": "on_time",
          "expected_arrival_time": null,
          "is_weekend": false,
          "is_default": false,
          "is_manual_override": false,
          "worked_minutes": 480,
          "worked_hours": 8.0,
          "worked_hours_str": "8",
          "deducted_minutes": 0,
          "extra_minutes": 0,
          "extra_hours": 0.0,
          "partial_leave_display": "",
          "remote_rest_from": null,
          "worked_minutes_override": null,
          "note": "",
          "exits": [
            {
              "id": 15,
              "user_id": 101,
              "work_date": "2026-12-24",
              "reason_type": "business",
              "is_deductible": false,
              "start_time": "2026-12-24T11:15:00+02:00",
              "end_time": "2026-12-24T12:30:00+02:00",
              "start_hm": "11:15",
              "end_hm": "12:30",
              "returned_at": "2026-12-24T12:30:00+02:00",
              "returned_hm": "12:30",
              "is_returned": true,
              "can_return": false,
              "duration_minutes": 75,
              "elapsed_minutes": 75,
              "elapsed_seconds": 4500,
              "is_open": false,
              "will_return": true,
              "after_exit_mode": "return",
              "comment": "Встреча в банке"
            }
          ],
          "arrival_mode": "exact",
          "arrival_time": "09:00",
          "arrival_time_end": null,
          "arrival_display": "09:00",
          "arrival_marked_by": "self",
          "departure_time": null,
          "departure_marked_by": null,
          "sessions": [
            { "id": 42, "start_time": "09:00", "end_time": null, "start_marked_by": "self", "end_marked_by": null, "is_open": true }
          ],
          "sessions_display": "09:00–...",
          "timeline_display": "Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе",
          "office_intervals_display": "09:00–11:15; 12:30–...",
          "timeline_events": [
            { "type": "start", "time": "09:00" },
            { "type": "exit", "time": "11:15", "open": false, "reason": "business", "comment": "Встреча в банке" },
            { "type": "return", "time": "12:30", "reason": "business", "comment": "Встреча в банке" }
          ],
          "has_exit_return": true,
          "is_checked_in": true,
          "is_departed": false
        }
      }
    }
  ],
  "leaves": [],
  "exits": [],
  "extra_entries": []
}
```
- **Ошибки:**
  - `400`: `{"ok": false, "error": "Period max 366 days"}` / `{"ok": false, "error": "Invalid date format"}`
  - `401` / `403` / `429`

#### `POST /api/admin/timesheet/update`
- **Назначение:** ручное редактирование ячейки табеля (статус, приход, уход, утренний статус, вычеты, override часов, заметка).
- **Request Body:**
```json
{
  "user_id": 101,
  "work_date": "2026-12-24",
  "status": "present",
  "deducted_minutes": 0,
  "worked_minutes_override": null,
  "note": "Уточнение времени HR",
  "update_arrival": true,
  "arrival_mode": "exact",
  "arrival_time": "09:15",
  "arrival_time_end": null,
  "update_departure": true,
  "departure_time": "18:00",
  "update_checkin_status": true,
  "checkin_status": "late",
  "expected_arrival_time": "09:30"
}
```
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "cell": {
    "status": "present",
    "checkin_status": "late",
    "expected_arrival_time": "09:30",
    "worked_minutes": 480,
    "worked_hours": 8.0,
    "deducted_minutes": 0,
    "worked_minutes_override": null,
    "is_manual_override": true,
    "note": "Уточнение времени HR",
    "arrival_mode": "exact",
    "arrival_time": "09:15",
    "arrival_time_end": null,
    "arrival_display": "09:15",
    "arrival_marked_by": "admin",
    "departure_time": "18:00",
    "is_checked_in": true
  }
}
```
- **Ошибки:** `400` (`Invalid parameters`, `Invalid status`, `Invalid checkin_status`), `404` (`Employee not found`), `401`, `403`.
- **Поведение:** при переводе `status` в значение, отличное от `"present"`, сервер автоматически сбрасывает `checkin_status` и `expected_arrival_time` в `null`.

#### `POST /api/admin/timesheet/reset`
- **Назначение:** сброс ручных правок ячейки табеля к расчётным значениям по умолчанию.
- **Request Body:** `{ "user_id": 101, "work_date": "2026-12-24" }`
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "cell": {
    "status": "present",
    "worked_minutes": 480,
    "worked_hours": 8.0,
    "deducted_minutes": 0,
    "is_manual_override": false,
    "note": ""
  }
}
```
- **Ошибки:** `400` (`Invalid parameters`), `401`, `403`.

#### `GET /api/admin/export`
- **Назначение:** генерация и скачивание/открытие отчёта **строго на румынском языке** (`ro`) в формате Excel (`.xlsx`) или интерактивного многостраничного HTML (`.html`).
- **Query-параметры:**
  - `format`: `detailed` (default) | `brief`
  - `file_type`: `xlsx` (default) | `html`
  - `disposition`: `attachment` (default) | `inline` (только для `html`)
  - `year`: `2020..2100` (если передан — формируется годовой отчёт `YYYY-01-01 .. YYYY-12-31`)
  - `start`, `end`: `YYYY-MM-DD` (максимум 366 дней; если не заданы — текущий месяц)
- **Ответ `200 OK`:** бинарный `.xlsx` (`application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`) или `text/html; charset=utf-8` с `Content-Disposition`.
- **Ошибки:** `400` (`Period max 366 days`, `Invalid date`), `401`, `403`.

---

### 3.3. Управление сотрудниками (`/api/admin/user/*`)

#### `POST /api/admin/user/create`
- **Назначение:** создать непривязанный профиль сотрудника (Telegram ID не требуется; сотрудник сможет привязать его при регистрации, подтвердив совпадение имени).
- **Request Body:**
```json
{
  "full_name": "Ion Popescu",
  "language": "ro",
  "department_key": "legal",
  "position_key": "lawyer",
  "registered_date": "2026-12-01"
}
```
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "user": {
    "id": 108,
    "telegram_id": null,
    "is_linked": false,
    "registered_date": "2026-12-01",
    "registered_dmy": "01.12.2026",
    "full_name": "Ion Popescu",
    "department_key": "legal",
    "position_key": "lawyer",
    "department_label": "Departamentul Juridic",
    "position_label": "Jurist",
    "role": "employee",
    "is_admin": false,
    "language": "ro"
  }
}
```
- **Ошибки:** `400` (`Invalid full name`, `Invalid registered_date`, invalid department/position), `401`, `403`.

#### `POST /api/admin/user/rename`
- **Request Body:** `{ "user_id": 108, "full_name": "Ion Popescu-Munteanu" }`
- **Ответ `200 OK`:** `{ "ok": true, "full_name": "Ion Popescu-Munteanu" }`
- **Ошибки:** `400` (`Invalid user_id`, `Invalid full name (FIO only)`), `404` (`Not found`), `401`, `403`.

#### `POST /api/admin/user/org`
- **Назначение:** перевод сотрудника в другой департамент и/или должность.
- **Request Body:** `{ "user_id": 108, "department_key": "audit", "position_key": "auditor" }`
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "user_id": 108,
  "department_key": "audit",
  "position_key": "auditor",
  "department_label": "Audit",
  "position_label": "Auditor"
}
```
- **Ошибки:** `400`, `404`, `401`, `403`.

#### `POST /api/admin/user/start-date`
- **Назначение:** изменить дату начала учёта (`registered_date`). Дни до этой даты не учитываются и не отображаются как пропуски.
- **Request Body:** `{ "user_id": 108, "registered_date": "2026-11-15" }`
- **Ответ `200 OK`:** `{ "ok": true, "registered_date": "2026-11-15", "registered_dmy": "15.11.2026" }`
- **Ошибки:** `400`, `404`, `401`, `403`.

#### `POST /api/admin/user/auto-clear`
- **Назначение:** индивидуальное время ежедневного авто-снятия присутствия для конкретного сотрудника (`null` / `""` — использовать общее время).
- **Request Body:** `{ "user_id": 108, "auto_clear_time": "20:30" }`
- **Ответ `200 OK`:** `{ "ok": true, "user_id": 108, "auto_clear_time": "20:30" }`
- **Ошибки:** `400`, `404`, `401`, `403`.

#### `POST /api/admin/user/delete`
- **Назначение:** полное удаление учётной записи сотрудника (каскадное удаление связанных записей и FSM-состояния; позволяет пройти регистрацию заново).
- **Request Body:** `{ "user_id": 108 }`
- **Ответ `200 OK`:** `{ "ok": true }`
- **Ошибки:**
  - `400` (`Invalid user_id`)
  - `403` (`Cannot delete your own admin account` / `Cannot delete an administrator account`)
  - `404` (`Not found`)
  - `401`

---

### 3.4. Присутствие и авто-сброс (`/api/admin/presence/*`, `/api/admin/auto-clear`)

#### `POST /api/admin/presence/clear-one`
- **Назначение:** снять присутствие (отметить уход) у одного сотрудника или восстановить его (`action: "restore"`).
- **Request Body:**
```json
{
  "user_id": 108,
  "work_date": "2026-12-24",
  "action": "clear",
  "departure_time": "18:00",
  "note": "Ушёл и забыл отметиться"
}
```
- **Ответ `200 OK`:** `{ "ok": true, "user_id": 108, "action": "clear", "departure_time": "18:00" }`
- **Ошибки:** `400`, `404` (`Employee not found`), `401`, `403`.

#### `POST /api/admin/presence/clear-all`
- **Назначение:** массовое снятие присутствия у всех активных сотрудников на указанную дату.
- **Request Body:** `{ "work_date": "2026-12-24", "departure_time": "18:00" }`
- **Ответ `200 OK`:** `{ "ok": true, "cleared_count": 7, "departure_time": "18:00", "work_date": "2026-12-24" }`
- **Ошибки:** `400`, `401`, `403`.

#### `GET /api/admin/auto-clear` · `POST /api/admin/auto-clear`
- **Назначение:** чтение/обновление настроек ежедневного автоматического снятия присутствия.
- **Request Body (`POST`):**
```json
{
  "enabled": true,
  "time": "22:00",
  "scope": "selected",
  "user_ids": [101, 108]
}
```
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "auto_clear": {
    "enabled": true,
    "time": "22:00",
    "scope": "selected",
    "user_ids": [101, 108],
    "last_run_date": null
  }
}
```
- **Ошибки:** `400`, `401`, `403`.

---

### 3.5. Выходы из офиса, заявки и Extra-часы (`/api/admin/exit/*`, `leave/*`, `extra/*`)

#### `POST /api/admin/exit/delete`
- **Request Body:** `{ "exit_id": 15 }`
- **Ответ `200 OK`:** `{ "ok": true }`
- **Ошибки:** `400` (`Invalid exit_id`), `404` (`Not found`), `401`, `403`.

#### `POST /api/admin/leave/delete`
- **Request Body:** `{ "leave_id": 22 }`
- **Ответ `200 OK`:** `{ "ok": true }`
- **Ошибки:** `400` (`Invalid leave_id`), `404` (`Not found`), `401`, `403`.

#### `POST /api/admin/extra`
- **Назначение:** начисление Extra-часов (переработки) сотруднику от имени HR (комментарий необязателен, в отличие от Mini App).
- **Request Body:**
```json
{
  "user_id": 108,
  "work_date": "2026-12-24",
  "duration_minutes": 120,
  "start_time": "18:00",
  "end_time": "20:00",
  "comment": "Закрытие квартального отчёта"
}
```
*(Можно передать `hours: 2.0` вместо `duration_minutes`.)*
- **Ответ `200 OK`:** `{ "ok": true, "id": 9, "duration_minutes": 120 }`
- **Ошибки:** `400`, `401`, `403`.

#### `POST /api/admin/extra/delete`
- **Request Body:** `{ "extra_id": 9 }`
- **Ответ `200 OK`:** `{ "ok": true }`
- **Ошибки:** `400` (`Invalid extra_id`), `404` (`Not found`), `401`, `403`.

---

### 3.6. Оргструктура и настройки портала (`/api/admin/org/*`, `/api/admin/customization`)

#### `POST /api/admin/org/department`
- **Request Body:**
```json
{
  "key": "tax_advisory",
  "label_ru": "Налоговый консалтинг",
  "label_ro": "Consultanță fiscală",
  "label_en": "Tax Advisory",
  "positions": [
    { "key": "tax_senior", "name_ru": "Старший консультант", "name_ro": "Consultant senior", "name_en": "Senior Consultant" }
  ]
}
```
- **Ответ `200 OK`:** `{ "ok": true, "org_catalog": [ ... ] }`
- **Ошибки:** `400`, `401`, `403`.

#### `POST /api/admin/org/position`
- **Request Body:** `{ "department_key": "tax_advisory", "name_ru": "Менеджер", "name_ro": "Manager", "name_en": "Manager" }`
- **Ответ `200 OK`:** `{ "ok": true, "org_catalog": [ ... ] }`
- **Ошибки:** `400`, `401`, `403`.

#### `POST /api/admin/org/department/delete`
- **Назначение:** удалить пользовательский отдел (базовые отделы удалять нельзя).
- **Request Body:** `{ "department_key": "tax_advisory" }`
- **Ответ `200 OK`:** `{ "ok": true, "org_catalog": [ ... ] }`
- **Ошибки:** `400` (`Cannot delete default department`), `401`, `403`.

#### `GET /api/admin/customization` · `POST /api/admin/customization`
- **Назначение:** чтение/сохранение кастомизации HR-портала, расписания, рассылок и настроек отчётов/PDF (хранится в `app_settings` под ключом `portal_customization`).
- **Request Body (`POST`, частичное обновление):**
```json
{
  "company_name": "Crowe",
  "portal_subtitle": "HR · Учёт рабочего времени",
  "sidebar_accent": "navy",
  "brand_accent": "gold",
  "default_theme": "light",
  "default_lang": "ru",
  "table_density": "comfortable",
  "default_sort": "name",
  "work_start": "09:00",
  "work_end": "18:00",
  "work_hours": 8.0,
  "lunch_free_minutes": 30,
  "late_grace_minutes": 10,
  "work_days": [1, 2, 3, 4, 5],
  "hours_rounding": "exact",
  "morning_reminder_enabled": true,
  "morning_reminder_time": "09:00",
  "evening_reminder_enabled": true,
  "evening_reminder_time": "18:00",
  "require_exit_comment": true,
  "report_default_format": "detailed",
  "report_lang": "auto",
  "pdf_orientation": "landscape",
  "report_include_extra": true,
  "report_include_signatures": true,
  "report_signer_hr": "HR Manager",
  "report_signer_director": "Managing Partner"
}
```
- **Ответ `200 OK`:** `{ "ok": true, "customization": { ... } }`

---

### 3.7. Внешний API Crowe Portal (`/api/portal/*`, read-only)

Авторизация: `Authorization: Bearer <PORTAL_API_KEY>` (или `X-Portal-Api-Key`, или токен админа).

#### `GET /api/portal/employees`
- **Query:** `lang` (`ro` default | `ru` | `en`).
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "company": "Crowe",
  "date": "2026-12-24",
  "language": "ro",
  "departments": [ ... ],
  "employees": [
    {
      "id": 101,
      "telegram_id": 9211827631,
      "full_name": "Alina Degteva",
      "department_key": "legal",
      "department_label": "Departamentul Juridic",
      "position_key": "junior_lawyer",
      "position_label": "Jurist junior",
      "is_linked": true,
      "registered_date": "2026-01-05",
      "today": {
        "date": "2026-12-24",
        "status": "present",
        "status_label": "Prezent",
        "arrival_time": "09:00",
        "departure_time": null,
        "timeline_display": "Start 09:00 → Ieșire 11:15 → Revenire 12:30 → În lucru",
        "office_intervals_display": "09:00–11:15; 12:30–...",
        "worked_hours": 8.0,
        "deducted_hours": 0.0,
        "extra_hours": 0.0,
        "partial_leave_display": "",
        "remote_rest_from": null
      }
    }
  ]
}
```
- **Ошибки:** `401`.

#### `GET /api/portal/summary`
- **Query:** `start` (alias `from`), `end` (alias `to`), `department` (optional key), `lang` (`ro | ru | en`). Максимум 366 дней.
- **Ответ `200 OK`:**
```json
{
  "ok": true,
  "company": "Crowe",
  "period": { "start": "2026-12-01", "end": "2026-12-31" },
  "language": "ro",
  "departments": [ ... ],
  "employees": [
    {
      "id": 101,
      "full_name": "Alina Degteva",
      "department_key": "legal",
      "department_label": "Departamentul Juridic",
      "position_key": "junior_lawyer",
      "position_label": "Jurist junior",
      "worked_hours": 144.0,
      "deducted_hours": 0.0,
      "extra_hours": 2.0,
      "total_with_extra_hours": 146.0
    }
  ]
}
```
- **Ошибки:** `400` (`Period max 366 days`, `Invalid date`), `401`.

---

### 3.8. Встроенные админ-эндпоинты Mini App (`/api/webapp/admin/*`)

Все принимают `POST` с `X-Telegram-Init-Data` от пользователя с правами `admin` и возвращают обновлённый state-payload Mini App (`_build_state_payload`).

| Метод и URL | Request Body | Доп. поля ответа |
|---|---|---|
| `POST /api/webapp/admin/roster` | `{}` | `{ "ok": true, "office_roster": { ... } }` (с админ-полями) |
| `POST /api/webapp/admin/mark-arrival` | `{ "user_id": 108, "work_date": "2026-12-24", "mode": "exact \| range \| clear", "arrival_time": "09:10", "arrival_time_end": null, "note": "" }` | state |
| `POST /api/webapp/admin/clear-presence` | `{ "user_id": 108, "work_date": "2026-12-24", "action": "clear \| restore", "departure_time": "18:00", "note": "" }` | state |
| `POST /api/webapp/admin/clear-all-presence` | `{ "work_date": "2026-12-24", "departure_time": "18:00" }` | state + `"cleared_count": N` |
| `POST /api/webapp/admin/auto-clear` | `{ "enabled": true, "time": "22:00", "scope": "all \| selected", "user_ids": [] }` | state + `"auto_clear": { ... }` |

---

### 3.9. Ключевые клиентские эндпоинты Mini App (`/api/webapp/*`)

Все маршруты используют метод **`POST`**, заголовок `X-Telegram-Init-Data` и возвращают полный обновлённый state-объект (`_build_state_payload`), включая `today.timeline_display`, `today.office_intervals_display`, `today.timeline_events`, `today.has_exit_return` и `open_exit`.

| URL | Назначение | Основные поля Request Body |
|---|---|---|
| `/api/webapp/state` | Получить состояние, календарь, команду и запустить утренний автостарт | `{ "month": "2026-12" }` (optional) |
| `/api/webapp/register` | Регистрация ФИО/отдел/должность или привязка существующего профиля | `{ "full_name", "department_key", "position_key", "language", "claim_user_id?", "force_create?" }` (возвращает `409` если профиль уже занят) |
| `/api/webapp/language` | Смена языка (`ru \| ro \| en`) | `{ "language": "ro" }` |
| `/api/webapp/checkin` | Отметить приход / подтвердить присутствие | `{}` |
| `/api/webapp/morning/confirm` | Утреннее подтверждение «На месте» (сохраняет старт `09:00`) | `{}` |
| `/api/webapp/morning/late` | Отметка «Немного опаздываю» + ожидаемое время прибытия | `{ "expected_arrival_time": "09:30" }` |
| `/api/webapp/arrival/adjust` | Коррекция фактического старта (`"now"` или `HH:MM`), сохраняет статус `late` | `{ "arrival_time": "09:24" }` |
| `/api/webapp/checkout` | Завершить рабочий день («Я ушёл») | `{}` |
| `/api/webapp/checkout/undo` | Отменить завершение дня («Я ещё на работе») | `{}` |
| `/api/webapp/leave` | Заявка: отпуск, больничный, удалёнка (`comment` ≥ 2 символов обязателен) | `{ "event_type": "concediu\|medical\|remote\|absent", "start_date", "end_date", "day_scope": "full\|partial\|rest_of_day", "start_time?", "end_time?", "duration_minutes?", "comment" }` |
| `/api/webapp/leave/cancel` | Отмена своей заявки (`404` если не найдена) | `{ "event_id": 22 }` |
| `/api/webapp/exit` | Выход из офиса (`comment` ≥ 2 символов обязателен) | `{ "work_date", "will_return": true, "reason_type": "business\|personal", "mode": "log\|now\|hours\|closed", "start_hm?", "end_hm?", "duration_minutes?", "after_exit_mode": "return\|remote_rest\|absent_rest", "comment" }` |
| `/api/webapp/exit/return` | Возврат в офис («Я вернулся на работу»); закрывает выход и перестраивает `timeline_display` | `{ "exit_id": 15 }` (`exit_id` optional) |
| `/api/webapp/exit/delete` | Удаление своего выхода | `{ "exit_id": 15 }` |
| `/api/webapp/extra` | Добавление Extra-часов (`comment` ≥ 2 символов обязателен) | `{ "work_date", "hours?" , "duration_minutes?", "start_time?", "end_time?", "comment" }` |
| `/api/webapp/extra/delete` | Удаление своей записи Extra | `{ "extra_id": 9 }` |
| `/api/webapp/note` | Добавление заметки в календарь | `{ "note_date": "2026-12-24", "text": "..." , "month?" }` |
| `/api/webapp/note/delete` | Удаление заметки | `{ "note_id": 5, "month?" }` |
| `/api/webapp/assistant` | Текстовый ассистент (до 500 симв.; `502` при ошибке внешнего API) | `{ "message": "завтра удалёнка", "language?", "history?" }` |
| `/api/webapp/assistant/clear` | Очистка истории ассистента | `{}` |
| `/api/webapp/roster` | Список «Кто в офисе / Удалённо» (публичный срез без приватных полей для `employee`) | `{}` |

---

## 4. Структура базы данных SQLite

Файл БД настраивается через `DB_PATH`, работает в режиме `WAL` с `PRAGMA foreign_keys = ON`.

```mermaid
erDiagram
    users ||--o{ daily_timesheets : "has"
    users ||--o{ presence_sessions : "has"
    users ||--o{ office_exits : "logs"
    users ||--o{ leave_events : "requests"
    users ||--o{ extra_hours : "logs"
    users ||--o{ calendar_notes : "writes"
    users ||--o{ assistant_messages : "chats"
    users ||--o{ daily_broadcast_log : "receives"
    users ||--o{ extra_tracking_sessions : "tracks"
    users ||--o{ work_days : "legacy"
    work_days ||--o{ work_segments : "contains"
    work_days ||--o{ absences : "contains"
```

### 4.1. Основные рабочие таблицы

#### `users`
| Поле | Тип | Ограничения / Default | Описание |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Внутренний ID сотрудника |
| `telegram_id` | `INTEGER` | `UNIQUE` (nullable) | Telegram ID (`NULL` для профилей, созданных HR до привязки) |
| `full_name` | `TEXT` | `NOT NULL` | ФИО сотрудника |
| `role` | `TEXT` | `NOT NULL DEFAULT 'employee'` | `'employee' \| 'admin'` |
| `created_at` | `TEXT` | `NOT NULL` | ISO-8601 дата создания |
| `language` | `TEXT` | `NOT NULL DEFAULT 'ru'` | `'ru' \| 'ro' \| 'en'` |
| `registered_date` | `TEXT` | nullable | Дата начала учёта `YYYY-MM-DD` |
| `department_key` | `TEXT` | `NOT NULL DEFAULT ''` | Ключ департамента из оргструктуры |
| `position_key` | `TEXT` | `NOT NULL DEFAULT ''` | Ключ должности |
| `auto_clear_time` | `TEXT` | nullable (миграция) | Индивидуальное время авто-сброса `HH:MM` |

#### `daily_timesheets`
| Поле | Тип | Ограничения / Default | Описание |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ID записи |
| `user_id` | `INTEGER` | `NOT NULL FK -> users(id) ON DELETE CASCADE` | Сотрудник |
| `work_date` | `TEXT` | `NOT NULL` | `YYYY-MM-DD`; **`UNIQUE(user_id, work_date)`** |
| `status` | `TEXT` | `NOT NULL DEFAULT 'present'` | `present \| remote \| concediu \| medical \| absent \| day_off \| no_data` |
| `deducted_minutes` | `INTEGER` | `NOT NULL DEFAULT 0` | Сумма вычетов (личные выходы) |
| `worked_minutes_override` | `INTEGER` | nullable | Ручное переопределение часов (мин) |
| `note` | `TEXT` | `NOT NULL DEFAULT ''` | Примечание / комментарий |
| `is_manual_override` | `INTEGER` | `NOT NULL DEFAULT 0` | `1` — правлено администратором |
| `updated_by_telegram_id` | `INTEGER` | nullable | Кто обновил |
| `updated_at` | `TEXT` | `NOT NULL` | ISO-8601 |
| `arrival_mode` | `TEXT` | nullable | `'exact' \| 'range'` |
| `arrival_time` | `TEXT` | nullable | `HH:MM` (начало диапазона или точное время) |
| `arrival_time_end` | `TEXT` | nullable | `HH:MM` (конец диапазона для `range`) |
| `arrival_marked_by` | `TEXT` | nullable | `'self' \| 'admin' \| 'auto'` |
| `arrival_marked_by_id` | `INTEGER` | nullable | TG ID отметившего |
| `departure_time` | `TEXT` | nullable | `HH:MM` |
| `departure_marked_by` | `TEXT` | nullable | `'self' \| 'admin' \| 'auto'` |
| `departure_marked_by_id` | `INTEGER` | nullable | TG ID отметившего |
| `checkin_status` | `TEXT` | nullable | `'auto' \| 'on_time' \| 'late'` |
| `expected_arrival_time` | `TEXT` | nullable | `HH:MM` (ETA при опоздании) |

*Индексы:* `idx_daily_timesheets_date(work_date)`, `idx_daily_timesheets_user_date(user_id, work_date)`.

#### `presence_sessions`
Хранит интервалы присутствия в офисе (поддерживает split-смены, например `09:00–12:00, 15:00–18:00`).

| Поле | Тип | Ограничения / Default |
|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `user_id` | `INTEGER` | `NOT NULL FK -> users(id) ON DELETE CASCADE` |
| `work_date` | `TEXT` | `NOT NULL` (`YYYY-MM-DD`) |
| `start_time` | `TEXT` | `NOT NULL` (`HH:MM`) |
| `end_time` | `TEXT` | nullable (`HH:MM`, `NULL` = открыта) |
| `start_marked_by` | `TEXT` | `NOT NULL DEFAULT 'self'` (`self\|admin\|auto`) |
| `end_marked_by` | `TEXT` | nullable (`self\|admin\|auto`) |
| `note` | `TEXT` | `NOT NULL DEFAULT ''` |
| `created_at` | `TEXT` | `NOT NULL` (ISO-8601) |

*Индексы:* `idx_presence_sessions_user_date(user_id, work_date, id)`, `idx_presence_sessions_date(work_date)`.

#### `office_exits`
| Поле | Тип | Ограничения / Default | Описание |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | ID выхода |
| `user_id` | `INTEGER` | `NOT NULL FK -> users(id) ON DELETE CASCADE` | Сотрудник |
| `work_date` | `TEXT` | `NOT NULL` | `YYYY-MM-DD` |
| `reason_type` | `TEXT` | `NOT NULL` | `'business' \| 'personal'` |
| `is_deductible` | `INTEGER` | `NOT NULL DEFAULT 0` | `1` для личных (кроме `remote_rest`) |
| `start_time` | `TEXT` | `NOT NULL` | ISO-8601 |
| `end_time` | `TEXT` | nullable | ISO-8601 (`NULL` = выход открыт) |
| `duration_minutes` | `INTEGER` | nullable | Длительность отсутствия (мин) |
| `expected_minutes` | `INTEGER` | nullable | Ожидаемая длительность для напоминаний |
| `comment` | `TEXT` | `NOT NULL DEFAULT ''` | Причина выхода (до 200 симв.) |
| `reminded` | `INTEGER` | `NOT NULL DEFAULT 0` | Флаг отправки напоминания |
| `created_at` | `TEXT` | `NOT NULL` | ISO-8601 |
| `returned_at` | `TEXT` | nullable | ISO-8601 фактического возврата |
| `will_return` | `INTEGER` | `NOT NULL DEFAULT 1` | Планирует ли вернуться сегодня |
| `after_exit_mode` | `TEXT` | `NOT NULL DEFAULT 'return'` | `'return' \| 'remote_rest' \| 'absent_rest'` |

*Индексы:* `idx_office_exits_user_date(user_id, work_date)`, `idx_office_exits_date(work_date)`, `idx_office_exits_open(end_time, reminded)`.

#### `leave_events`
| Поле | Тип | Ограничения / Default |
|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` |
| `user_id` | `INTEGER` | `NOT NULL FK -> users(id) ON DELETE CASCADE` |
| `event_type` | `TEXT` | `NOT NULL` (`concediu\|medical\|remote\|absent`) |
| `start_date` / `end_date` | `TEXT` | `NOT NULL` (`YYYY-MM-DD`) |
| `comment` | `TEXT` | `NOT NULL DEFAULT ''` |
| `created_by_telegram_id` | `INTEGER` | nullable |
| `created_at` | `TEXT` | `NOT NULL` |
| `day_scope` | `TEXT` | `NOT NULL DEFAULT 'full'` (`full\|partial\|rest_of_day`) |
| `start_time` / `end_time` | `TEXT` | nullable (`HH:MM` для частичного дня) |
| `duration_minutes` | `INTEGER` | nullable |

*Индексы:* `idx_leave_events_dates(start_date, end_date)`, `idx_leave_events_user(user_id, start_date)`.

#### `extra_hours`
`id (PK)`, `user_id (FK -> users CASCADE)`, `work_date (TEXT NOT NULL)`, `minutes (INTEGER NOT NULL)`, `start_time (TEXT)`, `end_time (TEXT)`, `comment (TEXT DEFAULT '')`, `created_by_telegram_id (INTEGER)`, `created_at (TEXT NOT NULL)`.  
*Индексы:* `idx_extra_hours_user_date(user_id, work_date)`, `idx_extra_hours_date(work_date)`.

#### `calendar_notes`
`id (PK)`, `user_id (FK -> users CASCADE)`, `note_date (TEXT NOT NULL)`, `text (TEXT NOT NULL)`, `created_at (TEXT NOT NULL)`.  
*Индекс:* `idx_calendar_notes_user_date(user_id, note_date)`.

#### `assistant_messages`
`id (PK)`, `user_id (FK -> users CASCADE)`, `role (TEXT NOT NULL)`, `text (TEXT NOT NULL)`, `summary (TEXT DEFAULT '')`, `action_taken (TEXT DEFAULT '')`, `created_at (TEXT NOT NULL)`.  
*Индекс:* `idx_assistant_messages_user(user_id, id)`.

#### `daily_broadcast_log`
Дедупликация утреннего автостарта и ежедневных рассылок.  
`id (PK)`, `work_date (TEXT NOT NULL)`, `kind (TEXT NOT NULL: 'auto_start' | 'morning' | 'evening')`, `user_id (FK -> users CASCADE)`, `sent_at (TEXT NOT NULL)`, `UNIQUE(work_date, kind, user_id)`.  
*Индекс:* `idx_daily_broadcast_date_kind(work_date, kind)`.

#### `extra_tracking_sessions`
Состояние почасовых напоминаний при работе после `18:00` (Extra).  
`id (PK)`, `user_id (FK -> users CASCADE)`, `work_date (TEXT NOT NULL)`, `started_at (TEXT NOT NULL)`, `start_hm (TEXT NOT NULL)`, `next_prompt_at (TEXT NOT NULL)`, `prompts_sent (INTEGER DEFAULT 0)`, `status (TEXT DEFAULT 'active')`, `ended_at (TEXT)`, `saved_extra_id (INTEGER)`, `UNIQUE(user_id, work_date)`.  
*Индекс:* `idx_extra_sessions_active(status, next_prompt_at)`.

#### `app_settings` и `fsm_states`
- **`app_settings`**: `key TEXT PRIMARY KEY`, `value TEXT NOT NULL`. Используемые ключи:
  - `portal_customization` — JSON настроек бренда, UI, расписания, рассылок и отчётов;
  - `custom_org_catalog` — JSON пользовательских департаментов/должностей;
  - `auto_clear_enabled` (`'1'`/`'0'`), `auto_clear_time` (`HH:MM`), `auto_clear_scope` (`all|selected`), `auto_clear_user_ids` (JSON-массив `int`), `auto_clear_last_run_date` (`YYYY-MM-DD`);
  - `daily_broadcasts_v1_migrated` (`'1'`).
- **`fsm_states`**: `key TEXT PRIMARY KEY`, `state TEXT`, `data TEXT NOT NULL DEFAULT '{}'`.

### 4.2. Legacy-таблицы (обратная совместимость)
Сохраняются для совместимости со старой моделью смен:
- **`work_days`**: `id`, `user_id (FK)`, `work_date`, `current_status`, `current_mode`, `first_start_time`, `office_first_arrival`, `end_time`, `late_minutes`, `had_office`, `had_remote`, `UNIQUE(user_id, work_date)`.
- **`work_segments`**: `id`, `work_day_id (FK)`, `user_id (FK)`, `work_date`, `mode`, `start_time`, `end_time`, `duration_minutes`, `comment`.
- **`absences`**: `id`, `work_day_id (FK)`, `user_id (FK)`, `work_date`, `absence_type`, `reason`, `expected_minutes`, `during_mode`, `start_time`, `end_time`, `duration_minutes`, `is_lunch`, `reminded`.

---

## 5. Правила валидации, фильтрации, сортировки и пагинации

### 5.1. Валидация
- **ФИО (`validate_and_normalize_fio`):** только настоящие имя и фамилия (2–4 слова, 5–100 символов, без цифр, `@`, `_`, ссылок, запрещённых заглушек вроде `test`, `admin`, `user`).
- **Даты:** строгий ISO-формат `YYYY-MM-DD`; максимальная ширина диапазона в `/api/admin/timesheet`, `/api/admin/export` и `/api/portal/summary` — **366 дней**.
- **Время (`normalize_arrival_hhmm`):** форматы `'9'`, `'9.10'`, `'09:10'` нормализуются в `'HH:MM'` (`00:00..23:59`).
- **Комментарии (Mini App):** для `/api/webapp/leave`, `/api/webapp/exit` и `/api/webapp/extra` обязательны, минимум `2` символа после `trim()` (иначе `400`). В `/api/admin/extra` комментарий необязателен.
- **Enums:**
  - `status`: `present`, `remote`, `concediu`, `medical`, `absent`, `day_off`, `no_data`
  - `checkin_status`: `auto`, `on_time`, `late`
  - `event_type` (заявки): `concediu`, `medical`, `remote`, `absent`
  - `day_scope`: `full`, `partial`, `rest_of_day`
  - `reason_type` (выходы): `business`, `personal`
  - `after_exit_mode`: `return`, `remote_rest`, `absent_rest`
  - `arrival_mode`: `exact`, `range`
  - `auto_clear.scope`: `all`, `selected`
  - `language`: `ru`, `ro`, `en`

### 5.2. Бизнес-правила расчёта и хронологии
- **Презумпция присутствия:** будний день начиная с `registered_date` и не позже `today` по умолчанию считается `present` (8 ч минус вычеты). Будущие даты и даты до регистрации имеют `status = 'no_data'`, `has_data = false` и **не** включаются в отчёты.
- **Автостарт в `09:00`:** в рабочие дни создаётся открытая сессия с `arrival_marked_by = 'auto'`, `checkin_status = 'auto'`. Повторный запуск в тот же день блокируется через `daily_broadcast_log(kind='auto_start')`.
- **Хронология дня (`build_workday_timeline`):** каждый выход и возврат автоматически разрезает рабочий интервал без искажения расчёта рабочих часов.
  - Пример: `Старт 09:00 → Выход 11:15 → Возврат 12:30 → В работе`
  - Компактные интервалы: `09:00–11:15; 12:30–...`
  - При `reason_type = 'business'` часы не вычитаются; при `'personal'` вычитается перекрытие с рабочим временем.

### 5.3. Фильтрация, сортировка и пагинация
- **Серверная фильтрация:** выполняется по периоду (`start`/`end`/`year`), а в `/api/portal/summary` — дополнительно по `department`.
- **Серверная сортировка:** сотрудники возвращаются отсортированными по `full_name COLLATE NOCASE ASC`; выходы — по `work_date ASC, start_time ASC, id ASC`.
- **Пагинация:** API `/api/admin/timesheet` возвращает полный срез за выбранный период (до 366 дней). Поиск, фильтрация по отделам/статусам, сортировка (`name | dept | status | hours`) и постраничная пагинация в таблицах выполняются **на стороне клиента** (в HR Admin SPA и в интерактивном HTML-отчёте: `25 / 50 / 100 / Все`).

---

## 6. Примеры быстрой проверки интеграции

### 6.1. `curl`

```bash
# 1. Проверка состояния сервиса
curl -sS "https://<BOT_HOST>/health" | jq .

# 2. Получение табеля за декабрь 2026 (по Admin Web Token)
curl -sS "https://<BOT_HOST>/api/admin/timesheet?start=2026-12-01&end=2026-12-31&lang=ru" \
  -H "Authorization: Bearer <ADMIN_TOKEN>" | jq '.kpi'

# 3. Редактирование ячейки табеля (статус «Немного опаздывает» + приход 09:24)
curl -sS -X POST "https://<BOT_HOST>/api/admin/timesheet/update" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -d '{
    "user_id": 101,
    "work_date": "2026-12-24",
    "status": "present",
    "update_arrival": true,
    "arrival_mode": "exact",
    "arrival_time": "09:24",
    "update_checkin_status": true,
    "checkin_status": "late",
    "expected_arrival_time": "09:30",
    "note": "Предупредил в боте"
  }' | jq .

# 4. Скачать детальный Excel-отчёт на румынском за год
curl -sSL "https://<BOT_HOST>/api/admin/export?file_type=xlsx&format=detailed&year=2026" \
  -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -o raport_ore_detaliat_anual_2026.xlsx

# 5. Внешний Portal API (read-only)
curl -sS "https://<BOT_HOST>/api/portal/employees?lang=ro" \
  -H "Authorization: Bearer <PORTAL_API_KEY>" | jq '.employees[] | {full_name, today}'
```

### 6.2. JavaScript (`fetch`)

```js
const BASE = 'https://<BOT_HOST>';
const headers = {
  'Content-Type': 'application/json',
  'Authorization': 'Bearer <ADMIN_TOKEN>',
};

// Получить табель и вывести хронологию выходов/возвратов
const res = await fetch(`${BASE}/api/admin/timesheet?start=2026-12-24&end=2026-12-24&lang=ru`, { headers });
if (!res.ok) throw new Error(`HTTP ${res.status}`);
const data = await res.json();

for (const row of data.rows) {
  const cell = row.cells['2026-12-24'];
  console.log(row.user.full_name, cell.display_status_label, cell.timeline_display);
}

// Снять присутствие у одного сотрудника
await fetch(`${BASE}/api/admin/presence/clear-one`, {
  method: 'POST',
  headers,
  body: JSON.stringify({
    user_id: 101,
    work_date: '2026-12-24',
    action: 'clear',
    departure_time: '18:00',
    note: 'Забыл отметиться при уходе',
  }),
});
```
