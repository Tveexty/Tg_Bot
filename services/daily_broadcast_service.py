from __future__ import annotations

from datetime import date, datetime, timedelta
import html
import logging

from aiogram import Bot

from config import Settings, calc_minutes, parse_iso_dt
from database import Database
from i18n import t
from keyboards import (
    evening_broadcast_keyboard,
    extra_hourly_keyboard,
    morning_broadcast_keyboard,
)
from services.activity_log import log_activity
from services.timesheet_service import TimesheetService, format_hours_str

logger = logging.getLogger(__name__)


def _is_workday(d: date, work_days: list[int] | None) -> bool:
    allowed = {int(x) for x in (work_days or [1, 2, 3, 4, 5]) if 1 <= int(x) <= 7}
    if not allowed:
        allowed = {1, 2, 3, 4, 5}
    return d.isoweekday() in allowed


def _hm_to_minutes(hm: str, fallback: str = "09:00") -> int:
    for cand in (str(hm or "").strip(), fallback):
        parts = cand.split(":")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            hh, mm = int(parts[0]), int(parts[1])
            if 0 <= hh <= 23 and 0 <= mm <= 59:
                return hh * 60 + mm
    return 9 * 60


def _is_permanent_tg_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return (
        "forbidden" in msg
        or "blocked" in msg
        or "chat not found" in msg
        or "user is deactivated" in msg
    )


async def auto_start_workday_if_due(
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> int:
    """Automatically start work tracking at scheduled start time (e.g., 09:00) on workdays."""
    cust = await db.get_portal_customization()
    now_dt = now or settings.now()
    if not _is_workday(now_dt.date(), cust.get("work_days")):
        return 0

    start_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)
    sched_min = _hm_to_minutes(start_hm, settings.work_start_str)
    now_min = now_dt.hour * 60 + now_dt.minute
    if not (sched_min <= now_min <= min(23 * 60 + 59, sched_min + 180)):
        return 0

    today_str = now_dt.date().isoformat()
    users, _, matrix, _, _ = await TimesheetService(db, settings).resolve_period(today_str, today_str)
    done_ids = await db.get_daily_broadcast_sent_user_ids(today_str, "auto_start")
    started_count = 0

    for u in users:
        if u.id in done_ids:
            continue
        if u.start_date and today_str < u.start_date:
            continue
        rd = matrix[u.id][today_str]
        if (
            rd.status in ("concediu", "medical", "absent", "remote", "day_off")
            or rd.departure_time
            or rd.arrival_time
            or rd.checkin_status is not None
        ):
            await db.mark_daily_broadcast_sent(today_str, "auto_start", u.id, now_dt.isoformat())
            continue
        started = await db.auto_start_user_workday(
            u.id,
            today_str,
            start_time=start_hm,
            now=now_dt,
        )
        await db.mark_daily_broadcast_sent(today_str, "auto_start", u.id, now_dt.isoformat())
        if started:
            started_count += 1
            log_activity("SYSTEM", "АВТОСТАРТ РАБОЧЕГО ДНЯ", user=u, details=f"с {start_hm}")

    return started_count


async def send_morning_broadcasts_if_due(
    bot: Bot,
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> int:
    """Auto-start work tracking at 09:00 and send morning check-in question once per workday."""
    cust = await db.get_portal_customization()
    now_dt = now or settings.now()
    if not _is_workday(now_dt.date(), cust.get("work_days")):
        return 0

    morning_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)
    sched_min = _hm_to_minutes(morning_hm, settings.work_start_str)
    now_min = now_dt.hour * 60 + now_dt.minute
    if not (sched_min <= now_min <= min(23 * 60 + 59, sched_min + 180)):
        return 0

    # Always auto-start work tracking at 09:00 before sending notifications
    await auto_start_workday_if_due(db, settings, now=now_dt)

    if not cust.get("morning_reminder_enabled", True):
        return 0

    today_str = now_dt.date().isoformat()
    users, _, matrix, _, _ = await TimesheetService(db, settings).resolve_period(today_str, today_str)
    sent_ids = await db.get_daily_broadcast_sent_user_ids(today_str, "morning")
    sent_count = 0

    for u in users:
        if u.telegram_id is None or u.id in sent_ids:
            continue
        if u.start_date and today_str < u.start_date:
            continue
        rd = matrix[u.id][today_str]
        if (
            rd.status in ("concediu", "medical", "absent", "remote", "day_off")
            or rd.departure_time
            or rd.checkin_status in ("on_time", "late")
            or rd.arrival_marked_by in ("self", "admin")
        ):
            continue
        text = t(
            "bc_morning_text",
            u.language,
            name=html.escape(u.full_name),
            work_start=morning_hm,
        )
        kb = morning_broadcast_keyboard(u.language)
        try:
            await bot.send_message(chat_id=u.telegram_id, text=text, reply_markup=kb)
            await db.mark_daily_broadcast_sent(today_str, "morning", u.id, now_dt.isoformat())
            sent_count += 1
            log_activity("SYSTEM", "УТРЕННЯЯ РАССЫЛКА", user=u, details=f"план {morning_hm}")
        except Exception as exc:
            logger.warning("Ошибка утренней рассылки пользователю %s (%s): %s", u.full_name, u.telegram_id, exc)
            if _is_permanent_tg_error(exc):
                await db.mark_daily_broadcast_sent(today_str, "morning", u.id, now_dt.isoformat())

    return sent_count


