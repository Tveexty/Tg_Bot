from __future__ import annotations

import asyncio
import calendar
from datetime import date, datetime, timezone
import hmac
import html
import json
import logging
from pathlib import Path
import re
import time
from typing import Any

from aiohttp import web
from aiogram import Bot
from aiogram.utils.web_app import WebAppInitData, safe_parse_webapp_init_data

from config import BASE_DIR, Settings, calc_minutes, format_hm, parse_iso_dt
from database import (
    VALID_CHECKIN_STATUSES,
    VALID_EXIT_REASONS,
    VALID_LEAVE_TYPES,
    VALID_TIMESHEET_STATUSES,
    Database,
    DomainError,
    OfficeExit,
    User,
    normalize_arrival_hhmm,
)
from i18n import (
    detect_lang,
    format_duration_loc,
    language_label,
    normalize_lang,
    t,
    ts_status_code,
    ts_status_label,
)
from keyboards import main_menu_keyboard
from org_structure import (
    get_department_label,
    get_position_label,
    serialize_org_catalog,
    validate_dept_position,
)
from services.activity_log import is_valid_fio, log_activity, validate_and_normalize_fio
from services.chat_cleaner import replace_ui_message, sync_chat_menu_button_for_user
from services.daily_broadcast_service import auto_start_workday_if_due
from services.reports import ReportService
from services.timesheet_service import (
    build_workday_timeline,
    classify_presence_bucket,
    compute_department_breakdown,
    effective_status_label,
    format_date_dmy,
    format_hours_str,
    get_active_remote_window,
)

logger = logging.getLogger(__name__)

WEBAPP_DIR = BASE_DIR / "webapp"
_MAX_INIT_DATA_AGE_SECONDS = 86400  # 24 часа


def _is_valid_full_name(text: str) -> bool:
    return is_valid_fio(text)


def _err_text(exc: ValueError, lang: str) -> str:
    if isinstance(exc, DomainError):
        return t(exc.code, lang)
    return str(exc)


def _no_cache_headers() -> dict[str, str]:
    return {
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        "Pragma": "no-cache",
    }


def _authenticate_init_data(raw_init_data: str, bot_token: str) -> WebAppInitData:
    if not raw_init_data or not raw_init_data.strip():
        raise web.HTTPUnauthorized(
            text='{"ok": false, "error": "Missing Telegram initData"}',
            content_type="application/json",
        )
    try:
        parsed = safe_parse_webapp_init_data(bot_token, raw_init_data.strip())
    except ValueError as exc:
        raise web.HTTPUnauthorized(
            text='{"ok": false, "error": "Invalid Telegram initData signature"}',
            content_type="application/json",
        ) from exc

    if parsed.user is None:
        raise web.HTTPUnauthorized(
            text='{"ok": false, "error": "Telegram user payload missing"}',
            content_type="application/json",
        )

    if parsed.auth_date is not None:
        now_utc = datetime.now(timezone.utc)
        auth_dt = (
            parsed.auth_date.astimezone(timezone.utc)
            if parsed.auth_date.tzinfo is not None
            else parsed.auth_date.replace(tzinfo=timezone.utc)
        )
        if (now_utc - auth_dt).total_seconds() > _MAX_INIT_DATA_AGE_SECONDS:
            raise web.HTTPUnauthorized(
                text='{"ok": false, "error": "Telegram initData expired. Reopen the Mini App."}',
                content_type="application/json",
            )

    return parsed


async def _read_json_body(request: web.Request) -> dict[str, Any]:
    try:
        raw = await request.text()
        if not raw.strip():
            return {}
        data = await request.json()
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


async def _get_authenticated_context(
    request: web.Request,
    settings: Settings,
) -> tuple[WebAppInitData, dict[str, Any]]:
    body = await _read_json_body(request)
    raw_init_data = (
        request.headers.get("X-Telegram-Init-Data")
        or str(body.get("initData") or "")
    )
    parsed = _authenticate_init_data(raw_init_data, settings.bot_token)
    return parsed, body


_AUTH_FAIL_WINDOW_SEC = 300.0
_AUTH_FAIL_MAX = 10
_AUTH_FAIL_BUCKETS: dict[str, list[float]] = {}


