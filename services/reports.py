from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
import html
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from database import Absence, Database, User, WorkDay, WorkSegment
from i18n import DEFAULT_LANGUAGE, absence_type_label, format_duration_loc, t


@dataclass(frozen=True, slots=True)
class DayMetrics:
    work_date: str
    user: User
    work_day: WorkDay | None
    mode_label: str
    arrival_display: str
    departure_display: str
    absence_intervals: tuple[str, ...]
    lunch_display: str
    lunch_total_minutes: int
    lunch_excess_minutes: int
    late_minutes: int
    total_absence_minutes: int
    office_presence_minutes: int
    remote_worked_minutes: int
    office_total_display: str

    @property
    def total_worked_minutes(self) -> int:
        return self.office_presence_minutes + self.remote_worked_minutes


@dataclass(frozen=True, slots=True)
class DetailedLogRow:
    work_date: str
    full_name: str
    event_type: str
    start_hm: str
    end_hm: str
    duration_minutes: int
    comment: str
    sort_key: tuple[str, str, str, int]


def format_date_ru(iso_date: str) -> str:
    return date.fromisoformat(iso_date).strftime("%d.%m.%Y")


def split_telegram_text(text: str, max_len: int = 3900) -> list[str]:
    """Разбивает длинный текст на безопасные фрагменты для отправки в Telegram."""
    if len(text) <= max_len:
        return [text]
    chunks: list[str] = []
    current_lines: list[str] = []
    current_len = 0
    for line in text.splitlines(keepends=True):
        if current_len + len(line) > max_len and current_lines:
            chunks.append("".join(current_lines).rstrip())
            current_lines = []
            current_len = 0
        current_lines.append(line)
        current_len += len(line)
    if current_lines:
        chunks.append("".join(current_lines).rstrip())
    return chunks