async def send_evening_broadcasts_if_due(
    bot: Bot,
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> int:
    """Send automatic end-of-day broadcast offering finish vs Extra hourly tracking."""
    cust = await db.get_portal_customization()
    if not cust.get("evening_reminder_enabled", True):
        return 0

    now_dt = now or settings.now()
    if not _is_workday(now_dt.date(), cust.get("work_days")):
        return 0

    evening_hm = str(cust.get("evening_reminder_time") or settings.work_end_str)
    sched_min = _hm_to_minutes(evening_hm, settings.work_end_str)
    now_min = now_dt.hour * 60 + now_dt.minute
    if not (sched_min <= now_min <= min(23 * 60 + 59, sched_min + 210)):
        return 0

    today_str = now_dt.date().isoformat()
    users, _, matrix, _, _ = await TimesheetService(db, settings).resolve_period(today_str, today_str)
    sent_ids = await db.get_daily_broadcast_sent_user_ids(today_str, "evening")
    sent_count = 0

    for u in users:
        if u.telegram_id is None or u.id in sent_ids:
            continue
        rd = matrix[u.id][today_str]
        if rd.status not in ("present", "remote") or rd.departure_time:
            continue
        text = t(
            "bc_evening_text",
            u.language,
            name=html.escape(u.full_name),
            work_end=evening_hm,
        )
        kb = evening_broadcast_keyboard(u.language)
        try:
            await bot.send_message(chat_id=u.telegram_id, text=text, reply_markup=kb)
            await db.mark_daily_broadcast_sent(today_str, "evening", u.id, now_dt.isoformat())
            sent_count += 1
            log_activity("SYSTEM", "ВЕЧЕРНЯЯ РАССЫЛКА (EXTRA)", user=u, details=f"план {evening_hm}")
        except Exception as exc:
            logger.warning("Ошибка вечерней рассылки пользователю %s (%s): %s", u.full_name, u.telegram_id, exc)
            if _is_permanent_tg_error(exc):
                await db.mark_daily_broadcast_sent(today_str, "evening", u.id, now_dt.isoformat())

    return sent_count


async def send_hourly_extra_checkins_if_due(
    bot: Bot,
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> int:
    """Send hourly follow-up messages for employees with active Extra tracking sessions."""
    now_dt = now or settings.now()
    today_str = now_dt.date().isoformat()
    now_hm = now_dt.strftime("%H:%M")

    due_sessions = await db.get_due_extra_tracking_sessions(now_dt.isoformat())
    sent_count = 0

    for s in due_sessions:
        if s["work_date"] != today_str or int(s["prompts_sent"]) >= 12:
            await db.set_extra_tracking_status(
                s["user_id"],
                s["work_date"],
                status="auto_closed",
                ended_at=now_dt,
            )
            continue

        started_dt = parse_iso_dt(s["started_at"], settings.tz)
        elapsed_min = max(15, calc_minutes(started_dt, now_dt))
        elapsed_str = format_hours_str(elapsed_min)

        text = t(
            "bc_extra_hourly_text",
            s["language"],
            start_hm=s["start_hm"],
            now_hm=now_hm,
            elapsed=elapsed_str,
        )
        kb = extra_hourly_keyboard(s["language"])
        try:
            await bot.send_message(chat_id=s["telegram_id"], text=text, reply_markup=kb)
            await db.advance_extra_tracking_session(
                s["id"],
                next_prompt_at=now_dt + timedelta(hours=1),
            )
            sent_count += 1
            log_activity(
                "SYSTEM",
                "ПОЧАСОВОЕ УТОЧНЕНИЕ EXTRA",
                details=f"{s['full_name']} (с {s['start_hm']}, прошло {elapsed_str} ч)",
            )
        except Exception as exc:
            logger.warning(
                "Ошибка почасового уточнения Extra пользователю %s (%s): %s",
                s["full_name"],
                s["telegram_id"],
                exc,
            )
            if _is_permanent_tg_error(exc):
                await db.set_extra_tracking_status(
                    s["user_id"],
                    s["work_date"],
                    status="auto_closed",
                    ended_at=now_dt,
                )

    return sent_count


async def run_daily_broadcasts_if_due(
    bot: Bot,
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> dict[str, int]:
    """Run auto-start, morning, evening, and hourly Extra follow-up broadcasts if due."""
    now_dt = now or settings.now()
    a = await auto_start_workday_if_due(db, settings, now=now_dt)
    m = await send_morning_broadcasts_if_due(bot, db, settings, now=now_dt)
    e = await send_evening_broadcasts_if_due(bot, db, settings, now=now_dt)
    x = await send_hourly_extra_checkins_if_due(bot, db, settings, now=now_dt)
    return {"auto_started": a, "morning": m, "evening": e, "extra_hourly": x}
