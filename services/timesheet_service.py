from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import html
from io import BytesIO
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from database import (
    DailyTimesheet,
    Database,
    ExtraHourEntry,
    LeaveEvent,
    OfficeExit,
    PresenceSession,
    User,
)
from i18n import (
    DEFAULT_LANGUAGE,
    format_duration_loc,
    normalize_lang,
    t,
    ts_status_code,
    ts_status_label,
)
from org_structure import get_department_label, get_position_label
from services.presence_calc import (
    ExitSlice,
    SessionSlice,
    compute_sessions_worked_minutes,
    earliest_session_start,
    format_sessions_display,
)


WEEKDAYS_SHORT: dict[str, tuple[str, ...]] = {
    "ru": ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"),
    "ro": ("Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"),
    "en": ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"),
}

MONTHS_LONG: dict[str, tuple[str, ...]] = {
    "ro": (
        "Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie",
        "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie",
    ),
    "ru": (
        "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
    ),
    "en": (
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ),
}

MONTHS_SHORT: dict[str, tuple[str, ...]] = {
    "ro": ("Ian", "Feb", "Mar", "Apr", "Mai", "Iun", "Iul", "Aug", "Sep", "Oct", "Nov", "Dec"),
    "ru": ("Янв", "Фев", "Мар", "Апр", "Май", "Июн", "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"),
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
}


def format_date_dmy(iso_date: str) -> str:
    return date.fromisoformat(iso_date).strftime("%d.%m.%Y")


def format_hours_str(minutes: int) -> str:
    hours = round(max(0, int(minutes)) / 60.0, 2)
    if abs(hours - round(hours)) < 1e-6:
        return str(int(round(hours)))
    return f"{hours:.2f}".rstrip("0").rstrip(".")


def iter_iso_dates(start_iso: str, end_iso: str) -> list[str]:
    start_d = date.fromisoformat(start_iso)
    end_d = date.fromisoformat(end_iso)
    if end_d < start_d:
        start_d, end_d = end_d, start_d
    days = (end_d - start_d).days + 1
    return [(start_d + timedelta(days=i)).isoformat() for i in range(days)]


def group_dates_by_month(dates: list[str]) -> list[tuple[str, list[str]]]:
    groups: dict[str, list[str]] = defaultdict(list)
    order: list[str] = []
    for d_str in dates:
        ym = d_str[:7]
        if ym not in groups:
            order.append(ym)
        groups[ym].append(d_str)
    return [(ym, groups[ym]) for ym in order]


def compute_department_breakdown(
    users: list[User],
    dates: list[str],
    matrix: dict[int, dict[str, "ResolvedDay"]],
    catalog: list[dict[str, Any]],
    *,
    lang: str = "ro",
    ref_date: str | None = None,
) -> list[dict[str, Any]]:
    """Считает статистику по отделам: численность, статусы на дату, часы и Extra."""
    lc = normalize_lang(lang)
    check_date = ref_date or (dates[-1] if dates else "")
    order_keys = [d["key"] for d in catalog]
    buckets: dict[str, dict[str, Any]] = {}

    def _ensure_bucket(d_key: str) -> dict[str, Any]:
        if d_key not in buckets:
            lbl = get_department_label(catalog, d_key, lc) if d_key else (
                "Fără departament" if lc == "ro" else ("Без отдела" if lc == "ru" else "Unassigned")
            )
            short_lbl = get_department_label(catalog, d_key, lc, short=True) if d_key else lbl
            buckets[d_key] = {
                "key": d_key or "unassigned",
                "label": lbl,
                "short_label": short_lbl,
                "employees": 0,
                "present": 0,
                "remote": 0,
                "leave": 0,
                "out_now": 0,
                "worked_minutes": 0,
                "extra_minutes": 0,
                "deducted_minutes": 0,
            }
        return buckets[d_key]

    for d_key in order_keys:
        _ensure_bucket(d_key)

    for u in users:
        d_key = str(getattr(u, "department_key", "") or "").strip().lower()
        b = _ensure_bucket(d_key)
        b["employees"] += 1
        for d_str in dates:
            rd = matrix.get(u.id, {}).get(d_str)
            if rd is None or not rd.has_data:
                continue
            b["worked_minutes"] += rd.worked_minutes
            b["extra_minutes"] += rd.extra_minutes
            b["deducted_minutes"] += rd.deducted_minutes
        rd_ref = matrix.get(u.id, {}).get(check_date) if check_date else None
        if rd_ref and rd_ref.has_data:
            if rd_ref.open_exit is not None:
                b["out_now"] += 1
            elif rd_ref.status == "present":
                b["present"] += 1
            elif rd_ref.status == "remote":
                b["remote"] += 1
            elif rd_ref.status in ("concediu", "medical", "absent"):
                b["leave"] += 1

    ordered: list[dict[str, Any]] = []
    seen: set[str] = set()
    for k in order_keys + list(buckets.keys()):
        if k in seen or k not in buckets:
            continue
        seen.add(k)
        b = buckets[k]
        if k == "" and b["employees"] == 0:
            continue
        ordered.append(
            {
                **b,
                "worked_hours": round(b["worked_minutes"] / 60.0, 2),
                "extra_hours": round(b["extra_minutes"] / 60.0, 2),
                "deducted_hours": round(b["deducted_minutes"] / 60.0, 2),
            }
        )
    return ordered


def format_arrival_str(
    arrival_mode: str | None,
    arrival_time: str | None,
    arrival_time_end: str | None = None,
) -> str:
    if not arrival_time:
        return ""
    if arrival_mode == "range" and arrival_time_end:
        return f"{arrival_time}–{arrival_time_end}"
    return arrival_time


def format_departure_str(
    rd: ResolvedDay,
    settings: Settings,
    *,
    today_str: str,
    now_hm: str,
    lang: str = "ro",
) -> str:
    if rd.departure_time:
        marker = getattr(rd, "departure_marked_by", None)
        if marker == "auto":
            tag = "авто" if lang == "ru" else "auto"
            return f"{rd.departure_time} ({tag})"
        if marker == "admin":
            tag = "админ" if lang == "ru" else "admin"
            return f"{rd.departure_time} ({tag})"
        return rd.departure_time
    if rd.status not in ("present", "remote"):
        return "—"
    if rd.work_date > today_str:
        return "—"
    if rd.work_date == today_str and now_hm < settings.work_end_str:
        return (
            "În desfășurare"
            if lang == "ro"
            else ("В процессе" if lang == "ru" else "In progress")
        )
    prog = "program" if lang == "ro" else ("график" if lang == "ru" else "sched.")
    return f"{settings.work_end_str} ({prog})"


def format_exits_summary(
    exits: tuple[OfficeExit, ...],
    settings: Settings,
    *,
    lang: str = "ro",
) -> str:
    if not exits:
        return "—"
    tz = settings.tz
    unit_h = "ч" if lang == "ru" else "h"
    parts: list[str] = []
    for ex in exits:
        s_hm = format_hm(ex.start_time, tz)
        e_hm = format_hm(ex.end_time, tz) if ex.end_time else t("end_now", lang)
        if ex.reason_type == "business":
            tag = "Serviciu" if lang == "ro" else ("Работа" if lang == "ru" else "Work")
            if ex.duration_minutes and ex.duration_minutes > 0:
                away_txt = format_duration_loc(ex.duration_minutes, lang)
                info = f"{tag}, {away_txt}, 0 {unit_h}"
            else:
                info = f"{tag}, 0 {unit_h}"
        else:
            tag = "Personal" if lang == "ro" else ("Личный" if lang == "ru" else "Personal")
            dur = format_hours_str(ex.duration_minutes or 0)
            info = f"{tag}, −{dur} {unit_h}"
        cmt = f": {ex.comment}" if ex.comment else ""
        parts.append(f"{s_hm}–{e_hm} ({info}{cmt})")
    return "; ".join(parts)


@dataclass(frozen=True, slots=True)
class ResolvedDay:
    user_id: int
    work_date: str
    status: str  # present | remote | concediu | medical | absent | day_off | no_data
    is_weekend: bool
    is_default: bool
    is_manual_override: bool
    base_minutes: int
    deducted_minutes: int
    worked_minutes: int
    worked_minutes_override: int | None
    note: str
    exits: tuple[OfficeExit, ...]
    open_exit: OfficeExit | None
    arrival_mode: str | None = None
    arrival_time: str | None = None
    arrival_time_end: str | None = None
    arrival_marked_by: str | None = None
    arrival_marked_by_id: int | None = None
    departure_time: str | None = None
    departure_marked_by: str | None = None
    departure_marked_by_id: int | None = None
    sessions: tuple[PresenceSession, ...] = ()
    extra_minutes: int = 0
    extra_entries: tuple[ExtraHourEntry, ...] = ()
    partial_leaves: tuple[LeaveEvent, ...] = ()
    partial_leave_minutes: int = 0
    partial_remote_minutes: int = 0
    partial_leave_display: str = ""
    remote_rest_from: str | None = None
    checkin_status: str | None = None
    expected_arrival_time: str | None = None

    @property
    def has_data(self) -> bool:
        return self.status != "no_data"

    @property
    def worked_hours(self) -> float:
        return round(self.worked_minutes / 60.0, 2)

    @property
    def deducted_hours(self) -> float:
        return round(self.deducted_minutes / 60.0, 2)

    @property
    def extra_hours(self) -> float:
        return round(self.extra_minutes / 60.0, 2)

    @property
    def total_with_extra_minutes(self) -> int:
        return self.worked_minutes + self.extra_minutes

    @property
    def total_with_extra_hours(self) -> float:
        return round(self.total_with_extra_minutes / 60.0, 2)

    @property
    def arrival_display(self) -> str:
        return format_arrival_str(self.arrival_mode, self.arrival_time, self.arrival_time_end)

    @property
    def sessions_display(self) -> str:
        if not self.sessions:
            return ""
        slices = [
            SessionSlice(
                start_time=s.start_time,
                end_time=s.end_time,
                start_marked_by=s.start_marked_by,
                end_marked_by=s.end_marked_by,
            )
            for s in self.sessions
        ]
        return format_sessions_display(slices, open_suffix="...", separator="; ")

    @property
    def has_multiple_sessions(self) -> bool:
        return len(self.sessions) > 1

    @property
    def is_checked_in(self) -> bool:
        return bool(self.arrival_time) or bool(self.sessions)

    @property
    def is_departed(self) -> bool:
        return bool(self.departure_time)

    @property
    def is_currently_present(self) -> bool:
        return self.status in ("present", "remote") and not self.departure_time and self.open_exit is None


