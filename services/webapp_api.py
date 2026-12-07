from __future__ import annotations

import asyncio
from datetime import datetime, timezone
import html
import logging
from pathlib import Path
from typing import Any

from aiohttp import web
from aiogram import Bot
from aiogram.utils.web_app import WebAppInitData, safe_parse_webapp_init_data

from config import BASE_DIR, Settings, calc_minutes, format_hm, parse_iso_dt
from database import Database, DomainError, User
from i18n import (
    absence_type_label,
    detect_lang,
    format_duration_loc,
    language_label,
    normalize_lang,
    t,
)
from keyboards import main_menu_keyboard
from services.reports import ReportService, format_date_ru

logger = logging.getLogger(__name__)

WEBAPP_DIR = BASE_DIR / "webapp"
_MAX_INIT_DATA_AGE_SECONDS = 86400  # 24 часа


def _is_valid_full_name(text: str) -> bool:
    cleaned = " ".join(text.split())
    if len(cleaned) < 3 or len(cleaned) > 100:
        return False
    if cleaned.startswith("/"):
        return False
    parts = cleaned.split(" ")
    if len(parts) < 2:
        return False
    alpha_parts = sum(1 for part in parts if any(ch.isalpha() for ch in part))
    return alpha_parts >= 2


def _err_text(exc: ValueError, lang: str) -> str:
    if isinstance(exc, DomainError):
        return t(exc.code, lang)
    return str(exc)


def _no_cache_headers() -> dict[str, str]:
    return {
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        "Pragma": "no-cache",
    }


def _authenticate_init_data(
    raw_init_data: str,
    bot_token: str,
) -> WebAppInitData:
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
        age = (now_utc - auth_dt).total_seconds()
        if age > _MAX_INIT_DATA_AGE_SECONDS:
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