class ReportService:
    """Расчёт рабочего времени, отлучек, live-статусов и генерация Excel-отчётов."""

    def __init__(self, db: Database, settings: Settings) -> None:
        from services.timesheet_service import TimesheetService

        self.db = db
        self.settings = settings
        self.timesheet = TimesheetService(db, settings)

    # ------------------------------------------------------------------
    # Базовая математика интервалов
    # ------------------------------------------------------------------

    def _effective_end_dt(
        self,
        start_dt: datetime,
        end_iso: str | None,
        work_date: str,
        now_dt: datetime,
    ) -> tuple[datetime, bool]:
        """Возвращает (эффективное время окончания, is_open)."""
        if end_iso is not None:
            return parse_iso_dt(end_iso, self.settings.tz), False
        today_str = now_dt.date().isoformat()
        if work_date == today_str:
            return max(now_dt, start_dt), True
        # Для незакрытого прошлого дня ограничиваем концом рабочего дня (например, 18:00),
        # чтобы не начислять ночные часы.
        return max(self.settings.work_end_dt(work_date), start_dt), True

    def _duration_of_interval(
        self,
        start_iso: str,
        end_iso: str | None,
        stored_duration: int | None,
        work_date: str,
        now_dt: datetime,
        *,
        is_late: bool = False,
    ) -> tuple[int, bool]:
        if end_iso is not None and stored_duration is not None:
            return max(0, stored_duration), False
        start_dt = parse_iso_dt(start_iso, self.settings.tz)
        end_dt, is_open = self._effective_end_dt(start_dt, end_iso, work_date, now_dt)
        if is_late:
            mins = max(0, int((end_dt - start_dt).total_seconds() // 60))
        else:
            mins = calc_minutes(start_dt, end_dt)
        return mins, is_open

    def compute_day_metrics(
        self,
        user: User,
        work_date: str,
        work_day: WorkDay | None,
        segments: list[WorkSegment],
        absences: list[Absence],
        now_dt: datetime | None = None,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> DayMetrics:
        now = now_dt or self.settings.now()
        tz = self.settings.tz
        today_str = now.date().isoformat()
        min_unit = t("min_unit", lang)

        if work_day is None:
            return DayMetrics(
                work_date=work_date,
                user=user,
                work_day=None,
                mode_label=t("mode_none", lang),
                arrival_display="—",
                departure_display="—",
                absence_intervals=(),
                lunch_display="—",
                lunch_total_minutes=0,
                lunch_excess_minutes=0,
                late_minutes=0,
                total_absence_minutes=0,
                office_presence_minutes=0,
                remote_worked_minutes=0,
                office_total_display="—",
            )

        # Режим рабочего дня
        if work_day.had_office and work_day.had_remote:
            first_mode = segments[0].mode if segments else "office"
            if first_mode == "remote":
                mode_label = t("mode_mixed_ro", lang)
            else:
                mode_label = t("mode_mixed_or", lang)
        elif work_day.had_office:
            mode_label = t("mode_office", lang)
        elif work_day.had_remote:
            mode_label = t("mode_remote", lang)
        elif work_day.current_status == "late_notice":
            mode_label = t("mode_late", lang)
        else:
            mode_label = t("mode_not_started", lang)

        # Длительность рабочих сегментов
        office_gross = 0
        remote_gross = 0
        for seg in segments:
            dur, _ = self._duration_of_interval(
                seg.start_time,
                seg.end_time,
                seg.duration_minutes,
                work_date,
                now,
            )
            if seg.mode == "office":
                office_gross += dur
            elif seg.mode == "remote":
                remote_gross += dur

        # Отлучки, обед и опоздание
        lunch_total = 0
        lunch_parts: list[str] = []
        non_lunch_absence_total = 0
        absence_intervals: list[str] = []
        office_breaks_all = 0
        remote_breaks_all = 0
        late_minutes = work_day.late_minutes

        for ab in absences:
            dur, is_open = self._duration_of_interval(
                ab.start_time,
                ab.end_time,
                ab.duration_minutes,
                work_date,
                now,
                is_late=(ab.absence_type == "late"),
            )
            start_hm = format_hm(ab.start_time, tz)
            if is_open:
                end_label = t("end_now", lang) if work_date == today_str else t("end_unclosed", lang)
                dur_prefix = "~"
            else:
                end_label = format_hm(ab.end_time, tz)
                dur_prefix = ""

            if ab.during_mode == "office":
                office_breaks_all += dur
            elif ab.during_mode == "remote":
                remote_breaks_all += dur

            if ab.is_lunch:
                lunch_total += dur
                lunch_parts.append(f"{start_hm} – {end_label} ({dur_prefix}{dur} {min_unit})")
            else:
                if ab.absence_type == "late":
                    late_minutes = max(late_minutes, dur)
                non_lunch_absence_total += dur
                short_reason = self._short_absence_reason(ab, lang=lang)
                absence_intervals.append(
                    f"{start_hm} – {end_label} ({dur_prefix}{dur} {min_unit}, {short_reason})"
                )

        # Обед до LUNCH_FREE_MINUTES (30 мин) НЕ засчитывается в общее отсутствие.
        # Если обед превысил лимит, в отсутствие идёт только превышение.
        free_lunch = self.settings.lunch_free_minutes
        lunch_excess = max(0, lunch_total - free_lunch)
        total_absence = non_lunch_absence_total + lunch_excess

        if lunch_parts:
            lunch_display = "; ".join(lunch_parts)
            if lunch_excess > 0:
                lunch_display += t("lunch_over_limit", lang, free=free_lunch, excess=lunch_excess)
        else:
            lunch_display = "—"

        office_presence = max(0, office_gross - office_breaks_all)
        remote_worked = max(0, remote_gross - remote_breaks_all)

        # Отображение времени прихода и ухода
        if work_day.first_start_time:
            arrival_display = format_hm(work_day.first_start_time, tz)
            if late_minutes > 0:
                arrival_display += t("late_short", lang, minutes=late_minutes)
            if (
                work_day.had_office
                and work_day.had_remote
                and work_day.office_first_arrival
                and work_day.office_first_arrival != work_day.first_start_time
            ):
                arrival_display += t(
                    "office_since_short",
                    lang,
                    hm=format_hm(work_day.office_first_arrival, tz),
                )
        else:
            arrival_display = "—"

        if work_day.end_time:
            departure_display = format_hm(work_day.end_time, tz)
        elif work_date == today_str:
            departure_display = t("dep_in_progress", lang)
        else:
            departure_display = t("dep_unclosed", lang)

        # Итоговое время в офисе
        if work_day.had_office and work_day.had_remote:
            office_total_display = (
                f"{format_duration_loc(office_presence, lang)} "
                f"({t('remote_short_tag', lang, duration=format_duration_loc(remote_worked, lang))})"
            )
        elif work_day.had_office:
            office_total_display = format_duration_loc(office_presence, lang)
        elif work_day.had_remote:
            office_total_display = t(
                "zero_min_remote",
                lang,
                duration=format_duration_loc(remote_worked, lang),
            )
        else:
            office_total_display = "—"

        return DayMetrics(
            work_date=work_date,
            user=user,
            work_day=work_day,
            mode_label=mode_label,
            arrival_display=arrival_display,
            departure_display=departure_display,
            absence_intervals=tuple(absence_intervals),
            lunch_display=lunch_display,
            lunch_total_minutes=lunch_total,
            lunch_excess_minutes=lunch_excess,
            late_minutes=late_minutes,
            total_absence_minutes=total_absence,
            office_presence_minutes=office_presence,
            remote_worked_minutes=remote_worked,
            office_total_display=office_total_display,
        )

    @staticmethod
    def _short_absence_reason(ab: Absence, *, lang: str = DEFAULT_LANGUAGE) -> str:
        if ab.reason:
            return ab.reason
        return absence_type_label(ab.absence_type, lang)

    # ------------------------------------------------------------------
    # Персональный статус сотрудника за сегодня
    # ------------------------------------------------------------------

    async def build_user_today_summary(self, user: User) -> str:
        lang = user.language
        now = self.settings.now()
        today_str = now.date().isoformat()
        wd = await self.db.get_work_day(user.id, today_str)
        segments = await self.db.get_segments_for_day(wd.id) if wd else []
        absences = await self.db.get_absences_for_day(wd.id) if wd else []
        m = self.compute_day_metrics(user, today_str, wd, segments, absences, now, lang=lang)

        safe_name = html.escape(user.full_name)
        lines = [
            t("today_header", lang, date=format_date_ru(today_str)),
            t("today_employee", lang, name=safe_name),
            t(
                "today_schedule",
                lang,
                work_start=self.settings.work_start_str,
                work_end=self.settings.work_end_str,
            ),
            "",
        ]

        if wd is None:
            lines.append(t("today_not_started", lang))
            lines.append(
                t(
                    "today_start_hint",
                    lang,
                    office_btn=t("btn_office_start", lang),
                    remote_btn=t("btn_remote_start", lang),
                )
            )
            return "\n".join(lines)

        open_abs = next((a for a in absences if a.end_time is None), None)
        status_line = self._format_current_status_badge(wd, open_abs, now, lang=lang)
        lines.append(t("today_cur_state", lang, state=status_line))
        lines.append(t("today_mode", lang, mode=html.escape(m.mode_label)))
        lines.append(t("today_arrival", lang, arrival=html.escape(m.arrival_display)))
        lines.append(t("today_departure", lang, departure=html.escape(m.departure_display)))

        if m.lunch_total_minutes > 0:
            lines.append(t("today_lunch", lang, lunch=html.escape(m.lunch_display)))
        else:
            lines.append(t("today_lunch_none", lang))

        if m.absence_intervals:
            lines.append(t("today_absences_header", lang))
            for item in m.absence_intervals:
                lines.append(f"  • {html.escape(item)}")
        else:
            lines.append(t("today_absences_none", lang))

        lines.append(
            t(
                "today_total_absence",
                lang,
                free=self.settings.lunch_free_minutes,
                duration=format_duration_loc(m.total_absence_minutes, lang),
                minutes=m.total_absence_minutes,
            )
        )
        lines.append(t("today_office_total", lang, office=html.escape(m.office_total_display)))
        return "\n".join(lines)

    def _format_current_status_badge(
        self,
        wd: WorkDay | None,
        open_absence: Absence | None,
        now: datetime,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> str:
        tz = self.settings.tz
        if wd is None:
            return t("badge_none", lang)
        if wd.current_status == "office":
            since = format_hm(wd.office_first_arrival or wd.first_start_time, tz)
            extra = (
                t("badge_office_late", lang, minutes=wd.late_minutes)
                if wd.late_minutes > 0
                else ""
            )
            return t("badge_office", lang, since=since, extra=extra)
        if wd.current_status == "remote":
            since = format_hm(wd.first_start_time, tz)
            return t("badge_remote", lang, since=since)
        if wd.current_status == "late_notice":
            if open_absence is not None:
                return t("badge_late_with_reason", lang, reason=html.escape(open_absence.reason))
            return t("badge_late", lang)
        if wd.current_status == "absent":
            if open_absence is not None:
                start_dt = parse_iso_dt(open_absence.start_time, tz)
                elapsed = calc_minutes(start_dt, now)
                start_hm = format_hm(start_dt, tz)
                if open_absence.is_lunch:
                    return t("badge_lunch", lang, hm=start_hm, elapsed=elapsed)
                return t(
                    "badge_absent_detail",
                    lang,
                    hm=start_hm,
                    elapsed=elapsed,
                    reason=html.escape(open_absence.reason),
                )
            return t("badge_absent", lang)
        # finished
        start_hm = format_hm(wd.first_start_time, tz)
        end_hm = format_hm(wd.end_time, tz)
        return t("badge_finished", lang, start_hm=start_hm, end_hm=end_hm)

    # ------------------------------------------------------------------
    # Live-статус для администратора («Кто сейчас где»)
    # ------------------------------------------------------------------

    async def build_live_status_text(
        self,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> tuple[str, dict[int, str]]:
        now = self.settings.now()
        today_str = now.date().isoformat()
        users = await self.db.list_users()
        work_days = await self.db.get_work_days_range(today_str, today_str)
        absences = await self.db.get_absences_range(today_str, today_str)

        wd_by_user = {wd.user_id: wd for wd in work_days}
        open_abs_by_wd = {a.work_day_id: a for a in absences if a.end_time is None}

        status_badges: dict[int, str] = {}
        buckets: dict[str, list[str]] = {
            "office": [],
            "remote": [],
            "lunch": [],
            "absent": [],
            "late_notice": [],
            "finished": [],
            "none": [],
        }

        for user in users:
            wd = wd_by_user.get(user.id)
            open_abs = open_abs_by_wd.get(wd.id) if wd else None
            safe_name = html.escape(user.full_name)
            line = (
                f"• <b>{safe_name}</b> — "
                f"{self._format_current_status_badge(wd, open_abs, now, lang=lang)}"
            )

            if wd is None:
                status_badges[user.id] = "⚪"
                buckets["none"].append(line)
            elif wd.current_status == "office":
                status_badges[user.id] = "🏢"
                buckets["office"].append(line)
            elif wd.current_status == "remote":
                status_badges[user.id] = "🏠"
                buckets["remote"].append(line)
            elif wd.current_status == "absent":
                if open_abs and open_abs.is_lunch:
                    status_badges[user.id] = "🍽"
                    buckets["lunch"].append(line)
                else:
                    status_badges[user.id] = "🚪"
                    buckets["absent"].append(line)
            elif wd.current_status == "late_notice":
                status_badges[user.id] = "⏰"
                buckets["late_notice"].append(line)
            else:
                status_badges[user.id] = "🏁"
                buckets["finished"].append(line)

        header = t(
            "live_header",
            lang,
            date=format_date_ru(today_str),
            now_hm=now.strftime("%H:%M"),
            total=len(users),
            c_office=len(buckets["office"]),
            c_remote=len(buckets["remote"]),
            c_lunch=len(buckets["lunch"]),
            c_absent=len(buckets["absent"]),
            c_late=len(buckets["late_notice"]),
            c_finished=len(buckets["finished"]),
            c_none=len(buckets["none"]),
        )

        sections = [
            (t("live_sec_office", lang), buckets["office"]),
            (t("live_sec_remote", lang), buckets["remote"]),
            (t("live_sec_lunch", lang), buckets["lunch"]),
            (t("live_sec_absent", lang), buckets["absent"]),
            (t("live_sec_late", lang), buckets["late_notice"]),
            (t("live_sec_finished", lang), buckets["finished"]),
            (t("live_sec_none", lang), buckets["none"]),
        ]

        parts = [header]
        if not users:
            parts.append(t("live_no_users", lang))
        else:
            for title, items in sections:
                if items:
                    parts.append(f"\n<b>{title} ({len(items)}):</b>")
                    parts.extend(items)

        return "\n".join(parts), status_badges

    async def get_today_status_badges(self) -> dict[int, str]:
        _, badges = await self.build_live_status_text()
        return badges

    # ------------------------------------------------------------------
    # Сбор данных и генерация отчётов (текст + Excel .xlsx)
    # ------------------------------------------------------------------

    async def collect_report_data(
        self,
        start_date: str,
        end_date: str,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> tuple[list[DayMetrics], list[DetailedLogRow]]:
        now = self.settings.now()
        tz = self.settings.tz
        today_str = now.date().isoformat()

        users = await self.db.list_users()
        user_by_id = {u.id: u for u in users}

        work_days = await self.db.get_work_days_range(start_date, end_date)
        segments = await self.db.get_segments_range(start_date, end_date)
        absences = await self.db.get_absences_range(start_date, end_date)

        segs_by_wd: dict[int, list[WorkSegment]] = defaultdict(list)
        for seg in segments:
            segs_by_wd[seg.work_day_id].append(seg)

        abs_by_wd: dict[int, list[Absence]] = defaultdict(list)
        for ab in absences:
            abs_by_wd[ab.work_day_id].append(ab)

        metrics: list[DayMetrics] = []
        if start_date == end_date:
            # Для отчёта за один день показываем ВСЕХ зарегистрированных сотрудников
            wd_by_user = {wd.user_id: wd for wd in work_days}
            for user in users:
                wd = wd_by_user.get(user.id)
                m = self.compute_day_metrics(
                    user,
                    start_date,
                    wd,
                    segs_by_wd.get(wd.id, []) if wd else [],
                    abs_by_wd.get(wd.id, []) if wd else [],
                    now,
                    lang=lang,
                )
                metrics.append(m)
        else:
            # Для периода выводим все зафиксированные рабочие дни в хронологическом порядке
            sorted_wds = sorted(
                work_days,
                key=lambda w: (
                    w.work_date,
                    user_by_id[w.user_id].full_name.lower()
                    if w.user_id in user_by_id
                    else "",
                ),
            )
            for wd in sorted_wds:
                user = user_by_id.get(wd.user_id)
                if user is None:
                    continue
                m = self.compute_day_metrics(
                    user,
                    wd.work_date,
                    wd,
                    segs_by_wd.get(wd.id, []),
                    abs_by_wd.get(wd.id, []),
                    now,
                    lang=lang,
                )
                metrics.append(m)

        # Детальный лог всех событий (Лист 2)
        log_rows: list[DetailedLogRow] = []

        for seg in segments:
            user = user_by_id.get(seg.user_id)
            if user is None:
                continue
            dur, is_open = self._duration_of_interval(
                seg.start_time,
                seg.end_time,
                seg.duration_minutes,
                seg.work_date,
                now,
            )
            event_type = (
                t("event_office", lang) if seg.mode == "office" else t("event_remote", lang)
            )
            end_hm = (
                (
                    t("dep_in_progress", lang)
                    if seg.work_date == today_str
                    else t("dep_unclosed", lang)
                )
                if is_open
                else format_hm(seg.end_time, tz)
            )
            log_rows.append(
                DetailedLogRow(
                    work_date=seg.work_date,
                    full_name=user.full_name,
                    event_type=event_type,
                    start_hm=format_hm(seg.start_time, tz),
                    end_hm=end_hm,
                    duration_minutes=dur,
                    comment=seg.comment,
                    sort_key=(seg.work_date, seg.start_time, user.full_name.lower(), 0),
                )
            )

        for ab in absences:
            user = user_by_id.get(ab.user_id)
            if user is None:
                continue
            dur, is_open = self._duration_of_interval(
                ab.start_time,
                ab.end_time,
                ab.duration_minutes,
                ab.work_date,
                now,
                is_late=(ab.absence_type == "late"),
            )
            event_type = absence_type_label(ab.absence_type, lang)
            end_hm = (
                (
                    t("dep_in_progress", lang)
                    if ab.work_date == today_str
                    else t("dep_unclosed", lang)
                )
                if is_open
                else format_hm(ab.end_time, tz)
            )
            comment = ab.reason
            if ab.is_lunch:
                free = self.settings.lunch_free_minutes
                if dur <= free:
                    comment = t("lunch_within_note", lang, comment=comment, free=free)
                else:
                    comment = t(
                        "lunch_over_note",
                        lang,
                        comment=comment,
                        free=free,
                        excess=dur - free,
                    )
            log_rows.append(
                DetailedLogRow(
                    work_date=ab.work_date,
                    full_name=user.full_name,
                    event_type=event_type,
                    start_hm=format_hm(ab.start_time, tz),
                    end_hm=end_hm,
                    duration_minutes=dur,
                    comment=comment,
                    sort_key=(ab.work_date, ab.start_time, user.full_name.lower(), 1),
                )
            )

        log_rows.sort(key=lambda r: r.sort_key)
        return metrics, log_rows

    async def generate_report(
        self,
        start_date: str,
        end_date: str,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> tuple[str, bytes, str]:
        """Возвращает (краткая текстовая сводка HTML, байты .xlsx, имя файла)."""
        metrics, log_rows = await self.collect_report_data(start_date, end_date, lang=lang)
        summary_text = self._build_text_summary(start_date, end_date, metrics, lang=lang)
        excel_bytes = self._build_excel_bytes(start_date, end_date, metrics, log_rows, lang=lang)

        if start_date == end_date:
            filename = f"attendance_{start_date}.xlsx"
        else:
            filename = f"attendance_{start_date}_to_{end_date}.xlsx"

        return summary_text, excel_bytes, filename

    def _build_text_summary(
        self,
        start_date: str,
        end_date: str,
        metrics: list[DayMetrics],
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> str:
        is_single_day = start_date == end_date
        if is_single_day:
            title = t("rep_title_day", lang, date=format_date_ru(start_date))
        else:
            title = t(
                "rep_title_period",
                lang,
                start=format_date_ru(start_date),
                end=format_date_ru(end_date),
            )

        lines = [title]
        if not metrics:
            lines.append(t("rep_empty", lang))
            return "\n".join(lines)

        if is_single_day:
            office_cnt = sum(1 for m in metrics if m.work_day and m.work_day.had_office)
            remote_cnt = sum(
                1
                for m in metrics
                if m.work_day and m.work_day.had_remote and not m.work_day.had_office
            )
            missing_cnt = sum(1 for m in metrics if m.work_day is None)
            lines.append(
                t(
                    "rep_day_counts",
                    lang,
                    total=len(metrics),
                    office=office_cnt,
                    remote=remote_cnt,
                    missing=missing_cnt,
                )
            )
            for m in metrics:
                safe_name = html.escape(m.user.full_name)
                if m.work_day is None:
                    lines.append(t("rep_day_missing_row", lang, name=safe_name))
                    continue
                icon = (
                    "🔄"
                    if (m.work_day.had_office and m.work_day.had_remote)
                    else ("🏢" if m.work_day.had_office else "🏠")
                )
                abs_info = (
                    t(
                        "rep_abs_some",
                        lang,
                        duration=format_duration_loc(m.total_absence_minutes, lang),
                    )
                    if m.total_absence_minutes > 0
                    else t("rep_abs_none", lang)
                )
                lunch_info = (
                    t("rep_lunch_part", lang, minutes=m.lunch_total_minutes)
                    if m.lunch_total_minutes > 0
                    else ""
                )
                lines.append(
                    t(
                        "rep_day_row",
                        lang,
                        icon=icon,
                        name=safe_name,
                        mode=html.escape(m.mode_label),
                        arrival=html.escape(m.arrival_display),
                        departure=html.escape(m.departure_display),
                        office=html.escape(m.office_total_display),
                        abs_info=abs_info,
                        lunch_info=lunch_info,
                    )
                )
                if m.absence_intervals:
                    lines.append(
                        f"   🚪 {html.escape('; '.join(m.absence_intervals))}"
                    )
        else:
            # Агрегация по сотрудникам для краткой сводки в чат
            by_user: dict[int, list[DayMetrics]] = defaultdict(list)
            for m in metrics:
                by_user[m.user.id].append(m)

            lines.append(
                t(
                    "rep_period_counts",
                    lang,
                    shifts=len(metrics),
                    users=len(by_user),
                )
            )
            for user_metrics in sorted(
                by_user.values(), key=lambda lst: lst[0].user.full_name.lower()
            ):
                u = user_metrics[0].user
                days_total = len(user_metrics)
                days_office = sum(
                    1
                    for m in user_metrics
                    if m.work_day and m.work_day.had_office and not m.work_day.had_remote
                )
                days_remote = sum(
                    1
                    for m in user_metrics
                    if m.work_day and m.work_day.had_remote and not m.work_day.had_office
                )
                days_mixed = sum(
                    1
                    for m in user_metrics
                    if m.work_day and m.work_day.had_office and m.work_day.had_remote
                )
                tot_abs = sum(m.total_absence_minutes for m in user_metrics)
                tot_office = sum(m.office_presence_minutes for m in user_metrics)
                tot_remote = sum(m.remote_worked_minutes for m in user_metrics)

                lines.append(
                    t(
                        "rep_period_row",
                        lang,
                        name=html.escape(u.full_name),
                        days_total=days_total,
                        days_office=days_office,
                        days_remote=days_remote,
                        days_mixed=days_mixed,
                        tot_office=format_duration_loc(tot_office, lang),
                        tot_remote=format_duration_loc(tot_remote, lang),
                        tot_abs=format_duration_loc(tot_abs, lang),
                        tot_abs_min=tot_abs,
                    )
                )

        lines.append(t("rep_excel_footer", lang))
        return "\n".join(lines)

    def _build_excel_bytes(
        self,
        start_date: str,
        end_date: str,
        metrics: list[DayMetrics],
        log_rows: list[DetailedLogRow],
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> bytes:
        wb = Workbook()
        is_single_day = start_date == end_date

        # Стили
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        body_font = Font(name="Calibri", size=11, color="111111")
        bold_font = Font(name="Calibri", size=11, bold=True, color="111111")

        zebra_fill = PatternFill(start_color="F7F9FC", end_color="F7F9FC", fill_type="solid")
        office_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
        remote_fill = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")
        mixed_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
        missing_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
        warn_fill = PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid")

        thin_side = Side(style="thin", color="D9D9D9")
        border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

        align_header = Alignment(horizontal="center", vertical="center", wrap_text=True)
        align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
        align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)

        # --------------------------------------------------------------
        # Лист 1: Сводка за день / Сводка по дням
        # --------------------------------------------------------------
        ws1 = wb.active
        ws1.title = t("xls_sheet_day", lang) if is_single_day else t("xls_sheet_days", lang)

        base_headers = [
            t("xls_col_name", lang),
            t("xls_col_mode", lang),
            t("xls_col_arrival", lang),
            t("xls_col_departure", lang),
            t("xls_col_absences", lang),
            t("xls_col_lunch", lang),
            t("xls_col_total_abs", lang),
            t("xls_col_office_total", lang),
        ]
        headers_1 = base_headers if is_single_day else [t("xls_col_date", lang), *base_headers]
        ws1.append(headers_1)
        ws1.row_dimensions[1].height = 30
        for col_idx in range(1, len(headers_1) + 1):
            cell = ws1.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = align_header
            cell.border = border

        offset = 0 if is_single_day else 1
        for row_idx, m in enumerate(metrics, start=2):
            intervals_str = "\n".join(m.absence_intervals) if m.absence_intervals else "—"
            row_values: list[object] = [
                m.user.full_name,
                m.mode_label,
                m.arrival_display,
                m.departure_display,
                intervals_str,
                m.lunch_display,
                m.total_absence_minutes,
                m.office_total_display,
            ]
            if not is_single_day:
                row_values.insert(0, format_date_ru(m.work_date))

            ws1.append(row_values)

            # Высота строки зависит от количества интервалов отлучек
            line_count = max(1, len(m.absence_intervals))
            ws1.row_dimensions[row_idx].height = max(22, line_count * 17)

            for col_idx in range(1, len(headers_1) + 1):
                cell = ws1.cell(row=row_idx, column=col_idx)
                cell.font = body_font
                cell.border = border
                if row_idx % 2 == 1:
                    cell.fill = zebra_fill

                # Выравнивание
                if col_idx in (1 + offset, 5 + offset, 6 + offset):
                    cell.alignment = align_left
                else:
                    cell.alignment = align_center

            # Цветовое выделение колонки «Режим работы»
            mode_cell = ws1.cell(row=row_idx, column=2 + offset)
            if m.work_day is None:
                mode_cell.fill = missing_fill
            elif m.work_day.had_office and m.work_day.had_remote:
                mode_cell.fill = mixed_fill
            elif m.work_day.had_office:
                mode_cell.fill = office_fill
            elif m.work_day.had_remote:
                mode_cell.fill = remote_fill

            # Выделение большого времени отсутствия
            abs_cell = ws1.cell(row=row_idx, column=7 + offset)
            if m.total_absence_minutes > 30:
                abs_cell.fill = warn_fill
                abs_cell.font = bold_font

        ws1.freeze_panes = "A2"
        ws1.auto_filter.ref = f"A1:{get_column_letter(len(headers_1))}{max(1, len(metrics) + 1)}"
        self._apply_column_widths(
            ws1,
            min_widths=(
                [24, 30, 22, 14, 42, 26, 20, 24]
                if is_single_day
                else [13, 24, 30, 22, 14, 42, 26, 20, 24]
            ),
            max_width=52,
        )

        # --------------------------------------------------------------
        # Лист 2: Детальный лог всех событий
        # --------------------------------------------------------------
        ws2 = wb.create_sheet(title=t("xls_sheet_log", lang))
        headers_2 = [
            t("xls_col_date", lang),
            t("xls_col_name", lang),
            t("xls_col_event_type", lang),
            t("xls_col_start", lang),
            t("xls_col_end", lang),
            t("xls_col_duration", lang),
            t("xls_col_comment", lang),
        ]
        ws2.append(headers_2)
        ws2.row_dimensions[1].height = 28
        for col_idx in range(1, len(headers_2) + 1):
            cell = ws2.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = align_header
            cell.border = border

        for row_idx, item in enumerate(log_rows, start=2):
            ws2.append(
                [
                    format_date_ru(item.work_date),
                    item.full_name,
                    item.event_type,
                    item.start_hm,
                    item.end_hm,
                    item.duration_minutes,
                    item.comment or "—",
                ]
            )
            ws2.row_dimensions[row_idx].height = 20
            for col_idx in range(1, len(headers_2) + 1):
                cell = ws2.cell(row=row_idx, column=col_idx)
                cell.font = body_font
                cell.border = border
                if row_idx % 2 == 1:
                    cell.fill = zebra_fill
                if col_idx in (2, 3, 7):
                    cell.alignment = align_left
                else:
                    cell.alignment = align_center

        ws2.freeze_panes = "A2"
        ws2.auto_filter.ref = f"A1:{get_column_letter(len(headers_2))}{max(1, len(log_rows) + 1)}"
        self._apply_column_widths(
            ws2,
            min_widths=[13, 24, 22, 15, 15, 20, 42],
            max_width=55,
        )

        # --------------------------------------------------------------
        # Лист 3 (только для многодневного периода): Итоги за период
        # --------------------------------------------------------------
        if not is_single_day:
            ws3 = wb.create_sheet(title=t("xls_sheet_totals", lang))
            headers_3 = [
                t("xls_col_name", lang),
                t("xls_col_total_shifts", lang),
                t("xls_col_days_office", lang),
                t("xls_col_days_remote", lang),
                t("xls_col_days_mixed", lang),
                t("xls_col_late_min", lang),
                t("xls_col_lunch_min", lang),
                t("xls_col_abs_min", lang),
                t("xls_col_office_total", lang),
                t("xls_col_remote_total", lang),
            ]
            ws3.append(headers_3)
            ws3.row_dimensions[1].height = 28
            for col_idx in range(1, len(headers_3) + 1):
                cell = ws3.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = align_header
                cell.border = border

            grouped: dict[int, list[DayMetrics]] = defaultdict(list)
            for m in metrics:
                grouped[m.user.id].append(m)

            sorted_groups = sorted(
                grouped.values(), key=lambda lst: lst[0].user.full_name.lower()
            )
            for row_idx, group in enumerate(sorted_groups, start=2):
                u = group[0].user
                d_office = sum(
                    1
                    for m in group
                    if m.work_day and m.work_day.had_office and not m.work_day.had_remote
                )
                d_remote = sum(
                    1
                    for m in group
                    if m.work_day and m.work_day.had_remote and not m.work_day.had_office
                )
                d_mixed = sum(
                    1
                    for m in group
                    if m.work_day and m.work_day.had_office and m.work_day.had_remote
                )
                sum_late = sum(m.late_minutes for m in group)
                sum_lunch = sum(m.lunch_total_minutes for m in group)
                sum_abs = sum(m.total_absence_minutes for m in group)
                sum_office = sum(m.office_presence_minutes for m in group)
                sum_remote = sum(m.remote_worked_minutes for m in group)

                ws3.append(
                    [
                        u.full_name,
                        len(group),
                        d_office,
                        d_remote,
                        d_mixed,
                        sum_late,
                        sum_lunch,
                        sum_abs,
                        format_duration_loc(sum_office, lang),
                        format_duration_loc(sum_remote, lang),
                    ]
                )
                ws3.row_dimensions[row_idx].height = 21
                for col_idx in range(1, len(headers_3) + 1):
                    cell = ws3.cell(row=row_idx, column=col_idx)
                    cell.font = body_font
                    cell.border = border
                    if row_idx % 2 == 1:
                        cell.fill = zebra_fill
                    cell.alignment = align_left if col_idx == 1 else align_center

            ws3.freeze_panes = "A2"
            ws3.auto_filter.ref = (
                f"A1:{get_column_letter(len(headers_3))}{max(1, len(sorted_groups) + 1)}"
            )
            self._apply_column_widths(
                ws3,
                min_widths=[24, 13, 15, 19, 17, 17, 20, 22, 18, 22],
                max_width=40,
            )

        buffer = BytesIO()
        wb.save(buffer)
        return buffer.getvalue()

    @staticmethod
    def _apply_column_widths(
        ws,
        min_widths: list[int],
        max_width: int = 50,
    ) -> None:
        for idx, min_w in enumerate(min_widths, start=1):
            col_letter = get_column_letter(idx)
            best = min_w
            for cell in ws[col_letter]:
                if cell.value is None:
                    continue
                for line in str(cell.value).splitlines():
                    best = max(best, len(line) + 3)
            ws.column_dimensions[col_letter].width = min(best, max_width)
