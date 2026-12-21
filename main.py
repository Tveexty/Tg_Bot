from __future__ import annotations

import asyncio
import contextlib
from datetime import datetime
import html
import ipaddress
import logging
import re
import signal
import sys

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import (
    TelegramConflictError,
    TelegramRetryAfter,
    TelegramUnauthorizedError,
)
from aiogram.types import BotCommand, ErrorEvent, MenuButtonWebApp, WebAppInfo
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from services.fsm_storage import SqliteFSMStorage

from config import (
    Settings,
    format_hm,
    get_runtime_public_base_url,
    load_settings,
    set_runtime_public_base_url,
)
from database import Database, OverdueAbsence, User
from handlers import admin_router, user_router
from i18n import t
from keyboards import set_default_webapp_url
from services.activity_logger import (
    log_activity,
    parse_device_label,
)
from services.reports import ReportService
from services.webapp_api import register_webapp_routes
import time as _time

logger = logging.getLogger(__name__)

_ROUTE_LABELS: dict[str, str] = {
    "/app": "Открыл Mini App (/app)",
    "/app/": "Открыл Mini App (/app)",
    "/admin": "Открыл Веб-Админку (/admin)",
    "/admin/": "Открыл Веб-Админку (/admin)",
    "/api/webapp/state": "Загрузка состояния Mini App",
    "/api/webapp/register": "Регистрация в Mini App",
    "/api/webapp/language": "Смена языка в Mini App",
    "/api/webapp/checkin": "Отметка прихода (В офисе)",
    "/api/webapp/checkout": "Отметка ухода (Завершил день)",
    "/api/webapp/checkout/undo": "Возврат на работу (Отмена ухода)",
    "/api/webapp/leave": "Заявка (отпуск/больничный/удалёнка)",
    "/api/webapp/leave/cancel": "Отмена заявки",
    "/api/webapp/exit": "Выход из офиса",
    "/api/webapp/exit/return": "Возврат в офис",
    "/api/webapp/exit/delete": "Удаление записи выхода",
    "/api/webapp/assistant": "Запрос ИИ-помощнику",
    "/api/webapp/assistant/clear": "Очистка чата помощника",
    "/api/webapp/assistant/transcribe": "Голосовая команда (транскрибация)",
    "/api/webapp/admin/roster": "Админ: список «Кто в офисе»",
    "/api/webapp/admin/mark-arrival": "Админ: отметил приход сотрудника",
    "/api/webapp/admin/clear-presence": "Админ: снял присутствие сотрудника",
    "/api/webapp/admin/clear-all-presence": "Админ: снял присутствие у всех",
    "/api/webapp/admin/auto-clear": "Админ: настройки авто-сброса",
    "/api/webapp/admin/broadcast": "Админ: HR рассылка/пинг из Mini App",
    "/api/admin/timesheet": "Веб-Админка: загрузка табеля",
    "/api/admin/timesheet/update": "Веб-Админка: правка дня в табеле",
    "/api/admin/timesheet/reset": "Веб-Админка: сброс дня к авто",
    "/api/admin/exit/delete": "Веб-Админка: удаление выхода",
    "/api/admin/leave/delete": "Веб-Админка: удаление заявки",
    "/api/admin/user/create": "Веб-Админка: добавлен сотрудник",
    "/api/admin/user/start-date": "Веб-Админка: дата начала учёта",
    "/api/admin/user/rename": "Веб-Админка: переименован сотрудник",
    "/api/admin/user/delete": "Веб-Админка: удалён сотрудник",
    "/api/admin/presence/clear-one": "Веб-Админка: снято присутствие",
    "/api/admin/presence/clear-all": "Веб-Админка: снято у всех",
    "/api/admin/auto-clear": "Веб-Админка: авто-сброс",
    "/api/admin/export": "Веб-Админка: выгрузка отчёта",
    "/api/admin/broadcast": "Веб-Админка: HR рассылка/пинг",
    "/api/admin/broadcast/history": "Веб-Админка: история рассылок",
    "/api/admin/activity": "Веб-Админка: журнал активности",
}


