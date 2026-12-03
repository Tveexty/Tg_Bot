from __future__ import annotations

import asyncio
import contextlib
import html
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from config import Settings, format_hm, load_settings
from database import Database, OverdueAbsence
from handlers import admin_router, user_router
from services.reports import ReportService

logger = logging.getLogger(__name__)


def build_reminder_text(item: OverdueAbsence, settings: Settings) -> str:
    ab = item.absence
    start_hm = format_hm(ab.start_time, settings.tz)
    elapsed = item.elapsed_minutes

    if ab.absence_type == "late":
        return (
            "⏰ <b>Мягкое напоминание</b>\n\n"
            f"Вы предупреждали об опоздании, с начала рабочего дня ({start_hm}) "
            f"прошло уже <b>{elapsed} мин</b>.\n"
            "Если вы уже на месте, нажмите «🏢 В офисе (Начать день)»."
        )

    if ab.is_lunch:
        free = settings.lunch_free_minutes
        return (
            "🍽 <b>Мягкое напоминание</b>\n\n"
            f"Вы ушли на обед в <b>{start_hm}</b>, прошло уже <b>{elapsed} мин</b> "
            f"(стандартный бесплатный лимит — {free} мин).\n"
            "Если вы уже вернулись, не забудьте нажать «✅ Вернулся в офис»!"
        )

    return (
        "⏰ <b>Мягкое напоминание</b>\n\n"
        f"Вы отметились «<b>{html.escape(ab.reason)}</b>» в <b>{start_hm}</b>, "
        f"прошло уже <b>{elapsed} мин</b>.\n"
        "Если вы уже на рабочем месте, нажмите кнопку «✅ Вернулся в офис»."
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

    return sent_count


async def reminder_loop(
    bot: Bot,
    db: Database,
    settings: Settings,
) -> None:
    """Фоновая asyncio-задача для периодической проверки просроченных отлучек."""
    logger.info(
        "Фоновая задача напоминаний запущена (интервал проверки: %s сек, запас: +%s мин).",
        settings.reminder_check_interval_seconds,
        settings.reminder_grace_minutes,
    )
    while True:
        try:
            await send_overdue_reminders_once(bot, db, settings)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Непредвиденная ошибка в цикле фоновых напоминаний.")
        await asyncio.sleep(settings.reminder_check_interval_seconds)


async def setup_bot_commands(bot: Bot) -> None:
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Главное меню / Регистрация"),
            BotCommand(command="status", description="Мой статус за сегодня"),
            BotCommand(command="admin", description="Админ-панель"),
            BotCommand(command="cancel", description="Отменить текущий ввод"),
        ]
    )


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )

    settings = load_settings(require_token=True)
    db = Database(settings)
    await db.connect()
    report_service = ReportService(db, settings)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp["settings"] = settings
    dp["db"] = db
    dp["report_service"] = report_service

    # Подключаем роутеры (админ-роутер и пользовательский роутер)
    dp.include_router(admin_router)
    dp.include_router(user_router)

    await setup_bot_commands(bot)
    reminder_task = asyncio.create_task(
        reminder_loop(bot, db, settings),
        name="absence-reminders",
    )

    logger.info(
        "Бот запущен! График: %s-%s, часовой пояс: %s, БД: %s",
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
    finally:
        reminder_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await reminder_task
        await db.close()
        await bot.session.close()
        logger.info("Бот корректно остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
