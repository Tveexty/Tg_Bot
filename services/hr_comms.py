from __future__ import annotations

import asyncio
import contextlib
import html
import logging
from typing import Any, Sequence

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import Settings
from database import Database, User
from i18n import normalize_lang, t
from services.activity_logger import log_activity

logger = logging.getLogger(__name__)

VALID_HR_KINDS: frozenset[str] = frozenset(
    {"message", "ping_checkin", "ping_checkout", "ack_request"}
)
VALID_HR_AUDIENCES: frozenset[str] = frozenset(
    {"all", "not_checked_in", "in_office", "remote", "out_now", "selected"}
)


def default_hr_message(kind: str, lang: str) -> str:
    lc = normalize_lang(lang)
    if kind == "ping_checkin":
        return t("hr_default_ping_checkin", lc)
    if kind == "ping_checkout":
        return t("hr_default_ping_checkout", lc)
    if kind == "ack_request":
        return t("hr_default_ack_request", lc)
    return t("hr_default_message", lc)


async def resolve_target_employees(
    db: Database,
    report_service: Any,
    settings: Settings,
    *,
    audience: str,
    user_ids: Sequence[int] | None = None,
) -> tuple[list[User], int]:
    """
    Resolve target employees for an HR broadcast/ping.
    Returns (linked_targets, unlinked_skipped_count).
    """
    aud = str(audience or "all").strip().lower()
    if aud not in VALID_HR_AUDIENCES:
        aud = "all"

    today_str = settings.today_str()
    users, _, matrix, _, _ = await report_service.timesheet.resolve_period(today_str, today_str)
    selected_set = {int(uid) for uid in (user_ids or []) if int(uid) > 0}

    candidates: list[User] = []
    for u in users:
        rd = matrix.get(u.id, {}).get(today_str)
        if aud == "selected":
            if u.id in selected_set:
                candidates.append(u)
        elif aud == "all":
            candidates.append(u)
        elif rd is None:
            continue
        elif aud == "not_checked_in":
            if (
                rd.status in ("present", "remote")
                and not rd.is_checked_in
                and not rd.is_departed
                and rd.open_exit is None
            ):
                candidates.append(u)
        elif aud == "in_office":
            if rd.status == "present" and rd.open_exit is None and not rd.is_departed:
                candidates.append(u)
        elif aud == "remote":
            if rd.status == "remote" and not rd.is_departed and rd.open_exit is None:
                candidates.append(u)
        elif aud == "out_now":
            if rd.open_exit is not None:
                candidates.append(u)

    linked = [u for u in candidates if u.telegram_id is not None]
    unlinked_skipped = len(candidates) - len(linked)
    return linked, unlinked_skipped


def build_hr_message_markup(
    delivery_id: int,
    kind: str,
    lang: str,
    webapp_url: str | None = None,
) -> InlineKeyboardMarkup:
    lc = normalize_lang(lang)
    builder = InlineKeyboardBuilder()

    if kind == "ping_checkin":
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_in_office", lc),
                callback_data=f"hr_act:{delivery_id}:checkin",
            ),
            InlineKeyboardButton(
                text=t("hr_btn_remote", lc),
                callback_data=f"hr_act:{delivery_id}:remote",
            ),
        )
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_reply", lc),
                callback_data=f"hr_reply:{delivery_id}",
            ),
        )
    elif kind == "ping_checkout":
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_still_working", lc),
                callback_data=f"hr_act:{delivery_id}:still_working",
            ),
            InlineKeyboardButton(
                text=t("hr_btn_already_left", lc),
                callback_data=f"hr_act:{delivery_id}:checkout",
            ),
        )
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_return_office", lc),
                callback_data=f"hr_act:{delivery_id}:return_office",
            ),
            InlineKeyboardButton(
                text=t("hr_btn_reply", lc),
                callback_data=f"hr_reply:{delivery_id}",
            ),
        )
    elif kind == "ack_request":
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_confirm_ack", lc),
                callback_data=f"hr_ack:{delivery_id}",
            ),
            InlineKeyboardButton(
                text=t("hr_btn_reply", lc),
                callback_data=f"hr_reply:{delivery_id}",
            ),
        )
    else:
        builder.row(
            InlineKeyboardButton(
                text=t("hr_btn_read_ack", lc),
                callback_data=f"hr_ack:{delivery_id}",
            ),
            InlineKeyboardButton(
                text=t("hr_btn_reply", lc),
                callback_data=f"hr_reply:{delivery_id}",
            ),
        )

    if webapp_url and webapp_url.startswith("https://"):
        builder.row(
            InlineKeyboardButton(
                text=t("ibtn_open_webapp", lc),
                web_app=WebAppInfo(url=webapp_url),
            )
        )

    return builder.as_markup()