class TelegramActivityMiddleware:
    """Aiogram outer middleware that logs every user/admin action in Telegram to terminal & DB."""

    def __init__(self, db: Database, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    async def __call__(self, handler, event, data):
        started = _time.monotonic()
        actor_name = ""
        actor_tg_id: int | None = None
        action = ""
        device = "Telegram Bot"

        msg = getattr(event, "message", None)
        cb = getattr(event, "callback_query", None)
        if msg is not None and getattr(msg, "from_user", None) is not None:
            fu = msg.from_user
            actor_tg_id = fu.id
            actor_name = (fu.full_name or fu.username or f"tg:{fu.id}").strip()
            if getattr(msg, "voice", None) is not None:
                device = "Telegram Bot (voice)"
                dur = getattr(msg.voice, "duration", 0) or 0
                action = f"Отправил голосовое сообщение ({dur} сек)"
            elif getattr(msg, "audio", None) is not None:
                device = "Telegram Bot (audio)"
                action = "Отправил аудиофайл"
            else:
                device = "Telegram Bot (chat)"
                txt = " ".join(str(getattr(msg, "text", "") or "").split())
                if txt.startswith("/"):
                    action = f"Команда {txt[:80]}"
                elif txt:
                    action = f"Сообщение: «{txt[:60]}»"
                else:
                    action = "Событие в чате"
        elif cb is not None and getattr(cb, "from_user", None) is not None:
            fu = cb.from_user
            actor_tg_id = fu.id
            actor_name = (fu.full_name or fu.username or f"tg:{fu.id}").strip()
            device = "Telegram Bot (inline)"
            cb_data = str(getattr(cb, "data", "") or "")[:80]
            action = f"Нажал кнопку ({cb_data})"

        status = "OK"
        try:
            return await handler(event, data)
        except Exception as exc:
            status = f"ERR:{type(exc).__name__}"
            raise
        finally:
            if action:
                elapsed_ms = int((_time.monotonic() - started) * 1000)
                if actor_tg_id is not None:
                    with contextlib.suppress(Exception):
                        u = await self.db.get_user_by_telegram_id(actor_tg_id)
                        if u is not None and u.full_name:
                            actor_name = u.full_name
                with contextlib.suppress(Exception):
                    await log_activity(
                        self.db,
                        self.settings,
                        channel="telegram",
                        device=device,
                        actor_name=actor_name,
                        actor_telegram_id=actor_tg_id,
                        action=action,
                        status=status,
                        duration_ms=elapsed_ms,
                    )

_PUBLIC_HOST_RE = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+$"
)
_KNOWN_HTTPS_PAAS_SUFFIXES = (
    ".apps.bot-hosting.cloud",
    ".bot-hosting.cloud",
    ".onrender.com",
    ".up.railway.app",
    ".koyeb.app",
    ".fly.dev",
)


def _extract_public_https_base_url(
    request: web.Request,
    *,
    allowed_hosts: frozenset[str] = frozenset(),
) -> str | None:
    """Извлекает доверенный публичный HTTPS-домен из заголовка Host/прокси (защита от подмены Host)."""
    raw_host = (
        request.headers.get("Host")
        or request.headers.get("X-Forwarded-Host")
        or ""
    )
    host = raw_host.split(",", 1)[0].strip().lower()
    if not host:
        return None
    if host.endswith(":443"):
        host = host[:-4]
    if ":" in host or not _PUBLIC_HOST_RE.match(host):
        return None
    if host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        return None
    try:
        ipaddress.ip_address(host)
        return None
    except ValueError:
        pass

    # Доверяем только явно разрешённым доменам (ALLOWED_PUBLIC_HOSTS) или известным PaaS-суффиксам
    is_trusted_host = (
        host in allowed_hosts
        or host.endswith(_KNOWN_HTTPS_PAAS_SUFFIXES)
    )
    if not is_trusted_host:
        return None

    xf_proto = (request.headers.get("X-Forwarded-Proto") or "").split(",", 1)[0].strip().lower()
    is_https = (
        xf_proto == "https"
        or request.scheme == "https"
        or host.endswith(_KNOWN_HTTPS_PAAS_SUFFIXES)
    )
    if not is_https:
        return None
    return f"https://{host}"