async def _build_state_payload(
    parsed: WebAppInitData,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> dict[str, Any]:
    assert parsed.user is not None
    tg_user = parsed.user
    now = settings.now()
    today_str = now.date().isoformat()
    tz = settings.tz

    user = await db.get_user_by_telegram_id(tg_user.id)
    if user is not None:
        user = await db.sync_user_role(user)

    lang = user.language if user is not None else detect_lang(tg_user.language_code)

    tg_full_name = " ".join(
        part for part in (tg_user.first_name, tg_user.last_name) if part
    ).strip()

    schedule_payload = {
        "work_start": settings.work_start_str,
        "work_end": settings.work_end_str,
        "work_start_iso": settings.work_start_dt(today_str).isoformat(),
        "work_end_iso": settings.work_end_dt(today_str).isoformat(),
        "timezone": settings.timezone_name,
        "lunch_free_minutes": settings.lunch_free_minutes,
        "reminder_grace_minutes": settings.reminder_grace_minutes,
        "now_iso": now.isoformat(),
        "now_hm": now.strftime("%H:%M"),
        "today_date": today_str,
        "today_ru": format_date_ru(today_str),
    }

    if user is None:
        return {
            "ok": True,
            "registered": False,
            "language": lang,
            "user": None,
            "telegram_user": {
                "id": tg_user.id,
                "first_name": tg_user.first_name or "",
                "last_name": tg_user.last_name or "",
                "full_name": tg_full_name,
                "language_code": tg_user.language_code or "",
            },
            "schedule": schedule_payload,
            "work_day": None,
            "open_absence": None,
            "metrics": None,
            "timeline": [],
        }

    wd = await db.get_work_day(user.id, today_str)
    segments = await db.get_segments_for_day(wd.id) if wd else []
    absences = await db.get_absences_for_day(wd.id) if wd else []
    open_abs = next((a for a in absences if a.end_time is None), None)
    metrics = report_service.compute_day_metrics(
        user, today_str, wd, segments, absences, now, lang=lang
    )

    timeline: list[dict[str, Any]] = []
    for seg in segments:
        start_dt = parse_iso_dt(seg.start_time, tz)
        end_dt = parse_iso_dt(seg.end_time, tz) if seg.end_time else now
        dur = seg.duration_minutes if seg.duration_minutes is not None else calc_minutes(start_dt, end_dt)
        timeline.append(
            {
                "kind": "segment",
                "mode": seg.mode,
                "title": t("event_office", lang) if seg.mode == "office" else t("event_remote", lang),
                "start_iso": seg.start_time,
                "start_hm": format_hm(seg.start_time, tz),
                "end_hm": format_hm(seg.end_time, tz) if seg.end_time else t("end_now", lang),
                "duration_minutes": max(0, dur),
                "is_open": seg.end_time is None,
                "detail": "",
                "_sort": (seg.start_time, 0),
            }
        )

    for ab in absences:
        start_dt = parse_iso_dt(ab.start_time, tz)
        end_dt = parse_iso_dt(ab.end_time, tz) if ab.end_time else now
        dur = (
            ab.duration_minutes
            if ab.duration_minutes is not None
            else calc_minutes(start_dt, end_dt)
        )
        timeline.append(
            {
                "kind": "lunch" if ab.is_lunch else ("late" if ab.absence_type == "late" else "absence"),
                "mode": ab.absence_type,
                "title": absence_type_label(ab.absence_type, lang),
                "start_iso": ab.start_time,
                "start_hm": format_hm(ab.start_time, tz),
                "end_hm": format_hm(ab.end_time, tz) if ab.end_time else t("end_now", lang),
                "duration_minutes": max(0, dur),
                "is_open": ab.end_time is None,
                "detail": ab.reason,
                "_sort": (ab.start_time, 1),
            }
        )

    timeline.sort(key=lambda item: item["_sort"])
    for item in timeline:
        item.pop("_sort", None)

    work_day_payload = None
    if wd is not None:
        work_day_payload = {
            "id": wd.id,
            "work_date": wd.work_date,
            "current_status": wd.current_status,
            "current_mode": wd.current_mode,
            "first_start_time": wd.first_start_time,
            "first_start_hm": format_hm(wd.first_start_time, tz),
            "office_first_arrival": wd.office_first_arrival,
            "end_time": wd.end_time,
            "end_hm": format_hm(wd.end_time, tz),
            "late_minutes": wd.late_minutes,
            "had_office": wd.had_office,
            "had_remote": wd.had_remote,
        }

    open_abs_payload = None
    if open_abs is not None:
        ab_start_dt = parse_iso_dt(open_abs.start_time, tz)
        elapsed_min = max(0, calc_minutes(ab_start_dt, now))
        open_abs_payload = {
            "id": open_abs.id,
            "absence_type": open_abs.absence_type,
            "reason": open_abs.reason,
            "expected_minutes": open_abs.expected_minutes,
            "during_mode": open_abs.during_mode,
            "start_time": open_abs.start_time,
            "start_hm": format_hm(open_abs.start_time, tz),
            "elapsed_minutes": elapsed_min,
            "is_lunch": open_abs.is_lunch,
        }

    metrics_payload = {
        "mode_label": metrics.mode_label,
        "arrival_display": metrics.arrival_display,
        "departure_display": metrics.departure_display,
        "lunch_display": metrics.lunch_display,
        "lunch_total_minutes": metrics.lunch_total_minutes,
        "lunch_excess_minutes": metrics.lunch_excess_minutes,
        "late_minutes": metrics.late_minutes,
        "total_absence_minutes": metrics.total_absence_minutes,
        "office_presence_minutes": metrics.office_presence_minutes,
        "remote_worked_minutes": metrics.remote_worked_minutes,
        "office_total_display": metrics.office_total_display,
        "total_worked_minutes": metrics.total_worked_minutes,
    }

    return {
        "ok": True,
        "registered": True,
        "language": user.language,
        "user": {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "full_name": user.full_name,
            "role": user.role,
            "is_admin": user.is_admin,
            "language": user.language,
        },
        "telegram_user": {
            "id": tg_user.id,
            "first_name": tg_user.first_name or "",
            "last_name": tg_user.last_name or "",
            "full_name": tg_full_name,
            "language_code": tg_user.language_code or "",
        },
        "schedule": schedule_payload,
        "work_day": work_day_payload,
        "open_absence": open_abs_payload,
        "metrics": metrics_payload,
        "timeline": timeline,
    }


def _schedule_chat_sync(
    bot: Bot,
    db: Database,
    settings: Settings,
    user: User,
    text: str,
) -> None:
    async def _send() -> None:
        try:
            wd = await db.get_today_work_day(user.id)
            kb = main_menu_keyboard(
                wd,
                is_admin=user.is_admin,
                lang=user.language,
                webapp_url=settings.telegram_webapp_url,
            )
            await bot.send_message(chat_id=user.telegram_id, text=text, reply_markup=kb)
        except Exception as exc:
            logger.debug("Не удалось синхронизировать чат после действия в Mini App: %s", exc)

    asyncio.create_task(_send())


def register_webapp_routes(
    app: web.Application,
    *,
    bot: Bot,
    db: Database,
    settings: Settings,
    report_service: ReportService,
) -> None:
    """Регистрирует статические файлы Mini App и защищённое API на aiohttp Application."""

    async def serve_file(filename: str, content_type: str) -> web.Response:
        file_path: Path = WEBAPP_DIR / filename
        if not file_path.is_file():
            raise web.HTTPNotFound(text="Mini App asset not found")
        return web.Response(
            text=file_path.read_text(encoding="utf-8"),
            content_type=content_type,
            charset="utf-8",
            headers=_no_cache_headers(),
        )

    async def handle_app_index(_request: web.Request) -> web.Response:
        return await serve_file("index.html", "text/html")

    async def handle_app_css(_request: web.Request) -> web.Response:
        return await serve_file("style.css", "text/css")

    async def handle_app_js(_request: web.Request) -> web.Response:
        return await serve_file("app.js", "application/javascript")

    async def api_state(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        payload = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(payload, headers=_no_cache_headers())

    async def api_register(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        assert parsed.user is not None
        lang = normalize_lang(str(body.get("language") or detect_lang(parsed.user.language_code)))
        full_name = " ".join(str(body.get("full_name") or "").split())

        if not _is_valid_full_name(full_name):
            return web.json_response(
                {"ok": False, "error": t("reg_invalid_name", lang)},
                status=400,
            )

        user = await db.register_user(parsed.user.id, full_name, language=lang)
        role_line = (
            t("reg_admin_role_line", user.language, admin_btn=t("btn_admin_panel", user.language))
            if user.is_admin
            else ""
        )
        _schedule_chat_sync(
            bot,
            db,
            settings,
            user,
            t(
                "reg_completed",
                user.language,
                full_name=html.escape(user.full_name),
                role_line=role_line,
                work_start=settings.work_start_str,
                work_end=settings.work_end_str,
            ),
        )
        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_language(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        assert parsed.user is not None
        new_lang = normalize_lang(str(body.get("language") or "ru"))
        user = await db.get_user_by_telegram_id(parsed.user.id)
        if user is not None:
            updated = await db.update_user_language(user.id, new_lang)
            if updated is not None:
                _schedule_chat_sync(
                    bot,
                    db,
                    settings,
                    updated,
                    t("lang_updated", new_lang, language_label=language_label(new_lang)),
                )
        state = await _build_state_payload(parsed, db, settings, report_service)
        state["language"] = new_lang
        return web.json_response(state, headers=_no_cache_headers())

    async def _require_registered(parsed: WebAppInitData) -> User:
        assert parsed.user is not None
        user = await db.get_user_by_telegram_id(parsed.user.id)
        if user is None:
            lang = detect_lang(parsed.user.language_code)
            raise web.HTTPBadRequest(
                text=f'{{"ok": false, "error": "{t("register_first_alert", lang)}"}}',
                content_type="application/json",
            )
        return await db.sync_user_role(user)

    async def api_office(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()
        res = await db.start_office(user.id, now=now, lang=lang)
        hm = format_hm(now, settings.tz)

        if res.already_in_office:
            chat_msg = t("office_already", lang)
        elif res.switched_from_remote:
            chat_msg = t("office_switched", lang, hm=hm)
        elif res.resumed:
            chat_msg = t("office_resumed", lang, hm=hm)
        elif res.closed_late_absence is not None:
            late_dur = res.closed_late_absence.duration_minutes or 0
            chat_msg = t(
                "office_after_late",
                lang,
                hm=hm,
                start_hm=format_hm(res.closed_late_absence.start_time, settings.tz),
                late_dur=late_dur,
            )
        elif res.late_minutes > 0:
            chat_msg = t(
                "office_late",
                lang,
                full_name=html.escape(user.full_name),
                hm=hm,
                late_minutes=res.late_minutes,
                work_start=settings.work_start_str,
            )
        else:
            chat_msg = t("office_on_time", lang, full_name=html.escape(user.full_name), hm=hm)

        if not res.already_in_office:
            _schedule_chat_sync(bot, db, settings, user, chat_msg)

        state = await _build_state_payload(parsed, db, settings, report_service)
        state["action_result"] = {
            "already_in_office": res.already_in_office,
            "switched_from_remote": res.switched_from_remote,
            "resumed": res.resumed,
            "late_minutes": res.late_minutes,
        }
        return web.json_response(state, headers=_no_cache_headers())

    async def api_remote(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()
        res = await db.start_remote(user.id, now=now)
        hm = format_hm(now, settings.tz)

        if res.already_remote:
            chat_msg = t("remote_already", lang)
        elif res.switched_from_office:
            chat_msg = t("remote_switched", lang, hm=hm)
        elif res.resumed:
            chat_msg = t("remote_resumed", lang, hm=hm)
        else:
            extra = ""
            if res.closed_late_absence is not None:
                late_dur = res.closed_late_absence.duration_minutes or 0
                extra = t("remote_late_closed", lang, late_dur=late_dur)
            chat_msg = t(
                "remote_started",
                lang,
                hm=hm,
                extra=extra,
                office_switch_btn=t("btn_office_switch", lang),
            )

        if not res.already_remote:
            _schedule_chat_sync(bot, db, settings, user, chat_msg)

        state = await _build_state_payload(parsed, db, settings, report_service)
        state["action_result"] = {
            "already_remote": res.already_remote,
            "switched_from_office": res.switched_from_office,
            "resumed": res.resumed,
        }
        return web.json_response(state, headers=_no_cache_headers())

    async def api_late(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language

        try:
            minutes = int(body.get("minutes", 15))
        except (TypeError, ValueError):
            minutes = 15
        minutes = max(5, min(180, minutes))
        reason_detail = " ".join(str(body.get("reason") or "").split())[:120] or None

        now = settings.now()
        try:
            res = await db.register_late_notice(
                user.id,
                expected_minutes=minutes,
                now=now,
                lang=lang,
                reason_detail=reason_detail,
            )
        except ValueError as exc:
            return web.json_response(
                {"ok": False, "error": _err_text(exc, lang)},
                status=400,
            )

        hm = format_hm(now, settings.tz)
        chat_msg = t(
            "late_accepted",
            lang,
            hm=hm,
            work_start=settings.work_start_str,
            office_start_btn=t("btn_office_start", lang),
        )
        if reason_detail:
            chat_msg = f"{chat_msg}\n💬 {html.escape(res.absence.reason)}"
        _schedule_chat_sync(bot, db, settings, user, chat_msg)

        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_absence(request: web.Request) -> web.Response:
        parsed, body = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language

        raw_type = str(body.get("absence_type") or "personal").strip()
        if raw_type not in ("short_break", "lunch", "personal", "work_trip"):
            raw_type = "personal"
        is_lunch = raw_type == "lunch" or bool(body.get("is_lunch", False))

        raw_expected = body.get("expected_minutes")
        expected_minutes: int | None
        if is_lunch:
            expected_minutes = settings.lunch_free_minutes
        elif raw_expected in (None, "", 0, "0"):
            expected_minutes = None
        else:
            try:
                expected_minutes = max(5, min(480, int(raw_expected)))
            except (TypeError, ValueError):
                expected_minutes = None

        reason = " ".join(str(body.get("reason") or "").split())[:120]
        if not reason:
            if is_lunch:
                reason = t("absence_reason_lunch", lang)
            elif raw_type == "short_break":
                reason = t("absence_reason_short_15", lang)
            elif raw_type == "work_trip":
                reason = t("absence_reason_work_trip", lang)
            else:
                reason = t("absence_reason_personal", lang)

        now = settings.now()
        try:
            res = await db.start_absence(
                user.id,
                absence_type=raw_type,
                reason=reason,
                expected_minutes=expected_minutes,
                is_lunch=is_lunch,
                now=now,
            )
        except ValueError as exc:
            return web.json_response(
                {"ok": False, "error": _err_text(exc, lang)},
                status=400,
            )

        hm = format_hm(now, settings.tz)
        if is_lunch:
            chat_msg = t("lunch_started", lang, hm=hm, free_minutes=settings.lunch_free_minutes)
        else:
            timer_hint = ""
            if expected_minutes is not None:
                remind_at = expected_minutes + settings.reminder_grace_minutes
                timer_hint = t(
                    "absence_timer_hint",
                    lang,
                    expected_minutes=expected_minutes,
                    remind_at=remind_at,
                )
            chat_msg = t(
                "absence_started",
                lang,
                hm=hm,
                reason=html.escape(res.absence.reason),
                timer_hint=timer_hint,
            )
        _schedule_chat_sync(bot, db, settings, user, chat_msg)

        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    async def api_return(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()

        try:
            res = await db.return_from_absence(user.id, now=now)
        except ValueError as exc:
            return web.json_response(
                {"ok": False, "error": _err_text(exc, lang)},
                status=400,
            )

        ab = res.absence
        start_hm = format_hm(ab.start_time, settings.tz)
        end_hm = format_hm(ab.end_time, settings.tz)
        dur = ab.duration_minutes or 0
        place = (
            t("return_place_office", lang)
            if res.returned_mode == "office"
            else t("return_place_remote", lang)
        )
        if ab.is_lunch:
            free = settings.lunch_free_minutes
            lunch_note = (
                t("return_lunch_within", lang, free=free)
                if dur <= free
                else t("return_lunch_excess", lang, free=free, excess=dur - free)
            )
            chat_msg = t(
                "return_lunch_msg",
                lang,
                place=place,
                start_hm=start_hm,
                end_hm=end_hm,
                duration=format_duration_loc(dur, lang),
                lunch_note=lunch_note,
            )
        else:
            chat_msg = t(
                "return_absence_msg",
                lang,
                place=place,
                start_hm=start_hm,
                end_hm=end_hm,
                duration=format_duration_loc(dur, lang),
                reason=html.escape(ab.reason),
            )
        _schedule_chat_sync(bot, db, settings, user, chat_msg)

        state = await _build_state_payload(parsed, db, settings, report_service)
        state["action_result"] = {
            "duration_minutes": dur,
            "is_lunch": ab.is_lunch,
            "returned_mode": res.returned_mode,
        }
        return web.json_response(state, headers=_no_cache_headers())

    async def api_finish(request: web.Request) -> web.Response:
        parsed, _ = await _get_authenticated_context(request, settings)
        user = await _require_registered(parsed)
        lang = user.language
        now = settings.now()

        try:
            await db.finish_work_day(user.id, now=now)
        except ValueError as exc:
            return web.json_response(
                {"ok": False, "error": _err_text(exc, lang)},
                status=400,
            )

        hm = format_hm(now, settings.tz)
        summary = await report_service.build_user_today_summary(user)
        _schedule_chat_sync(
            bot,
            db,
            settings,
            user,
            f"{t('finish_completed', lang, hm=hm)}\n\n{summary}",
        )

        state = await _build_state_payload(parsed, db, settings, report_service)
        return web.json_response(state, headers=_no_cache_headers())

    app.router.add_get("/app", handle_app_index)
    app.router.add_get("/app/", handle_app_index)
    app.router.add_get("/app/style.css", handle_app_css)
    app.router.add_get("/app/app.js", handle_app_js)

    app.router.add_post("/api/webapp/state", api_state)
    app.router.add_post("/api/webapp/register", api_register)
    app.router.add_post("/api/webapp/language", api_language)
    app.router.add_post("/api/webapp/office", api_office)
    app.router.add_post("/api/webapp/remote", api_remote)
    app.router.add_post("/api/webapp/late", api_late)
    app.router.add_post("/api/webapp/absence", api_absence)
    app.router.add_post("/api/webapp/return", api_return)
    app.router.add_post("/api/webapp/finish", api_finish)