def format_hr_notification_html(
    *,
    kind: str,
    message_text: str,
    sender_name: str,
    lang: str,
) -> str:
    lc = normalize_lang(lang)
    hdr_key = {
        "ping_checkin": "hr_hdr_ping_checkin",
        "ping_checkout": "hr_hdr_ping_checkout",
        "ack_request": "hr_hdr_ack_request",
    }.get(kind, "hr_hdr_message")
    header = t(hdr_key, lc)
    safe_body = html.escape(message_text.strip())
    safe_sender = html.escape((sender_name or "HR").strip())
    return f"{header}\n\n{safe_body}\n\n<i>— {safe_sender}</i>"


async def send_hr_broadcast(
    bot: Any,
    db: Database,
    report_service: Any,
    settings: Settings,
    *,
    sender_telegram_id: int | None,
    sender_name: str,
    kind: str,
    audience: str,
    message_text: str = "",
    user_ids: Sequence[int] | None = None,
    device_label: str = "Admin Panel",
) -> dict[str, Any]:
    clean_kind = str(kind or "message").strip().lower()
    if clean_kind not in VALID_HR_KINDS:
        clean_kind = "message"
    clean_aud = str(audience or "all").strip().lower()
    if clean_aud not in VALID_HR_AUDIENCES:
        clean_aud = "all"

    clean_text = str(message_text or "").strip()[:1500]
    if not clean_text:
        if clean_kind in ("ping_checkin", "ping_checkout", "ack_request"):
            clean_text = default_hr_message(clean_kind, "ru")
        else:
            raise ValueError("Введите текст сообщения для рассылки.")

    targets, unlinked_skipped = await resolve_target_employees(
        db,
        report_service,
        settings,
        audience=clean_aud,
        user_ids=user_ids,
    )

    notification_id = await db.create_hr_notification(
        sender_telegram_id=sender_telegram_id,
        sender_name=sender_name or "HR",
        kind=clean_kind,
        audience=clean_aud,
        message_text=clean_text,
        total_targets=len(targets),
    )

    sent_count = 0
    failed_count = 0
    webapp_url = settings.telegram_webapp_url

    for idx, emp in enumerate(targets):
        if emp.telegram_id is None:
            continue
        emp_lang = normalize_lang(emp.language)
        effective_body = (
            str(message_text).strip()[:1500]
            if str(message_text or "").strip()
            else default_hr_message(clean_kind, emp_lang)
        )
        msg_html = format_hr_notification_html(
            kind=clean_kind,
            message_text=effective_body,
            sender_name=sender_name or "HR",
            lang=emp_lang,
        )

        # Insert delivery record first so inline buttons carry exact delivery_id
        delivery_id = await db.add_hr_delivery(
            notification_id=notification_id,
            user_id=emp.id,
            telegram_id=emp.telegram_id,
            status="pending",
        )
        markup = build_hr_message_markup(delivery_id, clean_kind, emp_lang, webapp_url)
        try:
            await bot.send_message(
                chat_id=emp.telegram_id,
                text=msg_html,
                reply_markup=markup,
            )
            await db.update_hr_delivery_status(delivery_id, status="sent")
            sent_count += 1
        except Exception as exc:
            failed_count += 1
            logger.warning(
                "HR broadcast failed for %s (%s): %s",
                emp.full_name,
                emp.telegram_id,
                exc,
            )
            await db.update_hr_delivery_status(
                delivery_id,
                status="failed",
                error_text=str(exc)[:240],
            )
        if idx < len(targets) - 1:
            with contextlib.suppress(Exception):
                await asyncio.sleep(0.04)

    await db.update_hr_notification_counts(notification_id, sent_count, failed_count)
    await log_activity(
        db,
        settings,
        channel="admin",
        device=device_label,
        actor_name=sender_name or "HR",
        actor_telegram_id=sender_telegram_id,
        action=(
            f"HR рассылка ({clean_kind}, аудитория={clean_aud}): "
            f"отправлено {sent_count}/{len(targets)}, ошибок={failed_count}"
        ),
        status="OK" if failed_count == 0 else "PARTIAL",
    )

    return {
        "notification_id": notification_id,
        "kind": clean_kind,
        "audience": clean_aud,
        "total_targets": len(targets),
        "sent_count": sent_count,
        "failed_count": failed_count,
        "unlinked_skipped": unlinked_skipped,
    }
