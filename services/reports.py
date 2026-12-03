from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
import html
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import Settings, calc_minutes, format_duration, format_hm, parse_iso_dt
from database import ABSENCE_TYPE_LABELS, Absence, Database, User, WorkDay, WorkSegment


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
        self.db = db
        self.settings = settings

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
    ) -> DayMetrics:
        now = now_dt or self.settings.now()
        tz = self.settings.tz
        today_str = now.date().isoformat()

        if work_day is None:
            return DayMetrics(
                work_date=work_date,
                user=user,
                work_day=None,
                mode_label="Не отмечался",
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
                mode_label = "Смешанный (Дистанционка + Офис)"
            else:
                mode_label = "Смешанный (Офис + Дистанционка)"
        elif work_day.had_office:
            mode_label = "Офис"
        elif work_day.had_remote:
            mode_label = "Дистанционная работа"
        elif work_day.current_status == "late_notice":
            mode_label = "Опоздание (в пути)"
        else:
            mode_label = "Не приступил"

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
                end_label = "сейчас" if work_date == today_str else "не закрыто"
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
                lunch_parts.append(f"{start_hm} – {end_label} ({dur_prefix}{dur} мин)")
            else:
                if ab.absence_type == "late":
                    late_minutes = max(late_minutes, dur)
                non_lunch_absence_total += dur
                short_reason = self._short_absence_reason(ab)
                absence_intervals.append(
                    f"{start_hm} – {end_label} ({dur_prefix}{dur} мин, {short_reason})"
                )

        # Обед до LUNCH_FREE_MINUTES (30 мин) НЕ засчитывается в общее отсутствие.
        # Если обед превысил лимит, в отсутствие идёт только превышение.
        free_lunch = self.settings.lunch_free_minutes
        lunch_excess = max(0, lunch_total - free_lunch)
        total_absence = non_lunch_absence_total + lunch_excess

        if lunch_parts:
            lunch_display = "; ".join(lunch_parts)
            if lunch_excess > 0:
                lunch_display += f" [сверх {free_lunch} мин: +{lunch_excess} мин]"
        else:
            lunch_display = "—"

        office_presence = max(0, office_gross - office_breaks_all)
        remote_worked = max(0, remote_gross - remote_breaks_all)

        # Отображение времени прихода и ухода
        if work_day.first_start_time:
            arrival_display = format_hm(work_day.first_start_time, tz)
            if late_minutes > 0:
                arrival_display += f" (опозд. {late_minutes} мин)"
            if (
                work_day.had_office
                and work_day.had_remote
                and work_day.office_first_arrival
                and work_day.office_first_arrival != work_day.first_start_time
            ):
                arrival_display += f" [офис с {format_hm(work_day.office_first_arrival, tz)}]"
        else:
            arrival_display = "—"

        if work_day.end_time:
            departure_display = format_hm(work_day.end_time, tz)
        elif work_date == today_str:
            departure_display = "В процессе"
        else:
            departure_display = "Не закрыто"

        # Итоговое время в офисе
        if work_day.had_office and work_day.had_remote:
            office_total_display = (
                f"{format_duration(office_presence)} "
                f"(дист.: {format_duration(remote_worked)})"
            )
        elif work_day.had_office:
            office_total_display = format_duration(office_presence)
        elif work_day.had_remote:
            office_total_display = f"0 мин (дист.: {format_duration(remote_worked)})"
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
    def _short_absence_reason(ab: Absence) -> str:
        if ab.reason:
            return ab.reason
        return ABSENCE_TYPE_LABELS.get(ab.absence_type, ab.absence_type)

    # ------------------------------------------------------------------
    # Персональный статус сотрудника за сегодня
    # ------------------------------------------------------------------

    async def build_user_today_summary(self, user: User) -> str:
        now = self.settings.now()
        today_str = now.date().isoformat()
        wd = await self.db.get_work_day(user.id, today_str)
        segments = await self.db.get_segments_for_day(wd.id) if wd else []
        absences = await self.db.get_absences_for_day(wd.id) if wd else []
        m = self.compute_day_metrics(user, today_str, wd, segments, absences, now)

        safe_name = html.escape(user.full_name)
        lines = [
            f"📋 <b>Мой статус — {format_date_ru(today_str)}</b>",
            f"👤 Сотрудник: <b>{safe_name}</b>",
            f"🕘 График: {self.settings.work_start_str} – {self.settings.work_end_str}",
            "",
        ]

        if wd is None:
            lines.append("Статус: ⚪ <b>Рабочий день ещё не начат</b>")
            lines.append(
                "Нажмите «🏢 В офисе (Начать день)» или «🏠 Удалённая работа»."
            )
            return "\n".join(lines)

        open_abs = next((a for a in absences if a.end_time is None), None)
        status_line = self._format_current_status_badge(wd, open_abs, now)
        lines.append(f"Текущее состояние: {status_line}")
        lines.append(f"Режим дня: <b>{html.escape(m.mode_label)}</b>")
        lines.append(f"Приход / старт: <b>{html.escape(m.arrival_display)}</b>")
        lines.append(f"Уход: <b>{html.escape(m.departure_display)}</b>")

        if m.lunch_total_minutes > 0:
            lines.append(f"🍽 Обед: {html.escape(m.lunch_display)}")
        else:
            lines.append("🍽 Обед: не брался")

        if m.absence_intervals:
            lines.append("\n🚪 <b>Интервалы отсутствия:</b>")
            for item in m.absence_intervals:
                lines.append(f"  • {html.escape(item)}")
        else:
            lines.append("\n🚪 Отлучек за сегодня: нет")

        lines.append(
            f"\n⏱ Суммарное отсутствие (без {self.settings.lunch_free_minutes} мин обеда): "
            f"<b>{format_duration(m.total_absence_minutes)} ({m.total_absence_minutes} мин)</b>"
        )
        lines.append(f"🏢 Фактически в офисе: <b>{html.escape(m.office_total_display)}</b>")
        return "\n".join(lines)

    def _format_current_status_badge(
        self,
        wd: WorkDay | None,
        open_absence: Absence | None,
        now: datetime,
    ) -> str:
        tz = self.settings.tz
        if wd is None:
            return "⚪ Не отмечался"
        if wd.current_status == "office":
            since = format_hm(wd.office_first_arrival or wd.first_start_time, tz)
            extra = f", опоздание {wd.late_minutes} мин" if wd.late_minutes > 0 else ""
            return f"🏢 <b>В офисе</b> (с {since}{extra})"
        if wd.current_status == "remote":
            since = format_hm(wd.first_start_time, tz)
            return f"🏠 <b>На дистанционке</b> (с {since})"
        if wd.current_status == "late_notice":
            if open_absence is not None:
                return f"⏰ <b>Опаздывает</b> ({html.escape(open_absence.reason)})"
            return "⏰ <b>Опаздывает</b>"
        if wd.current_status == "absent":
            if open_absence is not None:
                start_dt = parse_iso_dt(open_absence.start_time, tz)
                elapsed = calc_minutes(start_dt, now)
                start_hm = format_hm(start_dt, tz)
                if open_absence.is_lunch:
                    return f"🍽 <b>На обеде</b> (вышел в {start_hm}, {elapsed} мин)"
                return (
                    f"🚪 <b>Отсутствует</b> (вышел в {start_hm}, {elapsed} мин — "
                    f"{html.escape(open_absence.reason)})"
                )
            return "🚪 <b>Отсутствует</b>"
        # finished
        start_hm = format_hm(wd.first_start_time, tz)
        end_hm = format_hm(wd.end_time, tz)
        return f"🏁 <b>Завершил день</b> ({start_hm} – {end_hm})"

    # ------------------------------------------------------------------
    # Live-статус для администратора («Кто сейчас где»)
    # ------------------------------------------------------------------

    async def build_live_status_text(self) -> tuple[str, dict[int, str]]:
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
            line = f"• <b>{safe_name}</b> — {self._format_current_status_badge(wd, open_abs, now)}"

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

        header = (
            f"👀 <b>Кто сейчас где — {format_date_ru(today_str)} "
            f"({now.strftime('%H:%M')})</b>\n"
            f"Всего сотрудников: <b>{len(users)}</b> | "
            f"🏢 {len(buckets['office'])} | "
            f"🏠 {len(buckets['remote'])} | "
            f"🍽 {len(buckets['lunch'])} | "
            f"🚪 {len(buckets['absent'])} | "
            f"⏰ {len(buckets['late_notice'])} | "
            f"🏁 {len(buckets['finished'])} | "
            f"⚪ {len(buckets['none'])}\n"
        )

        sections = [
            ("🏢 В офисе", buckets["office"]),
            ("🏠 На дистанционке", buckets["remote"]),
            ("🍽 На обеде", buckets["lunch"]),
            ("🚪 Вышли / Отсутствуют", buckets["absent"]),
            ("⏰ Опаздывают", buckets["late_notice"]),
            ("🏁 Завершили день", buckets["finished"]),
            ("⚪ Не отмечались", buckets["none"]),
        ]

        parts = [header]
        if not users:
            parts.append("В базе пока нет зарегистрированных сотрудников.")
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
            event_type = "Работа в офисе" if seg.mode == "office" else "Удалённая работа"
            end_hm = (
                ("В процессе" if seg.work_date == today_str else "Не закрыто")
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
            event_type = ABSENCE_TYPE_LABELS.get(ab.absence_type, ab.absence_type)
            end_hm = (
                ("В процессе" if ab.work_date == today_str else "Не закрыто")
                if is_open
                else format_hm(ab.end_time, tz)
            )
            comment = ab.reason
            if ab.is_lunch:
                free = self.settings.lunch_free_minutes
                if dur <= free:
                    comment = f"{comment} (в пределах бесплатного лимита {free} мин)"
                else:
                    comment = f"{comment} (превышение лимита {free} мин на {dur - free} мин)"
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
    ) -> tuple[str, bytes, str]:
        """Возвращает (краткая текстовая сводка HTML, байты .xlsx, имя файла)."""
        metrics, log_rows = await self.collect_report_data(start_date, end_date)
        summary_text = self._build_text_summary(start_date, end_date, metrics)
        excel_bytes = self._build_excel_bytes(start_date, end_date, metrics, log_rows)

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
    ) -> str:
        is_single_day = start_date == end_date
        if is_single_day:
            title = f"📊 <b>Сводка за {format_date_ru(start_date)}</b>"
        else:
            title = (
                f"📊 <b>Сводка за период {format_date_ru(start_date)} – "
                f"{format_date_ru(end_date)}</b>"
            )

        lines = [title]
        if not metrics:
            lines.append("\nЗа выбранный период записей не найдено.")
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
                f"Всего: <b>{len(metrics)}</b> | Офис/смешанный: <b>{office_cnt}</b> | "
                f"Дистанционка: <b>{remote_cnt}</b> | Не отмечались: <b>{missing_cnt}</b>\n"
            )
            for m in metrics:
                safe_name = html.escape(m.user.full_name)
                if m.work_day is None:
                    lines.append(f"⚪ <b>{safe_name}</b> — не отмечался")
                    continue
                icon = (
                    "🔄"
                    if (m.work_day.had_office and m.work_day.had_remote)
                    else ("🏢" if m.work_day.had_office else "🏠")
                )
                abs_info = (
                    f"отсутствие {format_duration(m.total_absence_minutes)}"
                    if m.total_absence_minutes > 0
                    else "без отлучек"
                )
                lunch_info = (
                    f", обед {m.lunch_total_minutes} мин"
                    if m.lunch_total_minutes > 0
                    else ""
                )
                lines.append(
                    f"{icon} <b>{safe_name}</b> ({html.escape(m.mode_label)})\n"
                    f"   ⏱ {html.escape(m.arrival_display)} – {html.escape(m.departure_display)} | "
                    f"В офисе: <b>{html.escape(m.office_total_display)}</b> | "
                    f"{abs_info}{lunch_info}"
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
                f"Зафиксировано рабочих смен: <b>{len(metrics)}</b> "
                f"(сотрудников: <b>{len(by_user)}</b>)\n"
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
                    f"👤 <b>{html.escape(u.full_name)}</b> — смен: {days_total} "
                    f"(🏢 {days_office}, 🏠 {days_remote}, 🔄 {days_mixed})\n"
                    f"   В офисе: <b>{format_duration(tot_office)}</b> | "
                    f"Дист.: <b>{format_duration(tot_remote)}</b> | "
                    f"Отсутствие: <b>{format_duration(tot_abs)} ({tot_abs} мин)</b>"
                )

        lines.append("\n📎 Полный отчёт прикреплён в Excel-файле ниже.")
        return "\n".join(lines)

    def _build_excel_bytes(
        self,
        start_date: str,
        end_date: str,
        metrics: list[DayMetrics],
        log_rows: list[DetailedLogRow],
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
        ws1.title = "Сводка за день" if is_single_day else "Сводка по дням"

        base_headers = [
            "Имя Фамилия",
            "Режим работы (Офис / Дистанционка)",
            "Время прихода",
            "Время ухода",
            "Интервалы отлучек (с ... до ...)",
            "Обед",
            "Общее время отсутствия (мин)",
            "Итого в офисе",
        ]
        headers_1 = base_headers if is_single_day else ["Дата", *base_headers]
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
        ws2 = wb.create_sheet(title="Детальный лог событий")
        headers_2 = [
            "Дата",
            "Имя Фамилия",
            "Тип события",
            "Начало (HH:MM)",
            "Конец (HH:MM)",
            "Длительность (мин)",
            "Комментарий/Причина",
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
            ws3 = wb.create_sheet(title="Итоги за период")
            headers_3 = [
                "Имя Фамилия",
                "Всего смен",
                "Дней в офисе",
                "Дней дистанционно",
                "Смешанных дней",
                "Опозданий (мин)",
                "Суммарный обед (мин)",
                "Общее отсутствие (мин)",
                "Итого в офисе",
                "Итого на дистанционке",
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
                        format_duration(sum_office),
                        format_duration(sum_remote),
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