def _client_ip_key(request: web.Request) -> str:
    fwd = (request.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
    return fwd or (request.remote or "unknown")


def _check_password_rate_limit(client_key: str) -> None:
    now_mono = time.monotonic()
    stamps = [t_val for t_val in _AUTH_FAIL_BUCKETS.get(client_key, []) if now_mono - t_val < _AUTH_FAIL_WINDOW_SEC]
    _AUTH_FAIL_BUCKETS[client_key] = stamps
    if len(stamps) >= _AUTH_FAIL_MAX:
        raise web.HTTPTooManyRequests(
            text=json.dumps({"ok": False, "error": "Too many failed login attempts. Try again later."}),
            content_type="application/json",
        )


def _record_password_failure(client_key: str) -> None:
    now_mono = time.monotonic()
    stamps = [t_val for t_val in _AUTH_FAIL_BUCKETS.get(client_key, []) if now_mono - t_val < _AUTH_FAIL_WINDOW_SEC]
    stamps.append(now_mono)
    _AUTH_FAIL_BUCKETS[client_key] = stamps


def _clear_password_failures(client_key: str) -> None:
    _AUTH_FAIL_BUCKETS.pop(client_key, None)


def _inject_asset_versions(html_text: str) -> str:
    """Dynamically stamp ?v=<mtime> on local CSS/JS links so Telegram WebView never caches stale assets."""
    asset_map = {
        "/app/style.css": WEBAPP_DIR / "style.css",
        "/app/app.js": WEBAPP_DIR / "app.js",
        "/app/qr.js": WEBAPP_DIR / "qr.js",
        "/admin/style.css": WEBAPP_DIR / "admin.css",
        "/admin/app.js": WEBAPP_DIR / "admin.js",
        "/admin/qr.js": WEBAPP_DIR / "qr.js",
        "/invite/qr.js": WEBAPP_DIR / "qr.js",
    }
    for asset_url, path in asset_map.items():
        if path.is_file():
            ver = str(int(path.stat().st_mtime))
            html_text = re.sub(
                re.escape(asset_url) + r"(?:\?v=[^\"'\s>]+)?",
                f"{asset_url}?v={ver}",
                html_text,
            )
    return html_text


async def _authenticate_admin(
    request: web.Request,
    db: Database,
    settings: Settings,
    body: dict[str, Any] | None = None,
) -> tuple[int | None, str]:
    """
    Авторизация администратора для Веб-Админки (/api/admin/*):
    1. Подписанный токен (заголовок Authorization: Bearer / X-Admin-Token или ?token=...)
    2. Telegram WebApp initData (заголовок X-Telegram-Init-Data) с проверкой роли admin
    3. Опциональный ADMIN_WEB_PASSWORD (только через заголовок X-Admin-Password или JSON body, с rate-limit)
    Возвращает (admin_telegram_id, preferred_lang).
    """
    auth_hdr = (request.headers.get("Authorization") or "").strip()
    bearer_token = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else ""
    raw_token = (
        bearer_token
        or request.headers.get("X-Admin-Token")
        or request.query.get("token")
        or (str(body.get("token") or "") if body else "")
    )
    if raw_token:
        tg_id = settings.verify_admin_web_token(raw_token)
        if tg_id is not None:
            user = await db.get_user_by_telegram_id(tg_id)
            if settings.is_admin_id(tg_id) or (user is not None and user.is_admin):
                return tg_id, (user.language if user else "ru")

    raw_init_data = (
        request.headers.get("X-Telegram-Init-Data")
        or (str(body.get("initData") or "") if body else "")
    )
    if raw_init_data:
        parsed = _authenticate_init_data(raw_init_data, settings.bot_token)
        assert parsed.user is not None
        tg_id = parsed.user.id
        user = await db.get_user_by_telegram_id(tg_id)
        if user is not None:
            user = await db.sync_user_role(user)
        if settings.is_admin_id(tg_id) or (user is not None and user.is_admin):
            return tg_id, (user.language if user else detect_lang(parsed.user.language_code))
        raise web.HTTPForbidden(
            text='{"ok": false, "error": "Admin access required"}',
            content_type="application/json",
        )

    if settings.admin_web_password:
        raw_pw = (
            request.headers.get("X-Admin-Password")
            or (str(body.get("password") or "") if body else "")
        )
        if raw_pw:
            client_key = _client_ip_key(request)
            _check_password_rate_limit(client_key)
            if hmac.compare_digest(raw_pw, settings.admin_web_password):
                _clear_password_failures(client_key)
                return None, "ru"
            _record_password_failure(client_key)

    raise web.HTTPUnauthorized(
        text='{"ok": false, "error": "Admin authorization required. Open the link from /admin in Telegram."}',
        content_type="application/json",
    )


async def _authenticate_portal(
    request: web.Request,
    db: Database,
    settings: Settings,
) -> str:
    """
    Авторизация Crowe Portal Integration API (/api/portal/*):
    1. Authorization: Bearer <PORTAL_API_KEY> или X-Portal-Api-Key (сравнение через hmac.compare_digest)
    2. Либо валидный токен администратора (через _authenticate_admin)
    """
    auth_hdr = (request.headers.get("Authorization") or "").strip()
    bearer_token = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else ""
    api_key = bearer_token or (request.headers.get("X-Portal-Api-Key") or "").strip()
    if settings.portal_api_key and api_key:
        if hmac.compare_digest(api_key, settings.portal_api_key):
            return normalize_lang(request.query.get("lang") or "ro")

    # Fallback: позволить админ-токен, если передан
    try:
        _, admin_lang = await _authenticate_admin(request, db, settings)
        return normalize_lang(request.query.get("lang") or admin_lang)
    except web.HTTPUnauthorized:
        raise web.HTTPUnauthorized(
            text='{"ok": false, "error": "Portal API authorization required (Bearer PORTAL_API_KEY)."}',
            content_type="application/json",
        )


def _serialize_exit(ex: OfficeExit, settings: Settings, now: datetime) -> dict[str, Any]:
    tz = settings.tz
    elapsed = (
        max(0, calc_minutes(parse_iso_dt(ex.start_time, tz), now))
        if ex.end_time is None
        else (ex.duration_minutes or 0)
    )
    elapsed_sec = (
        max(0, int((now - parse_iso_dt(ex.start_time, tz)).total_seconds()))
        if ex.end_time is None
        else max(0, (ex.duration_minutes or 0) * 60)
    )
    returned_at = getattr(ex, "returned_at", None)
    is_returned = bool(returned_at)
    return {
        "id": ex.id,
        "user_id": ex.user_id,
        "work_date": ex.work_date,
        "reason_type": ex.reason_type,
        "is_deductible": ex.is_deductible,
        "start_time": ex.start_time,
        "end_time": ex.end_time,
        "start_hm": format_hm(ex.start_time, tz),
        "end_hm": format_hm(ex.end_time, tz) if ex.end_time else None,
        "returned_at": returned_at,
        "returned_hm": format_hm(returned_at, tz) if returned_at else None,
        "is_returned": is_returned,
        "can_return": not is_returned,
        "duration_minutes": ex.duration_minutes,
        "elapsed_minutes": elapsed,
        "elapsed_seconds": elapsed_sec,
        "is_open": ex.end_time is None,
        "will_return": getattr(ex, "will_return", True),
        "after_exit_mode": getattr(ex, "after_exit_mode", "return"),
        "comment": ex.comment,
    }


def _serialize_sessions(rd: Any) -> list[dict[str, Any]]:
    sessions = getattr(rd, "sessions", ()) or ()
    return [
        {
            "id": s.id,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "start_marked_by": s.start_marked_by,
            "end_marked_by": s.end_marked_by,
            "is_open": s.end_time is None,
        }
        for s in sessions
    ]


def _arrival_start_seconds(
    ts_row: Any | None,
    arrival_time: str | None,
    tz: Any,
) -> int | None:
    """Возвращает секунды с начала суток для времени прихода (с точностью до секунды при self check-in)."""
    if not arrival_time or ":" not in arrival_time:
        return None
    try:
        hh_s, mm_s = arrival_time.split(":", 1)
        hh, mm = int(hh_s), int(mm_s)
        base = hh * 3600 + mm * 60
    except ValueError:
        return None
    if ts_row is not None and getattr(ts_row, "arrival_marked_by", None) == "self":
        upd = getattr(ts_row, "updated_at", None)
        if upd:
            try:
                dt = parse_iso_dt(upd, tz)
                if (
                    dt.date().isoformat() == getattr(ts_row, "work_date", "")
                    and dt.hour == hh
                    and dt.minute == mm
                ):
                    return base + dt.second
            except Exception:
                pass
    return base


async def _build_state_payload(
    parsed: WebAppInitData,
    db: Database,
    settings: Settings,
    report_service: ReportService,
    *,
    month_param: str | None = None,
) -> dict[str, Any]:
    assert parsed.user is not None
    tg_user = parsed.user
    now = settings.now()
    today = now.date()
    today_str = today.isoformat()
    await auto_start_workday_if_due(db, settings, now=now)

    user = await db.get_user_by_telegram_id(tg_user.id)
    if user is not None:
        user = await db.sync_user_role(user)

    lang = user.language if user is not None else detect_lang(tg_user.language_code)
    tg_full_name = " ".join(
        part for part in (tg_user.first_name, tg_user.last_name) if part
    ).strip()

    org_catalog_raw = await db.get_org_catalog()
    org_catalog_payload = serialize_org_catalog(org_catalog_raw, lang)

    schedule_payload = {
        "company_name": settings.company_name,
        "work_start": settings.work_start_str,
        "work_end": settings.work_end_str,
        "work_start_seconds": settings.work_start.hour * 3600 + settings.work_start.minute * 60,
        "work_end_seconds": settings.work_end.hour * 3600 + settings.work_end.minute * 60,
        "standard_work_hours": settings.standard_work_hours,
        "standard_work_minutes": settings.standard_work_minutes,
        "lunch_free_minutes": settings.lunch_free_minutes,
        "bot_username": settings.bot_username,
        "bot_register_link": settings.bot_register_link,
        "invite_url": settings.invite_page_url or "/invite",
        "timezone": settings.timezone_name,
        "now_iso": now.isoformat(),
        "now_hm": now.strftime("%H:%M"),
        "now_seconds_of_day": now.hour * 3600 + now.minute * 60 + now.second,
        "today_date": today_str,
        "today_dmy": format_date_dmy(today_str),
        "weekday": today.weekday(),
    }

    if user is None:
        return {
            "ok": True,
            "registered": False,
            "language": lang,
            "company_name": settings.company_name,
            "org_catalog": org_catalog_payload,
            "user": None,
            "telegram_user": {
                "id": tg_user.id,
                "username": tg_user.username or "",
                "first_name": tg_user.first_name or "",
                "last_name": tg_user.last_name or "",
                "full_name": tg_full_name,
                "language_code": tg_user.language_code or "",
            },
            "schedule": schedule_payload,
            "today": None,
            "open_exit": None,
            "month": None,
            "profile_stats": None,
            "leaves": [],
            "extra_hours": [],
            "calendar_notes": [],
            "admin_link": None,
        }

    # Месяц для личного календаря
    cal_year, cal_month = today.year, today.month
    if month_param and len(month_param) == 7 and month_param[4] == "-":
        try:
            y_p, m_p = int(month_param[:4]), int(month_param[5:7])
            if 2020 <= y_p <= 2100 and 1 <= m_p <= 12:
                cal_year, cal_month = y_p, m_p
        except ValueError:
            pass

    last_day = calendar.monthrange(cal_year, cal_month)[1]
    month_start = f"{cal_year:04d}-{cal_month:02d}-01"
    month_end = f"{cal_year:04d}-{cal_month:02d}-{last_day:02d}"

    _, month_dates, matrix, _, _ = await report_service.timesheet.resolve_period(
        month_start, month_end, user_id=user.id
    )
    user_month_map = matrix.get(user.id, {})

    today_rd = await report_service.timesheet.resolve_user_day(user.id, today_str)
    today_ts = await db.get_timesheet(user.id, today_str)
    open_exit = await db.get_open_office_exit(user.id)
    leaves = await db.list_user_leave_events(user.id, limit=25)
    extra_entries = await db.list_user_extra_hours(user.id, limit=30)
    calendar_notes = await db.get_calendar_notes_range(user.id, month_start, month_end)

    month_days = []
    tot_worked_min = 0
    tot_deducted_min = 0
    tot_extra_min = 0
    attended_worked_min = 0
    expected_worked_to_date_min = 0
    count_present = 0
    count_remote = 0
    count_concediu = 0
    count_medical = 0
    count_total_workdays = 0
    count_attended_office = 0
    count_attended_remote = 0
    month_exits_count = 0
    month_personal_exits_count = 0
    month_business_exits_count = 0
    arrival_minutes_samples: list[int] = []

    user_start = user.start_date or ""
    for d_str in month_dates:
        rd = user_month_map[d_str]
        is_future = d_str > today_str
        tot_worked_min += rd.worked_minutes
        tot_deducted_min += rd.deducted_minutes
        tot_extra_min += rd.extra_minutes
        if not rd.is_weekend and (not user_start or d_str >= user_start):
            count_total_workdays += 1
        if not is_future and rd.has_data:
            attended_worked_min += rd.worked_minutes
            if rd.status in ("present", "remote"):
                expected_worked_to_date_min += settings.standard_work_minutes
        if rd.status == "present" and not is_future:
            count_present += 1
            count_attended_office += 1
        elif rd.status == "remote":
            count_remote += 1
            if not is_future:
                count_attended_remote += 1
        elif rd.status == "concediu":
            count_concediu += 1
        elif rd.status == "medical":
            count_medical += 1

        if rd.exits:
            month_exits_count += len(rd.exits)
            for ex in rd.exits:
                if ex.is_deductible:
                    month_personal_exits_count += 1
                else:
                    month_business_exits_count += 1

        if not is_future and rd.arrival_time and ":" in rd.arrival_time:
            try:
                ah, am = rd.arrival_time.split(":", 1)
                arrival_minutes_samples.append(int(ah) * 60 + int(am))
            except ValueError:
                pass

        day_tl = build_workday_timeline(
            rd, settings, today_str=today_str, now_hm=now.strftime("%H:%M"), lang=lang
        )
        month_days.append(
            {
                "date": d_str,
                "status": rd.status,
                "has_data": rd.has_data,
                "status_label": ts_status_label(rd.status, lang),
                "code": ts_status_code(rd.status, lang),
                "is_weekend": rd.is_weekend,
                "is_future": is_future,
                "is_default": rd.is_default,
                "is_manual_override": rd.is_manual_override,
                "worked_minutes": rd.worked_minutes,
                "worked_hours": rd.worked_hours,
                "worked_hours_str": format_hours_str(rd.worked_minutes),
                "deducted_minutes": rd.deducted_minutes,
                "deducted_hours": rd.deducted_hours,
                "extra_minutes": rd.extra_minutes,
                "extra_hours": rd.extra_hours,
                "partial_leave_display": rd.partial_leave_display,
                "remote_rest_from": rd.remote_rest_from,
                "note": rd.note,
                "exits_count": len(rd.exits),
                "arrival_mode": rd.arrival_mode,
                "arrival_time": rd.arrival_time,
                "arrival_time_end": rd.arrival_time_end,
                "arrival_display": rd.arrival_display,
                "arrival_marked_by": rd.arrival_marked_by,
                "checkin_status": rd.checkin_status,
                "expected_arrival_time": rd.expected_arrival_time,
                "display_status_label": effective_status_label(rd, lang),
                "departure_time": rd.departure_time,
                "departure_marked_by": rd.departure_marked_by,
                "sessions": _serialize_sessions(rd),
                "sessions_display": rd.sessions_display,
                "timeline_display": day_tl["timeline_display"],
                "office_intervals_display": day_tl["intervals_display"],
                "has_exit_return": day_tl["has_exit_return"],
                "is_checked_in": rd.is_checked_in,
                "is_departed": rd.is_departed,
            }
        )

    avg_arrival_hm: str | None = None
    if arrival_minutes_samples:
        avg_min = int(round(sum(arrival_minutes_samples) / len(arrival_minutes_samples)))
        avg_arrival_hm = f"{(avg_min // 60) % 24:02d}:{avg_min % 60:02d}"

    year_start = f"{today.year:04d}-01-01"
    year_end = f"{today.year:04d}-12-31"
    year_events = await db.get_leave_events_range(year_start, year_end, user_id=user.id)
    year_days_by_type: dict[str, set[str]] = {
        "concediu": set(),
        "medical": set(),
        "remote": set(),
    }
    for lv in year_events:
        if lv.event_type not in year_days_by_type:
            continue
        cur_d = max(date.fromisoformat(lv.start_date), date(today.year, 1, 1))
        end_d = min(date.fromisoformat(lv.end_date), date(today.year, 12, 31))
        span_days: list[date] = []
        while cur_d <= end_d:
            span_days.append(cur_d)
            cur_d = date.fromordinal(cur_d.toordinal() + 1)
        weekdays = [d for d in span_days if d.weekday() < 5]
        effective = weekdays if (len(span_days) > 1 and weekdays) else span_days
        for d_obj in effective:
            year_days_by_type[lv.event_type].add(d_obj.isoformat())

    upcoming_leaves_count = sum(1 for lv in leaves if lv.end_date >= today_str)
    profile_stats = {
        "year": today.year,
        "month_ym": f"{cal_year:04d}-{cal_month:02d}",
        "avg_arrival_hm": avg_arrival_hm,
        "arrival_samples_count": len(arrival_minutes_samples),
        "month_exits_count": month_exits_count,
        "month_personal_exits_count": month_personal_exits_count,
        "month_business_exits_count": month_business_exits_count,
        "month_deducted_minutes": tot_deducted_min,
        "expected_worked_to_date_minutes": expected_worked_to_date_min,
        "balance_minutes": attended_worked_min - expected_worked_to_date_min,
        "year_concediu_days": len(year_days_by_type["concediu"]),
        "year_medical_days": len(year_days_by_type["medical"]),
        "year_remote_days": len(year_days_by_type["remote"]),
        "upcoming_leaves_count": upcoming_leaves_count,
    }

    is_admin = bool(
        user.is_admin or (user.telegram_id is not None and settings.is_admin_id(user.telegram_id))
    )
    admin_link: str | None = None
    if is_admin and user.telegram_id is not None:
        admin_link = settings.build_admin_magic_link(user.telegram_id)
        if not admin_link:
            token = settings.make_admin_web_token(user.telegram_id)
            admin_link = f"/admin?token={token}"
    office_roster = await _build_office_roster_payload(
        settings, report_service, lang, include_admin_details=is_admin
    )

    today_tl = build_workday_timeline(
        today_rd, settings, today_str=today_str, now_hm=now.strftime("%H:%M"), lang=lang
    )
    return {
        "ok": True,
        "registered": True,
        "language": user.language,
        "company_name": settings.company_name,
        "org_catalog": org_catalog_payload,
        "user": {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "is_linked": user.is_linked,
            "registered_date": user.start_date,
            "registered_dmy": format_date_dmy(user.start_date) if user.start_date else "—",
            "full_name": user.full_name,
            "department_key": user.department_key,
            "position_key": user.position_key,
            "department_label": get_department_label(org_catalog_raw, user.department_key, lang),
            "position_label": get_position_label(
                org_catalog_raw, user.department_key, user.position_key, lang
            ),
            "role": "admin" if is_admin else user.role,
            "is_admin": is_admin,
            "language": user.language,
        },
        "telegram_user": {
            "id": tg_user.id,
            "username": tg_user.username or "",
            "first_name": tg_user.first_name or "",
            "last_name": tg_user.last_name or "",
            "full_name": tg_full_name,
            "language_code": tg_user.language_code or "",
        },
        "schedule": schedule_payload,
        "today": {
            "date": today_str,
            "status": today_rd.status,
            "has_data": today_rd.has_data,
            "status_label": ts_status_label(today_rd.status, lang),
            "display_status_label": effective_status_label(today_rd, lang),
            "checkin_status": today_rd.checkin_status,
            "expected_arrival_time": today_rd.expected_arrival_time,
            "is_weekend": today_rd.is_weekend,
            "is_default": today_rd.is_default,
            "is_manual_override": today_rd.is_manual_override,
            "worked_minutes": today_rd.worked_minutes,
            "worked_hours": today_rd.worked_hours,
            "worked_hours_str": format_hours_str(today_rd.worked_minutes),
            "deducted_minutes": today_rd.deducted_minutes,
            "deducted_hours": today_rd.deducted_hours,
            "extra_minutes": today_rd.extra_minutes,
            "extra_hours": today_rd.extra_hours,
            "partial_leave_display": today_rd.partial_leave_display,
            "remote_rest_from": today_rd.remote_rest_from,
            "note": today_rd.note,
            "exits": [_serialize_exit(e, settings, now) for e in today_rd.exits],
            "arrival_mode": today_rd.arrival_mode,
            "arrival_time": today_rd.arrival_time,
            "arrival_time_end": today_rd.arrival_time_end,
            "arrival_display": today_rd.arrival_display,
            "arrival_marked_by": today_rd.arrival_marked_by,
            "arrival_start_seconds": _arrival_start_seconds(
                today_ts, today_rd.arrival_time, settings.tz
            ),
            "departure_time": today_rd.departure_time,
            "departure_marked_by": today_rd.departure_marked_by,
            "sessions": _serialize_sessions(today_rd),
            "sessions_display": today_rd.sessions_display,
            "timeline_display": today_tl["timeline_display"],
            "office_intervals_display": today_tl["intervals_display"],
            "timeline_events": today_tl["events"],
            "has_exit_return": today_tl["has_exit_return"],
            "is_checked_in": today_rd.is_checked_in,
            "is_departed": today_rd.is_departed,
        },
        "open_exit": _serialize_exit(open_exit, settings, now) if open_exit else None,
        "month": {
            "ym": f"{cal_year:04d}-{cal_month:02d}",
            "year": cal_year,
            "month": cal_month,
            "days": month_days,
            "summary": {
                "worked_hours": round(tot_worked_min / 60.0, 2),
                "worked_hours_str": format_hours_str(tot_worked_min),
                "attended_hours": round(attended_worked_min / 60.0, 2),
                "attended_hours_str": format_hours_str(attended_worked_min),
                "deducted_hours": round(tot_deducted_min / 60.0, 2),
                "extra_hours": round(tot_extra_min / 60.0, 2),
                "extra_hours_str": format_hours_str(tot_extra_min),
                "present_days": count_present,
                "remote_days": count_remote,
                "concediu_days": count_concediu,
                "medical_days": count_medical,
                "total_workdays": count_total_workdays,
                "attended_office_days": count_attended_office,
                "attended_remote_days": count_attended_remote,
                "is_past_month": month_end < today_str,
            },
        },
        "profile_stats": {
            **profile_stats,
            "month_extra_minutes": tot_extra_min,
            "month_extra_hours": round(tot_extra_min / 60.0, 2),
        },
        "leaves": [
            {
                "id": lv.id,
                "event_type": lv.event_type,
                "title": t(f"leave_title_{lv.event_type}", lang),
                "start_date": lv.start_date,
                "end_date": lv.end_date,
                "start_dmy": format_date_dmy(lv.start_date),
                "end_dmy": format_date_dmy(lv.end_date),
                "day_scope": lv.day_scope,
                "start_time": lv.start_time,
                "end_time": lv.end_time,
                "duration_minutes": lv.duration_minutes,
                "comment": lv.comment,
            }
            for lv in leaves
        ],
        "extra_hours": [
            {
                "id": eh.id,
                "work_date": eh.work_date,
                "work_dmy": format_date_dmy(eh.work_date),
                "duration_minutes": eh.minutes,
                "hours": round(eh.minutes / 60.0, 2),
                "hours_str": format_hours_str(eh.minutes),
                "start_time": eh.start_time,
                "end_time": eh.end_time,
                "comment": eh.comment,
                "created_at": eh.created_at,
            }
            for eh in extra_entries
        ],
        "calendar_notes": [
            {
                "id": cn.id,
                "note_date": cn.note_date,
                "text": cn.text,
                "created_at": cn.created_at,
            }
            for cn in calendar_notes
        ],
        "admin_link": admin_link,
        "office_roster": office_roster,
        "assistant_history": await db.get_assistant_messages(user.id, limit=30),
    }


async def _build_office_roster_payload(
    settings: Settings,
    report_service: ReportService,
    lang: str,
    *,
    include_admin_details: bool = True,
) -> dict[str, Any]:
    """Срез на сегодня по всем сотрудникам (публичный или расширенный для HR/админа)."""
    now = settings.now()
    today_str = now.date().isoformat()
    now_hm = now.strftime("%H:%M")
    users, _, matrix, _, _ = await report_service.timesheet.resolve_period(today_str, today_str)
    auto_clear_cfg = (
        await report_service.db.get_auto_clear_settings()
        if include_admin_details
        else None
    )

    employees: list[dict[str, Any]] = []
    counts = {
        "in_office": 0,
        "remote": 0,
        "out_now": 0,
        "departed": 0,
        "away": 0,
        "active_total": 0,
        "total": len(users),
    }

    org_catalog_raw = await report_service.db.get_org_catalog()
    for u in users:
        rd = matrix[u.id][today_str]
        bucket = classify_presence_bucket(rd, now_hm)
        active_remote_window = get_active_remote_window(rd, now_hm)
        open_exit_since = (
            format_hm(rd.open_exit.start_time, settings.tz)
            if rd.open_exit is not None
            else None
        )
        counts[bucket] += 1
        if bucket in ("in_office", "remote", "out_now"):
            counts["active_total"] += 1

        entry: dict[str, Any] = {
            "id": u.id,
            "full_name": u.full_name,
            "department_key": u.department_key,
            "position_key": u.position_key,
            "department_label": get_department_label(org_catalog_raw, u.department_key, lang),
            "position_label": get_position_label(
                org_catalog_raw, u.department_key, u.position_key, lang
            ),
            "bucket": bucket,
            "status": rd.status,
            "status_label": ts_status_label(rd.status, lang),
            "display_status_label": effective_status_label(rd, lang),
            "checkin_status": rd.checkin_status,
            "expected_arrival_time": rd.expected_arrival_time,
            "arrival_time": rd.arrival_time,
            "departure_time": rd.departure_time,
            "remote_rest_from": rd.remote_rest_from,
            "active_remote_window": active_remote_window,
            "open_exit_since": open_exit_since,
            "is_checked_in": rd.is_checked_in,
            "is_departed": rd.is_departed,
        }
        if include_admin_details:
            entry.update(
                {
                    "telegram_id": u.telegram_id,
                    "is_linked": u.is_linked,
                    "registered_date": u.start_date,
                    "is_admin": u.is_admin,
                    "worked_minutes": rd.worked_minutes,
                    "worked_hours": rd.worked_hours,
                    "worked_hours_str": format_hours_str(rd.worked_minutes),
                    "deducted_minutes": rd.deducted_minutes,
                    "deducted_hours": rd.deducted_hours,
                    "extra_minutes": rd.extra_minutes,
                    "extra_hours": rd.extra_hours,
                    "partial_leave_display": rd.partial_leave_display,
                    "note": rd.note,
                    "open_exit": _serialize_exit(rd.open_exit, settings, now) if rd.open_exit else None,
                    "exits_count": len(rd.exits),
                    "arrival_mode": rd.arrival_mode,
                    "arrival_time_end": rd.arrival_time_end,
                    "arrival_display": rd.arrival_display,
                    "arrival_marked_by": rd.arrival_marked_by,
                    "departure_marked_by": rd.departure_marked_by,
                    "sessions": _serialize_sessions(rd),
                    "sessions_display": rd.sessions_display,
                }
            )
        employees.append(entry)

    order = {"in_office": 0, "remote": 1, "out_now": 2, "departed": 3, "away": 4}
    employees.sort(key=lambda e: (order.get(e["bucket"], 9), e["full_name"].lower()))

    payload: dict[str, Any] = {
        "date": today_str,
        "date_dmy": format_date_dmy(today_str),
        "now_hm": now_hm,
        "now_seconds_of_day": now.hour * 3600 + now.minute * 60 + now.second,
        "counts": counts,
        "employees": employees,
    }
    if include_admin_details:
        payload["auto_clear"] = auto_clear_cfg
    return payload


async def _schedule_chat_sync_task(
    bot: Bot,
    db: Database,
    settings: Settings,
    user: User,
    text: str,
) -> None:
    if user.telegram_id is None:
        return
    try:
        is_admin = bool(user.is_admin or settings.is_admin_id(user.telegram_id))
        magic_link = settings.build_admin_magic_link(user.telegram_id) if is_admin else None
        kb = main_menu_keyboard(
            is_admin=is_admin,
            lang=user.language,
            webapp_url=settings.telegram_webapp_url,
            admin_web_url=magic_link,
            telegram_admin_url=settings.telegram_admin_panel_url if is_admin else None,
        )
        await replace_ui_message(
            bot,
            db,
            user.telegram_id,
            text,
            reply_markup=kb,
            disable_notification=True,
        )
    except Exception as exc:
        logger.debug("Не удалось синхронизировать чат после регистрации в Mini App: %s", exc)


def _schedule_chat_sync(
    bot: Bot,
    db: Database,
    settings: Settings,
    user: User,
    text: str,
) -> None:
    asyncio.create_task(_schedule_chat_sync_task(bot, db, settings, user, text))


def register_webapp_routes(
    app: web.Application,
    *,
    bot: Bot,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    """Регистрирует Mini App сотрудника (/app), Веб-Админку (/admin) и защищённое API."""

    async def serve_file(filename: str, content_type: str) -> web.Response:
        file_path: Path = WEBAPP_DIR / filename
        if not file_path.is_file():
            raise web.HTTPNotFound(text=f"Asset {filename} not found")
        text = file_path.read_text(encoding="utf-8")
        if content_type == "text/html":
            text = _inject_asset_versions(text)
        return web.Response(
            text=text,
            content_type=content_type,
            charset="utf-8",
            headers=_no_cache_headers(),
        )

    # --- Статика Employee Mini App ---
    app.router.add_get("/app", lambda _r: serve_file("index.html", "text/html"))
    app.router.add_get("/app/", lambda _r: serve_file("index.html", "text/html"))
    app.router.add_get("/app/style.css", lambda _r: serve_file("style.css", "text/css"))
    app.router.add_get("/app/app.js", lambda _r: serve_file("app.js", "application/javascript"))
    app.router.add_get("/app/qr.js", lambda _r: serve_file("qr.js", "application/javascript"))

    # --- Статика Web Admin Panel ---
    app.router.add_get("/admin", lambda _r: serve_file("admin.html", "text/html"))
    app.router.add_get("/admin/", lambda _r: serve_file("admin.html", "text/html"))
    app.router.add_get("/admin/style.css", lambda _r: serve_file("admin.css", "text/css"))
    app.router.add_get("/admin/app.js", lambda _r: serve_file("admin.js", "application/javascript"))
    app.router.add_get("/admin/qr.js", lambda _r: serve_file("qr.js", "application/javascript"))

    # --- Страница приглашения и QR-кода для новых сотрудников ---
    app.router.add_get("/invite", lambda _r: serve_file("invite.html", "text/html"))
    app.router.add_get("/invite/", lambda _r: serve_file("invite.html", "text/html"))
    app.router.add_get("/invite/qr.js", lambda _r: serve_file("qr.js", "application/javascript"))

    # ------------------------------------------------------------------
    # Employee Mini App API (/api/webapp/*)
    # ------------------------------------------------------------------

    async def _require_registered(parsed: WebAppInitData) -> User:
        assert parsed.user is not None
        user = await db.get_user_by_telegram_id(parsed.user.id)
        if user is None:
            lang = detect_lang(parsed.user.language_code)
            raise web.HTTPBadRequest(
                text=json.dumps({"ok": False, "error": t("register_first_alert", lang)}, ensure_ascii=False),
                content_type="application/json",
            )
        return await db.sync_user_role(user)

    async def api_state(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        month_param = str(body.get("month") or "") or None
        payload = await _build_state_payload(
            parsed, db, settings, report_service, month_param=month_param
        )
        return web.json_response(payload, headers=_no_cache_headers())

    async def api_register(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        assert parsed.user is not None
        lang = normalize_lang(str(body.get("language") or detect_lang(parsed.user.language_code)))
        full_name = " ".join(str(body.get("full_name") or "").split())
        department_key = str(body.get("department_key") or "").strip()
        position_key = str(body.get("position_key") or "").strip()
        raw_claim_id = body.get("claim_user_id")
        force_create = bool(body.get("force_create", False))
        org_catalog_raw = await db.get_org_catalog()

        claimed = False
        user: User | None = None

        if raw_claim_id not in (None, "", 0):
            try:
                claim_uid = int(raw_claim_id)
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid claim_user_id"}, status=400)
            if department_key and position_key and not validate_dept_position(
                org_catalog_raw, department_key, position_key
            ):
                return web.json_response(
                    {"ok": False, "error": t("err_invalid_dept_pos", lang)}, status=400
                )
            user = await db.claim_unlinked_user(
                claim_uid,
                parsed.user.id,
                language=lang,
                department_key=department_key or None,
                position_key=position_key or None,
            )
            if user is None:
                return web.json_response(
                    {"ok": False, "error": t("reg_claim_unavailable", lang)},
                    status=409,
                )
            claimed = True
        else:
            ok_fio, norm_fio = validate_and_normalize_fio(full_name)
            if not ok_fio:
                return web.json_response(
                    {"ok": False, "error": t("reg_invalid_name", lang)},
                    status=400,
                )
            full_name = norm_fio
            if not validate_dept_position(org_catalog_raw, department_key, position_key):
                return web.json_response(
                    {"ok": False, "error": t("err_invalid_dept_pos", lang)},
                    status=400,
                )
            existing_self = await db.get_user_by_telegram_id(parsed.user.id)
            if existing_self is None and not force_create:
                matches = await db.find_matching_unlinked_users(full_name)
                if matches:
                    return web.json_response(
                        {
                            "ok": True,
                            "registered": False,
                            "needs_claim_confirm": True,
                            "entered_name": full_name,
                            "department_key": department_key,
                            "position_key": position_key,
                            "language": lang,
                            "matches": [
                                {
                                    "id": m.id,
                                    "full_name": m.full_name,
                                    "registered_date": m.start_date,
                                    "registered_dmy": (
                                        format_date_dmy(m.start_date) if m.start_date else "—"
                                    ),
                                }
                                for m in matches
                            ],
                        },
                        headers=_no_cache_headers(),
                    )
            user = await db.register_user(
                parsed.user.id,
                full_name,
                language=lang,
                department_key=department_key,
                position_key=position_key,
            )

        assert user is not None
        role_line = (
            t("reg_admin_role_line", user.language, admin_btn=t("btn_admin_panel", user.language))
            if user.is_admin
            else ""
        )
        if claimed:
            reg_dmy = format_date_dmy(user.start_date) if user.start_date else "—"
            chat_text = t(
                "reg_claimed_completed",
                user.language,
                full_name=html.escape(user.full_name),
                reg_date=reg_dmy,
                role_line=role_line,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
            )
        else:
            chat_text = t(
                "reg_completed",
                user.language,
                full_name=html.escape(user.full_name),
                role_line=role_line,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
            )
        log_activity(
            "MINI APP",
            "РЕГИСТРАЦИЯ (привязка профиля)" if claimed else "РЕГИСТРАЦИЯ",
            user=user,
            details=f"отдел={user.department_key or '—'}, должность={user.position_key or '—'}",
        )
        _schedule_chat_sync(bot, db, settings, user, chat_text)
        state = await _build_state_payload(parsed, db, settings, report_service)
        state["claimed_profile"] = claimed
        return web.json_response(state, headers=_no_cache_headers())

    async def api_language(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        assert parsed.user is not None
        new_lang = normalize_lang(str(body.get("language") or "ru"))
        user = await db.get_user_by_telegram_id(parsed.user.id)
        if user is not None:
            updated = await db.update_user_language(user.id, new_lang)
            if updated is not None:
                # Обновляем кнопку меню тихо без засорения чата сообщениями
                asyncio.create_task(
                    sync_chat_menu_button_for_user(bot, settings, updated.telegram_id, new_lang)
                )
        state = await _build_state_payload(parsed, db, settings, report_service)
        state["language"] = new_lang
        return web.json_response(state, headers=_no_cache_headers())

    async def api_leave(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language

        event_type = str(body.get("event_type") or "").strip()
        if event_type not in VALID_LEAVE_TYPES:
            return web.json_response({"ok": False, "error": "Invalid event_type"}, status=400)

        start_date = str(body.get("start_date") or settings.today_str()).strip()
        end_date = str(body.get("end_date") or start_date).strip()
        day_scope = str(body.get("day_scope") or "full").strip().lower()
        start_time = str(body.get("start_time") or "").strip() or None
        end_time = str(body.get("end_time") or "").strip() or None
        raw_dur = body.get("duration_minutes")
        duration_minutes: int | None = None
        if raw_dur not in (None, ""):
            try:
                duration_minutes = int(raw_dur)
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid duration_minutes"}, status=400)
        comment = str(body.get("comment") or "").strip()
        if len(comment) < 2:
            return web.json_response(
                {"ok": False, "error": t("err_comment_required", lang)},
                status=400,
            )

        try:
            await db.record_leave_or_remote(
                user.id,
                event_type=event_type,
                start_date=start_date,
                end_date=end_date,
                comment=comment,
                actor_telegram_id=user.telegram_id,
                day_scope=day_scope,
                start_time=start_time,
                end_time=end_time,
                duration_minutes=duration_minutes,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)

        log_activity(
            "MINI APP",
            f"ЗАЯВКА ({event_type})",
            user=user,
            details=f"{start_date}..{end_date}, режим={day_scope}"
            + (f" {start_time}-{end_time}" if start_time and end_time else "")
            + (f", комм.: «{comment}»" if comment else ""),
        )
        month_param = start_date[:7] if len(start_date) >= 7 else None
        state = await _build_state_payload(
            parsed, db, settings, report_service, month_param=month_param
        )
        return web.json_response(state, headers=_no_cache_headers())

    async def api_leave_cancel(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        try:
            event_id = int(body.get("event_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid event_id"}, status=400)
        deleted = await db.cancel_leave_event(event_id, user_id=user.id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        log_activity("MINI APP", "ОТМЕНА ЗАЯВКИ", user=user, details=f"id={event_id}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_exit(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()

        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        try:
            d_obj = date.fromisoformat(work_date)
        except ValueError:
            return web.json_response({"ok": False, "error": "Invalid work_date"}, status=400)

        comment = str(body.get("comment") or "").strip()
        if len(comment) < 2:
            return web.json_response(
                {"ok": False, "error": t("err_comment_required", lang)},
                status=400,
            )
        will_return = bool(body.get("will_return", True))
        after_exit_mode = str(body.get("after_exit_mode") or "return").strip().lower()

        if not will_return or after_exit_mode in ("remote_rest", "absent_rest"):
            if after_exit_mode not in ("remote_rest", "absent_rest"):
                after_exit_mode = "remote_rest"
            try:
                await db.record_exit_no_return(
                    user.id,
                    work_date=work_date,
                    after_exit_mode=after_exit_mode,
                    comment=comment,
                    now=now,
                    actor_telegram_id=user.telegram_id,
                )
            except ValueError as exc:
                return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)
            log_activity(
                "MINI APP",
                "ВЫХОД ИЗ ОФИСА (не вернётся)",
                user=user,
                details=f"режим={after_exit_mode}, дата={work_date}" + (f", комм.: «{comment}»" if comment else ""),
            )
            state = await _build_state_payload(parsed, db, settings, report_service)
            return web.json_response(state, headers=_no_cache_headers())

        reason_type = str(body.get("reason_type") or "personal").strip()
        if reason_type not in VALID_EXIT_REASONS:
            return web.json_response({"ok": False, "error": "Invalid reason_type"}, status=400)

        mode = str(body.get("mode") or ("log" if reason_type == "business" else "hours")).strip()

        start_iso = now.isoformat()
        end_iso: str | None = None
        duration_minutes: int | None = None
        expected_minutes: int | None = None

        if reason_type == "business":
            if mode == "closed":
                end_iso = now.isoformat()
                duration_minutes = 0
            else:
                end_iso = None
                duration_minutes = None
        elif mode == "now":
            end_iso = None
            duration_minutes = None
            expected_minutes = 60
        else:
            # Режим указания длительности или интервала времени HH:MM - HH:MM
            start_hm = str(body.get("start_hm") or "").strip()
            end_hm = str(body.get("end_hm") or "").strip()
            if start_hm and end_hm:
                try:
                    sh, sm = map(int, start_hm.split(":"))
                    eh, em = map(int, end_hm.split(":"))
                    dt1 = datetime(d_obj.year, d_obj.month, d_obj.day, sh, sm, tzinfo=settings.tz)
                    dt2 = datetime(d_obj.year, d_obj.month, d_obj.day, eh, em, tzinfo=settings.tz)
                    if dt2 <= dt1:
                        return web.json_response(
                            {"ok": False, "error": t("err_invalid_date_range", lang)},
                            status=400,
                        )
                    start_iso = dt1.isoformat()
                    end_iso = dt2.isoformat()
                    duration_minutes = max(5, calc_minutes(dt1, dt2))
                except ValueError:
                    return web.json_response({"ok": False, "error": "Invalid HH:MM"}, status=400)
            else:
                try:
                    duration_minutes = max(5, min(16 * 60, int(body.get("duration_minutes") or 60)))
                except (TypeError, ValueError):
                    duration_minutes = 60

        try:
            await db.create_office_exit(
                user.id,
                work_date=work_date,
                reason_type=reason_type,
                start_time=start_iso,
                end_time=end_iso,
                duration_minutes=duration_minutes,
                expected_minutes=expected_minutes,
                comment=comment,
                now=now,
                will_return=True,
                after_exit_mode="return",
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)

        log_activity(
            "MINI APP",
            f"ВЫХОД ИЗ ОФИСА ({reason_type})",
            user=user,
            details=f"дата={work_date}, вернётся=да"
            + (f", {duration_minutes} мин" if duration_minutes else "")
            + (f", комм.: «{comment}»" if comment else ""),
        )
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_extra_add(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        work_date = str(body.get("work_date") or settings.today_str()).strip()
        start_time = str(body.get("start_time") or "").strip() or None
        end_time = str(body.get("end_time") or "").strip() or None
        comment = str(body.get("comment") or "").strip()
        if len(comment) < 2:
            return web.json_response(
                {"ok": False, "error": t("err_comment_required", lang)},
                status=400,
            )
        duration_minutes: int | None = None
        if body.get("duration_minutes") not in (None, ""):
            try:
                duration_minutes = int(body.get("duration_minutes"))
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid duration_minutes"}, status=400)
        elif body.get("hours") not in (None, ""):
            try:
                duration_minutes = int(round(float(body.get("hours")) * 60))
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid hours"}, status=400)
        try:
            await db.add_extra_hours(
                user.id,
                work_date=work_date,
                minutes=duration_minutes,
                start_time=start_time,
                end_time=end_time,
                comment=comment,
                actor_telegram_id=user.telegram_id,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)

        log_activity("MINI APP", "ДОБАВИЛ EXTRA-ЧАСЫ", user=user, details=f"дата={work_date}, мин={duration_minutes or 0}")
        month_param = work_date[:7] if len(work_date) >= 7 else None
        state = await _build_state_payload(
            parsed, db, settings, report_service, month_param=month_param
        )
        return web.json_response(state, headers=_no_cache_headers())

    async def api_extra_delete(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        try:
            extra_id = int(body.get("extra_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid extra_id"}, status=400)
        deleted = await db.delete_extra_hours(extra_id, user_id=user.id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        log_activity("MINI APP", "УДАЛИЛ EXTRA-ЧАСЫ", user=user, details=f"id={extra_id}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_note_add(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        note_date = str(body.get("note_date") or body.get("date") or settings.today_str()).strip()
        text = str(body.get("text") or "").strip()
        try:
            await db.add_calendar_note(user.id, note_date, text)
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        log_activity("MINI APP", "ЗАМЕТКА В КАЛЕНДАРЕ", user=user, details=f"дата={note_date}")
        month_param = str(body.get("month") or note_date[:7]).strip()
        state = await _build_state_payload(
            parsed, db, settings, report_service, month_param=month_param
        )
        return web.json_response(state, headers=_no_cache_headers())

    async def api_note_delete(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        try:
            note_id = int(body.get("note_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid note_id"}, status=400)
        deleted = await db.delete_calendar_note(note_id, user_id=user.id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        month_param = str(body.get("month") or deleted.note_date[:7]).strip()
        state = await _build_state_payload(
            parsed, db, settings, report_service, month_param=month_param
        )
        return web.json_response(state, headers=_no_cache_headers())

    async def api_exit_return(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()

        exit_id: int | None = None
        if body.get("exit_id") not in (None, "", 0):
            try:
                exit_id = int(body.get("exit_id"))
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid exit_id"}, status=400)

        try:
            await db.close_open_office_exit(user.id, exit_id=exit_id, now=now)
        except ValueError as exc:
            return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)

        log_activity("MINI APP", "ВЕРНУЛСЯ В ОФИС", user=user, details=f"время={now.strftime('%H:%M')}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_exit_delete(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        try:
            exit_id = int(body.get("exit_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid exit_id"}, status=400)
        deleted = await db.delete_office_exit(exit_id, user_id=user.id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_assistant(request: web.Request) -> web.Response:
        from services.assistant_service import AssistantApiError, handle_assistant_message

        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        raw_lang = str(body.get("language") or "").strip().lower()
        lang = normalize_lang(raw_lang) if raw_lang in ("ro", "ru", "en") else user.language
        if raw_lang in ("ro", "ru", "en") and lang != user.language:
            await db.update_user_language(user.id, lang)

        raw_msg = str(body.get("message") or "").strip()
        if not raw_msg:
            return web.json_response({"ok": False, "error": "Message is required"}, status=400)
        if len(raw_msg) > 500:
            raw_msg = raw_msg[:500]

        persisted_history = await db.get_assistant_messages(user.id, limit=12)
        if persisted_history:
            history: list[dict[str, str]] = [
                {
                    "role": item["role"],
                    "text": item["text"],
                    "summary": item.get("summary", ""),
                }
                for item in persisted_history
            ]
        else:
            raw_history = body.get("history")
            history = []
            if isinstance(raw_history, list):
                for item in raw_history[-10:]:
                    if isinstance(item, dict):
                        role = str(item.get("role") or "user").strip().lower()
                        txt = str(item.get("text") or "").strip()[:500]
                        summary = str(item.get("summary") or "").strip()[:160]
                        if txt and role in ("user", "bot", "model", "assistant"):
                            history.append({"role": role, "text": txt, "summary": summary})

        try:
            result = await handle_assistant_message(
                message=raw_msg,
                user=user,
                db=db,
                settings=settings,
                report_service=report_service,
                lang=lang,
                history=history,
            )
        except AssistantApiError as exc:
            return web.json_response(
                {"ok": False, "error": f"Assistant error: {exc}"},
                status=502,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": _err_text(exc, lang)}, status=400)

        await db.add_assistant_message(user.id, "user", raw_msg)
        await db.add_assistant_message(
            user.id,
            "bot",
            result["reply"],
            summary=result.get("summary", ""),
            action_taken=result.get("action_taken", ""),
        )

        state = await _build_state_payload(
            parsed,
            db,
            settings,
            report_service,
            month_param=result.get("month_param"),
        )
        state["assistant"] = {
            "reply": result["reply"],
            "action_taken": result["action_taken"],
            "summary": result["summary"],
            "needs_clarification": bool(result["needs_clarification"]),
            "language": lang,
        }
        return web.json_response(state, headers=_no_cache_headers())

    async def api_assistant_clear(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        await db.clear_assistant_messages(user.id)
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_roster(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        is_admin = bool(user.is_admin or settings.is_admin_id(user.telegram_id))
        roster = await _build_office_roster_payload(
            settings,
            report_service,
            user.language,
            include_admin_details=is_admin,
        )
        return web.json_response({"ok": True, "office_roster": roster}, headers=_no_cache_headers())

    async def api_admin_roster(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        if not (user.is_admin or settings.is_admin_id(user.telegram_id)):
            return web.json_response({"ok": False, "error": "Admin access required"}, status=403)
        roster = await _build_office_roster_payload(
            settings,
            report_service,
            user.language,
            include_admin_details=True,
        )
        return web.json_response({"ok": True, "office_roster": roster}, headers=_no_cache_headers())

    async def api_checkin(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        today_str = now.date().isoformat()
        hm = now.strftime("%H:%M")
        cust = await db.get_portal_customization()
        start_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)
        today_ts = await db.get_timesheet(user.id, today_str)

        if today_ts is not None and today_ts.checkin_status == "late":
            await db.mark_morning_late(
                user.id,
                today_str,
                actual_arrival_time=hm,
                actor_telegram_id=user.telegram_id,
                now=now,
            )
        elif today_ts is not None and today_ts.checkin_status == "auto":
            await db.confirm_morning_on_time(
                user.id,
                today_str,
                default_start_time=start_hm,
                actor_telegram_id=user.telegram_id,
                now=now,
            )
        else:
            await db.record_arrival(
                user.id,
                today_str,
                arrival_mode="exact",
                arrival_time=hm,
                marked_by="self",
                actor_telegram_id=user.telegram_id,
                force_present=True,
                checkin_status="on_time",
                update_checkin_status=True,
                now=now,
            )
        log_activity("MINI APP", "ПРИХОД НА РАБОТУ", user=user, details=f"время={hm}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_morning_confirm(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        today_str = now.date().isoformat()
        cust = await db.get_portal_customization()
        start_hm = str(cust.get("morning_reminder_time") or cust.get("work_start") or settings.work_start_str)

        ts = await db.confirm_morning_on_time(
            user.id,
            today_str,
            default_start_time=start_hm,
            actor_telegram_id=user.telegram_id,
            now=now,
        )
        log_activity("MINI APP", "УТРЕННЯЯ ОТМЕТКА: НА МЕСТЕ", user=user, details=f"старт={ts.arrival_time or start_hm}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_morning_late(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        today_str = now.date().isoformat()
        raw_eta = str(body.get("expected_arrival_time") or "").strip()
        if not raw_eta:
            return web.json_response({"ok": False, "error": "expected_arrival_time is required"}, status=400)
        try:
            eta_hm = normalize_arrival_hhmm(raw_eta)
        except ValueError:
            return web.json_response({"ok": False, "error": "Invalid time format (HH:MM)"}, status=400)

        await db.mark_morning_late(
            user.id,
            today_str,
            expected_arrival_time=eta_hm,
            actor_telegram_id=user.telegram_id,
            now=now,
        )
        log_activity("MINI APP", "ОПОЗДАНИЕ: ОЖИДАЕМОЕ ВРЕМЯ", user=user, details=f"eta=~{eta_hm}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_arrival_adjust(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        today_str = now.date().isoformat()
        raw_time = str(body.get("arrival_time") or "").strip()
        if not raw_time:
            return web.json_response({"ok": False, "error": "arrival_time is required"}, status=400)
        if raw_time.lower() == "now":
            arr_hm = now.strftime("%H:%M")
        else:
            try:
                arr_hm = normalize_arrival_hhmm(raw_time)
            except ValueError:
                return web.json_response({"ok": False, "error": "Invalid time format (HH:MM)"}, status=400)

        today_ts = await db.get_timesheet(user.id, today_str)
        if today_ts is not None and today_ts.checkin_status == "late":
            await db.mark_morning_late(
                user.id,
                today_str,
                actual_arrival_time=arr_hm,
                actor_telegram_id=user.telegram_id,
                now=now,
            )
        else:
            await db.record_arrival(
                user.id,
                today_str,
                arrival_mode="exact",
                arrival_time=arr_hm,
                marked_by="self",
                actor_telegram_id=user.telegram_id,
                force_present=True,
                checkin_status="on_time",
                update_checkin_status=True,
                replace_existing_start=True,
                now=now,
            )
        log_activity("MINI APP", "КОРРЕКЦИЯ ВРЕМЕНИ СТАРТА", user=user, details=f"факт={arr_hm}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_checkout(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        today_str = now.date().isoformat()
        hm = now.strftime("%H:%M")

        await db.record_departure(
            user.id,
            today_str,
            departure_time=hm,
            marked_by="self",
            actor_telegram_id=user.telegram_id,
            now=now,
        )
        await db.close_active_extra_sessions_for_users(
            {user.id},
            today_str,
            ended_at=now,
            status="finished",
        )
        log_activity("MINI APP", "УШЁЛ С РАБОТЫ", user=user, details=f"время={hm}")
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_checkout_undo(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        now = settings.now()
        await db.clear_departure(user.id, now.date().isoformat(), now=now)
        log_activity("MINI APP", "ОТМЕНА УХОДА (ещё на работе)", user=user)
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_admin_mark_arrival(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        admin = await _require_registered(parsed)
        if not (admin.is_admin or settings.is_admin_id(admin.telegram_id)):
            return web.json_response({"ok": False, "error": "Admin access required"}, status=403)

        now = settings.now()
        try:
            target_user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)

        target = await db.get_user_by_id(target_user_id)
        if target is None:
            return web.json_response({"ok": False, "error": "Employee not found"}, status=404)

        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        mode = str(body.get("mode") or "exact").strip().lower()
        note = str(body.get("note") or "").strip()

        try:
            date.fromisoformat(work_date)
            if mode == "clear":
                await db.clear_arrival(target.id, work_date, now=now)
            else:
                arr_time = str(body.get("arrival_time") or now.strftime("%H:%M")).strip()
                arr_end_raw = body.get("arrival_time_end")
                arr_end = str(arr_end_raw).strip() if arr_end_raw not in (None, "") else None
                await db.record_arrival(
                    target.id,
                    work_date,
                    arrival_mode=mode,
                    arrival_time=arr_time,
                    arrival_time_end=arr_end,
                    marked_by="admin",
                    actor_telegram_id=admin.telegram_id,
                    note=note,
                    force_present=True,
                    now=now,
                )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_admin_webapp_clear_presence(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        admin = await _require_registered(parsed)
        if not (admin.is_admin or settings.is_admin_id(admin.telegram_id)):
            return web.json_response({"ok": False, "error": "Admin access required"}, status=403)

        now = settings.now()
        try:
            target_user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)

        target = await db.get_user_by_id(target_user_id)
        if target is None:
            return web.json_response({"ok": False, "error": "Employee not found"}, status=404)

        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        action = str(body.get("action") or "clear").strip().lower()
        dep_time = str(body.get("departure_time") or "").strip() or now.strftime("%H:%M")
        note = str(body.get("note") or "").strip()

        try:
            date.fromisoformat(work_date)
            if action == "restore":
                await db.clear_departure(target.id, work_date, now=now, reopen_last=True)
            else:
                await db.record_departure(
                    target.id,
                    work_date,
                    departure_time=dep_time,
                    marked_by="admin",
                    actor_telegram_id=admin.telegram_id,
                    note=note,
                    now=now,
                )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_admin_webapp_clear_all_presence(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        admin = await _require_registered(parsed)
        if not (admin.is_admin or settings.is_admin_id(admin.telegram_id)):
            return web.json_response({"ok": False, "error": "Admin access required"}, status=403)

        now = settings.now()
        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        dep_time = str(body.get("departure_time") or "").strip() or now.strftime("%H:%M")
        try:
            cleared = await db.clear_all_active_presence(
                work_date=work_date,
                departure_time=dep_time,
                marked_by="admin",
                actor_telegram_id=admin.telegram_id,
                now=now,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        state = await _build_state_payload(parsed, db, settings, report_service)
        state["cleared_count"] = len(cleared)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_admin_webapp_auto_clear(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        admin = await _require_registered(parsed)
        if not (admin.is_admin or settings.is_admin_id(admin.telegram_id)):
            return web.json_response({"ok": False, "error": "Admin access required"}, status=403)

        raw_en = body.get("enabled")
        enabled = bool(raw_en) if raw_en is not None else None
        raw_time = body.get("time")
        time_hhmm = str(raw_time).strip() if raw_time not in (None, "") else None
        raw_scope = body.get("scope")
        scope = str(raw_scope).strip().lower() if raw_scope not in (None, "") else None
        raw_uids = body.get("user_ids")
        user_ids = raw_uids if isinstance(raw_uids, list) else None
        try:
            cfg = await db.set_auto_clear_settings(
                enabled=enabled,
                time_hhmm=time_hhmm,
                scope=scope,
                user_ids=user_ids,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        state = await _build_state_payload(parsed, db, settings, report_service)
        state["auto_clear"] = cfg
        return web.json_response(state, headers=_no_cache_headers())

    # ------------------------------------------------------------------
    # Web Admin Panel API (/api/admin/*)
    # ------------------------------------------------------------------

    async def api_admin_timesheet(request: web.Request) -> web.Response:
        _, auth_lang = await _authenticate_admin(request, db, settings)
        admin_lang = normalize_lang(request.query.get("lang") or auth_lang)
        now = settings.now()
        today = now.date()

        raw_start = (request.query.get("start") or "").strip()
        raw_end = (request.query.get("end") or "").strip()
        if not raw_start or not raw_end:
            last_day = calendar.monthrange(today.year, today.month)[1]
            start_str = today.replace(day=1).isoformat()
            end_str = today.replace(day=last_day).isoformat()
        else:
            try:
                d1 = date.fromisoformat(raw_start)
                d2 = date.fromisoformat(raw_end)
                if d2 < d1:
                    d1, d2 = d2, d1
                if (d2 - d1).days > 366:
                    return web.json_response(
                        {"ok": False, "error": "Period max 366 days"}, status=400
                    )
                start_str, end_str = d1.isoformat(), d2.isoformat()
            except ValueError:
                return web.json_response({"ok": False, "error": "Invalid date format"}, status=400)

        today_str = today.isoformat()
        await auto_start_workday_if_due(db, settings, now=now)
        users, dates, matrix, leaves, exits = await report_service.timesheet.resolve_period(
            start_str, end_str
        )
        if start_str <= today_str <= end_str:
            today_matrix = {u.id: matrix[u.id][today_str] for u in users}
        else:
            _, _, t_mat, _, _ = await report_service.timesheet.resolve_period(today_str, today_str)
            today_matrix = {u.id: t_mat[u.id][today_str] for u in users if u.id in t_mat}

        auto_clear_cfg = await db.get_auto_clear_settings()
        org_catalog_raw = await db.get_org_catalog()
        org_catalog_payload = serialize_org_catalog(org_catalog_raw, admin_lang)
        extra_entries_period = await db.get_extra_hours_range(start_str, end_str)
        users_by_id = {u.id: u for u in users}

        rows_payload = []
        kpi = {
            "employees": len(users),
            "present_today": 0,
            "remote_today": 0,
            "active_now": 0,
            "departed_today": 0,
            "concediu_today": 0,
            "medical_today": 0,
            "deducted_hours_period": 0.0,
            "extra_hours_period": 0.0,
            "manual_edits": 0,
        }
        total_deducted_min_all = 0
        total_extra_min_all = 0

        for u in users:
            cells = {}
            sum_worked_min = 0
            sum_deduct_min = 0
            sum_extra_min = 0
            for d_str in dates:
                rd = matrix[u.id][d_str]
                sum_worked_min += rd.worked_minutes
                sum_deduct_min += rd.deducted_minutes
                sum_extra_min += rd.extra_minutes
                total_deducted_min_all += rd.deducted_minutes
                total_extra_min_all += rd.extra_minutes
                if rd.is_manual_override:
                    kpi["manual_edits"] += 1

                tl = build_workday_timeline(
                    rd, settings, today_str=today_str, now_hm=now.strftime("%H:%M"), lang=admin_lang
                )
                cells[d_str] = {
                    "status": rd.status,
                    "has_data": rd.has_data,
                    "code": ts_status_code(rd.status, admin_lang),
                    "label": ts_status_label(rd.status, admin_lang),
                    "display_status_label": effective_status_label(rd, admin_lang),
                    "checkin_status": rd.checkin_status,
                    "expected_arrival_time": rd.expected_arrival_time,
                    "is_weekend": rd.is_weekend,
                    "is_default": rd.is_default,
                    "is_manual_override": rd.is_manual_override,
                    "worked_minutes": rd.worked_minutes,
                    "worked_hours": rd.worked_hours,
                    "worked_hours_str": format_hours_str(rd.worked_minutes),
                    "deducted_minutes": rd.deducted_minutes,
                    "extra_minutes": rd.extra_minutes,
                    "extra_hours": rd.extra_hours,
                    "partial_leave_display": rd.partial_leave_display,
                    "remote_rest_from": rd.remote_rest_from,
                    "worked_minutes_override": rd.worked_minutes_override,
                    "note": rd.note,
                    "exits": [_serialize_exit(e, settings, now) for e in rd.exits],
                    "arrival_mode": rd.arrival_mode,
                    "arrival_time": rd.arrival_time,
                    "arrival_time_end": rd.arrival_time_end,
                    "arrival_display": rd.arrival_display,
                    "arrival_marked_by": rd.arrival_marked_by,
                    "departure_time": rd.departure_time,
                    "departure_marked_by": rd.departure_marked_by,
                    "sessions": _serialize_sessions(rd),
                    "sessions_display": rd.sessions_display,
                    "timeline_display": tl["timeline_display"],
                    "office_intervals_display": tl["intervals_display"],
                    "timeline_events": tl["events"],
                    "has_exit_return": tl["has_exit_return"],
                    "is_checked_in": rd.is_checked_in,
                    "is_departed": rd.is_departed,
                }

            trd = today_matrix.get(u.id)
            today_bucket = "away"
            today_dep = None
            today_dep_by = None
            if trd is not None:
                today_dep = trd.departure_time
                today_dep_by = trd.departure_marked_by
                if trd.open_exit is not None:
                    today_bucket = "out_now"
                    kpi["active_now"] += 1
                elif trd.status in ("present", "remote") and trd.departure_time:
                    today_bucket = "departed"
                    kpi["departed_today"] += 1
                elif trd.status == "present":
                    today_bucket = "in_office"
                    kpi["present_today"] += 1
                    kpi["active_now"] += 1
                elif trd.status == "remote":
                    today_bucket = "remote"
                    kpi["remote_today"] += 1
                    kpi["active_now"] += 1
                elif trd.status == "concediu":
                    kpi["concediu_today"] += 1
                elif trd.status == "medical":
                    kpi["medical_today"] += 1

            rows_payload.append(
                {
                    "user": {
                        "id": u.id,
                        "telegram_id": u.telegram_id,
                        "is_linked": u.is_linked,
                        "registered_date": u.start_date,
                        "registered_dmy": format_date_dmy(u.start_date) if u.start_date else "—",
                        "full_name": u.full_name,
                        "department_key": u.department_key,
                        "position_key": u.position_key,
                        "department_label": get_department_label(
                            org_catalog_raw, u.department_key, admin_lang
                        ),
                        "position_label": get_position_label(
                            org_catalog_raw, u.department_key, u.position_key, admin_lang
                        ),
                        "role": u.role,
                        "is_admin": u.is_admin,
                        "language": u.language,
                        "today_bucket": today_bucket,
                        "today_status": trd.status if trd else "no_data",
                        "today_checkin_status": trd.checkin_status if trd else None,
                        "today_expected_arrival": trd.expected_arrival_time if trd else None,
                        "today_display_status": effective_status_label(trd, admin_lang) if trd else ts_status_label("no_data", admin_lang),
                        "today_departure": today_dep,
                        "today_departure_by": today_dep_by,
                        "auto_clear_time": u.auto_clear_time,
                    },
                    "total_worked_hours": round(sum_worked_min / 60.0, 2),
                    "total_deducted_hours": round(sum_deduct_min / 60.0, 2),
                    "total_extra_hours": round(sum_extra_min / 60.0, 2),
                    "cells": cells,
                }
            )

        kpi["deducted_hours_period"] = round(total_deducted_min_all / 60.0, 2)
        kpi["extra_hours_period"] = round(total_extra_min_all / 60.0, 2)

        departments_summary = compute_department_breakdown(
            users, dates, matrix, org_catalog_raw, lang=admin_lang, ref_date=today_str
        )

        leaves_payload = [
            {
                "id": lv.id,
                "user_id": lv.user_id,
                "full_name": users_by_id[lv.user_id].full_name if lv.user_id in users_by_id else "—",
                "event_type": lv.event_type,
                "start_date": lv.start_date,
                "end_date": lv.end_date,
                "day_scope": lv.day_scope,
                "start_time": lv.start_time,
                "end_time": lv.end_time,
                "duration_minutes": lv.duration_minutes,
                "comment": lv.comment,
                "created_at": lv.created_at,
            }
            for lv in leaves
        ]
        exits_payload = [
            {
                **_serialize_exit(ex, settings, now),
                "full_name": users_by_id[ex.user_id].full_name if ex.user_id in users_by_id else "—",
            }
            for ex in exits
        ]
        extra_payload = [
            {
                "id": eh.id,
                "user_id": eh.user_id,
                "full_name": users_by_id[eh.user_id].full_name if eh.user_id in users_by_id else "—",
                "work_date": eh.work_date,
                "work_dmy": format_date_dmy(eh.work_date),
                "duration_minutes": eh.minutes,
                "hours": round(eh.minutes / 60.0, 2),
                "hours_str": format_hours_str(eh.minutes),
                "start_time": eh.start_time,
                "end_time": eh.end_time,
                "comment": eh.comment,
                "created_by": eh.created_by_telegram_id,
                "created_at": eh.created_at,
            }
            for eh in extra_entries_period
        ]

        customization = await db.get_portal_customization()

        return web.json_response(
            {
                "ok": True,
                "language": admin_lang,
                "company_name": customization.get("company_name") or settings.company_name,
                "customization": customization,
                "bot_username": settings.bot_username,
                "bot_register_link": settings.bot_register_link,
                "invite_url": settings.invite_page_url or "/invite",
                "org_catalog": org_catalog_payload,
                "departments_summary": departments_summary,
                "period": {
                    "start": start_str,
                    "end": end_str,
                    "today": today_str,
                    "now_hm": now.strftime("%H:%M"),
                    "timezone": settings.timezone_name,
                    "standard_work_hours": settings.standard_work_hours,
                    "standard_work_minutes": settings.standard_work_minutes,
                },
                "auto_clear": auto_clear_cfg,
                "kpi": kpi,
                "dates": [
                    {
                        "iso": d_str,
                        "day": int(d_str[8:10]),
                        "weekday": date.fromisoformat(d_str).weekday(),
                        "is_weekend": date.fromisoformat(d_str).weekday() >= 5,
                    }
                    for d_str in dates
                ],
                "rows": rows_payload,
                "leaves": leaves_payload,
                "exits": exits_payload,
                "extra_entries": extra_payload,
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_timesheet_update(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)

        try:
            user_id = int(body.get("user_id") or 0)
            work_date = str(body.get("work_date") or "").strip()
            status = str(body.get("status") or "present").strip()
            deducted_minutes = int(body.get("deducted_minutes") or 0)
            raw_override = body.get("worked_minutes_override")
            worked_minutes_override = (
                None if raw_override in (None, "") else int(raw_override)
            )
            note = str(body.get("note") or "").strip()
            update_arrival = bool(body.get("update_arrival", False))
            raw_arr_mode = body.get("arrival_mode")
            arrival_mode = (
                str(raw_arr_mode).strip().lower()
                if raw_arr_mode not in (None, "", "none")
                else None
            )
            raw_arr_time = body.get("arrival_time")
            arrival_time = str(raw_arr_time).strip() if raw_arr_time not in (None, "") else None
            raw_arr_end = body.get("arrival_time_end")
            arrival_time_end = str(raw_arr_end).strip() if raw_arr_end not in (None, "") else None
            update_departure = bool(body.get("update_departure", False))
            raw_dep = body.get("departure_time")
            departure_time = str(raw_dep).strip() if raw_dep not in (None, "") else None
            update_checkin_status = bool(body.get("update_checkin_status", False))
            raw_cs = body.get("checkin_status")
            checkin_status = (
                str(raw_cs).strip().lower()
                if raw_cs not in (None, "", "none")
                else None
            )
            raw_eta = body.get("expected_arrival_time")
            expected_arrival_time = str(raw_eta).strip() if raw_eta not in (None, "") else None
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid parameters"}, status=400)

        if status not in VALID_TIMESHEET_STATUSES:
            return web.json_response({"ok": False, "error": "Invalid status"}, status=400)
        if update_checkin_status and checkin_status is not None and checkin_status not in VALID_CHECKIN_STATUSES:
            return web.json_response({"ok": False, "error": "Invalid checkin_status"}, status=400)

        user = await db.get_user_by_id(user_id)
        if user is None:
            return web.json_response({"ok": False, "error": "Employee not found"}, status=404)

        try:
            await db.admin_upsert_timesheet(
                user_id,
                work_date,
                status=status,
                deducted_minutes=deducted_minutes,
                worked_minutes_override=worked_minutes_override,
                note=note,
                admin_telegram_id=admin_tg_id,
                arrival_mode=arrival_mode,
                arrival_time=arrival_time,
                arrival_time_end=arrival_time_end,
                update_arrival=update_arrival,
                departure_time=departure_time,
                update_departure=update_departure,
                checkin_status=checkin_status,
                expected_arrival_time=expected_arrival_time,
                update_checkin_status=update_checkin_status,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        rd = await report_service.timesheet.resolve_user_day(user_id, work_date)
        return web.json_response(
            {
                "ok": True,
                "cell": {
                    "status": rd.status,
                    "checkin_status": rd.checkin_status,
                    "expected_arrival_time": rd.expected_arrival_time,
                    "worked_minutes": rd.worked_minutes,
                    "worked_hours": rd.worked_hours,
                    "deducted_minutes": rd.deducted_minutes,
                    "worked_minutes_override": rd.worked_minutes_override,
                    "is_manual_override": rd.is_manual_override,
                    "note": rd.note,
                    "arrival_mode": rd.arrival_mode,
                    "arrival_time": rd.arrival_time,
                    "arrival_time_end": rd.arrival_time_end,
                    "arrival_display": rd.arrival_display,
                    "arrival_marked_by": rd.arrival_marked_by,
                    "departure_time": rd.departure_time,
                    "is_checked_in": rd.is_checked_in,
                },
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_timesheet_reset(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
            work_date = str(body.get("work_date") or "").strip()
            date.fromisoformat(work_date)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid parameters"}, status=400)

        await db.admin_reset_timesheet(user_id, work_date)
        rd = await report_service.timesheet.resolve_user_day(user_id, work_date)
        return web.json_response(
            {
                "ok": True,
                "cell": {
                    "status": rd.status,
                    "worked_minutes": rd.worked_minutes,
                    "worked_hours": rd.worked_hours,
                    "deducted_minutes": rd.deducted_minutes,
                    "is_manual_override": rd.is_manual_override,
                    "note": rd.note,
                },
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_delete_exit(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            exit_id = int(body.get("exit_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid exit_id"}, status=400)
        deleted = await db.delete_office_exit(exit_id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        return web.json_response({"ok": True}, headers=_no_cache_headers())

    async def api_admin_delete_leave(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            leave_id = int(body.get("leave_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid leave_id"}, status=400)
        deleted = await db.cancel_leave_event(leave_id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        return web.json_response({"ok": True}, headers=_no_cache_headers())

    async def api_admin_create_user(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        _, auth_lang = await _authenticate_admin(request, db, settings, body)
        full_name = " ".join(str(body.get("full_name") or "").split())
        if not _is_valid_full_name(full_name):
            return web.json_response({"ok": False, "error": "Invalid full name"}, status=400)
        lang_code = normalize_lang(str(body.get("language") or auth_lang or "ro"))
        department_key = str(body.get("department_key") or "").strip()
        position_key = str(body.get("position_key") or "").strip()
        org_catalog_raw = await db.get_org_catalog()
        if (department_key or position_key) and not validate_dept_position(
            org_catalog_raw, department_key, position_key
        ):
            return web.json_response(
                {"ok": False, "error": t("err_invalid_dept_pos", lang_code)}, status=400
            )
        raw_reg_date = str(body.get("registered_date") or "").strip()
        reg_date: str | None = None
        if raw_reg_date:
            try:
                reg_date = date.fromisoformat(raw_reg_date).isoformat()
            except ValueError:
                return web.json_response({"ok": False, "error": "Invalid registered_date"}, status=400)
        try:
            created = await db.admin_create_user(
                full_name,
                language=lang_code,
                registered_date=reg_date,
                department_key=department_key,
                position_key=position_key,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response(
            {
                "ok": True,
                "user": {
                    "id": created.id,
                    "telegram_id": created.telegram_id,
                    "is_linked": created.is_linked,
                    "registered_date": created.start_date,
                    "registered_dmy": format_date_dmy(created.start_date) if created.start_date else "—",
                    "full_name": created.full_name,
                    "department_key": created.department_key,
                    "position_key": created.position_key,
                    "department_label": get_department_label(
                        org_catalog_raw, created.department_key, lang_code
                    ),
                    "position_label": get_position_label(
                        org_catalog_raw, created.department_key, created.position_key, lang_code
                    ),
                    "role": created.role,
                    "is_admin": created.is_admin,
                    "language": created.language,
                },
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_update_user_org(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        _, auth_lang = await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        department_key = str(body.get("department_key") or "").strip()
        position_key = str(body.get("position_key") or "").strip()
        org_catalog_raw = await db.get_org_catalog()
        if not validate_dept_position(org_catalog_raw, department_key, position_key):
            return web.json_response(
                {"ok": False, "error": t("err_invalid_dept_pos", auth_lang)}, status=400
            )
        updated = await db.update_user_org(
            user_id, department_key=department_key, position_key=position_key
        )
        if updated is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        return web.json_response(
            {
                "ok": True,
                "user_id": updated.id,
                "department_key": updated.department_key,
                "position_key": updated.position_key,
                "department_label": get_department_label(
                    org_catalog_raw, updated.department_key, auth_lang
                ),
                "position_label": get_position_label(
                    org_catalog_raw, updated.department_key, updated.position_key, auth_lang
                ),
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_add_org_department(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        _, auth_lang = await _authenticate_admin(request, db, settings, body)
        label_ru = str(body.get("label_ru") or body.get("name_ru") or "").strip()
        label_ro = str(body.get("label_ro") or body.get("name_ro") or "").strip()
        label_en = str(body.get("label_en") or body.get("name_en") or "").strip()
        dept_key = str(body.get("key") or "").strip()
        raw_positions = body.get("positions")
        positions: list[dict[str, str]] = []
        if isinstance(raw_positions, list):
            for p in raw_positions:
                if isinstance(p, str) and p.strip():
                    positions.append({"name_ru": p.strip(), "name_ro": p.strip(), "name_en": p.strip()})
                elif isinstance(p, dict):
                    positions.append(
                        {
                            "key": str(p.get("key") or "").strip(),
                            "name_ru": str(p.get("name_ru") or p.get("ru") or p.get("label_ru") or "").strip(),
                            "name_ro": str(p.get("name_ro") or p.get("ro") or p.get("label_ro") or "").strip(),
                            "name_en": str(p.get("name_en") or p.get("en") or p.get("label_en") or "").strip(),
                        }
                    )
        try:
            updated_catalog = await db.add_custom_org_department(
                key=dept_key,
                name_ru=label_ru,
                name_ro=label_ro,
                name_en=label_en,
                positions=positions,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response(
            {
                "ok": True,
                "org_catalog": serialize_org_catalog(updated_catalog, auth_lang),
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_add_org_position(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        _, auth_lang = await _authenticate_admin(request, db, settings, body)
        dept_key = str(body.get("department_key") or "").strip().lower()
        name_ru = str(body.get("name_ru") or body.get("label_ru") or body.get("name") or "").strip()
        name_ro = str(body.get("name_ro") or body.get("label_ro") or "").strip()
        name_en = str(body.get("name_en") or body.get("label_en") or "").strip()
        try:
            updated_catalog = await db.add_position_to_org_department(
                department_key=dept_key,
                name_ru=name_ru,
                name_ro=name_ro,
                name_en=name_en,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response(
            {
                "ok": True,
                "org_catalog": serialize_org_catalog(updated_catalog, auth_lang),
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_delete_org_department(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        _, auth_lang = await _authenticate_admin(request, db, settings, body)
        dept_key = str(body.get("department_key") or body.get("key") or "").strip().lower()
        try:
            updated_catalog = await db.delete_custom_org_department(dept_key)
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response(
            {
                "ok": True,
                "org_catalog": serialize_org_catalog(updated_catalog, auth_lang),
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_customization(request: web.Request) -> web.Response:
        if request.method == "GET":
            await _authenticate_admin(request, db, settings)
            cfg = await db.get_portal_customization()
            return web.json_response({"ok": True, "customization": cfg}, headers=_no_cache_headers())
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        cfg = await db.save_portal_customization(body)
        return web.json_response({"ok": True, "customization": cfg}, headers=_no_cache_headers())

    async def api_admin_extra_add(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        work_date = str(body.get("work_date") or settings.today_str()).strip()
        start_time = str(body.get("start_time") or "").strip() or None
        end_time = str(body.get("end_time") or "").strip() or None
        comment = str(body.get("comment") or "").strip()
        duration_minutes: int | None = None
        if body.get("duration_minutes") not in (None, ""):
            try:
                duration_minutes = int(body.get("duration_minutes"))
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid duration_minutes"}, status=400)
        elif body.get("hours") not in (None, ""):
            try:
                duration_minutes = int(round(float(body.get("hours")) * 60))
            except (TypeError, ValueError):
                return web.json_response({"ok": False, "error": "Invalid hours"}, status=400)
        try:
            eh = await db.add_extra_hours(
                user_id,
                work_date=work_date,
                minutes=duration_minutes,
                start_time=start_time,
                end_time=end_time,
                comment=comment,
                actor_telegram_id=admin_tg_id,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response(
            {"ok": True, "id": eh.id, "duration_minutes": eh.minutes},
            headers=_no_cache_headers(),
        )

    async def api_admin_extra_delete(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            extra_id = int(body.get("extra_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid extra_id"}, status=400)
        deleted = await db.delete_extra_hours(extra_id)
        if deleted is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        return web.json_response({"ok": True}, headers=_no_cache_headers())

    async def api_admin_update_start_date(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
            reg_date = date.fromisoformat(str(body.get("registered_date") or "").strip()).isoformat()
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid parameters"}, status=400)
        updated = await db.update_user_registered_date(user_id, reg_date)
        if updated is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        return web.json_response(
            {
                "ok": True,
                "registered_date": updated.start_date,
                "registered_dmy": format_date_dmy(updated.start_date),
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_rename_user(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        full_name = " ".join(str(body.get("full_name") or "").split())
        ok_fio, norm_fio = validate_and_normalize_fio(full_name)
        if not ok_fio:
            return web.json_response({"ok": False, "error": "Invalid full name (FIO only)"}, status=400)
        updated = await db.update_user_full_name(user_id, norm_fio)
        if updated is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        log_activity("HR ADMIN", "ПЕРЕИМЕНОВАЛ СОТРУДНИКА", actor="HR", details=f"id={user_id} → {updated.full_name}")
        return web.json_response({"ok": True, "full_name": updated.full_name})

    async def api_admin_user_auto_clear(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        raw_time = body.get("auto_clear_time")
        clean_time = str(raw_time or "").strip() or None
        try:
            updated = await db.set_user_auto_clear_time(user_id, clean_time)
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        if updated is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        actor_lbl = f"HR (tg:{admin_tg_id})" if admin_tg_id else "HR (web)"
        log_activity(
            "HR ADMIN",
            "ИЗМЕНИЛ АВТО-СБРОС СОТРУДНИКА",
            actor=actor_lbl,
            details=f"{updated.full_name} → {updated.auto_clear_time or 'по умолчанию (общий)'}",
        )
        return web.json_response(
            {"ok": True, "user_id": updated.id, "auto_clear_time": updated.auto_clear_time},
            headers=_no_cache_headers(),
        )

    async def api_admin_delete_user(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        target = await db.get_user_by_id(user_id)
        if target is None:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        if admin_tg_id is not None and target.telegram_id == admin_tg_id:
            return web.json_response({"ok": False, "error": "Cannot delete your own admin account"}, status=403)
        if target.is_admin or (target.telegram_id is not None and settings.is_admin_id(target.telegram_id)):
            return web.json_response({"ok": False, "error": "Cannot delete an administrator account"}, status=403)
        ok = await db.delete_user(user_id)
        if not ok:
            return web.json_response({"ok": False, "error": "Not found"}, status=404)
        actor_lbl = f"HR (tg:{admin_tg_id})" if admin_tg_id else "HR (web)"
        log_activity(
            "HR ADMIN",
            "УДАЛИЛ УЧЁТНУЮ ЗАПИСЬ (нужна повторная регистрация)",
            actor=actor_lbl,
            details=f"{target.full_name} (id={target.id}, tg={target.telegram_id or 'не привязан'})",
        )
        return web.json_response({"ok": True})

    async def api_admin_export(request: web.Request) -> web.Response:
        await _authenticate_admin(request, db, settings)
        fmt = (request.query.get("format") or "detailed").strip().lower()
        if fmt not in ("brief", "detailed"):
            fmt = "detailed"
        file_type = (request.query.get("file_type") or "xlsx").strip().lower()
        if file_type not in ("xlsx", "html"):
            file_type = "xlsx"
        disposition = (request.query.get("disposition") or "attachment").strip().lower()
        if disposition not in ("attachment", "inline"):
            disposition = "attachment"
        # Все отчёты (Excel и HTML) строго на румынском языке
        report_lang = "ro"

        today = settings.today()
        raw_year = (request.query.get("year") or "").strip()
        raw_start = (request.query.get("start") or "").strip()
        raw_end = (request.query.get("end") or "").strip()
        if raw_year and raw_year.isdigit() and 2020 <= int(raw_year) <= 2100:
            yr = int(raw_year)
            start_str = f"{yr:04d}-01-01"
            end_str = f"{yr:04d}-12-31"
        elif not raw_start or not raw_end:
            last_day = calendar.monthrange(today.year, today.month)[1]
            start_str = today.replace(day=1).isoformat()
            end_str = today.replace(day=last_day).isoformat()
        else:
            try:
                d1 = date.fromisoformat(raw_start)
                d2 = date.fromisoformat(raw_end)
                if d2 < d1:
                    d1, d2 = d2, d1
                if (d2 - d1).days > 366:
                    return web.json_response(
                        {"ok": False, "error": "Period max 366 days"}, status=400
                    )
                start_str, end_str = d1.isoformat(), d2.isoformat()
            except ValueError:
                return web.json_response({"ok": False, "error": "Invalid date"}, status=400)

        is_full_year = (
            start_str.endswith("-01-01")
            and end_str.endswith("-12-31")
            and start_str[:4] == end_str[:4]
        )
        suffix = (
            f"anual_{start_str[:4]}"
            if is_full_year
            else (start_str if start_str == end_str else f"{start_str}_{end_str}")
        )

        if file_type == "html":
            content = await report_service.timesheet.generate_html_report(
                start_str, end_str, report_format=fmt
            )
            prefix = "tabel_pontaj" if fmt == "brief" else "raport_pontaj_detaliat"
            filename = f"{prefix}_{suffix}.html"
            return web.Response(
                body=content,
                content_type="text/html",
                charset="utf-8",
                headers={
                    "Content-Disposition": f'{disposition}; filename="{filename}"',
                    **_no_cache_headers(),
                },
            )

        if fmt == "detailed":
            content = await report_service.timesheet.generate_detailed_hourly_excel(
                start_str, end_str, lang=report_lang
            )
            prefix = "raport_ore_detaliat"
        else:
            content = await report_service.timesheet.generate_brief_timesheet_excel(
                start_str, end_str, lang=report_lang
            )
            prefix = "tabel_pontaj"

        filename = f"{prefix}_{suffix}.xlsx"
        return web.Response(
            body=content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                **_no_cache_headers(),
            },
        )

    async def api_admin_clear_one_presence(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)
        now = settings.now()
        try:
            user_id = int(body.get("user_id") or 0)
        except (TypeError, ValueError):
            return web.json_response({"ok": False, "error": "Invalid user_id"}, status=400)
        target = await db.get_user_by_id(user_id)
        if target is None:
            return web.json_response({"ok": False, "error": "Employee not found"}, status=404)

        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        action = str(body.get("action") or "clear").strip().lower()
        dep_time = str(body.get("departure_time") or "").strip() or now.strftime("%H:%M")
        note = str(body.get("note") or "").strip()

        try:
            date.fromisoformat(work_date)
            if action == "restore":
                await db.clear_departure(target.id, work_date, reopen_last=True, now=now)
            else:
                await db.record_departure(
                    target.id,
                    work_date,
                    departure_time=dep_time,
                    marked_by="admin",
                    actor_telegram_id=admin_tg_id,
                    note=note,
                    now=now,
                )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        return web.json_response(
            {"ok": True, "user_id": target.id, "action": action, "departure_time": dep_time},
            headers=_no_cache_headers(),
        )

    async def api_admin_clear_all_presence(request: web.Request) -> web.Response:
        body = await _read_json_body(request)
        admin_tg_id, _ = await _authenticate_admin(request, db, settings, body)
        now = settings.now()
        work_date = str(body.get("work_date") or now.date().isoformat()).strip()
        dep_time = str(body.get("departure_time") or "").strip() or now.strftime("%H:%M")
        try:
            cleared = await db.clear_all_active_presence(
                work_date=work_date,
                departure_time=dep_time,
                marked_by="admin",
                actor_telegram_id=admin_tg_id,
                now=now,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)

        return web.json_response(
            {
                "ok": True,
                "cleared_count": len(cleared),
                "departure_time": dep_time,
                "work_date": work_date,
            },
            headers=_no_cache_headers(),
        )

    async def api_admin_auto_clear(request: web.Request) -> web.Response:
        if request.method == "GET":
            await _authenticate_admin(request, db, settings)
            cfg = await db.get_auto_clear_settings()
            return web.json_response({"ok": True, "auto_clear": cfg}, headers=_no_cache_headers())

        body = await _read_json_body(request)
        await _authenticate_admin(request, db, settings, body)
        raw_en = body.get("enabled")
        enabled = bool(raw_en) if raw_en is not None else None
        raw_time = body.get("time")
        time_hhmm = str(raw_time).strip() if raw_time not in (None, "") else None
        raw_scope = body.get("scope")
        scope = str(raw_scope).strip().lower() if raw_scope not in (None, "") else None
        raw_uids = body.get("user_ids")
        user_ids = raw_uids if isinstance(raw_uids, list) else None
        try:
            cfg = await db.set_auto_clear_settings(
                enabled=enabled,
                time_hhmm=time_hhmm,
                scope=scope,
                user_ids=user_ids,
            )
        except ValueError as exc:
            return web.json_response({"ok": False, "error": str(exc)}, status=400)
        return web.json_response({"ok": True, "auto_clear": cfg}, headers=_no_cache_headers())

    # ------------------------------------------------------------------
    # Crowe Portal Integration API (/api/portal/*, read-only Bearer auth)
    # ------------------------------------------------------------------

    async def api_portal_employees(request: web.Request) -> web.Response:
        lang = await _authenticate_portal(request, db, settings)
        today_str = settings.today_str()
        users, dates, matrix, _, _ = await report_service.timesheet.resolve_period(
            today_str, today_str
        )
        org_catalog_raw = await db.get_org_catalog()
        departments_summary = compute_department_breakdown(
            users, dates, matrix, org_catalog_raw, lang=lang, ref_date=today_str
        )
        employees = []
        for u in users:
            rd = matrix[u.id][today_str]
            emp_tl = build_workday_timeline(
                rd, settings, today_str=today_str, now_hm=settings.now().strftime("%H:%M"), lang=lang
            )
            employees.append(
                {
                    "id": u.id,
                    "telegram_id": u.telegram_id,
                    "full_name": u.full_name,
                    "department_key": u.department_key,
                    "department_label": get_department_label(org_catalog_raw, u.department_key, lang),
                    "position_key": u.position_key,
                    "position_label": get_position_label(
                        org_catalog_raw, u.department_key, u.position_key, lang
                    ),
                    "is_linked": u.is_linked,
                    "registered_date": u.start_date,
                    "today": {
                        "date": today_str,
                        "status": rd.status,
                        "status_label": ts_status_label(rd.status, lang),
                        "arrival_time": rd.arrival_time,
                        "departure_time": rd.departure_time,
                        "timeline_display": emp_tl["timeline_display"],
                        "office_intervals_display": emp_tl["intervals_display"],
                        "worked_hours": rd.worked_hours,
                        "deducted_hours": rd.deducted_hours,
                        "extra_hours": rd.extra_hours,
                        "partial_leave_display": rd.partial_leave_display,
                        "remote_rest_from": rd.remote_rest_from,
                    },
                }
            )
        return web.json_response(
            {
                "ok": True,
                "company": settings.company_name,
                "date": today_str,
                "language": lang,
                "departments": departments_summary,
                "employees": employees,
            },
            headers=_no_cache_headers(),
        )

    async def api_portal_summary(request: web.Request) -> web.Response:
        lang = await _authenticate_portal(request, db, settings)
        today = settings.today()
        raw_start = (request.query.get("start") or request.query.get("from") or "").strip()
        raw_end = (request.query.get("end") or request.query.get("to") or "").strip()
        dept_filter = (request.query.get("department") or "").strip().lower()
        if not raw_start or not raw_end:
            last_day = calendar.monthrange(today.year, today.month)[1]
            start_str = today.replace(day=1).isoformat()
            end_str = today.replace(day=last_day).isoformat()
        else:
            try:
                d1 = date.fromisoformat(raw_start)
                d2 = date.fromisoformat(raw_end)
                if d2 < d1:
                    d1, d2 = d2, d1
                if (d2 - d1).days > 366:
                    return web.json_response({"ok": False, "error": "Period max 366 days"}, status=400)
                start_str, end_str = d1.isoformat(), d2.isoformat()
            except ValueError:
                return web.json_response({"ok": False, "error": "Invalid date"}, status=400)

        users, dates, matrix, _, _ = await report_service.timesheet.resolve_period(start_str, end_str)
        if dept_filter:
            users = [u for u in users if (u.department_key or "").strip().lower() == dept_filter]
        org_catalog_raw = await db.get_org_catalog()
        departments_summary = compute_department_breakdown(
            users, dates, matrix, org_catalog_raw, lang=lang, ref_date=today.isoformat()
        )
        employees = []
        for u in users:
            worked_min = sum(matrix[u.id][d].worked_minutes for d in dates)
            deducted_min = sum(matrix[u.id][d].deducted_minutes for d in dates)
            extra_min = sum(matrix[u.id][d].extra_minutes for d in dates)
            employees.append(
                {
                    "id": u.id,
                    "full_name": u.full_name,
                    "department_key": u.department_key,
                    "department_label": get_department_label(org_catalog_raw, u.department_key, lang),
                    "position_key": u.position_key,
                    "position_label": get_position_label(
                        org_catalog_raw, u.department_key, u.position_key, lang
                    ),
                    "worked_hours": round(worked_min / 60.0, 2),
                    "deducted_hours": round(deducted_min / 60.0, 2),
                    "extra_hours": round(extra_min / 60.0, 2),
                    "total_with_extra_hours": round((worked_min + extra_min) / 60.0, 2),
                }
            )
        return web.json_response(
            {
                "ok": True,
                "company": settings.company_name,
                "period": {"start": start_str, "end": end_str},
                "language": lang,
                "departments": departments_summary,
                "employees": employees,
            },
            headers=_no_cache_headers(),
        )

    # Employee routes
    app.router.add_post("/api/webapp/state", api_state)
    app.router.add_post("/api/webapp/register", api_register)
    app.router.add_post("/api/webapp/language", api_language)
    app.router.add_post("/api/webapp/checkin", api_checkin)
    app.router.add_post("/api/webapp/morning/confirm", api_morning_confirm)
    app.router.add_post("/api/webapp/morning/late", api_morning_late)
    app.router.add_post("/api/webapp/arrival/adjust", api_arrival_adjust)
    app.router.add_post("/api/webapp/checkout", api_checkout)
    app.router.add_post("/api/webapp/checkout/undo", api_checkout_undo)
    app.router.add_post("/api/webapp/leave", api_leave)
    app.router.add_post("/api/webapp/leave/cancel", api_leave_cancel)
    app.router.add_post("/api/webapp/exit", api_exit)
    app.router.add_post("/api/webapp/exit/return", api_exit_return)
    app.router.add_post("/api/webapp/exit/delete", api_exit_delete)
    app.router.add_post("/api/webapp/extra", api_extra_add)
    app.router.add_post("/api/webapp/extra/delete", api_extra_delete)
    app.router.add_post("/api/webapp/note", api_note_add)
    app.router.add_post("/api/webapp/note/delete", api_note_delete)
    app.router.add_post("/api/webapp/assistant", api_assistant)
    app.router.add_post("/api/webapp/assistant/clear", api_assistant_clear)
    app.router.add_post("/api/webapp/roster", api_roster)
    app.router.add_post("/api/webapp/admin/roster", api_admin_roster)
    app.router.add_post("/api/webapp/admin/mark-arrival", api_admin_mark_arrival)
    app.router.add_post("/api/webapp/admin/clear-presence", api_admin_webapp_clear_presence)
    app.router.add_post("/api/webapp/admin/clear-all-presence", api_admin_webapp_clear_all_presence)
    app.router.add_post("/api/webapp/admin/auto-clear", api_admin_webapp_auto_clear)

    # Admin Web Panel routes
    app.router.add_get("/api/admin/timesheet", api_admin_timesheet)
    app.router.add_post("/api/admin/timesheet/update", api_admin_timesheet_update)
    app.router.add_post("/api/admin/timesheet/reset", api_admin_timesheet_reset)
    app.router.add_post("/api/admin/exit/delete", api_admin_delete_exit)
    app.router.add_post("/api/admin/leave/delete", api_admin_delete_leave)
    app.router.add_post("/api/admin/user/create", api_admin_create_user)
    app.router.add_post("/api/admin/user/org", api_admin_update_user_org)
    app.router.add_post("/api/admin/org/department", api_admin_add_org_department)
    app.router.add_post("/api/admin/org/position", api_admin_add_org_position)
    app.router.add_post("/api/admin/org/department/delete", api_admin_delete_org_department)
    app.router.add_get("/api/admin/customization", api_admin_customization)
    app.router.add_post("/api/admin/customization", api_admin_customization)
    app.router.add_post("/api/admin/extra", api_admin_extra_add)
    app.router.add_post("/api/admin/extra/delete", api_admin_extra_delete)
    app.router.add_post("/api/admin/user/start-date", api_admin_update_start_date)
    app.router.add_post("/api/admin/user/rename", api_admin_rename_user)
    app.router.add_post("/api/admin/user/auto-clear", api_admin_user_auto_clear)
    app.router.add_post("/api/admin/user/delete", api_admin_delete_user)
    app.router.add_post("/api/admin/presence/clear-one", api_admin_clear_one_presence)
    app.router.add_post("/api/admin/presence/clear-all", api_admin_clear_all_presence)
    app.router.add_get("/api/admin/auto-clear", api_admin_auto_clear)
    app.router.add_post("/api/admin/auto-clear", api_admin_auto_clear)
    app.router.add_get("/api/admin/export", api_admin_export)

    # Crowe Portal Integration API
    app.router.add_get("/api/portal/employees", api_portal_employees)
    app.router.add_get("/api/portal/summary", api_portal_summary)