def build_reminder_text(item: OverdueAbsence, settings: Settings) -> str:
    ab = item.absence
    lang = item.language
    start_hm = format_hm(ab.start_time, settings.tz)
    elapsed = item.elapsed_minutes
    return_btn = (
        t("btn_return_remote", lang)
        if ab.during_mode == "remote"
        else t("btn_return_office", lang)
    )

    if ab.absence_type == "late":
        return t(
            "reminder_late",
            lang,
            start_hm=start_hm,
            elapsed=elapsed,
            office_start_btn=t("btn_office_start", lang),
        )

    if ab.is_lunch:
        return t(
            "reminder_lunch",
            lang,
            start_hm=start_hm,
            elapsed=elapsed,
            free=settings.lunch_free_minutes,
            return_btn=return_btn,
        )

    return t(
        "reminder_absence",
        lang,
        reason=html.escape(ab.reason),
        start_hm=start_hm,
        elapsed=elapsed,
        return_btn=return_btn,
    )


async def send_overdue_reminders_once(
    bot: Bot,
    db: Database,
    settings: Settings,
) -> int:
    """Проверяет просроченные отлучки и отправляет напоминания. Возвращает число отправленных."""
    overdue_items = await db.get_overdue_absences()
    sent_count = 0

    for item in overdue_items:
        text = build_reminder_text(item, settings)
        try:
            await bot.send_message(chat_id=item.telegram_id, text=text)
            await db.mark_absence_reminded(item.absence.id)
            sent_count += 1
            logger.info(
                "Отправлено напоминание пользователю %s (%s) по отлучке #%s (%s мин)",
                item.full_name,
                item.telegram_id,
                item.absence.id,
                item.elapsed_minutes,
            )
        except Exception as exc:
            logger.warning(
                "Ошибка отправки напоминания пользователю %s (%s): %s",
                item.full_name,
                item.telegram_id,
                exc,
            )
            # Помечаем, чтобы не пытаться бесконечно, если бот заблокирован пользователем
            if "forbidden" in str(exc).lower() or "blocked" in str(exc).lower():
                await db.mark_absence_reminded(item.absence.id)

    overdue_exits = await db.get_overdue_office_exits()
    for ex_item in overdue_exits:
        ex = ex_item.exit_event
        reason_lbl = (
            t("ibtn_exit_business", ex_item.language)
            if ex.reason_type == "business"
            else t("ibtn_exit_personal", ex_item.language)
        )
        text = t(
            "exit_reminder_text",
            ex_item.language,
            reason=html.escape(ex.comment or reason_lbl),
            start_hm=format_hm(ex.start_time, settings.tz),
            elapsed=ex_item.elapsed_minutes,
        )
        try:
            await bot.send_message(chat_id=ex_item.telegram_id, text=text)
            await db.mark_office_exit_reminded(ex.id)
            sent_count += 1
        except Exception as exc:
            logger.warning(
                "Ошибка напоминания о выходе пользователю %s (%s): %s",
                ex_item.full_name,
                ex_item.telegram_id,
                exc,
            )
            if "forbidden" in str(exc).lower() or "blocked" in str(exc).lower():
                await db.mark_office_exit_reminded(ex.id)

    return sent_count


