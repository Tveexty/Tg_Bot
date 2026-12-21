from __future__ import annotations

import asyncio
import contextlib
import logging
import re
from typing import Any

from config import Settings

activity_logger = logging.getLogger("timetrack.activity")

_ANDROID_MODEL_RE = re.compile(r"Android\s+([\d.]+)(?:;\s*([^;)]+))?", re.IGNORECASE)
_IOS_VER_RE = re.compile(r"OS\s+([\d_]+)\s+like Mac OS X", re.IGNORECASE)


def parse_device_label(user_agent: str, client_device_header: str = "") -> str:
    """
    Build a concise, readable device description from X-Client-Device and User-Agent.
    Examples:
      - 'iPhone (iOS 18.2 · TG 7.10 · 390x844)'
      - 'Android (SM-S918B · TG · 360x800)'
      - 'Windows · Chrome (1440x900)'
      - 'Telegram Bot (chat)'
    """
    hdr = " ".join(str(client_device_header or "").split())[:120]
    ua = " ".join(str(user_agent or "").split())

    if hdr and hdr.lower().startswith("telegram bot"):
        return hdr

    os_label = ""
    model = ""
    browser = ""

    ua_low = ua.lower()
    if "iphone" in ua_low:
        model = "iPhone"
        m = _IOS_VER_RE.search(ua)
        os_label = f"iOS {m.group(1).replace('_', '.')}" if m else "iOS"
    elif "ipad" in ua_low:
        model = "iPad"
        m = _IOS_VER_RE.search(ua)
        os_label = f"iPadOS {m.group(1).replace('_', '.')}" if m else "iPadOS"
    elif "android" in ua_low:
        m = _ANDROID_MODEL_RE.search(ua)
        if m:
            os_label = f"Android {m.group(1)}"
            cand = (m.group(2) or "").strip()
            cand = re.sub(r"\s*Build/.*$", "", cand, flags=re.IGNORECASE).strip()
            if cand and cand.lower() not in ("k", "wv", "linux", "u", "mobile"):
                model = cand[:32]
        else:
            os_label = "Android"
        if not model:
            model = "Android"
    elif "windows" in ua_low:
        os_label = "Windows"
    elif "macintosh" in ua_low or "mac os x" in ua_low:
        os_label = "macOS"
    elif "linux" in ua_low:
        os_label = "Linux"

    if "edg/" in ua_low or "edga/" in ua_low or "edgios/" in ua_low:
        browser = "Edge"
    elif "opr/" in ua_low or "opera" in ua_low:
        browser = "Opera"
    elif "firefox/" in ua_low or "fxios/" in ua_low:
        browser = "Firefox"
    elif "chrome/" in ua_low or "crios/" in ua_low:
        browser = "Chrome"
    elif "safari/" in ua_low:
        browser = "Safari"

    if hdr:
        # Avoid repeating identical OS word if model/header already includes it
        if model and model.lower() not in hdr.lower():
            return f"{model} ({hdr})"
        if os_label and os_label.split()[0].lower() not in hdr.lower():
            return f"{os_label} ({hdr})"
        return hdr

    parts: list[str] = []
    if model and os_label and model != os_label:
        parts.append(f"{model} ({os_label})")
    elif model:
        parts.append(model)
    elif os_label:
        parts.append(os_label)
    if browser:
        parts.append(browser)
    if not parts:
        return "Web" if ua else "Unknown device"
    return " · ".join(parts)


def format_activity_line(
    *,
    time_display: str,
    device: str,
    actor: str,
    action: str,
    status: str = "OK",
    duration_ms: int = 0,
) -> str:
    clean_device = " ".join(str(device or "Unknown").split())[:140]
    clean_actor = " ".join(str(actor or "Гость").split())[:120]
    clean_action = " ".join(str(action or "Запрос").split())[:240]
    clean_status = " ".join(str(status or "OK").split())[:40]
    ms_part = f" ({int(duration_ms)}ms)" if duration_ms > 0 else ""
    return (
        f"[ACTIVITY] {time_display} | Устройство: {clean_device} | "
        f"Пользователь: {clean_actor} | Действие: {clean_action} | "
        f"Статус: {clean_status}{ms_part}"
    )


def set_request_activity(
    request: Any,
    *,
    actor_name: str | None = None,
    actor_telegram_id: int | None = None,
    action: str | None = None,
) -> None:
    """Attach human-readable actor/action metadata onto an aiohttp Request for terminal logging."""
    try:
        if actor_name is not None:
            request["act_actor"] = str(actor_name)[:120]
        if actor_telegram_id is not None:
            request["act_tg_id"] = int(actor_telegram_id)
        if action is not None:
            request["act_action"] = str(action)[:240]
    except Exception:
        pass


async def log_activity(
    db: Any | None,
    settings: Settings,
    *,
    channel: str,
    device: str,
    action: str,
    actor_name: str = "",
    actor_telegram_id: int | None = None,
    ip_address: str = "",
    status: str = "OK",
    duration_ms: int = 0,
    persist: bool = True,
) -> str:
    """Emit structured [ACTIVITY] terminal line and persist to SQLite activity_logs."""
    now_dt = settings.now()
    time_display = now_dt.strftime("%d.%m.%Y %H:%M:%S")
    actor_disp = actor_name.strip() if actor_name else ""
    if actor_telegram_id is not None:
        actor_disp = (
            f"{actor_disp} (id={actor_telegram_id})"
            if actor_disp
            else f"tg:{actor_telegram_id}"
        )
    if not actor_disp:
        actor_disp = "Гость"

    line = format_activity_line(
        time_display=time_display,
        device=device,
        actor=actor_disp,
        action=action,
        status=status,
        duration_ms=duration_ms,
    )
    activity_logger.info("%s", line)

    if persist and db is not None and hasattr(db, "add_activity_log"):
        with contextlib.suppress(Exception):
            await db.add_activity_log(
                created_at=now_dt.isoformat(),
                time_display=time_display,
                channel=channel,
                device=device,
                ip_address=ip_address,
                actor_name=actor_name or actor_disp,
                actor_telegram_id=actor_telegram_id,
                action=action,
                status=status,
                duration_ms=duration_ms,
            )
    return line


def schedule_activity_log(
    db: Any | None,
    settings: Settings,
    **kwargs: Any,
) -> None:
    """Fire-and-forget wrapper when awaiting is undesirable."""
    try:
        asyncio.create_task(log_activity(db, settings, **kwargs))
    except RuntimeError:
        pass
