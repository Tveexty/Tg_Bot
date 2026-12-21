from __future__ import annotations

from datetime import datetime

from config import Settings
from database import Database, User
from services.activity_log import log_activity


async def run_auto_clear_presence_if_due(
    db: Database,
    settings: Settings,
    *,
    now: datetime | None = None,
) -> list[User]:
    """Выполняет ежедневный авто-сброс присутствия с поддержкой личного времени сотрудников.

    - Сотрудники с индивидуальным ``auto_clear_time`` (раньше или позже общего)
      сбрасываются строго по своему времени и НЕ сбрасываются досрочно в общее время.
    - Остальные сотрудники сбрасываются по общему расписанию компании.
    """
    cfg = await db.get_auto_clear_settings()
    if not cfg.get("enabled", True):
        return []

    now_dt = now or settings.now()
    today_str = now_dt.date().isoformat()
    now_hm = now_dt.strftime("%H:%M")
    scheduled_hm = str(cfg.get("time") or "22:00")
    last_run = cfg.get("last_run_date")
    scope = str(cfg.get("scope") or "all").strip().lower()
    raw_user_ids = cfg.get("user_ids") or []
    allowed_scope_ids: set[int] | None = None
    if scope == "selected":
        allowed_scope_ids = {int(uid) for uid in raw_user_ids if int(uid) > 0}

    all_users = await db.list_users()
    cleared_total: list[User] = []

    # 1. Индивидуальный авто-сброс (раньше или позже общего времени)
    custom_ran_ids = await db.get_custom_auto_clear_ran_ids(today_str)
    custom_due_users = [
        u
        for u in all_users
        if u.auto_clear_time
        and u.id not in custom_ran_ids
        and now_hm >= u.auto_clear_time
    ]
    if custom_due_users:
        newly_marked: list[int] = []
        for u in custom_due_users:
            assert u.auto_clear_time is not None
            res = await db.clear_all_active_presence(
                work_date=today_str,
                departure_time=u.auto_clear_time,
                marked_by="auto",
                actor_telegram_id=None,
                target_user_ids={u.id},
                now=now_dt,
            )
            newly_marked.append(u.id)
            if res:
                cleared_total.extend(res)
                log_activity(
                    "SYSTEM",
                    f"АВТО-СБРОС (личный {u.auto_clear_time})",
                    user=u,
                    details=f"дата {today_str}",
                )
        if newly_marked:
            await db.mark_custom_auto_clear_ran(today_str, newly_marked)

    # 2. Общий авто-сброс (только для сотрудников без индивидуального времени)
    if last_run != today_str and now_hm >= scheduled_hm:
        default_user_ids = {
            u.id
            for u in all_users
            if not u.auto_clear_time
            and (allowed_scope_ids is None or u.id in allowed_scope_ids)
        }
        cleared_default = await db.clear_all_active_presence(
            work_date=today_str,
            departure_time=scheduled_hm,
            marked_by="auto",
            actor_telegram_id=None,
            target_user_ids=default_user_ids,
            now=now_dt,
        )
        await db.set_app_setting("auto_clear_last_run_date", today_str)
        cleared_total.extend(cleared_default)
        names_preview = ", ".join(u.full_name for u in cleared_default[:8])
        if len(cleared_default) > 8:
            names_preview += f" и ещё {len(cleared_default) - 8}"
        log_activity(
            "SYSTEM",
            f"АВТО-СБРОС (общий {scheduled_hm})",
            details=f"дата {today_str}, закрыто: {len(cleared_default)}"
            + (f" [{names_preview}]" if names_preview else ""),
        )

    if cleared_total:
        await db.close_active_extra_sessions_for_users(
            {u.id for u in cleared_total},
            today_str,
            ended_at=now_dt,
            status="auto_closed",
        )

    return cleared_total
