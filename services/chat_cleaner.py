from __future__ import annotations

import asyncio
import contextlib
import logging
from typing import Any

from aiogram import Bot
from aiogram.types import MenuButtonWebApp, Message, ReplyKeyboardRemove, WebAppInfo

from config import Settings
from database import Database
from i18n import t

logger = logging.getLogger(__name__)

# In-memory кэш ID последнего сервисного сообщения бота на каждый chat_id
# (дополнительно дублируется в SQLite app_settings, чтобы переживать рестарты)
_LAST_UI_MSG: dict[int, int] = {}


def _setting_key(chat_id: int) -> str:
    return f"ui_msg:{chat_id}"


async def _get_last_ui_msg_id(db: Database, chat_id: int) -> int | None:
    cached = _LAST_UI_MSG.get(chat_id)
    if cached is not None:
        return cached
    raw = await db.get_app_setting(_setting_key(chat_id))
    if not raw:
        return None
    try:
        msg_id = int(raw)
        _LAST_UI_MSG[chat_id] = msg_id
        return msg_id
    except ValueError:
        return None


async def track_ui_message(db: Database, chat_id: int, message_id: int) -> None:
    """Запоминает message_id последнего интерактивного сообщения бота в чате."""
    _LAST_UI_MSG[chat_id] = message_id
    with contextlib.suppress(Exception):
        await db.set_app_setting(_setting_key(chat_id), str(message_id))


async def delete_message_quietly(bot: Bot, chat_id: int, message_id: int | None) -> None:
    if not message_id:
        return
    with contextlib.suppress(Exception):
        await bot.delete_message(chat_id=chat_id, message_id=message_id)


async def cleanup_previous_ui(
    bot: Bot,
    db: Database,
    chat_id: int,
    *,
    exclude_message_id: int | None = None,
) -> None:
    """Удаляет предыдущее сервисное сообщение бота, чтобы чат не засорялся."""
    prev_id = await _get_last_ui_msg_id(db, chat_id)
    if prev_id and prev_id != exclude_message_id:
        await delete_message_quietly(bot, chat_id, prev_id)
        if _LAST_UI_MSG.get(chat_id) == prev_id:
            _LAST_UI_MSG.pop(chat_id, None)


async def replace_ui_message(
    bot: Bot,
    db: Database,
    chat_id: int,
    text: str,
    *,
    reply_markup: Any = None,
    trigger_message: Message | None = None,
    extra_delete_id: int | None = None,
    disable_notification: bool = False,
) -> Message:
    """
    Отправляет одно чистое сообщение вместо предыдущего:
    1) тихо удаляет предыдущее сервисное сообщение бота (и, при наличии, extra_delete_id),
    2) тихо удаляет входящее сообщение-нажатие кнопки / команду (trigger_message),
    3) отправляет новое сообщение и запоминает его ID как текущее UI-сообщение.
    """
    prev_id = await _get_last_ui_msg_id(db, chat_id)
    sent = await bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=reply_markup,
        disable_notification=disable_notification,
    )
    await track_ui_message(db, chat_id, sent.message_id)

    ids_to_delete: set[int] = set()
    if prev_id and prev_id != sent.message_id:
        ids_to_delete.add(prev_id)
    if extra_delete_id and extra_delete_id != sent.message_id:
        ids_to_delete.add(extra_delete_id)
    if trigger_message is not None and trigger_message.message_id != sent.message_id:
        ids_to_delete.add(trigger_message.message_id)

    for mid in ids_to_delete:
        await delete_message_quietly(bot, chat_id, mid)

    return sent


async def clear_reply_keyboard_quietly(
    bot: Bot,
    chat_id: int,
) -> None:
    """Тихо убирает старую Reply-клавиатуру у пользователя без оставления мусорных сообщений."""
    with contextlib.suppress(Exception):
        tmp = await bot.send_message(
            chat_id=chat_id,
            text="⏳",
            reply_markup=ReplyKeyboardRemove(),
            disable_notification=True,
        )
        await delete_message_quietly(bot, chat_id, tmp.message_id)


async def sync_chat_menu_button_for_user(
    bot: Bot,
    settings: Settings,
    telegram_id: int,
    lang: str,
) -> None:
    """Тихо обновляет подпись синей кнопки Mini App для конкретного чата без отправки сообщений."""
    webapp_url = settings.telegram_webapp_url
    if not webapp_url:
        return
    with contextlib.suppress(Exception):
        await asyncio.wait_for(
            bot.set_chat_menu_button(
                chat_id=telegram_id,
                menu_button=MenuButtonWebApp(
                    text=t("webapp_menu_btn", lang),
                    web_app=WebAppInfo(url=webapp_url),
                ),
            ),
            timeout=8.0,
        )