async def run_auto_clear_presence_if_due(
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> list[User]:
    """
    Ежедневное автоматическое снятие присутствия в заданное время (по умолчанию 22:00).
    Снимает присутствие только у тех, кто забыл отметить уход; те, кто работал после 18:00
    и сам отметил уход (или был отмечен админом), сохраняют своё точное время ухода.
    """
    cfg = await db.get_auto_clear_settings()
    if not cfg.get("enabled", True):
        return []

    now_dt = now or settings.now()
    today_str = now_dt.date().isoformat()
    now_hm = now_dt.strftime("%H:%M")
    scheduled_hm = str(cfg.get("time") or "22:00")
    last_run = cfg.get("last_run_date")

    if last_run == today_str or now_hm < scheduled_hm:
        return []

    scope = str(cfg.get("scope") or "all").strip().lower()
    raw_user_ids = cfg.get("user_ids") or []
    target_user_ids: set[int] | None = None
    if scope == "selected":
        target_user_ids = {int(uid) for uid in raw_user_ids if int(uid) > 0}

    cleared = await db.clear_all_active_presence(
        work_date=today_str,
        departure_time=scheduled_hm,
        marked_by="auto",
        actor_telegram_id=None,
        target_user_ids=target_user_ids,
        now=now_dt,
    )
    await db.set_app_setting("auto_clear_last_run_date", today_str)
    logger.info(
        "Авто-сброс присутствия выполнен за %s (%s, scope=%s): снято присутствие у %s сотр.",
        today_str,
        scheduled_hm,
        scope,
        len(cleared),
    )
    return cleared


async def reminder_loop(
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    """Фоновая asyncio-задача для напоминаний и ежедневного авто-снятия присутствия."""
    logger.info(
        "Фоновая задача напоминаний и авто-сброса запущена (интервал: %s сек, запас: +%s мин).",
        settings.reminder_check_interval_seconds,
        settings.reminder_grace_minutes,
    )
    while True:
        try:
            await send_overdue_reminders_once(bot, db, settings)
            await run_auto_clear_presence_if_due(db, settings)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Непредвиденная ошибка в цикле фоновых задач.")
        await asyncio.sleep(settings.reminder_check_interval_seconds)


async def verify_bot_identity(bot: Bot) -> None:
    try:
        me = await bot.get_me()
    except TelegramUnauthorizedError:
        logger.error(
            "Ошибка авторизации (TelegramUnauthorizedError): BOT_TOKEN неверный или был "
            "отозван в @BotFather. Обновите переменную BOT_TOKEN во вкладке Environment!"
        )
        raise
    except Exception as exc:
        logger.warning("Не удалось проверить get_me() при старте: %s", exc)
        return
    logger.info(
        "Авторизован бот: @%s (id=%s, name='%s')",
        me.username or "unknown",
        me.id,
        me.first_name,
    )


async def setup_bot_commands(bot: Bot) -> None:
    commands_by_lang: list[tuple[str | None, list[BotCommand]]] = [
        (
            None,
            [
                BotCommand(command="start", description="Открыть TimeTrack / Меню"),
                BotCommand(command="app", description="Открыть приложение"),
                BotCommand(command="admin", description="Админ-панель"),
                BotCommand(command="language", description="Язык / Language / Limbă"),
            ],
        ),
        (
            "ru",
            [
                BotCommand(command="start", description="Открыть TimeTrack / Меню"),
                BotCommand(command="app", description="Открыть приложение"),
                BotCommand(command="admin", description="Админ-панель"),
                BotCommand(command="language", description="Сменить язык"),
            ],
        ),
        (
            "en",
            [
                BotCommand(command="start", description="Open TimeTrack / Menu"),
                BotCommand(command="app", description="Open Mini App"),
                BotCommand(command="admin", description="Admin panel"),
                BotCommand(command="language", description="Change language"),
            ],
        ),
        (
            "ro",
            [
                BotCommand(command="start", description="Deschide TimeTrack / Meniu"),
                BotCommand(command="app", description="Deschide aplicația"),
                BotCommand(command="admin", description="Panou admin"),
                BotCommand(command="language", description="Schimbă limba"),
            ],
        ),
    ]
    try:
        for lang_code, commands in commands_by_lang:
            await bot.set_my_commands(commands, language_code=lang_code)
    except TelegramUnauthorizedError:
        raise
    except Exception as exc:
        logger.warning("Не удалось обновить список команд бота: %s", exc)


async def setup_menu_button(bot: Bot, settings: Settings) -> None:
    webapp_url = settings.telegram_webapp_url
    if not webapp_url:
        return
    try:
        await asyncio.wait_for(
            bot.set_chat_menu_button(
                menu_button=MenuButtonWebApp(
                    text=t("webapp_menu_btn", "ru"),
                    web_app=WebAppInfo(url=webapp_url),
                )
            ),
            timeout=10.0,
        )
        logger.info("Кнопка меню Telegram Mini App установлена: %s", webapp_url)
    except TelegramUnauthorizedError:
        raise
    except Exception as exc:
        logger.warning("Не удалось установить кнопку меню Mini App: %s", exc)


async def register_webhook_with_retries(
    bot: Bot,
    dp: Dispatcher,
    settings: Settings,
    *,
    attempts: int = 5,
) -> None:
    webhook_url = settings.webhook_url
    if not webhook_url:
        raise ValueError("URL вебхука не задан.")

    allowed_updates = dp.resolve_used_update_types()
    for attempt in range(1, attempts + 1):
        try:
            await bot.set_webhook(
                url=webhook_url,
                secret_token=settings.webhook_secret or None,
                allowed_updates=allowed_updates,
                drop_pending_updates=False,
            )
            logger.info("Webhook успешно зарегистрирован: %s", webhook_url)
            return
        except TelegramUnauthorizedError:
            raise
        except TelegramRetryAfter as exc:
            if attempt == attempts:
                raise
            wait_seconds = max(1.0, float(exc.retry_after) + 1.0)
            logger.warning(
                "Telegram ограничил set_webhook (попытка %s/%s), повтор через %.1f сек.",
                attempt,
                attempts,
                wait_seconds,
            )
            await asyncio.sleep(wait_seconds)
        except Exception as exc:
            if attempt == attempts:
                raise
            wait_seconds = float(attempt * 2)
            logger.warning(
                "Ошибка set_webhook (попытка %s/%s): %s. Повтор через %.1f сек.",
                attempt,
                attempts,
                exc,
                wait_seconds,
            )
            await asyncio.sleep(wait_seconds)


def create_web_app(
    dp: Dispatcher,
    bot: Bot,
    db: Database,
    settings: Settings,
    *,
    webhook_mode: bool,
    report_service: ReportService | None = None,
) -> tuple[web.Application, SimpleRequestHandler | None]:
    @web.middleware
    async def auto_discover_public_url(
        request: web.Request,
        handler,
    ) -> web.StreamResponse:
        if (
            settings.webhook_base_url is None
            and settings.webapp_url_override is None
            and get_runtime_public_base_url() is None
        ):
            candidate = _extract_public_https_base_url(
                request,
                allowed_hosts=settings.allowed_public_hosts,
            )
            if candidate:
                set_runtime_public_base_url(candidate)
                set_default_webapp_url(settings.telegram_webapp_url)
                logger.info(
                    "Автоматически определён доверенный HTTPS-адрес: %s "
                    "(Mini App: %s, Веб-Админка: %s)",
                    candidate,
                    settings.telegram_webapp_url,
                    settings.telegram_admin_panel_url,
                )
                with contextlib.suppress(Exception):
                    await db.set_app_setting("public_base_url", candidate)
                try:
                    asyncio.create_task(setup_menu_button(bot, settings))
                except RuntimeError:
                    pass
        return await handler(request)

    @web.middleware
    async def activity_audit_middleware(
        request: web.Request,
        handler,
    ) -> web.StreamResponse:
        path = request.path or "/"
        # Skip noisy health checks & static assets; log page entries and all API calls
        if path in ("/health", "/healthz", "/favicon.ico") or (
            not path.startswith("/api/")
            and path not in ("/app", "/app/", "/admin", "/admin/")
        ):
            return await handler(request)

        started = _time.monotonic()
        status_label = "OK"
        resp_status = 200
        try:
            resp = await handler(request)
            resp_status = int(getattr(resp, "status", 200) or 200)
            status_label = "OK" if resp_status < 400 else f"HTTP {resp_status}"
            return resp
        except web.HTTPException as exc:
            resp_status = int(getattr(exc, "status", 500) or 500)
            status_label = f"HTTP {resp_status}"
            raise
        except Exception as exc:
            status_label = f"ERR:{type(exc).__name__}"
            raise
        finally:
            elapsed_ms = int((_time.monotonic() - started) * 1000)
            ua = request.headers.get("User-Agent", "")
            dev_hdr = request.headers.get("X-Client-Device", "")
            device = parse_device_label(ua, dev_hdr)
            fwd = (request.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
            ip_addr = fwd or (request.remote or "")
            actor_name = str(request.get("act_actor") or "").strip()
            actor_tg_id = request.get("act_tg_id")
            action = str(request.get("act_action") or "").strip()
            if not action:
                action = _ROUTE_LABELS.get(path, f"{request.method} {path}")
            channel = (
                "admin"
                if path.startswith("/api/admin/") or path.startswith("/admin")
                else "webapp"
            )
            with contextlib.suppress(Exception):
                await log_activity(
                    db,
                    settings,
                    channel=channel,
                    device=device,
                    ip_address=ip_addr,
                    actor_name=actor_name,
                    actor_telegram_id=actor_tg_id,
                    action=action,
                    status=status_label,
                    duration_ms=elapsed_ms,
                )

    app = web.Application(
        middlewares=[auto_discover_public_url, activity_audit_middleware],
        client_max_size=6 * 1024 * 1024,
    )

    async def health_check(_request: web.Request) -> web.Response:
        db_ok = await db.ping()
        payload = {
            "status": "ok" if db_ok else "degraded",
            "service": "tg-attendance-bot",
            "mode": settings.resolved_mode,
            "webapp": bool(settings.webapp_url),
            "voice_server_enabled": bool(settings.gemini_api_key),
            "public_url": settings.effective_public_base_url,
        }
        return web.json_response(payload, status=200 if db_ok else 503)

    async def root_entry(request: web.Request) -> web.Response:
        accept = request.headers.get("Accept", "")
        if request.method == "GET" and "text/html" in accept:
            raise web.HTTPFound("/app")
        return await health_check(request)

    app.router.add_get("/", root_entry)
    app.router.add_get("/health", health_check)
    app.router.add_get("/healthz", health_check)

    resolved_report_service = (
        report_service or dp.get("report_service") or ReportService(db, settings)
    )
    register_webapp_routes(
        app,
        bot=bot,
        db=db,
        settings=settings,
        report_service=resolved_report_service,
    )

    webhook_handler: SimpleRequestHandler | None = None
    if webhook_mode:
        webhook_handler = SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
            handle_in_background=True,
            secret_token=settings.webhook_secret or None,
        )
        webhook_handler.register(app, path=settings.webhook_path)
        setup_application(app, dp, bot=bot)

    return app, webhook_handler


def _install_stop_signals(stop_event: asyncio.Event) -> list[signal.Signals]:
    installed: list[signal.Signals] = []
    if sys.platform == "win32":
        return installed
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
            installed.append(sig)
        except (NotImplementedError, RuntimeError):
            pass
    return installed


def _remove_stop_signals(signals_to_remove: list[signal.Signals]) -> None:
    if not signals_to_remove:
        return
    loop = asyncio.get_running_loop()
    for sig in signals_to_remove:
        with contextlib.suppress(NotImplementedError, RuntimeError):
            loop.remove_signal_handler(sig)


async def run_webhook(
    bot: Bot,
    dp: Dispatcher,
    db: Database,
    settings: Settings,
) -> None:
    app, webhook_handler = create_web_app(dp, bot, db, settings, webhook_mode=True)
    runner = web.AppRunner(app)
    site: web.TCPSite | None = None
    reminder_task: asyncio.Task[None] | None = None
    stop_event = asyncio.Event()
    installed_signals = _install_stop_signals(stop_event)

    try:
        await runner.setup()
        site = web.TCPSite(runner, host=settings.host, port=settings.effective_port)
        await site.start()
        logger.info(
            "HTTP-сервер запущен на http://%s:%s (health: /health, app: /app, webhook: %s)",
            settings.host,
            settings.effective_port,
            settings.webhook_path,
        )

        await setup_bot_commands(bot)
        await setup_menu_button(bot, settings)
        await register_webhook_with_retries(bot, dp, settings)

        reminder_task = asyncio.create_task(
            reminder_loop(bot, db, settings),
            name="absence-reminders",
        )

        logger.info(
            "Бот запущен в режиме WEBHOOK! URL: %s | График: %s-%s, часовой пояс: %s, БД: %s",
            settings.webhook_url,
            settings.work_start_str,
            settings.work_end_str,
            settings.timezone_name,
            settings.db_path,
        )
        await stop_event.wait()
        logger.info("Получен сигнал остановки, завершаем работу...")
    finally:
        _remove_stop_signals(installed_signals)
        if site is not None:
            with contextlib.suppress(Exception):
                await site.stop()
        if reminder_task is not None:
            reminder_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await reminder_task
        if webhook_handler is not None:
            pending = set(webhook_handler._background_feed_update_tasks)
            if pending:
                logger.info("Ожидаем завершения %s активных обновлений...", len(pending))
                with contextlib.suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(
                        asyncio.gather(*pending, return_exceptions=True),
                        timeout=10.0,
                    )
        # Не вызываем delete_webhook при остановке, чтобы при передеплое на Render
        # старый контейнер не удалил webhook, уже зарегистрированный новым контейнером.
        await runner.cleanup()


async def delete_webhook_with_retries(
    bot: Bot,
    *,
    attempts: int = 5,
) -> None:
    for attempt in range(1, attempts + 1):
        try:
            await bot.delete_webhook(drop_pending_updates=False)
            return
        except TelegramUnauthorizedError:
            raise
        except TelegramRetryAfter as exc:
            if attempt == attempts:
                raise
            wait_seconds = max(1.0, float(exc.retry_after) + 1.0)
            logger.warning(
                "Telegram ограничил delete_webhook (попытка %s/%s), повтор через %.1f сек.",
                attempt,
                attempts,
                wait_seconds,
            )
            await asyncio.sleep(wait_seconds)
        except Exception as exc:
            if attempt == attempts:
                raise
            wait_seconds = float(attempt * 2)
            logger.warning(
                "Ошибка delete_webhook (попытка %s/%s): %s. Повтор через %.1f сек.",
                attempt,
                attempts,
                exc,
                wait_seconds,
            )
            await asyncio.sleep(wait_seconds)


async def run_polling(
    bot: Bot,
    dp: Dispatcher,
    db: Database,
    settings: Settings,
) -> None:
    runner: web.AppRunner | None = None
    reminder_task: asyncio.Task[None] | None = None

    try:
        if settings.should_run_http_server:
            app, _ = create_web_app(dp, bot, db, settings, webhook_mode=False)
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, host=settings.host, port=settings.effective_port)
            await site.start()
            logger.info(
                "HTTP-сервер запущен на http://%s:%s (health: /health, app: /app)",
                settings.host,
                settings.effective_port,
            )

        await setup_bot_commands(bot)
        await setup_menu_button(bot, settings)
        await delete_webhook_with_retries(bot)

        reminder_task = asyncio.create_task(
            reminder_loop(bot, db, settings),
            name="absence-reminders",
        )

        logger.info(
            "Бот запущен в режиме POLLING! График: %s-%s, часовой пояс: %s, БД: %s",
            settings.work_start_str,
            settings.work_end_str,
            settings.timezone_name,
            settings.db_path,
        )

        try:
            await dp.start_polling(
                bot,
                allowed_updates=dp.resolve_used_update_types(),
            )
        except TelegramConflictError:
            logger.error(
                "Конфликт запуска (TelegramConflictError): с этим BOT_TOKEN уже работает "
                "другая копия бота (например, на Render или на локальном ПК). Остановите её."
            )
            raise
    finally:
        if reminder_task is not None:
            reminder_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await reminder_task
        if runner is not None:
            await runner.cleanup()


async def main() -> None:
    with contextlib.suppress(Exception):
        sys.stdout.reconfigure(line_buffering=True)
    with contextlib.suppress(Exception):
        sys.stderr.reconfigure(line_buffering=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        stream=sys.stdout,
    )

    settings = load_settings(require_token=True)
    if not settings.admin_ids:
        logger.warning(
            "Переменная ADMIN_IDS не задана — никто не имеет прав администратора по умолчанию. "
            "Добавьте Telegram ID администраторов в ADMIN_IDS."
        )
    db = Database(settings)
    await db.connect()
    synced_roles = await db.sync_all_admin_roles()
    if synced_roles:
        logger.info("Синхронизированы права администраторов для %s пользователей.", synced_roles)

    if settings.webhook_base_url is None and settings.webapp_url_override is None:
        saved_public_url = await db.get_app_setting("public_base_url")
        if saved_public_url:
            with contextlib.suppress(ValueError):
                set_runtime_public_base_url(saved_public_url)
                logger.info("Загружен сохранённый публичный URL из БД: %s", saved_public_url)

    set_default_webapp_url(settings.telegram_webapp_url)
    report_service = ReportService(db, settings)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=SqliteFSMStorage(db))
    dp["settings"] = settings
    dp["db"] = db
    dp["report_service"] = report_service

    # Подключаем аудит активности Telegram-бота (вывод устройства, пользователя и действия в терминал)
    dp.update.outer_middleware(TelegramActivityMiddleware(db, settings))

    # Подключаем роутеры (админ-роутер и пользовательский роутер)
    dp.include_router(admin_router)
    dp.include_router(user_router)

    @dp.error()
    async def on_dispatcher_error(event: ErrorEvent) -> None:
        logger.exception(
            "Ошибка при обработке обновления %s: %s",
            event.update.update_id,
            event.exception,
        )

    try:
        await verify_bot_identity(bot)
        if settings.resolved_mode == "webhook":
            await run_webhook(bot, dp, db, settings)
        else:
            await run_polling(bot, dp, db, settings)
    finally:
        await db.close()
        await bot.session.close()
        logger.info("Бот корректно остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