def effective_status_label(rd: ResolvedDay, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return user/report display label honoring morning check-in status (auto / on_time / late)."""
    lc = normalize_lang(lang)
    if rd.status == "present" and rd.checkin_status in ("auto", "on_time", "late"):
        return t(f"checkin_status_{rd.checkin_status}", lc)
    return ts_status_label(rd.status, lc)


def build_workday_timeline(
    rd: ResolvedDay,
    settings: Settings,
    *,
    today_str: str | None = None,
    now_hm: str | None = None,
    lang: str = DEFAULT_LANGUAGE,
) -> dict[str, Any]:
    """Build structured workday intervals and human-readable start -> exit -> return -> continue timeline."""
    lc = normalize_lang(lang)
    tz = settings.tz
    eff_today = today_str or settings.today_str()
    eff_now_hm = now_hm or settings.now().strftime("%H:%M")

    session_slices = tuple(
        SessionSlice(
            start_time=s.start_time,
            end_time=s.end_time,
            start_marked_by=s.start_marked_by,
            end_marked_by=s.end_marked_by,
        )
        for s in (rd.sessions or ())
    )
    arr_hm = rd.arrival_time if (rd.arrival_time and ":" in rd.arrival_time and "–" not in rd.arrival_time) else None
    start_hm = (
        arr_hm
        or earliest_session_start(session_slices)
        or (
            settings.work_start_str
            if (rd.status in ("present", "remote") and rd.has_data and rd.work_date <= eff_today)
            else None
        )
    )
    if not start_hm or (
        rd.status not in ("present", "remote") and not rd.sessions and not rd.exits
    ):
        return {
            "events": [],
            "office_intervals": [],
            "intervals_display": "",
            "timeline_display": "",
            "has_exit_return": False,
        }

    if lc == "ro":
        lbl_start, lbl_exit, lbl_ret = "Start", "Ieșire", "Revenire"
        lbl_out, lbl_working, lbl_dep = "(în afara oficiului)", "În lucru", "Plecare"
        lbl_until, lbl_remote, out_sfx = "până la", "La distanță din", " (în afara oficiului)"
    elif lc == "en":
        lbl_start, lbl_exit, lbl_ret = "Start", "Exit", "Return"
        lbl_out, lbl_working, lbl_dep = "(out of office)", "Working", "Left"
        lbl_until, lbl_remote, out_sfx = "until", "Remote from", " (out)"
    else:
        lbl_start, lbl_exit, lbl_ret = "Старт", "Выход", "Возврат"
        lbl_out, lbl_working, lbl_dep = "(вне офиса)", "В работе", "Уход"
        lbl_until, lbl_remote, out_sfx = "до", "Удалённо с", " (вне офиса)"

    # Base office intervals
    if len(rd.sessions) > 1:
        intervals: list[list[str | None]] = [[s.start_time, s.end_time] for s in rd.sessions]
    else:
        intervals = [[start_hm, rd.departure_time]]

    events: list[dict[str, Any]] = [{"type": "start", "time": start_hm}]
    sorted_exits = sorted(rd.exits, key=lambda e: (e.start_time or "", e.id or 0))
    out_now = False
    ended_absent_rest = False
    remote_rest_hm: str | None = rd.remote_rest_from

    for ex in sorted_exits:
        ex_start = format_hm(ex.start_time, tz)
        ex_mode = str(getattr(ex, "after_exit_mode", "return") or "return").strip().lower()
        ex_will_ret = bool(getattr(ex, "will_return", True))
        ex_end = format_hm(ex.end_time, tz) if ex.end_time else None
        raw_ret = getattr(ex, "returned_at", None)
        ret_hm = format_hm(raw_ret, tz) if raw_ret else ex_end
        reason = getattr(ex, "reason_type", "business")
        comment = getattr(ex, "comment", "") or ""

        if ex_mode == "remote_rest":
            if intervals and intervals[-1][1] is None:
                intervals[-1][1] = ex_start
            remote_rest_hm = remote_rest_hm or ex_start
            events.append({"type": "remote_rest", "time": ex_start, "reason": reason, "comment": comment})
            continue

        if ex_mode == "absent_rest":
            if intervals and intervals[-1][1] is None:
                intervals[-1][1] = ex_start
            ended_absent_rest = True
            events.append({"type": "departure", "time": ex_start, "reason": reason, "comment": comment})
            continue

        # Standard returnable exit (ex_mode == "return" or ex_will_ret)
        if ex.end_time is None:
            # Currently out of office
            out_now = True
            target_idx = len(intervals) - 1
            for i in range(len(intervals) - 1, -1, -1):
                s_i, e_i = intervals[i]
                if e_i is None and (s_i or "") <= ex_start:
                    target_idx = i
                    break
            if intervals:
                s_i, e_i = intervals[target_idx]
                if e_i is None:
                    if s_i and ex_start >= s_i:
                        intervals[target_idx][1] = ex_start
                    else:
                        intervals.pop(target_idx)
            events.append({"type": "exit", "time": ex_start, "open": True, "reason": reason, "comment": comment})
            continue

        # Returned exit: split containing interval into (seg_start, ex_start) and (ret_hm, seg_end)
        eff_ret = ret_hm if (ret_hm and ret_hm >= ex_start) else ex_start
        split_idx: int | None = None
        for i, (seg_s, seg_e) in enumerate(intervals):
            if seg_s and seg_s <= ex_start and (seg_e is None or ex_start <= seg_e):
                split_idx = i
                break
        if split_idx is None and intervals:
            split_idx = len(intervals) - 1
        if split_idx is not None:
            seg_s, seg_e = intervals[split_idx]
            replacement: list[list[str | None]] = []
            if seg_s and ex_start >= seg_s:
                replacement.append([seg_s, ex_start])
            if seg_e is None or eff_ret <= seg_e:
                replacement.append([eff_ret, seg_e])
            intervals[split_idx : split_idx + 1] = replacement
        events.append({"type": "exit", "time": ex_start, "open": False, "reason": reason, "comment": comment})
        events.append({"type": "return", "time": eff_ret, "reason": reason, "comment": comment})

    # If split presence sessions exist without explicit office_exits, emit session boundaries
    if not sorted_exits and len(rd.sessions) > 1:
        for i, sess in enumerate(rd.sessions):
            if sess.end_time and i < len(rd.sessions) - 1:
                events.append({"type": "departure", "time": sess.end_time})
                events.append({"type": "return", "time": rd.sessions[i + 1].start_time})
            elif sess.end_time and i == len(rd.sessions) - 1:
                events.append({"type": "departure", "time": sess.end_time})
    elif rd.departure_time and not ended_absent_rest and not out_now:
        events.append({"type": "departure", "time": rd.departure_time})
    elif not out_now and not remote_rest_hm and not ended_absent_rest and (
        rd.work_date < eff_today
        or (rd.work_date == eff_today and eff_now_hm >= settings.work_end_str)
    ):
        if any(e["type"] == "return" for e in events) or sorted_exits:
            events.append({"type": "departure", "time": settings.work_end_str, "scheduled": True})

    # Format compact office intervals string
    fmt_parts: list[str] = []
    for s_i, e_i in intervals:
        if not s_i:
            continue
        if e_i:
            fmt_parts.append(f"{s_i}–{e_i}")
        elif out_now:
            continue
        elif rd.work_date < eff_today or (rd.work_date == eff_today and eff_now_hm >= settings.work_end_str):
            fmt_parts.append(f"{s_i}–{settings.work_end_str}")
        else:
            fmt_parts.append(f"{s_i}–...")
    intervals_display = "; ".join(fmt_parts)
    if out_now and intervals_display:
        intervals_display = f"{intervals_display}{out_sfx}"
    elif out_now:
        intervals_display = lbl_out.strip("()")
    if remote_rest_hm:
        rm_part = f"{remote_rest_hm}–{settings.work_end_str} (RM)"
        intervals_display = f"{intervals_display}; {rm_part}" if intervals_display else rm_part

    # Format human-readable step-by-step timeline
    tl_steps: list[str] = []
    has_dep = False
    has_rm = False
    for ev in events:
        et = ev["type"]
        tm = ev["time"]
        if et == "start":
            tl_steps.append(f"{lbl_start} {tm}")
        elif et == "exit":
            if ev.get("open"):
                tl_steps.append(f"{lbl_exit} {tm} {lbl_out}")
            else:
                tl_steps.append(f"{lbl_exit} {tm}")
        elif et == "return":
            tl_steps.append(f"{lbl_ret} {tm}")
        elif et == "remote_rest":
            has_rm = True
            tl_steps.append(f"{lbl_remote} {tm} {lbl_until} {settings.work_end_str}")
        elif et == "departure":
            has_dep = True
            tl_steps.append(f"{lbl_dep} {tm}")

    if not out_now and not has_dep and not has_rm and not ended_absent_rest:
        tl_steps.append(lbl_working)

    has_exit_return = bool(rd.exits) or len(rd.sessions) > 1
    return {
        "events": events,
        "office_intervals": [{"start": s_i, "end": e_i} for s_i, e_i in intervals if s_i],
        "intervals_display": intervals_display,
        "timeline_display": " → ".join(tl_steps),
        "has_exit_return": has_exit_return,
    }


def get_active_remote_window(rd: ResolvedDay, now_hm: str) -> str | None:
    """Return active partial remote interval 'HH:MM–HH:MM' covering now_hm, if any."""
    for lv in rd.partial_leaves:
        if (
            lv.event_type == "remote"
            and lv.start_time
            and lv.end_time
            and lv.start_time <= now_hm < lv.end_time
        ):
            return f"{lv.start_time}–{lv.end_time}"
    return None


def classify_presence_bucket(rd: ResolvedDay, now_hm: str) -> str:
    """Classify a resolved day into a live presence bucket for team/roster views."""
    if rd.open_exit is not None:
        return "out_now"
    if rd.status in ("present", "remote") and rd.departure_time:
        return "departed"
    if rd.status == "remote":
        return "remote"
    if rd.status == "present":
        if rd.remote_rest_from and now_hm >= rd.remote_rest_from:
            return "remote"
        if get_active_remote_window(rd, now_hm) is not None:
            return "remote"
        return "in_office"
    return "away"


class TimesheetService:
    """
    Движок презумпции присутствия, ручных правок администратора
    и генерации многостраничных Excel (.xlsx) и HTML (.html) отчётов.
    """

    def __init__(self, db: Database, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def _user_start_date(self, user: User | None) -> str | None:
        if user is None:
            return None
        if user.registered_date and len(user.registered_date) >= 10:
            return user.registered_date[:10]
        if user.created_at:
            try:
                return parse_iso_dt(user.created_at, self.settings.tz).date().isoformat()
            except Exception:
                if len(user.created_at) >= 10:
                    return user.created_at[:10]
        return None

    def resolve_day(
        self,
        user_id: int,
        work_date: str,
        ts: DailyTimesheet | None,
        exits: list[OfficeExit] | tuple[OfficeExit, ...],
        *,
        sessions: list[PresenceSession] | tuple[PresenceSession, ...] = (),
        partial_leaves: list[LeaveEvent] | tuple[LeaveEvent, ...] = (),
        extra_entries: list[ExtraHourEntry] | tuple[ExtraHourEntry, ...] = (),
        now_dt: datetime | None = None,
        legacy_departure_hm: str | None = None,
        user_start_date: str | None = None,
    ) -> ResolvedDay:
        d = date.fromisoformat(work_date)
        is_weekend = d.weekday() >= 5
        std_min = self.settings.standard_work_minutes
        exits_tuple = tuple(exits)
        sessions_tuple = tuple(sessions)
        partial_tuple = tuple(lv for lv in partial_leaves if getattr(lv, "day_scope", "full") != "full")
        extra_tuple = tuple(extra_entries)
        extra_min = sum(max(0, int(e.minutes or 0)) for e in extra_tuple)

        partial_ded_min = 0
        partial_rem_min = 0
        remote_rest_from: str | None = None
        partial_parts: list[str] = []
        for lv in partial_tuple:
            dur = max(0, int(lv.duration_minutes or 0))
            rng = f"{lv.start_time}–{lv.end_time}" if (lv.start_time and lv.end_time) else (
                f"{format_hours_str(dur)}h" if dur else ""
            )
            if lv.event_type == "remote":
                partial_rem_min = min(std_min, partial_rem_min + dur)
                if lv.day_scope == "rest_of_day" and lv.start_time:
                    remote_rest_from = lv.start_time
                partial_parts.append(f"remote {rng}".strip())
            else:
                partial_ded_min = min(std_min, partial_ded_min + dur)
                partial_parts.append(f"{lv.event_type} {rng}".strip())
        partial_display = "; ".join(p for p in partial_parts if p)

        open_exit = next((e for e in reversed(exits_tuple) if e.end_time is None), None)
        eff_now = now_dt or self.settings.now()
        today_str = eff_now.date().isoformat()
        now_hm = eff_now.strftime("%H:%M")
        is_future_day = work_date > today_str

        tz = self.settings.tz
        session_slices = tuple(
            SessionSlice(
                start_time=s.start_time,
                end_time=s.end_time,
                start_marked_by=s.start_marked_by,
                end_marked_by=s.end_marked_by,
            )
            for s in sessions_tuple
        )
        exit_slices = tuple(
            ExitSlice(
                is_deductible=bool(e.is_deductible),
                start_hm=format_hm(e.start_time, tz) if e.start_time else None,
                end_hm=format_hm(e.end_time, tz) if e.end_time else None,
                duration_minutes=e.duration_minutes,
            )
            for e in exits_tuple
        )

        if ts is None:
            # Без явных записей: не придумываем посещаемость ДО даты регистрации и НАПЕРЁД (в будущем)
            if (
                not exits_tuple
                and not sessions_tuple
                and not partial_tuple
                and not extra_tuple
                and legacy_departure_hm is None
            ):
                if is_future_day or (user_start_date and work_date < user_start_date):
                    return ResolvedDay(
                        user_id=user_id,
                        work_date=work_date,
                        status="no_data",
                        is_weekend=is_weekend,
                        is_default=True,
                        is_manual_override=False,
                        base_minutes=0,
                        deducted_minutes=0,
                        worked_minutes=0,
                        worked_minutes_override=None,
                        note="",
                        exits=(),
                        open_exit=None,
                        departure_time=None,
                        sessions=(),
                    )

            status = "day_off" if is_weekend else "present"
            base_min = 0 if (is_weekend or is_future_day) else std_min
            deducted = sum(
                max(0, e.duration_minutes or 0)
                for e in exits_tuple
                if e.is_deductible and e.duration_minutes is not None
            )
            sessions_worked = (
                compute_sessions_worked_minutes(
                    session_slices,
                    status=status,
                    std_minutes=std_min,
                    deducted_minutes=deducted,
                    work_end_hm=self.settings.work_end_str,
                    work_date=work_date,
                    today_date=today_str,
                    now_hm=now_hm,
                    exits=exit_slices,
                )
                if not is_future_day
                else None
            )
            if sessions_worked is not None:
                worked = max(0, sessions_worked - partial_ded_min)
            else:
                worked = max(0, base_min - deducted - partial_ded_min) if base_min > 0 else 0

            first_sess_arr = earliest_session_start(session_slices)
            return ResolvedDay(
                user_id=user_id,
                work_date=work_date,
                status=status,
                is_weekend=is_weekend,
                is_default=(deducted == 0 and not sessions_tuple and not partial_tuple and extra_min == 0),
                is_manual_override=False,
                base_minutes=base_min,
                deducted_minutes=deducted,
                worked_minutes=worked,
                worked_minutes_override=None,
                note="",
                exits=exits_tuple,
                open_exit=open_exit,
                arrival_mode="exact" if first_sess_arr else None,
                arrival_time=first_sess_arr,
                departure_time=legacy_departure_hm,
                sessions=sessions_tuple,
                extra_minutes=extra_min,
                extra_entries=extra_tuple,
                partial_leaves=partial_tuple,
                partial_leave_minutes=partial_ded_min,
                partial_remote_minutes=partial_rem_min,
                partial_leave_display=partial_display,
                remote_rest_from=remote_rest_from,
            )

        status = ts.status
        # На будущие даты (например, запланированная удалёнка) не засчитываем рабочие часы наперёд
        base_min = std_min if (status in ("present", "remote") and not is_future_day) else 0
        deducted = max(0, ts.deducted_minutes)
        if ts.worked_minutes_override is not None:
            worked = max(0, ts.worked_minutes_override)
        elif not is_future_day:
            sessions_worked = compute_sessions_worked_minutes(
                session_slices,
                status=status,
                std_minutes=std_min,
                deducted_minutes=deducted,
                work_end_hm=self.settings.work_end_str,
                work_date=work_date,
                today_date=today_str,
                now_hm=now_hm,
                exits=exit_slices,
                worked_minutes_override=ts.worked_minutes_override,
                is_manual_override=ts.is_manual_override,
            )
            if sessions_worked is not None:
                worked = max(0, sessions_worked - partial_ded_min)
            elif status in ("present", "remote"):
                worked = max(0, base_min - deducted - partial_ded_min)
            else:
                worked = 0
        else:
            worked = 0

        eff_arrival_time = ts.arrival_time or earliest_session_start(session_slices)
        eff_arrival_mode = ts.arrival_mode or ("exact" if eff_arrival_time else None)
        return ResolvedDay(
            user_id=user_id,
            work_date=work_date,
            status=status,
            is_weekend=is_weekend,
            is_default=False,
            is_manual_override=ts.is_manual_override,
            base_minutes=base_min,
            deducted_minutes=deducted,
            worked_minutes=worked,
            worked_minutes_override=ts.worked_minutes_override,
            note=ts.note,
            exits=exits_tuple,
            open_exit=open_exit,
            arrival_mode=eff_arrival_mode,
            arrival_time=eff_arrival_time,
            arrival_time_end=ts.arrival_time_end,
            arrival_marked_by=ts.arrival_marked_by,
            arrival_marked_by_id=ts.arrival_marked_by_id,
            departure_time=ts.departure_time or legacy_departure_hm,
            departure_marked_by=ts.departure_marked_by if ts.departure_time else None,
            departure_marked_by_id=ts.departure_marked_by_id if ts.departure_time else None,
            sessions=sessions_tuple,
            extra_minutes=extra_min,
            extra_entries=extra_tuple,
            partial_leaves=partial_tuple,
            partial_leave_minutes=partial_ded_min,
            partial_remote_minutes=partial_rem_min,
            partial_leave_display=partial_display,
            remote_rest_from=remote_rest_from,
            checkin_status=ts.checkin_status,
            expected_arrival_time=ts.expected_arrival_time,
        )

    async def resolve_period(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> tuple[
        list[User],
        list[str],
        dict[int, dict[str, ResolvedDay]],
        list[LeaveEvent],
        list[OfficeExit],
    ]:
        dates = iter_iso_dates(start_date, end_date)
        if user_id is not None:
            u = await self.db.get_user_by_id(user_id)
            users = [u] if u is not None else []
        else:
            users = await self.db.list_users()

        timesheets = await self.db.get_timesheets_range(start_date, end_date, user_id=user_id)
        exits = await self.db.get_office_exits_range(start_date, end_date, user_id=user_id)
        leaves = await self.db.get_leave_events_range(start_date, end_date, user_id=user_id)
        extra_hours = await self.db.get_extra_hours_range(start_date, end_date, user_id=user_id)
        sessions_all = await self.db.get_presence_sessions_range(start_date, end_date, user_id=user_id)
        work_days = await self.db.get_work_days_range(start_date, end_date)

        ts_map: dict[tuple[int, str], DailyTimesheet] = {
            (row.user_id, row.work_date): row for row in timesheets
        }
        exits_map: dict[tuple[int, str], list[OfficeExit]] = defaultdict(list)
        for ex in exits:
            exits_map[(ex.user_id, ex.work_date)].append(ex)

        partial_leaves_map: dict[tuple[int, str], list[LeaveEvent]] = defaultdict(list)
        for lv in leaves:
            if getattr(lv, "day_scope", "full") != "full":
                lv_start = max(lv.start_date, start_date)
                lv_end = min(lv.end_date, end_date)
                for d_str in iter_iso_dates(lv_start, lv_end):
                    partial_leaves_map[(lv.user_id, d_str)].append(lv)

        extra_map: dict[tuple[int, str], list[ExtraHourEntry]] = defaultdict(list)
        for eh in extra_hours:
            extra_map[(eh.user_id, eh.work_date)].append(eh)

        sessions_map: dict[tuple[int, str], list[PresenceSession]] = defaultdict(list)
        for sess in sessions_all:
            sessions_map[(sess.user_id, sess.work_date)].append(sess)

        tz = self.settings.tz
        legacy_dep_map: dict[tuple[int, str], str] = {}
        for wd in work_days:
            if wd.end_time and (user_id is None or wd.user_id == user_id):
                hm = format_hm(wd.end_time, tz)
                if hm and hm != "—":
                    legacy_dep_map[(wd.user_id, wd.work_date)] = hm

        matrix: dict[int, dict[str, ResolvedDay]] = {}
        now_dt = self.settings.now()
        for u in users:
            u_start = self._user_start_date(u)
            row_map: dict[str, ResolvedDay] = {}
            for d_str in dates:
                row_map[d_str] = self.resolve_day(
                    u.id,
                    d_str,
                    ts_map.get((u.id, d_str)),
                    exits_map.get((u.id, d_str), []),
                    sessions=sessions_map.get((u.id, d_str), []),
                    partial_leaves=partial_leaves_map.get((u.id, d_str), []),
                    extra_entries=extra_map.get((u.id, d_str), []),
                    now_dt=now_dt,
                    legacy_departure_hm=legacy_dep_map.get((u.id, d_str)),
                    user_start_date=u_start,
                )
            matrix[u.id] = row_map

        return users, dates, matrix, leaves, exits

    async def resolve_user_day(self, user_id: int, work_date: str) -> ResolvedDay:
        user = await self.db.get_user_by_id(user_id)
        ts = await self.db.get_timesheet(user_id, work_date)
        exits = await self.db.get_office_exits_range(work_date, work_date, user_id=user_id)
        leaves = await self.db.get_leave_events_range(work_date, work_date, user_id=user_id)
        extra_entries = await self.db.get_extra_hours_range(work_date, work_date, user_id=user_id)
        sessions = await self.db.get_presence_sessions(user_id, work_date)
        wd = await self.db.get_work_day(user_id, work_date)
        legacy_dep: str | None = None
        if wd is not None and wd.end_time:
            hm = format_hm(wd.end_time, self.settings.tz)
            if hm and hm != "—":
                legacy_dep = hm
        return self.resolve_day(
            user_id,
            work_date,
            ts,
            exits,
            sessions=sessions,
            partial_leaves=[lv for lv in leaves if getattr(lv, "day_scope", "full") != "full"],
            extra_entries=extra_entries,
            now_dt=self.settings.now(),
            legacy_departure_hm=legacy_dep,
            user_start_date=self._user_start_date(user),
        )

    def compute_department_breakdown(
        self,
        users: list[User],
        dates: list[str],
        matrix: dict[int, dict[str, ResolvedDay]],
        catalog: list[dict[str, Any]],
        *,
        lang: str = "ro",
        ref_date: str | None = None,
    ) -> list[dict[str, Any]]:
        """Считает статистику по отделам: численность, статусы на дату, часы и Extra."""
        return compute_department_breakdown(
            users,
            dates,
            matrix,
            catalog,
            lang=lang,
            ref_date=ref_date or (dates[-1] if dates else self.settings.today_str()),
        )

    async def generate_html_report(
        self,
        start_date: str,
        end_date: str,
        *,
        report_format: str = "detailed",
    ) -> bytes:
        """Генерирует автономный интерактивный многостраничный HTML-отчёт строго на румынском языке."""
        from services.html_report import build_romanian_html_report

        users, dates, matrix, leaves, exits = await self.resolve_period(start_date, end_date)
        return build_romanian_html_report(
            start_date=start_date,
            end_date=end_date,
            users=users,
            dates=dates,
            matrix=matrix,
            leaves=leaves,
            exits=exits,
            settings=self.settings,
            report_format=report_format,
            now=self.settings.now(),
        )

    # ------------------------------------------------------------------
    # Текстовые сводки для Telegram
    # ------------------------------------------------------------------

    async def build_user_today_summary(self, user: User, *, lang: str | None = None) -> str:
        lc = normalize_lang(lang or user.language)
        today_str = self.settings.today_str()
        resolved = await self.resolve_user_day(user.id, today_str)
        upcoming = await self.db.list_user_leave_events(user.id, from_date=today_str, limit=5)

        std_hours_str = format_hours_str(self.settings.standard_work_minutes)
        worked_hours_str = format_hours_str(resolved.worked_minutes)
        default_hint = (
            t("summary_default_hint", lc)
            if resolved.is_default and resolved.status == "present"
            else ""
        )
        deducted_line = (
            t(
                "summary_deducted_line",
                lc,
                deducted=format_duration_loc(resolved.deducted_minutes, lc),
            )
            if resolved.deducted_minutes > 0
            else ""
        )

        lines = [
            t("summary_presumption_header", lc, date=format_date_dmy(today_str)),
            "",
            t(
                "summary_presumption_body",
                lc,
                full_name=html.escape(user.full_name),
                status_label=effective_status_label(resolved, lc),
                default_hint=default_hint,
                worked_hours=worked_hours_str,
                std_hours=std_hours_str,
                deducted_line=deducted_line,
            ),
        ]

        if resolved.arrival_display:
            if resolved.arrival_marked_by == "admin":
                src = " (админ)" if lc == "ru" else " (admin)"
            elif resolved.arrival_marked_by == "auto":
                src = " (авто)" if lc == "ru" else " (auto)"
            else:
                src = ""
            if lc == "ro":
                lines.append(f"🕘 Sosire la oficiu: <b>{resolved.arrival_display}</b>{src}")
            elif lc == "en":
                lines.append(f"🕘 Workplace arrival: <b>{resolved.arrival_display}</b>{src}")
            else:
                lines.append(f"🕘 Приход на работу: <b>{resolved.arrival_display}</b>{src}")

        if resolved.checkin_status == "late" and resolved.expected_arrival_time:
            if lc == "ro":
                lines.append(f"⏰ Sosire estimată: <b>~{resolved.expected_arrival_time}</b>")
            elif lc == "en":
                lines.append(f"⏰ Estimated arrival: <b>~{resolved.expected_arrival_time}</b>")
            else:
                lines.append(f"⏰ Ожидаемое время прибытия: <b>~{resolved.expected_arrival_time}</b>")

        if resolved.departure_time:
            dep_tag = ""
            if resolved.departure_marked_by == "admin":
                dep_tag = " (админ)" if lc == "ru" else " (admin)"
            elif resolved.departure_marked_by == "auto":
                dep_tag = " (авто)" if lc == "ru" else " (auto)"
            if lc == "ro":
                lines.append(f"🏁 Plecare de la serviciu: <b>{resolved.departure_time}</b>{dep_tag}")
            elif lc == "en":
                lines.append(f"🏁 Left workplace: <b>{resolved.departure_time}</b>{dep_tag}")
            else:
                lines.append(f"🏁 Уход с работы: <b>{resolved.departure_time}</b>{dep_tag}")

        tl = build_workday_timeline(resolved, self.settings, today_str=today_str, lang=lc)
        if tl["has_exit_return"] and tl["timeline_display"]:
            if lc == "ro":
                lines.append(f"🕒 Cronologie: <b>{html.escape(tl['timeline_display'])}</b>")
            elif lc == "en":
                lines.append(f"🕒 Timeline: <b>{html.escape(tl['timeline_display'])}</b>")
            else:
                lines.append(f"🕒 Хронология: <b>{html.escape(tl['timeline_display'])}</b>")
        elif resolved.sessions_display and (resolved.has_multiple_sessions or resolved.departure_time):
            if lc == "ro":
                lines.append(f"🕒 Intervale în oficiu: <b>{resolved.sessions_display}</b>")
            elif lc == "en":
                lines.append(f"🕒 Office intervals: <b>{resolved.sessions_display}</b>")
            else:
                lines.append(f"🕒 Интервалы в офисе: <b>{resolved.sessions_display}</b>")

        if resolved.partial_leave_display:
            if lc == "ro":
                lines.append(f"⏱ Parte de zi: <b>{html.escape(resolved.partial_leave_display)}</b>")
            elif lc == "en":
                lines.append(f"⏱ Partial day: <b>{html.escape(resolved.partial_leave_display)}</b>")
            else:
                lines.append(f"⏱ Часть дня: <b>{html.escape(resolved.partial_leave_display)}</b>")

        if resolved.extra_minutes > 0:
            ex_h = format_hours_str(resolved.extra_minutes)
            if lc == "ro":
                lines.append(f"⭐ Extra / Ore suplimentare: <b>+{ex_h} h</b>")
            elif lc == "en":
                lines.append(f"⭐ Extra / Overtime: <b>+{ex_h} h</b>")
            else:
                lines.append(f"⭐ Доп. часы (Extra): <b>+{ex_h} ч</b>")

        if resolved.note:
            lines.append(f"💬 {html.escape(resolved.note)}")

        if resolved.exits:
            lines.append(t("summary_exits_heading", lc))
            tz = self.settings.tz
            now_dt = self.settings.now()
            for ex in resolved.exits:
                s_hm = format_hm(ex.start_time, tz)
                icon = "💼" if ex.reason_type == "business" else "👤"
                if ex.end_time is None:
                    elapsed = max(0, calc_minutes(parse_iso_dt(ex.start_time, tz), now_dt))
                    tail = f"{s_hm} – {t('end_now', lc)} (~{format_duration_loc(elapsed, lc)})"
                else:
                    e_hm = format_hm(ex.end_time, tz)
                    dur = format_duration_loc(ex.duration_minutes or 0, lc)
                    tail = f"{s_hm} – {e_hm} ({dur})"
                tag = "−" if ex.is_deductible else "0h"
                note_part = f" · {html.escape(ex.comment)}" if ex.comment else ""
                lines.append(f"• {icon} [{tag}] {tail}{note_part}")

        if upcoming:
            lines.append(t("summary_upcoming_leaves", lc))
            for ev in upcoming:
                ev_title = t(f"leave_title_{ev.event_type}", lc)
                d_label = (
                    format_date_dmy(ev.start_date)
                    if ev.start_date == ev.end_date
                    else f"{format_date_dmy(ev.start_date)} – {format_date_dmy(ev.end_date)}"
                )
                lines.append(f"• {ev_title}: <b>{d_label}</b>")

        return "\n".join(lines)

    async def build_live_status_text(self, *, lang: str = DEFAULT_LANGUAGE) -> str:
        lc = normalize_lang(lang)
        now = self.settings.now()
        today_str = now.date().isoformat()
        users, _, matrix, _, _ = await self.resolve_period(today_str, today_str)
        if not users:
            return t("live_no_users", lc)

        ac_cfg = await self.db.get_auto_clear_settings()
        unit_h = "ч" if lc == "ru" else "h"
        auto_lbl = "авто" if lc == "ru" else "auto"
        groups: dict[str, list[str]] = {
            "present": [],
            "late": [],
            "remote": [],
            "out_now": [],
            "departed": [],
            "concediu": [],
            "medical": [],
            "other": [],
        }

        for u in users:
            rd = matrix[u.id][today_str]
            name = html.escape(u.full_name)
            hrs = format_hours_str(rd.worked_minutes)
            tl = build_workday_timeline(
                rd, self.settings, today_str=today_str, now_hm=now.strftime("%H:%M"), lang=lc
            )
            arr_auto_sfx = f" ({auto_lbl})" if rd.arrival_marked_by == "auto" else ""
            if tl["has_exit_return"] and tl["intervals_display"]:
                arr_tag = f" · 🕒 {tl['intervals_display']}"
            else:
                arr_tag = f" · 🕘 {rd.arrival_display}{arr_auto_sfx}" if rd.arrival_display else ""
            if rd.open_exit is not None:
                s_hm = format_hm(rd.open_exit.start_time, self.settings.tz)
                icon = "💼" if rd.open_exit.reason_type == "business" else "👤"
                note = f" ({html.escape(rd.open_exit.comment)})" if rd.open_exit.comment else ""
                groups["out_now"].append(f"• {name} — {icon} {s_hm}{note}")
            elif rd.status in ("present", "remote") and rd.departure_time:
                dep_tag = ""
                if rd.departure_marked_by == "auto":
                    dep_tag = " (авто)" if lc == "ru" else " (auto)"
                elif rd.departure_marked_by == "admin":
                    dep_tag = " (админ)" if lc == "ru" else " (admin)"
                groups["departed"].append(f"• {name} — 🏁 {rd.departure_time}{dep_tag}{arr_tag}")
            elif rd.status == "present" and rd.checkin_status == "late":
                eta_part = f" (~{rd.expected_arrival_time})" if rd.expected_arrival_time else ""
                act_part = f" · 🕘 {rd.arrival_display}" if rd.arrival_display and rd.arrival_display != rd.expected_arrival_time else ""
                groups["late"].append(f"• {name} — {hrs} {unit_h}{eta_part}{act_part}")
            elif rd.status == "present":
                ded = f" (−{format_hours_str(rd.deducted_minutes)} {unit_h})" if rd.deducted_minutes else ""
                groups["present"].append(f"• {name} — {hrs} {unit_h}{ded}{arr_tag}")
            elif rd.status == "remote":
                ded = f" (−{format_hours_str(rd.deducted_minutes)} {unit_h})" if rd.deducted_minutes else ""
                groups["remote"].append(f"• {name} — {hrs} {unit_h}{ded}{arr_tag}")
            elif rd.status == "concediu":
                groups["concediu"].append(f"• {name}")
            elif rd.status == "medical":
                groups["medical"].append(f"• {name}")
            else:
                groups["other"].append(f"• {name} — {ts_status_label(rd.status, lc)}")

        std_h = format_hours_str(self.settings.standard_work_minutes)
        ac_time = str(ac_cfg.get("time") or "22:00")
        ac_on = bool(ac_cfg.get("enabled", True))
        if lc == "ro":
            title_line = f"👀 <b>Status live ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            ac_info = f"⏰ Auto-eliberare: {ac_time} ({'Activ' if ac_on else 'Oprit'})"
            sub_line = f"<i>Prezumția prezenței: {std_h} h/zi · {ac_info}</i>"
            sec_labels = {
                "present": "🏢 Prezent acum",
                "late": "⏰ Întârzie puțin",
                "remote": "🏠 Lucru la distanță",
                "out_now": "🚪 Plecați din oficiu acum",
                "departed": "🏁 Plecați (zi încheiată)",
                "concediu": "🏖 Concediu",
                "medical": "🏥 Concediu medical",
                "other": "📅 Altele / Zi liberă",
            }
        elif lc == "en":
            title_line = f"👀 <b>Live Status ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            ac_info = f"⏰ Auto-clear: {ac_time} ({'ON' if ac_on else 'OFF'})"
            sub_line = f"<i>Presumption of presence: {std_h} h/day · {ac_info}</i>"
            sec_labels = {
                "present": "🏢 Currently Present",
                "late": "⏰ Running Late",
                "remote": "🏠 Remote Work",
                "out_now": "🚪 Currently Stepped Out",
                "departed": "🏁 Departed (day finished)",
                "concediu": "🏖 Vacation",
                "medical": "🏥 Sick Leave",
                "other": "📅 Other / Day Off",
            }
        else:
            title_line = f"👀 <b>Текущий статус ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            ac_info = f"⏰ Авто-сброс: {ac_time} ({'Вкл' if ac_on else 'Выкл'})"
            sub_line = f"<i>Презумпция присутствия: {std_h} ч/день · {ac_info}</i>"
            sec_labels = {
                "present": "🏢 Присутствуют сейчас",
                "late": "⏰ Немного опаздывают",
                "remote": "🏠 Удалённая работа",
                "out_now": "🚪 Вышли из офиса сейчас",
                "departed": "🏁 Ушли / Завершили день",
                "concediu": "🏖 Отпуск",
                "medical": "🏥 Больничный",
                "other": "📅 Прочие / Выходной",
            }

        lines = [title_line, sub_line, ""]
        for key in ("present", "late", "remote", "out_now", "departed", "concediu", "medical", "other"):
            items = groups[key]
            if not items:
                continue
            lines.append(f"<b>{sec_labels[key]} ({len(items)}):</b>")
            lines.extend(items)
            lines.append("")

        return "\n".join(lines).strip()

    async def build_team_presence_text(
        self,
        *,
        lang: str = DEFAULT_LANGUAGE,
        filter_mode: str = "all",
        html_format: bool = True,
        now_dt: datetime | None = None,
    ) -> tuple[str, dict[str, int]]:
        """Build an employee-safe team presence summary (who is in office vs remote)."""
        lc = normalize_lang(lang)
        eff_filter = filter_mode if filter_mode in ("all", "office", "remote") else "all"
        now = now_dt or self.settings.now()
        today_str = now.date().isoformat()
        now_hm = now.strftime("%H:%M")

        users, _, matrix, _, _ = await self.resolve_period(today_str, today_str)
        counts = {
            "in_office": 0,
            "remote": 0,
            "out_now": 0,
            "departed": 0,
            "away": 0,
            "active_total": 0,
            "total": len(users),
        }
        if not users:
            return t("live_no_users", lc), counts

        org_catalog = await self.db.get_org_catalog()

        def esc(val: str) -> str:
            return html.escape(val) if html_format else val

        def b(val: str) -> str:
            return f"<b>{val}</b>" if html_format else val

        def it(val: str) -> str:
            return f"<i>{val}</i>" if html_format else val

        groups: dict[str, list[tuple[str, str]]] = {
            "in_office": [],
            "remote": [],
            "out_now": [],
            "departed": [],
            "away": [],
        }

        for u in users:
            rd = matrix[u.id][today_str]
            bucket = classify_presence_bucket(rd, now_hm)
            counts[bucket] += 1
            if bucket in ("in_office", "remote", "out_now"):
                counts["active_total"] += 1

            name = esc(u.full_name)
            dept_short = get_department_label(org_catalog, u.department_key, lc, short=True)
            dept_tag = f" ({esc(dept_short)})" if dept_short else ""
            active_rem_win = get_active_remote_window(rd, now_hm)

            if bucket == "in_office":
                details: list[str] = []
                if rd.checkin_status == "late":
                    eta_txt = f" (~{rd.expected_arrival_time})" if rd.expected_arrival_time else ""
                    if lc == "ro":
                        details.append(f"⏰ întârzie{eta_txt}")
                    elif lc == "en":
                        details.append(f"⏰ late{eta_txt}")
                    else:
                        details.append(f"⏰ опаздывает{eta_txt}")
                elif rd.arrival_time:
                    if lc == "ro":
                        details.append(f"de la {rd.arrival_time}")
                    elif lc == "en":
                        details.append(f"since {rd.arrival_time}")
                    else:
                        details.append(f"с {rd.arrival_time}")
                if rd.remote_rest_from and now_hm < rd.remote_rest_from:
                    if lc == "ro":
                        details.append(f"remote de la {rd.remote_rest_from}")
                    elif lc == "en":
                        details.append(f"remote from {rd.remote_rest_from}")
                    else:
                        details.append(f"с {rd.remote_rest_from} удалённо")
                tail = f" — {', '.join(details)}" if details else ""
                line = f"• {name}{dept_tag}{tail}"
            elif bucket == "remote":
                detail = ""
                if rd.remote_rest_from and now_hm >= rd.remote_rest_from:
                    if lc == "ro":
                        detail = f"remote de la {rd.remote_rest_from}"
                    elif lc == "en":
                        detail = f"remote from {rd.remote_rest_from}"
                    else:
                        detail = f"удалённо с {rd.remote_rest_from}"
                elif active_rem_win:
                    detail = active_rem_win
                elif rd.arrival_time:
                    if lc == "ro":
                        detail = f"de la {rd.arrival_time}"
                    elif lc == "en":
                        detail = f"since {rd.arrival_time}"
                    else:
                        detail = f"с {rd.arrival_time}"
                tail = f" — {detail}" if detail else ""
                line = f"• {name}{dept_tag}{tail}"
            elif bucket == "out_now":
                assert rd.open_exit is not None
                out_hm = format_hm(rd.open_exit.start_time, self.settings.tz)
                if lc == "ro":
                    out_lbl = f"ieșit la {out_hm}"
                elif lc == "en":
                    out_lbl = f"stepped out at {out_hm}"
                else:
                    out_lbl = f"вышел в {out_hm}"
                line = f"• {name}{dept_tag} — {out_lbl}"
            elif bucket == "departed":
                if lc == "ro":
                    dep_lbl = f"până la {rd.departure_time}"
                elif lc == "en":
                    dep_lbl = f"until {rd.departure_time}"
                else:
                    dep_lbl = f"до {rd.departure_time}"
                line = f"• {name}{dept_tag} — {dep_lbl}"
            else:
                line = f"• {name}{dept_tag} — {esc(ts_status_label(rd.status, lc))}"

            groups[bucket].append((u.full_name.lower(), line))

        for key in groups:
            groups[key].sort(key=lambda item: item[0])

        dmy = format_date_dmy(today_str)
        if lc == "ro":
            title_line = f"👥 {b(f'Echipa acum ({dmy}, {now_hm})')}"
            sum_parts = [f"🏢 La birou: {counts['in_office']}", f"🏠 Remote: {counts['remote']}"]
            if counts["out_now"] > 0:
                sum_parts.append(f"🚪 Ieșiți: {counts['out_now']}")
            sum_parts.append(f"Total: {counts['total']}")
            sec_labels = {
                "in_office": "🏢 La birou",
                "remote": "🏠 Lucrează la distanță (Remote)",
                "out_now": "🚪 Ieșiți din oficiu acum",
                "departed": "🏁 Zi încheiată",
                "away": "📅 Absenți / Concediu / Liber",
            }
            empty_office = "Nimeni nu este marcat la birou acum."
            empty_remote = "Nimeni nu lucrează la distanță acum."
        elif lc == "en":
            title_line = f"👥 {b(f'Team Right Now ({dmy}, {now_hm})')}"
            sum_parts = [f"🏢 In office: {counts['in_office']}", f"🏠 Remote: {counts['remote']}"]
            if counts["out_now"] > 0:
                sum_parts.append(f"🚪 Out: {counts['out_now']}")
            sum_parts.append(f"Total: {counts['total']}")
            sec_labels = {
                "in_office": "🏢 In Office",
                "remote": "🏠 Working Remotely (Remote)",
                "out_now": "🚪 Stepped Out Now",
                "departed": "🏁 Finished for Today",
                "away": "📅 Away / Leave / Day Off",
            }
            empty_office = "No one is currently in the office."
            empty_remote = "No one is currently working remotely."
        else:
            title_line = f"👥 {b(f'Сотрудники сейчас ({dmy}, {now_hm})')}"
            sum_parts = [f"🏢 В офисе: {counts['in_office']}", f"🏠 Удалённо: {counts['remote']}"]
            if counts["out_now"] > 0:
                sum_parts.append(f"🚪 Вышли: {counts['out_now']}")
            sum_parts.append(f"Всего: {counts['total']}")
            sec_labels = {
                "in_office": "🏢 В офисе (на месте)",
                "remote": "🏠 Удалённо (Remote)",
                "out_now": "🚪 Вышли из офиса",
                "departed": "🏁 Завершили рабочий день",
                "away": "📅 Отсутствуют / Отпуск / Выходной",
            }
            empty_office = "Сейчас в офисе никого нет."
            empty_remote = "Сейчас никто не работает удалённо."

        lines = [title_line, it(" · ".join(sum_parts)), ""]
        if eff_filter == "office":
            items = [ln for _, ln in groups["in_office"]]
            lines.append(b(f"{sec_labels['in_office']} ({len(items)}):"))
            lines.extend(items if items else [it(empty_office)])
        elif eff_filter == "remote":
            items = [ln for _, ln in groups["remote"]]
            lines.append(b(f"{sec_labels['remote']} ({len(items)}):"))
            lines.extend(items if items else [it(empty_remote)])
        else:
            for key in ("in_office", "remote", "out_now", "departed", "away"):
                items = [ln for _, ln in groups[key]]
                if key in ("out_now", "departed", "away") and not items:
                    continue
                lines.append(b(f"{sec_labels[key]} ({len(items)}):"))
                if items:
                    lines.extend(items)
                else:
                    lines.append(it(empty_office if key == "in_office" else empty_remote))
                lines.append("")

        return "\n".join(lines).strip(), counts

    # ------------------------------------------------------------------
    # Excel Format 1: Краткий отчет (Табель / Pontaj для печати и подписи)
    # ------------------------------------------------------------------

    def _build_excel_palette(self) -> dict[str, Any]:
        thin = Side(style="thin", color="CBD5E1")
        return {
            "title_font": Font(name="Calibri", size=14, bold=True, color="1F2937"),
            "sub_font": Font(name="Calibri", size=10, italic=True, color="4B5563"),
            "head_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
            "body_font": Font(name="Calibri", size=10, color="111827"),
            "bold_font": Font(name="Calibri", size=10, bold=True, color="111827"),
            "head_fill": PatternFill("solid", fgColor="1E293B"),
            "dark_head_fill": PatternFill("solid", fgColor="0F172A"),
            "wknd_head_fill": PatternFill("solid", fgColor="475569"),
            "deduct_fill": PatternFill("solid", fgColor="FFF7ED"),
            "remote_fill": PatternFill("solid", fgColor="E0F2FE"),
            "leave_fill": PatternFill("solid", fgColor="FEF3C7"),
            "late_fill": PatternFill("solid", fgColor="FEF3C7"),
            "late_font": Font(name="Calibri", size=10, bold=True, color="B45309"),
            "med_fill": PatternFill("solid", fgColor="FFE4E6"),
            "wknd_fill": PatternFill("solid", fgColor="F3F4F6"),
            "no_data_fill": PatternFill("solid", fgColor="F8FAFC"),
            "zebra_fill": PatternFill("solid", fgColor="F8FAFC"),
            "status_fills": {
                "present": PatternFill("solid", fgColor="ECFDF5"),
                "remote": PatternFill("solid", fgColor="E0F2FE"),
                "concediu": PatternFill("solid", fgColor="FEF3C7"),
                "medical": PatternFill("solid", fgColor="FFE4E6"),
                "absent": PatternFill("solid", fgColor="FEE2E2"),
                "day_off": PatternFill("solid", fgColor="F3F4F6"),
                "no_data": PatternFill("solid", fgColor="F8FAFC"),
            },
            "status_fonts": {
                "present": Font(name="Calibri", size=10, bold=True, color="065F46"),
                "remote": Font(name="Calibri", size=10, bold=True, color="0369A1"),
                "concediu": Font(name="Calibri", size=10, bold=True, color="92400E"),
                "medical": Font(name="Calibri", size=10, bold=True, color="9F1239"),
                "absent": Font(name="Calibri", size=10, bold=True, color="991B1B"),
                "day_off": Font(name="Calibri", size=9, color="9CA3AF"),
                "no_data": Font(name="Calibri", size=9, color="CBD5E1"),
            },
            "border": Border(left=thin, right=thin, top=thin, bottom=thin),
            "align_center": Alignment(horizontal="center", vertical="center", wrap_text=True),
            "align_left": Alignment(horizontal="left", vertical="center", wrap_text=True),
        }

    def _populate_brief_month_sheet(
        self,
        ws: Any,
        *,
        users: list[User],
        dates: list[str],
        matrix: dict[int, dict[str, ResolvedDay]],
        period_label: str,
        lc: str,
        pal: dict[str, Any],
        today_str: str,
        now_hm: str,
    ) -> None:
        wd_names = WEEKDAYS_SHORT[lc]
        compact = len(dates) > 7
        summary_cols = [
            (ts_status_label("present", lc), "present"),
            (ts_status_label("remote", lc), "remote"),
            (ts_status_label("concediu", lc), "concediu"),
            (ts_status_label("medical", lc), "medical"),
            ("Total zile" if lc == "ro" else ("Раб. дн." if lc == "ru" else "Work days"), "work_total"),
            ("Semnătura" if lc == "ro" else ("Подпись" if lc == "ru" else "Signature"), "signature"),
        ]
        total_cols = 2 + len(dates) + len(summary_cols)
        last_col_letter = get_column_letter(total_cols)

        title_str = (
            "TABEL DE PONTAJ (RAPORT SCURT)"
            if lc == "ro"
            else ("ТАБЕЛЬ УЧЁТА РАБОЧЕГО ВРЕМЕНИ (КРАТКИЙ)" if lc == "ru" else "ATTENDANCE TIMESHEET (BRIEF)")
        )
        ws.merge_cells(f"A1:{last_col_letter}1")
        ws["A1"] = f"{title_str} · {period_label}"
        ws["A1"].font = pal["title_font"]
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[1].height = 24

        std_h_str = format_hours_str(self.settings.standard_work_minutes)
        legend_items = ", ".join(
            f"{ts_status_code(st, lc)} = {ts_status_label(st, lc)}"
            for st in ("present", "remote", "concediu", "medical", "day_off", "absent")
        )
        ws.merge_cells(f"A2:{last_col_letter}2")
        if lc == "ro":
            ws["A2"] = (
                f"Normă: {std_h_str} h/zi · {legend_items} · — = fără date (înainte de înregistrare / viitor) "
                "(* = deducere personală)"
            )
        elif lc == "en":
            ws["A2"] = (
                f"Norm: {std_h_str} h/day · {legend_items} · — = no data (pre-registration / future) "
                "(* = personal deduction)"
            )
        else:
            ws["A2"] = (
                f"Норма: {std_h_str} ч/день · {legend_items} · — = нет данных (до регистрации / будущее) "
                "(* = личный вычет)"
            )
        ws["A2"].font = pal["sub_font"]
        ws.row_dimensions[2].height = 17

        header_row = 4
        ws.cell(row=header_row, column=1, value="№")
        ws.cell(
            row=header_row,
            column=2,
            value="Angajat (Nume, Prenume)" if lc == "ro" else ("Сотрудник (ФИО)" if lc == "ru" else "Employee"),
        )
        for idx, d_str in enumerate(dates, start=3):
            dt_obj = date.fromisoformat(d_str)
            wd_str = wd_names[dt_obj.weekday()]
            label = f"{dt_obj.strftime('%d')}\n{wd_str}" if compact else f"{dt_obj.strftime('%d.%m')}\n{wd_str}"
            c = ws.cell(row=header_row, column=idx, value=label)
            c.fill = pal["wknd_head_fill"] if dt_obj.weekday() >= 5 else pal["head_fill"]

        sum_start_col = 3 + len(dates)
        for offset, (col_title, _) in enumerate(summary_cols):
            ws.cell(row=header_row, column=sum_start_col + offset, value=col_title)

        ws.row_dimensions[header_row].height = 28
        for col_i in range(1, total_cols + 1):
            cell = ws.cell(row=header_row, column=col_i)
            cell.font = pal["head_font"]
            if cell.fill.fill_type is None:
                cell.fill = pal["head_fill"]
            cell.alignment = pal["align_center"]
            cell.border = pal["border"]

        unit_h = "ч" if lc == "ru" else "h"
        adm_short = "админ" if lc == "ru" else "admin"
        has_any_arrival = False
        has_range_arrival = False

        if not users:
            empty_row = header_row + 1
            ws.merge_cells(f"A{empty_row}:{last_col_letter}{empty_row}")
            c_empty = ws.cell(
                row=empty_row,
                column=1,
                value=(
                    "Nu există date înregistrate pentru această perioadă."
                    if lc == "ro"
                    else (
                        "Нет данных за выбранный период."
                        if lc == "ru"
                        else "No recorded data for this period."
                    )
                ),
            )
            c_empty.font = pal["sub_font"]
            c_empty.alignment = pal["align_center"]
            ws.row_dimensions[empty_row].height = 26

        for row_num, u in enumerate(users, start=1):
            r_idx = header_row + row_num
            row_has_extra = False

            c_no = ws.cell(row=r_idx, column=1, value=row_num)
            c_no.font = pal["body_font"]
            c_no.alignment = pal["align_center"]
            c_no.border = pal["border"]

            c_name = ws.cell(row=r_idx, column=2, value=u.full_name)
            c_name.font = pal["bold_font"]
            c_name.alignment = pal["align_left"]
            c_name.border = pal["border"]

            counts = defaultdict(int)
            for idx, d_str in enumerate(dates, start=3):
                rd = matrix[u.id][d_str]
                if not rd.has_data:
                    c = ws.cell(row=r_idx, column=idx, value="—")
                    c.fill = pal["status_fills"]["no_data"]
                    c.font = pal["status_fonts"]["no_data"]
                    c.alignment = pal["align_center"]
                    c.border = pal["border"]
                    continue

                if rd.status in ("present", "remote") and d_str <= today_str:
                    counts[rd.status] += 1
                elif rd.status in ("concediu", "medical", "absent"):
                    counts[rd.status] += 1

                has_multi_sess = bool(rd.sessions_display and len(rd.sessions) > 1)
                tl = build_workday_timeline(
                    rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                )
                has_timeline = bool(tl["has_exit_return"] and tl["intervals_display"])
                is_work_or_partial = rd.status in ("present", "remote") or (
                    rd.status in ("concediu", "medical") and rd.worked_minutes > 0
                )
                is_late_checkin = rd.status == "present" and rd.checkin_status == "late"
                auto_short = "авто" if lc == "ru" else "auto"
                if compact:
                    val = ts_status_code(rd.status, lc)
                    if is_late_checkin:
                        late_short = "оп." if lc == "ru" else ("înt." if lc == "ro" else "late")
                        val = f"{val} ({late_short})"
                    if rd.deducted_minutes > 0 and rd.status in ("present", "remote"):
                        val = f"{val}*"
                    if (has_multi_sess or has_timeline) and is_work_or_partial:
                        val = f"{val}\n{tl['intervals_display'] if has_timeline else rd.sessions_display}"
                        row_has_extra = True
                        has_any_arrival = True
                    else:
                        if rd.arrival_display and is_work_or_partial:
                            arr_lbl = f"~{rd.expected_arrival_time}" if (is_late_checkin and rd.expected_arrival_time and rd.arrival_display == rd.expected_arrival_time) else rd.arrival_display
                            val = f"{val}\n{arr_lbl}"
                            row_has_extra = True
                            has_any_arrival = True
                            if rd.arrival_mode == "range":
                                has_range_arrival = True
                        if rd.departure_time and is_work_or_partial:
                            val = f"{val}\n→{rd.departure_time}"
                            row_has_extra = True
                            has_any_arrival = True
                else:
                    val = effective_status_label(rd, lc)
                    if rd.deducted_minutes > 0 and rd.status in ("present", "remote"):
                        val = f"{val} (-{format_hours_str(rd.deducted_minutes)}{unit_h})"
                    if (has_multi_sess or has_timeline) and is_work_or_partial:
                        val = f"{val}\n{tl['intervals_display'] if has_timeline else rd.sessions_display}"
                        row_has_extra = True
                        has_any_arrival = True
                    else:
                        if rd.arrival_display and is_work_or_partial:
                            if rd.arrival_marked_by == "admin":
                                src_sfx = f" ({adm_short})"
                            elif rd.arrival_marked_by == "auto":
                                src_sfx = f" ({auto_short})"
                            else:
                                src_sfx = ""
                            arr_lbl = f"~{rd.expected_arrival_time}" if (is_late_checkin and rd.expected_arrival_time and rd.arrival_display == rd.expected_arrival_time) else rd.arrival_display
                            val = f"{val}\n{arr_lbl}{src_sfx}"
                            row_has_extra = True
                            has_any_arrival = True
                            if rd.arrival_mode == "range":
                                has_range_arrival = True
                        if rd.departure_time and is_work_or_partial:
                            val = f"{val}\n→ {rd.departure_time}"
                            row_has_extra = True
                            has_any_arrival = True
                c = ws.cell(row=r_idx, column=idx, value=val)
                if is_late_checkin:
                    c.fill = pal["late_fill"]
                    c.font = pal["late_font"]
                else:
                    c.fill = pal["status_fills"].get(rd.status, pal["status_fills"]["present"])
                    c.font = pal["status_fonts"].get(rd.status, pal["body_font"])
                c.alignment = pal["align_center"]
                c.border = pal["border"]

            ws.row_dimensions[r_idx].height = 34 if row_has_extra else 24

            work_days_total = counts["present"] + counts["remote"]
            summary_vals = [
                counts["present"],
                counts["remote"],
                counts["concediu"],
                counts["medical"],
                work_days_total,
                "",
            ]
            for offset, sval in enumerate(summary_vals):
                c = ws.cell(row=r_idx, column=sum_start_col + offset, value=sval)
                c.font = pal["bold_font"] if offset == 4 else pal["body_font"]
                c.alignment = pal["align_center"]
                c.border = pal["border"]

        footer_row = header_row + len(users) + 3
        ws.cell(
            row=footer_row,
            column=2,
            value=(
                "Întocmit (HR): ______________________"
                if lc == "ro"
                else ("Составил (HR): ______________________" if lc == "ru" else "Prepared by (HR): ______________________")
            ),
        ).font = pal["body_font"]
        ws.cell(
            row=footer_row + 2,
            column=2,
            value=(
                "Aprobat (Director): ___________________"
                if lc == "ro"
                else ("Утвердил (Руководитель): ___________________" if lc == "ru" else "Approved by (Director): ___________________")
            ),
        ).font = pal["body_font"]

        ws.column_dimensions["A"].width = 4.5
        ws.column_dimensions["B"].width = 26
        if compact:
            day_col_w = 10.5 if has_range_arrival else (7.6 if has_any_arrival else 4.6)
        else:
            day_col_w = 18.5 if has_any_arrival else 14.5
        for idx in range(3, 3 + len(dates)):
            ws.column_dimensions[get_column_letter(idx)].width = day_col_w
        for offset, (_, key) in enumerate(summary_cols):
            w = 18 if key == "signature" else 9.5
            ws.column_dimensions[get_column_letter(sum_start_col + offset)].width = w

        ws.freeze_panes = "C5"
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    def _populate_hourly_month_sheet(
        self,
        ws: Any,
        *,
        users: list[User],
        dates: list[str],
        matrix: dict[int, dict[str, ResolvedDay]],
        period_label: str,
        lc: str,
        pal: dict[str, Any],
        today_str: str,
        now_hm: str,
    ) -> None:
        wd_names = WEEKDAYS_SHORT[lc]
        std_min = self.settings.standard_work_minutes
        is_single_day = len(dates) == 1
        adm_short = "админ" if lc == "ru" else "admin"

        summary_headers = (
            [
                "Normă (h)",
                "Lucrat (h)",
                "Oficiu (h)",
                "Distanță (h)",
                "Deduceri pers. (h)",
                "Extra (h)",
                "Concediu (zile)",
                "Medical (zile)",
            ]
            if lc == "ro"
            else (
                [
                    "Норма (ч)",
                    "Отработано (ч)",
                    "В офисе (ч)",
                    "Дистанционка (ч)",
                    "Личные вычеты (ч)",
                    "Доп. часы / Extra (ч)",
                    "Отпуск (дн)",
                    "Больничный (дн)",
                ]
                if lc == "ru"
                else [
                    "Norm (h)",
                    "Worked (h)",
                    "Office (h)",
                    "Remote (h)",
                    "Personal Ded. (h)",
                    "Extra (h)",
                    "Vacation (d)",
                    "Sick Leave (d)",
                ]
            )
        )
        if is_single_day:
            summary_headers.extend(
                [
                    "Ora sosirii" if lc == "ro" else ("Время прихода" if lc == "ru" else "Arrival Time"),
                    "Ora plecării" if lc == "ro" else ("Время ухода" if lc == "ru" else "Departure Time"),
                    "Ieșiri din oficiu" if lc == "ro" else ("Выходы из офиса" if lc == "ru" else "Office Exits"),
                ]
            )

        total_cols = 2 + len(dates) + len(summary_headers)
        last_col = get_column_letter(total_cols)

        ws.merge_cells(f"A1:{last_col}1")
        ws["A1"] = (
            f"RAPORT EXTINS PE ORE · {period_label}"
            if lc == "ro"
            else (f"РАСШИРЕННЫЙ ПОЧАСОВОЙ ОТЧЁТ · {period_label}" if lc == "ru" else f"DETAILED HOURLY REPORT · {period_label}")
        )
        ws["A1"].font = pal["title_font"]
        ws.row_dimensions[1].height = 24

        ws.merge_cells(f"A2:{last_col}2")
        if lc == "ro":
            ws["A2"] = (
                f"Prezumția prezenței: {format_hours_str(std_min)} h/zi lucr. · "
                "Ieșirile în interes de serviciu nu se scad; ieșirile personale, sosirile, plecările și editările admin sunt incluse."
            )
        elif lc == "en":
            ws["A2"] = (
                f"Presumption of presence: {format_hours_str(std_min)} h/workday · "
                "Work business exits are not deducted; personal exits, arrivals, departures and admin overrides are included."
            )
        else:
            ws["A2"] = (
                f"Презумпция присутствия: {format_hours_str(std_min)} ч/раб. день · "
                "Выходы по рабочим делам не вычитаются; личные выходы, приход/уход и правки админа учтены."
            )
        ws["A2"].font = pal["sub_font"]
        ws.row_dimensions[2].height = 17

        header_row = 4
        ws.cell(row=header_row, column=1, value="№")
        ws.cell(
            row=header_row,
            column=2,
            value="Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee"),
        )
        for idx, d_str in enumerate(dates, start=3):
            dt_obj = date.fromisoformat(d_str)
            c = ws.cell(
                row=header_row,
                column=idx,
                value=f"{dt_obj.strftime('%d')}\n{wd_names[dt_obj.weekday()]}",
            )
            c.fill = pal["wknd_head_fill"] if dt_obj.weekday() >= 5 else pal["dark_head_fill"]

        sum_start_col = 3 + len(dates)
        for offset, h_title in enumerate(summary_headers):
            ws.cell(row=header_row, column=sum_start_col + offset, value=h_title)

        ws.row_dimensions[header_row].height = 28
        for col_i in range(1, total_cols + 1):
            c = ws.cell(row=header_row, column=col_i)
            c.font = pal["head_font"]
            if c.fill.fill_type is None:
                c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]

        if not users:
            empty_row = header_row + 1
            ws.merge_cells(f"A{empty_row}:{last_col}{empty_row}")
            c_empty = ws.cell(
                row=empty_row,
                column=1,
                value=(
                    "Nu există date înregistrate pentru această perioadă."
                    if lc == "ro"
                    else (
                        "Нет данных за выбранный период."
                        if lc == "ru"
                        else "No recorded data for this period."
                    )
                ),
            )
            c_empty.font = pal["sub_font"]
            c_empty.alignment = pal["align_center"]
            ws.row_dimensions[empty_row].height = 26

        for row_num, u in enumerate(users, start=1):
            r_idx = header_row + row_num
            ws.row_dimensions[r_idx].height = 22

            c_no = ws.cell(row=r_idx, column=1, value=row_num)
            c_no.font = pal["body_font"]
            c_no.alignment = pal["align_center"]
            c_no.border = pal["border"]

            c_name = ws.cell(row=r_idx, column=2, value=u.full_name)
            c_name.font = pal["bold_font"]
            c_name.alignment = pal["align_left"]
            c_name.border = pal["border"]

            u_norm_weekdays = 0
            tot_worked = 0
            tot_office = 0
            tot_remote = 0
            tot_deduct = 0
            tot_extra = 0
            days_concediu = 0
            days_medical = 0

            for idx, d_str in enumerate(dates, start=3):
                rd = matrix[u.id][d_str]
                c = ws.cell(row=r_idx, column=idx)
                if not rd.has_data:
                    c.value = "—"
                    c.fill = pal["no_data_fill"]
                    c.font = pal["status_fonts"]["no_data"]
                    c.alignment = pal["align_center"]
                    c.border = pal["border"]
                    continue

                if not rd.is_weekend and d_str <= today_str:
                    u_norm_weekdays += 1

                tot_worked += rd.worked_minutes
                tot_extra += rd.extra_minutes
                if rd.status == "present":
                    rem_part = min(rd.worked_minutes, rd.partial_remote_minutes)
                    tot_remote += rem_part
                    tot_office += max(0, rd.worked_minutes - rem_part)
                elif rd.status == "remote":
                    tot_remote += rd.worked_minutes
                elif rd.status == "concediu":
                    days_concediu += 1
                    if rd.worked_minutes > 0:
                        tot_office += rd.worked_minutes
                elif rd.status == "medical":
                    days_medical += 1
                    if rd.worked_minutes > 0:
                        tot_office += rd.worked_minutes
                tot_deduct += rd.deducted_minutes

                if rd.status == "day_off" and rd.worked_minutes == 0:
                    c.value = f"+{rd.extra_hours}" if rd.extra_minutes > 0 else "—"
                    c.fill = pal["wknd_fill"]
                    c.font = Font(name="Calibri", size=9, color="6D28D9" if rd.extra_minutes > 0 else "9CA3AF")
                elif rd.status == "concediu" and rd.worked_minutes == 0:
                    c.value = ts_status_code("concediu", lc)
                    c.fill = pal["leave_fill"]
                    c.font = Font(name="Calibri", size=10, bold=True, color="92400E")
                elif rd.status == "medical" and rd.worked_minutes == 0:
                    c.value = ts_status_code("medical", lc)
                    c.fill = pal["med_fill"]
                    c.font = Font(name="Calibri", size=10, bold=True, color="9F1239")
                elif rd.status == "remote" and rd.worked_minutes == 0:
                    c.value = ts_status_code("remote", lc)
                    c.fill = pal["remote_fill"]
                    c.font = Font(name="Calibri", size=10, bold=True, color="0369A1")
                elif rd.status == "absent" and rd.worked_minutes == 0:
                    c.value = 0
                    c.fill = pal["med_fill"]
                    c.font = Font(name="Calibri", size=10, bold=True, color="991B1B")
                else:
                    c.value = rd.worked_hours
                    c.number_format = "0.##"
                    if rd.status == "present" and rd.checkin_status == "late":
                        c.fill = pal["late_fill"]
                        c.font = pal["late_font"]
                    elif rd.deducted_minutes > 0 or rd.partial_leave_minutes > 0 or rd.is_manual_override:
                        c.fill = pal["deduct_fill"]
                        c.font = Font(name="Calibri", size=10, bold=True, color="C2410C")
                    elif rd.status == "remote" or rd.partial_remote_minutes > 0:
                        c.fill = pal["remote_fill"]
                        c.font = Font(name="Calibri", size=10, bold=True, color="0369A1")
                    else:
                        c.font = pal["body_font"]
                        if row_num % 2 == 0:
                            c.fill = pal["zebra_fill"]
                c.alignment = pal["align_center"]
                c.border = pal["border"]

            u_norm_hours = round((u_norm_weekdays * std_min) / 60.0, 2)
            sum_values: list[object] = [
                u_norm_hours,
                round(tot_worked / 60.0, 2),
                round(tot_office / 60.0, 2),
                round(tot_remote / 60.0, 2),
                round(tot_deduct / 60.0, 2),
                round(tot_extra / 60.0, 2),
                days_concediu,
                days_medical,
            ]
            if is_single_day:
                only_rd = matrix[u.id][dates[0]]
                auto_short = "авто" if lc == "ru" else "auto"
                only_tl = build_workday_timeline(
                    only_rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                )
                if only_tl["has_exit_return"] and only_tl["intervals_display"]:
                    arr_str = only_tl["intervals_display"]
                elif only_rd.sessions_display and len(only_rd.sessions) > 1:
                    arr_str = only_rd.sessions_display
                elif only_rd.arrival_display:
                    if only_rd.arrival_marked_by == "admin":
                        sfx = f" ({adm_short})"
                    elif only_rd.arrival_marked_by == "auto":
                        sfx = f" ({auto_short})"
                    else:
                        sfx = ""
                    if only_rd.checkin_status == "late" and only_rd.expected_arrival_time:
                        if only_rd.arrival_display != only_rd.expected_arrival_time:
                            est_lbl = "ожид." if lc == "ru" else ("est." if lc == "ro" else "ETA")
                            arr_str = f"{only_rd.arrival_display} ({est_lbl} ~{only_rd.expected_arrival_time}){sfx}"
                        else:
                            arr_str = f"~{only_rd.expected_arrival_time}{sfx}"
                    else:
                        arr_str = f"{only_rd.arrival_display}{sfx}"
                elif only_rd.status in ("present", "remote") and dates[0] <= today_str:
                    arr_str = f"{self.settings.work_start_str} (auto)"
                else:
                    arr_str = "—"
                dep_str = format_departure_str(
                    only_rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                )
                ex_str = format_exits_summary(only_rd.exits, self.settings, lang=lc)
                sum_values.extend([arr_str, dep_str, ex_str])
                if ex_str != "—" or (only_rd.sessions_display and len(only_rd.sessions) > 1):
                    ws.row_dimensions[r_idx].height = 30

            for offset, sval in enumerate(sum_values):
                c = ws.cell(row=r_idx, column=sum_start_col + offset, value=sval)
                c.font = pal["bold_font"] if offset in (1, 5) else pal["body_font"]
                if offset < 6:
                    c.number_format = "0.##"
                c.alignment = (
                    pal["align_left"]
                    if (is_single_day and offset == len(sum_values) - 1)
                    else pal["align_center"]
                )
                c.border = pal["border"]

        ws.column_dimensions["A"].width = 4.5
        ws.column_dimensions["B"].width = 25
        for idx in range(3, 3 + len(dates)):
            ws.column_dimensions[get_column_letter(idx)].width = 5.4
        for offset in range(len(summary_headers)):
            if is_single_day and offset == len(summary_headers) - 1:
                col_w = 34.0
            elif is_single_day and offset >= len(summary_headers) - 3:
                col_w = 18.5
            else:
                col_w = 13.5
            ws.column_dimensions[get_column_letter(sum_start_col + offset)].width = col_w

        ws.freeze_panes = "C5"
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    def _populate_annual_summary_sheet(
        self,
        ws: Any,
        *,
        users: list[User],
        month_groups: list[tuple[str, list[str]]],
        matrix: dict[int, dict[str, ResolvedDay]],
        period_label: str,
        lc: str,
        pal: dict[str, Any],
        today_str: str,
        include_signature: bool = False,
    ) -> None:
        m_short = MONTHS_SHORT[lc]
        std_min = self.settings.standard_work_minutes
        unit_h = "ч" if lc == "ru" else "h"

        month_headers = [
            f"{m_short[int(ym[5:7]) - 1]}\n({unit_h})" for ym, _ in month_groups
        ]
        tail_headers = (
            [
                "Normă (h)",
                "Lucrat (h)",
                "Oficiu (h)",
                "Distanță (h)",
                "Deduceri (h)",
                "Prezent (z)",
                "Concediu (z)",
                "Medical (z)",
                "Sosiri",
            ]
            if lc == "ro"
            else (
                [
                    "Норма (ч)",
                    "Отработано (ч)",
                    "Офис (ч)",
                    "Удалёнка (ч)",
                    "Вычеты (ч)",
                    "Присутств. (д)",
                    "Отпуск (д)",
                    "Больничн. (д)",
                    "Приходов",
                ]
                if lc == "ru"
                else [
                    "Norm (h)",
                    "Worked (h)",
                    "Office (h)",
                    "Remote (h)",
                    "Ded. (h)",
                    "Present (d)",
                    "Vacation (d)",
                    "Sick (d)",
                    "Check-ins",
                ]
            )
        )
        if include_signature:
            tail_headers.append(
                "Semnătura" if lc == "ro" else ("Подпись" if lc == "ru" else "Signature")
            )

        since_hdr = "Din data" if lc == "ro" else ("В учёте с" if lc == "ru" else "Since")
        headers = (
            ["№", "Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee"), since_hdr]
            + month_headers
            + tail_headers
        )
        total_cols = len(headers)
        last_col = get_column_letter(total_cols)

        ws.merge_cells(f"A1:{last_col}1")
        ws["A1"] = (
            f"REZUMAT ANUAL / PERIOADĂ · {period_label}"
            if lc == "ro"
            else (f"СВОДНЫЙ ОТЧЁТ ЗА ПЕРИОД · {period_label}" if lc == "ru" else f"ANNUAL / PERIOD SUMMARY · {period_label}")
        )
        ws["A1"].font = pal["title_font"]
        ws.row_dimensions[1].height = 24

        ws.merge_cells(f"A2:{last_col}2")
        ws["A2"] = (
            f"Doar datele existente până la {format_date_dmy(today_str)}, din data înregistrării fiecărui angajat · Normă: {format_hours_str(std_min)} h/zi"
            if lc == "ro"
            else (
                f"Только фактические данные по {format_date_dmy(today_str)}, начиная с даты регистрации сотрудника · Норма: {format_hours_str(std_min)} ч/день"
                if lc == "ru"
                else f"Recorded data up to {format_date_dmy(today_str)} starting from each employee's registration date · Norm: {format_hours_str(std_min)} h/day"
            )
        )
        ws["A2"].font = pal["sub_font"]
        ws.row_dimensions[2].height = 17

        header_row = 4
        for col_i, h_val in enumerate(headers, start=1):
            c = ws.cell(row=header_row, column=col_i, value=h_val)
            c.font = pal["head_font"]
            c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]
        ws.row_dimensions[header_row].height = 28

        for row_num, u in enumerate(users, start=1):
            r_idx = header_row + row_num
            ws.row_dimensions[r_idx].height = 22
            u_norm_weekdays = 0
            tot_w = 0
            tot_off = 0
            tot_rem = 0
            tot_ded = 0
            cnt_p = 0
            cnt_c = 0
            cnt_m = 0
            cnt_arr = 0
            month_vals: list[object] = []

            for _, m_dates in month_groups:
                mw = 0
                m_has_data = False
                for d_str in m_dates:
                    rd = matrix[u.id][d_str]
                    if not rd.has_data:
                        continue
                    m_has_data = True
                    if not rd.is_weekend and d_str <= today_str:
                        u_norm_weekdays += 1
                    mw += rd.worked_minutes
                    tot_w += rd.worked_minutes
                    tot_ded += rd.deducted_minutes
                    if rd.status == "present" and d_str <= today_str:
                        tot_off += rd.worked_minutes
                        cnt_p += 1
                    elif rd.status == "remote" and d_str <= today_str:
                        tot_rem += rd.worked_minutes
                    elif rd.status == "concediu":
                        cnt_c += 1
                        if rd.worked_minutes > 0 and d_str <= today_str:
                            tot_off += rd.worked_minutes
                    elif rd.status == "medical":
                        cnt_m += 1
                        if rd.worked_minutes > 0 and d_str <= today_str:
                            tot_off += rd.worked_minutes
                    if rd.arrival_display:
                        cnt_arr += 1
                month_vals.append(round(mw / 60.0, 2) if m_has_data else "—")

            u_start = self._user_start_date(u)
            since_val = format_date_dmy(u_start) if u_start else "—"
            u_norm_h = round((u_norm_weekdays * std_min) / 60.0, 2)

            row_vals: list[object] = (
                [row_num, u.full_name, since_val]
                + month_vals
                + [
                    u_norm_h,
                    round(tot_w / 60.0, 2),
                    round(tot_off / 60.0, 2),
                    round(tot_rem / 60.0, 2),
                    round(tot_ded / 60.0, 2),
                    cnt_p,
                    cnt_c,
                    cnt_m,
                    cnt_arr,
                ]
            )
            if include_signature:
                row_vals.append("")

            worked_col_idx = 3 + len(month_groups) + 2
            for col_i, val in enumerate(row_vals, start=1):
                c = ws.cell(row=r_idx, column=col_i, value=val)
                c.font = pal["bold_font"] if col_i in (2, worked_col_idx) else pal["body_font"]
                c.alignment = pal["align_left"] if col_i == 2 else pal["align_center"]
                c.border = pal["border"]
                if isinstance(val, float):
                    c.number_format = "0.##"
                if val == "—":
                    c.font = pal["status_fonts"]["no_data"]
                if row_num % 2 == 0:
                    c.fill = pal["zebra_fill"]

        ws.column_dimensions["A"].width = 4.5
        ws.column_dimensions["B"].width = 26
        ws.column_dimensions["C"].width = 12.5
        for idx in range(4, 4 + len(month_groups)):
            ws.column_dimensions[get_column_letter(idx)].width = 8.5
        for offset in range(len(tail_headers)):
            col_i = 4 + len(month_groups) + offset
            is_sig = include_signature and offset == len(tail_headers) - 1
            ws.column_dimensions[get_column_letter(col_i)].width = 18.0 if is_sig else 12.5

        ws.freeze_panes = "D5"
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    def _populate_daily_details_sheet(
        self,
        ws: Any,
        *,
        users: list[User],
        dates: list[str],
        matrix: dict[int, dict[str, ResolvedDay]],
        lc: str,
        pal: dict[str, Any],
        today_str: str,
        now_hm: str,
        catalog: list[dict[str, Any]] | None = None,
    ) -> None:
        wd_names = WEEKDAYS_SHORT[lc]
        m_long = MONTHS_LONG[lc]
        headers = (
            [
                "Data",
                "Luna",
                "Ziua",
                "Angajat",
                "Departament",
                "Funcție",
                "Status",
                "Ora sosirii",
                "Marcat de",
                "Ora plecării",
                "Intervale în oficiu",
                "Ieșiri din oficiu",
                "Deduceri (h)",
                "Ore lucrate (h)",
                "Extra (h)",
                "Concediu / Notă",
            ]
            if lc == "ro"
            else (
                [
                    "Дата",
                    "Месяц",
                    "День",
                    "Сотрудник",
                    "Отдел",
                    "Должность",
                    "Статус",
                    "Время прихода",
                    "Кем отмечено",
                    "Время ухода",
                    "Интервалы в офисе",
                    "Выходы из офиса",
                    "Вычет (ч)",
                    "Отработано (ч)",
                    "Доп. часы (ч)",
                    "Часть дня / Примечание",
                ]
                if lc == "ru"
                else [
                    "Date",
                    "Month",
                    "Day",
                    "Employee",
                    "Department",
                    "Position",
                    "Status",
                    "Arrival Time",
                    "Marked By",
                    "Departure Time",
                    "Office Intervals",
                    "Office Exits",
                    "Deducted (h)",
                    "Worked (h)",
                    "Extra (h)",
                    "Partial / Note",
                ]
            )
        )
        ws.append(headers)
        ws.row_dimensions[1].height = 24
        for col_i in range(1, len(headers) + 1):
            c = ws.cell(row=1, column=col_i)
            c.font = pal["head_font"]
            c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]

        auto_lbl = "Automat" if lc == "ro" else ("Авто" if lc == "ru" else "Auto")
        emp_lbl = "Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee")
        adm_lbl = "Administrator" if lc == "ro" else ("Администратор" if lc == "ru" else "Administrator")

        row_idx = 2
        for d_str in dates:
            dt_obj = date.fromisoformat(d_str)
            d_dmy = dt_obj.strftime("%d.%m.%Y")
            m_lbl = f"{m_long[dt_obj.month - 1]} {dt_obj.year}"
            wd_lbl = wd_names[dt_obj.weekday()]
            for u in users:
                rd = matrix[u.id][d_str]
                if not rd.has_data:
                    continue
                if rd.arrival_display:
                    if rd.checkin_status == "late" and rd.expected_arrival_time:
                        if rd.arrival_display != rd.expected_arrival_time:
                            est_lbl = "ожид." if lc == "ru" else ("est." if lc == "ro" else "ETA")
                            arr_val = f"{rd.arrival_display} ({est_lbl} ~{rd.expected_arrival_time})"
                        else:
                            arr_val = f"~{rd.expected_arrival_time}"
                    else:
                        arr_val = rd.arrival_display
                    by_val = (
                        adm_lbl
                        if rd.arrival_marked_by == "admin"
                        else (auto_lbl if rd.arrival_marked_by == "auto" else emp_lbl)
                    )
                elif rd.status in ("present", "remote") and d_str <= today_str:
                    arr_val = f"{self.settings.work_start_str} (auto)"
                    by_val = auto_lbl
                else:
                    arr_val = "—"
                    by_val = "—"

                dep_val = format_departure_str(
                    rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                )
                tl = build_workday_timeline(
                    rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                )
                sessions_val = (
                    tl["timeline_display"]
                    if (tl["has_exit_return"] and tl["timeline_display"])
                    else (
                        rd.sessions_display
                        or (
                            f"{rd.arrival_time}–{rd.departure_time}"
                            if (rd.arrival_time and rd.departure_time)
                            else "—"
                        )
                    )
                )
                ex_val = format_exits_summary(rd.exits, self.settings, lang=lc)
                note_parts = [p for p in (rd.partial_leave_display, rd.note) if p]
                note_val = " · ".join(note_parts) if note_parts else (
                    "—" if rd.status in ("present", "day_off") else ts_status_label(rd.status, lc)
                )
                dept_lbl = (
                    get_department_label(catalog or [], u.department_key, lc, short=True)
                    if u.department_key
                    else "—"
                )
                pos_lbl = (
                    get_position_label(catalog or [], u.department_key, u.position_key, lc)
                    if u.position_key
                    else "—"
                )

                ws.append(
                    [
                        d_dmy,
                        m_lbl,
                        wd_lbl,
                        u.full_name,
                        dept_lbl,
                        pos_lbl,
                        effective_status_label(rd, lc),
                        arr_val,
                        by_val,
                        dep_val,
                        sessions_val,
                        ex_val,
                        rd.deducted_hours,
                        rd.worked_hours,
                        rd.extra_hours,
                        note_val,
                    ]
                )
                ws.row_dimensions[row_idx].height = 20
                fill_st = (
                    pal["late_fill"]
                    if (rd.status == "present" and rd.checkin_status == "late")
                    else pal["status_fills"].get(rd.status)
                )
                for col_i in range(1, len(headers) + 1):
                    c = ws.cell(row=row_idx, column=col_i)
                    c.font = pal["bold_font"] if col_i in (4, 14, 15) else pal["body_font"]
                    c.border = pal["border"]
                    c.alignment = pal["align_left"] if col_i in (4, 5, 6, 11, 12, 16) else pal["align_center"]
                    if col_i in (13, 14, 15):
                        c.number_format = "0.##"
                    if col_i == 7 and fill_st is not None:
                        c.fill = fill_st
                        if rd.status == "present" and rd.checkin_status == "late":
                            c.font = pal["late_font"]
                    elif row_idx % 2 == 1:
                        c.fill = pal["zebra_fill"]
                row_idx += 1

        if row_idx == 2:
            ws.merge_cells("A2:P2")
            c_empty = ws.cell(
                row=2,
                column=1,
                value=(
                    "Nu există date înregistrate pentru această perioadă."
                    if lc == "ro"
                    else (
                        "Нет данных за выбранный период."
                        if lc == "ru"
                        else "No recorded data for this period."
                    )
                ),
            )
            c_empty.font = pal["sub_font"]
            c_empty.alignment = pal["align_center"]
            ws.row_dimensions[2].height = 24

        widths = [13, 16, 7, 24, 20, 22, 17, 15, 14, 15, 44, 34, 12, 13, 11, 30]
        for col_i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(col_i)].width = w
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:P{max(1, row_idx - 1)}"

    # ------------------------------------------------------------------
    # Excel Format 1: Краткий отчет (Табель для печати и подписи)
    # ------------------------------------------------------------------

    async def generate_brief_timesheet_excel(
        self,
        start_date: str,
        end_date: str,
        *,
        lang: str = "ro",
    ) -> bytes:
        lc = normalize_lang(lang)
        users, dates, matrix, _, _ = await self.resolve_period(start_date, end_date)
        now_dt = self.settings.now()
        today_str = now_dt.date().isoformat()
        now_hm = now_dt.strftime("%H:%M")
        pal = self._build_excel_palette()
        month_groups = group_dates_by_month(dates)
        m_long = MONTHS_LONG[lc]

        # В отчёт включаем только сотрудников и месяцы, по которым реально есть данные
        active_users = [
            u for u in users if any(matrix[u.id][d].has_data for d in dates)
        ]
        active_month_groups = [
            (ym, m_dates)
            for ym, m_dates in month_groups
            if any(matrix[u.id][d].has_data for u in active_users for d in m_dates)
        ]

        wb = Workbook()
        period_str = (
            format_date_dmy(start_date)
            if start_date == end_date
            else f"{format_date_dmy(start_date)} – {format_date_dmy(end_date)}"
        )

        if len(active_month_groups) == 0:
            ws = wb.active
            ws.title = "Tabel Pontaj" if lc == "ro" else ("Табель" if lc == "ru" else "Timesheet")
            fallback_dates = month_groups[0][1] if month_groups else dates
            self._populate_brief_month_sheet(
                ws,
                users=[],
                dates=fallback_dates,
                matrix=matrix,
                period_label=period_str,
                lc=lc,
                pal=pal,
                today_str=today_str,
                now_hm=now_hm,
            )
        elif len(active_month_groups) == 1:
            only_ym, only_dates = active_month_groups[0]
            y_num, m_num = int(only_ym[:4]), int(only_ym[5:7])
            ws = wb.active
            ws.title = "Tabel Pontaj" if lc == "ro" else ("Табель" if lc == "ru" else "Timesheet")
            lbl = (
                period_str
                if len(month_groups) == 1
                else f"{m_long[m_num - 1]} {y_num} ({period_str})"
            )
            self._populate_brief_month_sheet(
                ws,
                users=active_users,
                dates=only_dates,
                matrix=matrix,
                period_label=lbl,
                lc=lc,
                pal=pal,
                today_str=today_str,
                now_hm=now_hm,
            )
        else:
            ws_sum = wb.active
            yr_tag = start_date[:4] if start_date[:4] == end_date[:4] else ""
            if lc == "ro":
                ws_sum.title = f"Rezumat Anual {yr_tag}".strip()[:31]
            elif lc == "ru":
                ws_sum.title = f"Сводка {yr_tag}".strip()[:31]
            else:
                ws_sum.title = f"Annual Summary {yr_tag}".strip()[:31]
            self._populate_annual_summary_sheet(
                ws_sum,
                users=active_users,
                month_groups=active_month_groups,
                matrix=matrix,
                period_label=period_str,
                lc=lc,
                pal=pal,
                today_str=today_str,
                include_signature=True,
            )
            for ym, m_dates in active_month_groups:
                y_num, m_num = int(ym[:4]), int(ym[5:7])
                sheet_name = f"{m_long[m_num - 1]} {y_num}"[:31]
                ws_m = wb.create_sheet(title=sheet_name)
                m_users = [
                    u for u in active_users if any(matrix[u.id][d].has_data for d in m_dates)
                ]
                self._populate_brief_month_sheet(
                    ws_m,
                    users=m_users,
                    dates=m_dates,
                    matrix=matrix,
                    period_label=f"{m_long[m_num - 1]} {y_num}",
                    lc=lc,
                    pal=pal,
                    today_str=today_str,
                    now_hm=now_hm,
                )

        buf = BytesIO()
        wb.save(buf)
        return buf.getvalue()

    # ------------------------------------------------------------------
    # Excel Format 2: Расширенный отчет (Почасовой + По дням + Журналы)
    # ------------------------------------------------------------------

    async def generate_detailed_hourly_excel(
        self,
        start_date: str,
        end_date: str,
        *,
        lang: str = "ro",
    ) -> bytes:
        lc = normalize_lang(lang)
        users, dates, matrix, leaves, exits = await self.resolve_period(start_date, end_date)
        users_by_id = {u.id: u for u in users}
        now_dt = self.settings.now()
        today_str = now_dt.date().isoformat()
        now_hm = now_dt.strftime("%H:%M")
        pal = self._build_excel_palette()
        month_groups = group_dates_by_month(dates)
        m_long = MONTHS_LONG[lc]

        active_users = [
            u for u in users if any(matrix[u.id][d].has_data for d in dates)
        ]
        active_month_groups = [
            (ym, m_dates)
            for ym, m_dates in month_groups
            if any(matrix[u.id][d].has_data for u in active_users for d in m_dates)
        ]

        wb = Workbook()
        period_str = (
            format_date_dmy(start_date)
            if start_date == end_date
            else f"{format_date_dmy(start_date)} – {format_date_dmy(end_date)}"
        )

        # Лист(ы) 1..N: Почасовой табель (или Годовая сводка + только реальные месяцы с данными!)
        if len(active_month_groups) == 0:
            ws1 = wb.active
            ws1.title = "Ore lucrate" if lc == "ro" else ("Почасовой табель" if lc == "ru" else "Hourly Report")
            fallback_dates = month_groups[0][1] if month_groups else dates
            self._populate_hourly_month_sheet(
                ws1,
                users=[],
                dates=fallback_dates,
                matrix=matrix,
                period_label=period_str,
                lc=lc,
                pal=pal,
                today_str=today_str,
                now_hm=now_hm,
            )
        elif len(active_month_groups) == 1:
            only_ym, only_dates = active_month_groups[0]
            y_num, m_num = int(only_ym[:4]), int(only_ym[5:7])
            ws1 = wb.active
            ws1.title = "Ore lucrate" if lc == "ro" else ("Почасовой табель" if lc == "ru" else "Hourly Report")
            lbl = (
                period_str
                if len(month_groups) == 1
                else f"{m_long[m_num - 1]} {y_num} ({period_str})"
            )
            self._populate_hourly_month_sheet(
                ws1,
                users=active_users,
                dates=only_dates,
                matrix=matrix,
                period_label=lbl,
                lc=lc,
                pal=pal,
                today_str=today_str,
                now_hm=now_hm,
            )
        else:
            ws_sum = wb.active
            yr_tag = start_date[:4] if start_date[:4] == end_date[:4] else ""
            if lc == "ro":
                ws_sum.title = f"Rezumat Anual {yr_tag}".strip()[:31]
            elif lc == "ru":
                ws_sum.title = f"Сводка {yr_tag}".strip()[:31]
            else:
                ws_sum.title = f"Annual Summary {yr_tag}".strip()[:31]
            self._populate_annual_summary_sheet(
                ws_sum,
                users=active_users,
                month_groups=active_month_groups,
                matrix=matrix,
                period_label=period_str,
                lc=lc,
                pal=pal,
                today_str=today_str,
                include_signature=False,
            )
            for ym, m_dates in active_month_groups:
                y_num, m_num = int(ym[:4]), int(ym[5:7])
                sheet_name = f"{m_long[m_num - 1]} {y_num}"[:31]
                ws_m = wb.create_sheet(title=sheet_name)
                m_users = [
                    u for u in active_users if any(matrix[u.id][d].has_data for d in m_dates)
                ]
                self._populate_hourly_month_sheet(
                    ws_m,
                    users=m_users,
                    dates=m_dates,
                    matrix=matrix,
                    period_label=f"{m_long[m_num - 1]} {y_num}",
                    lc=lc,
                    pal=pal,
                    today_str=today_str,
                    now_hm=now_hm,
                )

        catalog = await self.db.get_org_catalog()

        # Лист «Detaliat pe Zile»: только фактические дни с данными (начиная с даты регистрации сотрудника, без будущего)
        ws_daily = wb.create_sheet(
            title="Detaliat pe Zile" if lc == "ro" else ("Подробно по дням" if lc == "ru" else "Daily Details")
        )
        self._populate_daily_details_sheet(
            ws_daily,
            users=active_users,
            dates=dates,
            matrix=matrix,
            lc=lc,
            pal=pal,
            today_str=today_str,
            now_hm=now_hm,
            catalog=catalog,
        )

        # Лист «Jurnal evenimente»: Детальный журнал выходов, отпусков, приходов и ручных правок
        ws2 = wb.create_sheet(
            title="Jurnal evenimente" if lc == "ro" else ("Журнал событий" if lc == "ru" else "Event Log")
        )
        log_headers = (
            ["Data / Perioada", "Angajat", "Tip eveniment", "Interval", "Deducere (h)", "Comentariu"]
            if lc == "ro"
            else (
                ["Дата / Период", "Сотрудник", "Тип события", "Интервал", "Вычет (ч)", "Комментарий"]
                if lc == "ru"
                else ["Date / Period", "Employee", "Event Type", "Interval", "Deducted (h)", "Comment"]
            )
        )
        ws2.append(log_headers)
        ws2.row_dimensions[1].height = 24
        for col_i in range(1, len(log_headers) + 1):
            c = ws2.cell(row=1, column=col_i)
            c.font = pal["head_font"]
            c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]

        tz = self.settings.tz
        unit_h = "ч" if lc == "ru" else "h"
        log_rows: list[tuple[str, str, str, str, float, str]] = []

        for lv in leaves:
            u = users_by_id.get(lv.user_id)
            if u is None:
                continue
            d_disp = (
                format_date_dmy(lv.start_date)
                if lv.start_date == lv.end_date
                else f"{format_date_dmy(lv.start_date)} – {format_date_dmy(lv.end_date)}"
            )
            log_rows.append(
                (
                    d_disp,
                    u.full_name,
                    ts_status_label(lv.event_type, lc),
                    "—",
                    0.0,
                    lv.comment,
                )
            )

        for ex in exits:
            u = users_by_id.get(ex.user_id)
            if u is None:
                continue
            s_hm = format_hm(ex.start_time, tz)
            e_hm = format_hm(ex.end_time, tz) if ex.end_time else t("end_now", lc)
            ded_h = round((ex.duration_minutes or 0) / 60.0, 2) if ex.is_deductible else 0.0
            if lc == "ro":
                ev_name = (
                    "Ieșire — În interes de serviciu (0h)"
                    if ex.reason_type == "business"
                    else "Ieșire — Motive personale"
                )
            elif lc == "en":
                ev_name = (
                    "Office Exit — Work Business (0h)"
                    if ex.reason_type == "business"
                    else "Office Exit — Personal Reasons"
                )
            else:
                ev_name = (
                    "Выход из офиса — По рабочим делам (0 ч)"
                    if ex.reason_type == "business"
                    else "Выход из офиса — По личным делам"
                )
            log_rows.append(
                (
                    format_date_dmy(ex.work_date),
                    u.full_name,
                    ev_name,
                    f"{s_hm} – {e_hm}",
                    ded_h,
                    ex.comment,
                )
            )

        admin_edit_prefix = (
            "Editare admin" if lc == "ro" else ("Правка админа" if lc == "ru" else "Admin edit")
        )
        arrival_sheet_rows: list[tuple[str, str, str, str, str, str, str, float, str]] = []
        for u in users:
            for d_str in dates:
                rd = matrix[u.id][d_str]
                if rd.arrival_display or rd.sessions:
                    if rd.arrival_marked_by == "admin":
                        if rd.arrival_mode == "range":
                            arr_ev = (
                                "Sosire la oficiu (admin — interval)"
                                if lc == "ro"
                                else (
                                    "Приход на работу (отметил админ — период)"
                                    if lc == "ru"
                                    else "Workplace Arrival (admin — window)"
                                )
                            )
                        else:
                            arr_ev = (
                                "Sosire la oficiu (admin — exact)"
                                if lc == "ro"
                                else (
                                    "Приход на работу (отметил админ — точно)"
                                    if lc == "ru"
                                    else "Workplace Arrival (admin — exact)"
                                )
                            )
                    else:
                        arr_ev = (
                            "Sosire la oficiu (angajat)"
                            if lc == "ro"
                            else (
                                "Приход на работу (сотрудник)"
                                if lc == "ru"
                                else "Workplace Check-in (employee)"
                            )
                        )
                    interval_disp = rd.sessions_display or rd.arrival_display
                    log_rows.append(
                        (
                            format_date_dmy(d_str),
                            u.full_name,
                            arr_ev,
                            interval_disp,
                            0.0,
                            rd.note,
                        )
                    )
                    mode_lbl = (
                        ("Intervale multiple" if lc == "ro" else ("Несколько визитов" if lc == "ru" else "Multiple intervals"))
                        if rd.has_multiple_sessions
                        else (
                            ("Interval sosire" if lc == "ro" else ("Период прихода" if lc == "ru" else "Arrival window"))
                            if rd.arrival_mode == "range"
                            else ("Oră exactă" if lc == "ro" else ("Точное время" if lc == "ru" else "Exact time"))
                        )
                    )
                    by_lbl = (
                        ("Administrator" if lc == "ro" else ("Администратор" if lc == "ru" else "Administrator"))
                        if rd.arrival_marked_by == "admin"
                        else ("Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee"))
                    )
                    dep_str = format_departure_str(
                        rd, self.settings, today_str=today_str, now_hm=now_hm, lang=lc
                    )
                    arrival_sheet_rows.append(
                        (
                            d_str,
                            (
                                format_date_dmy(d_str),
                                u.full_name,
                                interval_disp,
                                mode_lbl,
                                by_lbl,
                                dep_str,
                                ts_status_label(rd.status, lc),
                                rd.worked_hours,
                                rd.note,
                            ),
                        )
                    )
                if rd.is_manual_override:
                    log_rows.append(
                        (
                            format_date_dmy(d_str),
                            u.full_name,
                            f"{admin_edit_prefix} → {ts_status_label(rd.status, lc)} ({format_hours_str(rd.worked_minutes)} {unit_h})",
                            rd.arrival_display or "—",
                            rd.deducted_hours,
                            rd.note,
                        )
                    )

        for idx, row_vals in enumerate(log_rows, start=2):
            ws2.append(list(row_vals))
            ws2.row_dimensions[idx].height = 20
            for col_i in range(1, len(log_headers) + 1):
                c = ws2.cell(row=idx, column=col_i)
                c.font = pal["body_font"]
                c.border = pal["border"]
                c.alignment = pal["align_left"] if col_i in (2, 3, 6) else pal["align_center"]
                if col_i == 5:
                    c.number_format = "0.##"
                if idx % 2 == 1:
                    c.fill = pal["zebra_fill"]

        col_widths_2 = [22, 26, 40, 18, 13, 38]
        for idx, w in enumerate(col_widths_2, start=1):
            ws2.column_dimensions[get_column_letter(idx)].width = w
        ws2.freeze_panes = "A2"
        ws2.auto_filter.ref = f"A1:F{max(1, len(log_rows) + 1)}"

        # Лист «Jurnal sosiri»: точные отметки и периоды прихода + уход
        ws3 = wb.create_sheet(
            title="Jurnal sosiri" if lc == "ro" else ("Журнал приходов" if lc == "ru" else "Arrival Log")
        )
        arr_headers = (
            [
                "Data",
                "Angajat",
                "Ora / Interval sosirii",
                "Tip marcare",
                "Marcat de",
                "Ora plecării",
                "Status zi",
                "Ore (h)",
                "Comentariu",
            ]
            if lc == "ro"
            else (
                [
                    "Дата",
                    "Сотрудник",
                    "Время / Период прихода",
                    "Тип отметки",
                    "Кем отмечено",
                    "Время ухода",
                    "Статус дня",
                    "Часы (ч)",
                    "Комментарий",
                ]
                if lc == "ru"
                else [
                    "Date",
                    "Employee",
                    "Arrival Time / Window",
                    "Mark Type",
                    "Marked By",
                    "Departure Time",
                    "Day Status",
                    "Hours (h)",
                    "Comment",
                ]
            )
        )
        ws3.append(arr_headers)
        ws3.row_dimensions[1].height = 24
        for col_i in range(1, len(arr_headers) + 1):
            c = ws3.cell(row=1, column=col_i)
            c.font = pal["head_font"]
            c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]

        arrival_sheet_rows.sort(key=lambda item: (item[0], item[1][1].lower()))
        for idx, (_, row_vals) in enumerate(arrival_sheet_rows, start=2):
            ws3.append(list(row_vals))
            ws3.row_dimensions[idx].height = 20
            for col_i in range(1, len(arr_headers) + 1):
                c = ws3.cell(row=idx, column=col_i)
                c.font = pal["bold_font"] if col_i == 3 else pal["body_font"]
                c.border = pal["border"]
                c.alignment = pal["align_left"] if col_i in (2, 9) else pal["align_center"]
                if col_i == 8:
                    c.number_format = "0.##"
                if idx % 2 == 1:
                    c.fill = pal["zebra_fill"]

        col_widths_3 = [14, 26, 22, 18, 16, 17, 16, 11, 34]
        for idx, w in enumerate(col_widths_3, start=1):
            ws3.column_dimensions[get_column_letter(idx)].width = w
        ws3.freeze_panes = "A2"
        ws3.auto_filter.ref = f"A1:I{max(1, len(arrival_sheet_rows) + 1)}"

        # Лист «Departamente / Сводка по отделам»: численность и часы по департаментам
        dept_rows = self.compute_department_breakdown(
            users, dates, matrix, catalog, lang=lc, ref_date=min(end_date, today_str)
        )
        ws4 = wb.create_sheet(
            title="Departamente" if lc == "ro" else ("Сводка по отделам" if lc == "ru" else "Departments")
        )
        dept_headers = (
            ["Departament", "Angajați", "Ore lucrate (h)", "Extra (h)", "Deduceri (h)"]
            if lc == "ro"
            else (
                ["Департамент", "Сотрудников", "Отработано (ч)", "Доп. часы / Extra (ч)", "Вычеты (ч)"]
                if lc == "ru"
                else ["Department", "Employees", "Worked (h)", "Extra (h)", "Deducted (h)"]
            )
        )
        ws4.append(dept_headers)
        ws4.row_dimensions[1].height = 24
        for col_i in range(1, len(dept_headers) + 1):
            c = ws4.cell(row=1, column=col_i)
            c.font = pal["head_font"]
            c.fill = pal["dark_head_fill"]
            c.alignment = pal["align_center"]
            c.border = pal["border"]
        for r_i, drow in enumerate(dept_rows, start=2):
            ws4.append(
                [
                    drow["label"],
                    drow["employees"],
                    drow["worked_hours"],
                    drow["extra_hours"],
                    drow["deducted_hours"],
                ]
            )
            ws4.row_dimensions[r_i].height = 20
            for col_i in range(1, len(dept_headers) + 1):
                c = ws4.cell(row=r_i, column=col_i)
                c.font = pal["bold_font"] if col_i in (1, 3) else pal["body_font"]
                c.border = pal["border"]
                c.alignment = pal["align_left"] if col_i == 1 else pal["align_center"]
                if col_i in (3, 4, 5):
                    c.number_format = "0.##"
                if r_i % 2 == 1:
                    c.fill = pal["zebra_fill"]
        for col_i, w in enumerate([34, 14, 16, 18, 14], start=1):
            ws4.column_dimensions[get_column_letter(col_i)].width = w
        ws4.freeze_panes = "A2"

        buf = BytesIO()
        wb.save(buf)
        return buf.getvalue()
