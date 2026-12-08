from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import html
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from database import DailyTimesheet, Database, LeaveEvent, OfficeExit, User
from i18n import (
    DEFAULT_LANGUAGE,
    format_duration_loc,
    normalize_lang,
    t,
    ts_status_code,
    ts_status_label,
)


WEEKDAYS_SHORT: dict[str, tuple[str, ...]] = {
    "ru": ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"),
    "ro": ("Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"),
    "en": ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"),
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


@dataclass(frozen=True, slots=True)
class ResolvedDay:
    user_id: int
    work_date: str
    status: str  # present | remote | concediu | medical | absent | day_off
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

    @property
    def worked_hours(self) -> float:
        return round(self.worked_minutes / 60.0, 2)

    @property
    def deducted_hours(self) -> float:
        return round(self.deducted_minutes / 60.0, 2)

    @property
    def arrival_display(self) -> str:
        return format_arrival_str(self.arrival_mode, self.arrival_time, self.arrival_time_end)

    @property
    def is_checked_in(self) -> bool:
        return bool(self.arrival_time)


class TimesheetService:
    """
    Движок презумпции присутствия, ручных правок администратора
    и генерации двух форматов Excel-отчётов (Краткий Табель и Расширенный Почасовой).
    """

    def __init__(self, db: Database, settings: Settings) -> None:
        self.db = db
        self.settings = settings

    def resolve_day(
        self,
        user_id: int,
        work_date: str,
        ts: DailyTimesheet | None,
        exits: list[OfficeExit] | tuple[OfficeExit, ...],
        *,
        now_dt: datetime | None = None,
    ) -> ResolvedDay:
        d = date.fromisoformat(work_date)
        is_weekend = d.weekday() >= 5
        std_min = self.settings.standard_work_minutes
        exits_tuple = tuple(exits)
        open_exit = next((e for e in reversed(exits_tuple) if e.end_time is None), None)

        if ts is None:
            status = "day_off" if is_weekend else "present"
            base_min = 0 if is_weekend else std_min
            deducted = sum(
                max(0, e.duration_minutes or 0)
                for e in exits_tuple
                if e.is_deductible and e.duration_minutes is not None
            )
            worked = max(0, base_min - deducted) if base_min > 0 else 0
            return ResolvedDay(
                user_id=user_id,
                work_date=work_date,
                status=status,
                is_weekend=is_weekend,
                is_default=(deducted == 0),
                is_manual_override=False,
                base_minutes=base_min,
                deducted_minutes=deducted,
                worked_minutes=worked,
                worked_minutes_override=None,
                note="",
                exits=exits_tuple,
                open_exit=open_exit,
            )

        status = ts.status
        base_min = std_min if status in ("present", "remote") else 0
        deducted = max(0, ts.deducted_minutes)
        if ts.worked_minutes_override is not None:
            worked = max(0, ts.worked_minutes_override)
        elif status in ("present", "remote"):
            worked = max(0, base_min - deducted)
        else:
            worked = 0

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
            arrival_mode=ts.arrival_mode,
            arrival_time=ts.arrival_time,
            arrival_time_end=ts.arrival_time_end,
            arrival_marked_by=ts.arrival_marked_by,
            arrival_marked_by_id=ts.arrival_marked_by_id,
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

        ts_map: dict[tuple[int, str], DailyTimesheet] = {
            (row.user_id, row.work_date): row for row in timesheets
        }
        exits_map: dict[tuple[int, str], list[OfficeExit]] = defaultdict(list)
        for ex in exits:
            exits_map[(ex.user_id, ex.work_date)].append(ex)

        matrix: dict[int, dict[str, ResolvedDay]] = {}
        now_dt = self.settings.now()
        for u in users:
            row_map: dict[str, ResolvedDay] = {}
            for d_str in dates:
                row_map[d_str] = self.resolve_day(
                    u.id,
                    d_str,
                    ts_map.get((u.id, d_str)),
                    exits_map.get((u.id, d_str), []),
                    now_dt=now_dt,
                )
            matrix[u.id] = row_map

        return users, dates, matrix, leaves, exits

    async def resolve_user_day(self, user_id: int, work_date: str) -> ResolvedDay:
        ts = await self.db.get_timesheet(user_id, work_date)
        exits = await self.db.get_office_exits_range(work_date, work_date, user_id=user_id)
        return self.resolve_day(user_id, work_date, ts, exits, now_dt=self.settings.now())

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
                status_label=ts_status_label(resolved.status, lc),
                default_hint=default_hint,
                worked_hours=worked_hours_str,
                std_hours=std_hours_str,
                deducted_line=deducted_line,
            ),
        ]

        if resolved.arrival_display:
            adm_tag = (
                " (админ)"
                if lc == "ru"
                else (" (admin)" if lc in ("ro", "en") else " (admin)")
            )
            src = adm_tag if resolved.arrival_marked_by == "admin" else ""
            if lc == "ro":
                lines.append(f"🕘 Sosire la oficiu: <b>{resolved.arrival_display}</b>{src}")
            elif lc == "en":
                lines.append(f"🕘 Workplace arrival: <b>{resolved.arrival_display}</b>{src}")
            else:
                lines.append(f"🕘 Приход на работу: <b>{resolved.arrival_display}</b>{src}")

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

        unit_h = "ч" if lc == "ru" else "h"
        groups: dict[str, list[str]] = {
            "present": [],
            "remote": [],
            "out_now": [],
            "concediu": [],
            "medical": [],
            "other": [],
        }

        for u in users:
            rd = matrix[u.id][today_str]
            name = html.escape(u.full_name)
            hrs = format_hours_str(rd.worked_minutes)
            arr_tag = f" · 🕘 {rd.arrival_display}" if rd.arrival_display else ""
            if rd.open_exit is not None:
                s_hm = format_hm(rd.open_exit.start_time, self.settings.tz)
                icon = "💼" if rd.open_exit.reason_type == "business" else "👤"
                note = f" ({html.escape(rd.open_exit.comment)})" if rd.open_exit.comment else ""
                groups["out_now"].append(f"• {name} — {icon} {s_hm}{note}")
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
        if lc == "ro":
            title_line = f"👀 <b>Status live ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            sub_line = f"<i>Prezumția prezenței: {std_h} h/zi</i>"
            sec_labels = {
                "present": "🏢 Prezent",
                "remote": "🏠 Lucru la distanță",
                "out_now": "🚪 Plecați din oficiu acum",
                "concediu": "🏖 Concediu",
                "medical": "🏥 Concediu medical",
                "other": "📅 Altele / Zi liberă",
            }
        elif lc == "en":
            title_line = f"👀 <b>Live Status ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            sub_line = f"<i>Presumption of presence: {std_h} h/day</i>"
            sec_labels = {
                "present": "🏢 Present",
                "remote": "🏠 Remote Work",
                "out_now": "🚪 Currently Stepped Out",
                "concediu": "🏖 Vacation",
                "medical": "🏥 Sick Leave",
                "other": "📅 Other / Day Off",
            }
        else:
            title_line = f"👀 <b>Текущий статус ({format_date_dmy(today_str)}, {now.strftime('%H:%M')})</b>"
            sub_line = f"<i>Презумпция присутствия: {std_h} ч/день</i>"
            sec_labels = {
                "present": "🏢 Присутствуют",
                "remote": "🏠 Удалённая работа",
                "out_now": "🚪 Вышли из офиса сейчас",
                "concediu": "🏖 Отпуск",
                "medical": "🏥 Больничный",
                "other": "📅 Прочие / Выходной",
            }

        lines = [title_line, sub_line, ""]
        for key in ("present", "remote", "out_now", "concediu", "medical", "other"):
            items = groups[key]
            if not items:
                continue
            lines.append(f"<b>{sec_labels[key]} ({len(items)}):</b>")
            lines.extend(items)
            lines.append("")

        return "\n".join(lines).strip()

    # ------------------------------------------------------------------
    # Excel Format 1: Краткий отчет (Табель / Pontaj для печати и подписи)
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
        wd_names = WEEKDAYS_SHORT[lc]
        compact = len(dates) > 7

        wb = Workbook()
        ws = wb.active
        ws.title = "Tabel Pontaj" if lc == "ro" else ("Табель" if lc == "ru" else "Timesheet")

        # Стили печати (чистый офисный корпоративный стиль)
        title_font = Font(name="Calibri", size=14, bold=True, color="1F2937")
        sub_font = Font(name="Calibri", size=10, italic=True, color="4B5563")
        head_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        body_font = Font(name="Calibri", size=10, color="111827")
        bold_font = Font(name="Calibri", size=10, bold=True, color="111827")

        head_fill = PatternFill("solid", fgColor="1E293B")
        wknd_head_fill = PatternFill("solid", fgColor="475569")
        status_fills = {
            "present": PatternFill("solid", fgColor="ECFDF5"),
            "remote": PatternFill("solid", fgColor="E0F2FE"),
            "concediu": PatternFill("solid", fgColor="FEF3C7"),
            "medical": PatternFill("solid", fgColor="FFE4E6"),
            "absent": PatternFill("solid", fgColor="FEE2E2"),
            "day_off": PatternFill("solid", fgColor="F3F4F6"),
        }
        status_fonts = {
            "present": Font(name="Calibri", size=10, bold=True, color="065F46"),
            "remote": Font(name="Calibri", size=10, bold=True, color="0369A1"),
            "concediu": Font(name="Calibri", size=10, bold=True, color="92400E"),
            "medical": Font(name="Calibri", size=10, bold=True, color="9F1239"),
            "absent": Font(name="Calibri", size=10, bold=True, color="991B1B"),
            "day_off": Font(name="Calibri", size=9, color="9CA3AF"),
        }
        thin = Side(style="thin", color="CBD5E1")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
        align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)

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

        # Заголовок документа
        title_str = (
            "TABEL DE PONTAJ (RAPORT SCURT)"
            if lc == "ro"
            else ("ТАБЕЛЬ УЧЁТА РАБОЧЕГО ВРЕМЕНИ (КРАТКИЙ)" if lc == "ru" else "ATTENDANCE TIMESHEET (BRIEF)")
        )
        period_str = (
            format_date_dmy(start_date)
            if start_date == end_date
            else f"{format_date_dmy(start_date)} – {format_date_dmy(end_date)}"
        )
        ws.merge_cells(f"A1:{last_col_letter}1")
        ws["A1"] = f"{title_str} · {period_str}"
        ws["A1"].font = title_font
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[1].height = 24

        std_h_str = format_hours_str(self.settings.standard_work_minutes)
        legend_items = ", ".join(
            f"{ts_status_code(st, lc)} = {ts_status_label(st, lc)}"
            for st in ("present", "remote", "concediu", "medical", "day_off", "absent")
        )
        ws.merge_cells(f"A2:{last_col_letter}2")
        if lc == "ro":
            ws["A2"] = f"Normă: {std_h_str} h/zi · {legend_items} (* = deducere personală)"
        elif lc == "en":
            ws["A2"] = f"Norm: {std_h_str} h/day · {legend_items} (* = personal deduction)"
        else:
            ws["A2"] = f"Норма: {std_h_str} ч/день · {legend_items} (* = личный вычет)"
        ws["A2"].font = sub_font
        ws.row_dimensions[2].height = 17

        # Шапка таблицы (строка 4)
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
            c.fill = wknd_head_fill if dt_obj.weekday() >= 5 else head_fill

        sum_start_col = 3 + len(dates)
        for offset, (col_title, _) in enumerate(summary_cols):
            ws.cell(row=header_row, column=sum_start_col + offset, value=col_title)

        ws.row_dimensions[header_row].height = 28
        for col_i in range(1, total_cols + 1):
            cell = ws.cell(row=header_row, column=col_i)
            cell.font = head_font
            if cell.fill.fill_type is None:
                cell.fill = head_fill
            cell.alignment = align_center
            cell.border = border

        unit_h = "ч" if lc == "ru" else "h"
        adm_short = "админ" if lc == "ru" else "admin"
        has_any_arrival = False
        has_range_arrival = False
        # Строки сотрудников
        for row_num, u in enumerate(users, start=1):
            r_idx = header_row + row_num
            row_has_arrival = False

            c_no = ws.cell(row=r_idx, column=1, value=row_num)
            c_no.font = body_font
            c_no.alignment = align_center
            c_no.border = border

            c_name = ws.cell(row=r_idx, column=2, value=u.full_name)
            c_name.font = bold_font
            c_name.alignment = align_left
            c_name.border = border

            counts = defaultdict(int)
            for idx, d_str in enumerate(dates, start=3):
                rd = matrix[u.id][d_str]
                counts[rd.status] += 1
                if compact:
                    val = ts_status_code(rd.status, lc)
                    if rd.deducted_minutes > 0 and rd.status in ("present", "remote"):
                        val = f"{val}*"
                    if rd.arrival_display and rd.status in ("present", "remote"):
                        val = f"{val}\n{rd.arrival_display}"
                        row_has_arrival = True
                        has_any_arrival = True
                        if rd.arrival_mode == "range":
                            has_range_arrival = True
                else:
                    val = ts_status_label(rd.status, lc)
                    if rd.deducted_minutes > 0 and rd.status in ("present", "remote"):
                        val = f"{val} (-{format_hours_str(rd.deducted_minutes)}{unit_h})"
                    if rd.arrival_display and rd.status in ("present", "remote"):
                        src_sfx = f" ({adm_short})" if rd.arrival_marked_by == "admin" else ""
                        val = f"{val}\n{rd.arrival_display}{src_sfx}"
                        row_has_arrival = True
                        has_any_arrival = True
                        if rd.arrival_mode == "range":
                            has_range_arrival = True
                c = ws.cell(row=r_idx, column=idx, value=val)
                c.fill = status_fills.get(rd.status, status_fills["present"])
                c.font = status_fonts.get(rd.status, body_font)
                c.alignment = align_center
                c.border = border

            ws.row_dimensions[r_idx].height = 30 if row_has_arrival else 24

            work_days_total = counts["present"] + counts["remote"]
            summary_vals = [
                counts["present"],
                counts["remote"],
                counts["concediu"],
                counts["medical"],
                work_days_total,
                "",  # пустая ячейка для подписи
            ]
            for offset, sval in enumerate(summary_vals):
                c = ws.cell(row=r_idx, column=sum_start_col + offset, value=sval)
                c.font = bold_font if offset == 4 else body_font
                c.alignment = align_center
                c.border = border

        # Блок подписей HR / Руководителя внизу
        footer_row = header_row + len(users) + 3
        ws.cell(
            row=footer_row,
            column=2,
            value=(
                "Întocmit (HR): ______________________"
                if lc == "ro"
                else ("Составил (HR): ______________________" if lc == "ru" else "Prepared by (HR): ______________________")
            ),
        ).font = body_font
        ws.cell(
            row=footer_row + 2,
            column=2,
            value=(
                "Aprobat (Director): ___________________"
                if lc == "ro"
                else ("Утвердил (Руководитель): ___________________" if lc == "ru" else "Approved by (Director): ___________________")
            ),
        ).font = body_font

        # Ширины колонок и настройки печати A4 Landscape
        ws.column_dimensions["A"].width = 4.5
        ws.column_dimensions["B"].width = 26
        if compact:
            day_col_w = 10.5 if has_range_arrival else (7.2 if has_any_arrival else 4.6)
        else:
            day_col_w = 17.5 if has_any_arrival else 14.5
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

        buf = BytesIO()
        wb.save(buf)
        return buf.getvalue()

    # ------------------------------------------------------------------
    # Excel Format 2: Расширенный отчет (Почасовой + Журнал выходов и событий)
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
        wd_names = WEEKDAYS_SHORT[lc]
        users_by_id = {u.id: u for u in users}
        std_min = self.settings.standard_work_minutes

        wb = Workbook()

        # --- Лист 1: Почасовой табель ---
        ws1 = wb.active
        ws1.title = "Ore lucrate" if lc == "ro" else ("Почасовой табель" if lc == "ru" else "Hourly Report")

        title_font = Font(name="Calibri", size=14, bold=True, color="1F2937")
        sub_font = Font(name="Calibri", size=10, italic=True, color="4B5563")
        head_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        body_font = Font(name="Calibri", size=10, color="111827")
        bold_font = Font(name="Calibri", size=10, bold=True, color="111827")

        head_fill = PatternFill("solid", fgColor="0F172A")
        wknd_head_fill = PatternFill("solid", fgColor="475569")
        deduct_fill = PatternFill("solid", fgColor="FFF7ED")
        remote_fill = PatternFill("solid", fgColor="E0F2FE")
        leave_fill = PatternFill("solid", fgColor="FEF3C7")
        med_fill = PatternFill("solid", fgColor="FFE4E6")
        wknd_fill = PatternFill("solid", fgColor="F3F4F6")
        zebra_fill = PatternFill("solid", fgColor="F8FAFC")

        thin = Side(style="thin", color="CBD5E1")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
        align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)

        is_single_day = len(dates) == 1
        adm_short = "админ" if lc == "ru" else "admin"
        summary_headers = (
            [
                "Normă (h)",
                "Lucrat (h)",
                "Oficiu (h)",
                "Distanță (h)",
                "Deduceri pers. (h)",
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
                    "Vacation (d)",
                    "Sick Leave (d)",
                ]
            )
        )
        if is_single_day:
            summary_headers.append(
                "Ora sosirii" if lc == "ro" else ("Время прихода" if lc == "ru" else "Arrival Time")
            )
        total_cols = 2 + len(dates) + len(summary_headers)
        last_col = get_column_letter(total_cols)

        period_str = (
            format_date_dmy(start_date)
            if start_date == end_date
            else f"{format_date_dmy(start_date)} – {format_date_dmy(end_date)}"
        )
        ws1.merge_cells(f"A1:{last_col}1")
        ws1["A1"] = (
            f"RAPORT EXTINS PE ORE · {period_str}"
            if lc == "ro"
            else (f"РАСШИРЕННЫЙ ПОЧАСОВОЙ ОТЧЁТ · {period_str}" if lc == "ru" else f"DETAILED HOURLY REPORT · {period_str}")
        )
        ws1["A1"].font = title_font
        ws1.row_dimensions[1].height = 24

        ws1.merge_cells(f"A2:{last_col}2")
        if lc == "ro":
            ws1["A2"] = (
                f"Prezumția prezenței: {format_hours_str(std_min)} h/zi lucr. · "
                "Ieșirile în interes de serviciu nu se scad; ieșirile personale, sosirile și editările admin sunt incluse."
            )
        elif lc == "en":
            ws1["A2"] = (
                f"Presumption of presence: {format_hours_str(std_min)} h/workday · "
                "Work business exits are not deducted; personal exits, arrivals and admin overrides are included."
            )
        else:
            ws1["A2"] = (
                f"Презумпция присутствия: {format_hours_str(std_min)} ч/раб. день · "
                "Выходы по рабочим делам не вычитаются; личные выходы, время прихода и правки админа учтены."
            )
        ws1["A2"].font = sub_font
        ws1.row_dimensions[2].height = 17

        header_row = 4
        ws1.cell(row=header_row, column=1, value="№")
        ws1.cell(
            row=header_row,
            column=2,
            value="Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee"),
        )
        for idx, d_str in enumerate(dates, start=3):
            dt_obj = date.fromisoformat(d_str)
            c = ws1.cell(
                row=header_row,
                column=idx,
                value=f"{dt_obj.strftime('%d')}\n{wd_names[dt_obj.weekday()]}",
            )
            c.fill = wknd_head_fill if dt_obj.weekday() >= 5 else head_fill

        sum_start_col = 3 + len(dates)
        for offset, h_title in enumerate(summary_headers):
            ws1.cell(row=header_row, column=sum_start_col + offset, value=h_title)

        ws1.row_dimensions[header_row].height = 28
        for col_i in range(1, total_cols + 1):
            c = ws1.cell(row=header_row, column=col_i)
            c.font = head_font
            if c.fill.fill_type is None:
                c.fill = head_fill
            c.alignment = align_center
            c.border = border

        norm_weekdays = sum(1 for d_str in dates if date.fromisoformat(d_str).weekday() < 5)
        period_norm_hours = round((norm_weekdays * std_min) / 60.0, 2)

        for row_num, u in enumerate(users, start=1):
            r_idx = header_row + row_num
            ws1.row_dimensions[r_idx].height = 22

            c_no = ws1.cell(row=r_idx, column=1, value=row_num)
            c_no.font = body_font
            c_no.alignment = align_center
            c_no.border = border

            c_name = ws1.cell(row=r_idx, column=2, value=u.full_name)
            c_name.font = bold_font
            c_name.alignment = align_left
            c_name.border = border

            tot_worked = 0
            tot_office = 0
            tot_remote = 0
            tot_deduct = 0
            days_concediu = 0
            days_medical = 0

            for idx, d_str in enumerate(dates, start=3):
                rd = matrix[u.id][d_str]
                tot_worked += rd.worked_minutes
                if rd.status == "present":
                    tot_office += rd.worked_minutes
                elif rd.status == "remote":
                    tot_remote += rd.worked_minutes
                elif rd.status == "concediu":
                    days_concediu += 1
                elif rd.status == "medical":
                    days_medical += 1
                tot_deduct += rd.deducted_minutes

                c = ws1.cell(row=r_idx, column=idx)
                if rd.status == "day_off" and rd.worked_minutes == 0:
                    c.value = "—"
                    c.fill = wknd_fill
                    c.font = Font(name="Calibri", size=9, color="9CA3AF")
                elif rd.status == "concediu" and rd.worked_minutes == 0:
                    c.value = ts_status_code("concediu", lc)
                    c.fill = leave_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="92400E")
                elif rd.status == "medical" and rd.worked_minutes == 0:
                    c.value = ts_status_code("medical", lc)
                    c.fill = med_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="9F1239")
                elif rd.status == "absent" and rd.worked_minutes == 0:
                    c.value = 0
                    c.fill = med_fill
                    c.font = Font(name="Calibri", size=10, bold=True, color="991B1B")
                else:
                    c.value = rd.worked_hours
                    c.number_format = "0.##"
                    if rd.deducted_minutes > 0 or rd.is_manual_override:
                        c.fill = deduct_fill
                        c.font = Font(name="Calibri", size=10, bold=True, color="C2410C")
                    elif rd.status == "remote":
                        c.fill = remote_fill
                        c.font = Font(name="Calibri", size=10, bold=True, color="0369A1")
                    else:
                        c.font = body_font
                        if row_num % 2 == 0:
                            c.fill = zebra_fill
                c.alignment = align_center
                c.border = border

            sum_values: list[object] = [
                period_norm_hours,
                round(tot_worked / 60.0, 2),
                round(tot_office / 60.0, 2),
                round(tot_remote / 60.0, 2),
                round(tot_deduct / 60.0, 2),
                days_concediu,
                days_medical,
            ]
            if is_single_day:
                only_rd = matrix[u.id][dates[0]]
                if only_rd.arrival_display:
                    sfx = f" ({adm_short})" if only_rd.arrival_marked_by == "admin" else ""
                    sum_values.append(f"{only_rd.arrival_display}{sfx}")
                else:
                    sum_values.append("—")
            for offset, sval in enumerate(sum_values):
                c = ws1.cell(row=r_idx, column=sum_start_col + offset, value=sval)
                c.font = bold_font if offset == 1 else body_font
                if offset < 5:
                    c.number_format = "0.##"
                c.alignment = align_center
                c.border = border

        ws1.column_dimensions["A"].width = 4.5
        ws1.column_dimensions["B"].width = 25
        for idx in range(3, 3 + len(dates)):
            ws1.column_dimensions[get_column_letter(idx)].width = 5.4
        for offset in range(len(summary_headers)):
            col_w = 19.0 if (is_single_day and offset == len(summary_headers) - 1) else 13.5
            ws1.column_dimensions[get_column_letter(sum_start_col + offset)].width = col_w

        ws1.freeze_panes = "C5"
        ws1.page_setup.orientation = ws1.ORIENTATION_LANDSCAPE
        ws1.page_setup.paperSize = ws1.PAPERSIZE_A4
        ws1.sheet_properties.pageSetUpPr.fitToPage = True
        ws1.page_setup.fitToWidth = 1
        ws1.page_setup.fitToHeight = 0

        # --- Лист 2: Детальный журнал выходов, отпусков и ручных правок ---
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
            c.font = head_font
            c.fill = head_fill
            c.alignment = align_center
            c.border = border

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

        # Добавляем отметки прихода и ручные правки администратора
        admin_edit_prefix = (
            "Editare admin" if lc == "ro" else ("Правка админа" if lc == "ru" else "Admin edit")
        )
        arrival_sheet_rows: list[tuple[str, str, str, str, str, str, float, str]] = []
        for u in users:
            for d_str in dates:
                rd = matrix[u.id][d_str]
                if rd.arrival_display:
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
                    log_rows.append(
                        (
                            format_date_dmy(d_str),
                            u.full_name,
                            arr_ev,
                            rd.arrival_display,
                            0.0,
                            rd.note,
                        )
                    )
                    mode_lbl = (
                        ("Interval sosire" if lc == "ro" else ("Период прихода" if lc == "ru" else "Arrival window"))
                        if rd.arrival_mode == "range"
                        else ("Oră exactă" if lc == "ro" else ("Точное время" if lc == "ru" else "Exact time"))
                    )
                    by_lbl = (
                        ("Administrator" if lc == "ro" else ("Администратор" if lc == "ru" else "Administrator"))
                        if rd.arrival_marked_by == "admin"
                        else ("Angajat" if lc == "ro" else ("Сотрудник" if lc == "ru" else "Employee"))
                    )
                    arrival_sheet_rows.append(
                        (
                            format_date_dmy(d_str),
                            u.full_name,
                            rd.arrival_display,
                            mode_lbl,
                            by_lbl,
                            ts_status_label(rd.status, lc),
                            rd.worked_hours,
                            rd.note,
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
                c.font = body_font
                c.border = border
                c.alignment = align_left if col_i in (2, 3, 6) else align_center
                if col_i == 5:
                    c.number_format = "0.##"
                if idx % 2 == 1:
                    c.fill = zebra_fill

        col_widths_2 = [22, 26, 40, 18, 13, 38]
        for idx, w in enumerate(col_widths_2, start=1):
            ws2.column_dimensions[get_column_letter(idx)].width = w
        ws2.freeze_panes = "A2"
        ws2.auto_filter.ref = f"A1:F{max(1, len(log_rows) + 1)}"

        # --- Лист 3: Журнал приходов (точные отметки и периоды прихода) ---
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
            c.font = head_font
            c.fill = head_fill
            c.alignment = align_center
            c.border = border

        arrival_sheet_rows.sort(key=lambda r: (r[0], r[1].lower()))
        for idx, row_vals in enumerate(arrival_sheet_rows, start=2):
            ws3.append(list(row_vals))
            ws3.row_dimensions[idx].height = 20
            for col_i in range(1, len(arr_headers) + 1):
                c = ws3.cell(row=idx, column=col_i)
                c.font = bold_font if col_i == 3 else body_font
                c.border = border
                c.alignment = align_left if col_i in (2, 8) else align_center
                if col_i == 7:
                    c.number_format = "0.##"
                if idx % 2 == 1:
                    c.fill = zebra_fill

        col_widths_3 = [14, 26, 22, 18, 18, 16, 11, 36]
        for idx, w in enumerate(col_widths_3, start=1):
            ws3.column_dimensions[get_column_letter(idx)].width = w
        ws3.freeze_panes = "A2"
        ws3.auto_filter.ref = f"A1:H{max(1, len(arrival_sheet_rows) + 1)}"

        buf = BytesIO()
        wb.save(buf)
        return buf.getvalue()
