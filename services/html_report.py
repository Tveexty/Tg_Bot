from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
import html
import json
from typing import Any, Sequence

from config import Settings, format_hm
from database import LeaveEvent, OfficeExit, User

MONTHS_RO: tuple[str, ...] = (
    "Ianuarie",
    "Februarie",
    "Martie",
    "Aprilie",
    "Mai",
    "Iunie",
    "Iulie",
    "August",
    "Septembrie",
    "Octombrie",
    "Noiembrie",
    "Decembrie",
)

MONTHS_RO_SHORT: tuple[str, ...] = (
    "Ian",
    "Feb",
    "Mar",
    "Apr",
    "Mai",
    "Iun",
    "Iul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)

WEEKDAYS_RO_SHORT: tuple[str, ...] = ("Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du")

STATUS_RO_LABEL: dict[str, str] = {
    "present": "Prezent",
    "remote": "Lucru la distanță",
    "concediu": "Concediu",
    "medical": "Concediu medical",
    "absent": "Absent",
    "day_off": "Liber",
    "no_data": "Fără date",
}

STATUS_RO_CODE: dict[str, str] = {
    "present": "P",
    "remote": "D",
    "concediu": "C",
    "medical": "M",
    "absent": "A",
    "day_off": "L",
    "no_data": "—",
}


def _dmy(iso_date: str) -> str:
    return date.fromisoformat(iso_date).strftime("%d.%m.%Y")


def _hours_str(minutes: int) -> str:
    hrs = round(max(0, int(minutes)) / 60.0, 2)
    if abs(hrs - round(hrs)) < 1e-6:
        return str(int(round(hrs)))
    return f"{hrs:.2f}".rstrip("0").rstrip(".")


def _format_exits_ro(exits: Sequence[OfficeExit], settings: Settings) -> list[dict[str, Any]]:
    tz = settings.tz
    out: list[dict[str, Any]] = []
    for ex in exits:
        s_hm = format_hm(ex.start_time, tz)
        e_hm = format_hm(ex.end_time, tz) if ex.end_time else "în desfășurare"
        dur_min = ex.duration_minutes or 0
        out.append(
            {
                "s": s_hm,
                "e": e_hm,
                "r": ex.reason_type,
                "ded": bool(ex.is_deductible),
                "dm": dur_min,
                "c": ex.comment or "",
            }
        )
    return out


def _resolve_departure_ro(
    rd: Any,
    settings: Settings,
    today_str: str,
    now_hm: str,
) -> tuple[str, bool]:
    """Возвращает (отображение ухода на румынском, is_exact_recorded)."""
    dep = getattr(rd, "departure_time", None)
    if dep:
        marker = getattr(rd, "departure_marked_by", None)
        if marker == "auto":
            return f"{dep} (auto)", True
        if marker == "admin":
            return f"{dep} (admin)", True
        return str(dep), True
    if rd.status not in ("present", "remote"):
        return "—", False
    if rd.work_date > today_str:
        return "—", False
    if rd.work_date == today_str and now_hm < settings.work_end_str:
        return "În desfășurare", False
    return f"{settings.work_end_str} (program)", False


def build_romanian_html_report(
    *,
    start_date: str,
    end_date: str,
    users: list[User],
    dates: list[str],
    matrix: dict[int, dict[str, Any]],
    leaves: list[LeaveEvent],
    exits: list[OfficeExit],
    settings: Settings,
    report_format: str = "detailed",
    now: datetime | None = None,
    options: dict[str, Any] | None = None,
) -> bytes:
    """
    Генерирует автономный интерактивный многостраничный HTML-отчёт строго на румынском языке.
    Берёт только фактические данные (начиная с даты регистрации каждого сотрудника и без будущих дней наперёд).
    Поддерживает периоды: 1 день, произвольный диапазон, весь месяц и полный год (365/366 дней),
    с переключением страниц (Rezumat / Tabel pe Luni / Detaliat pe Zile / Jurnal Sosiri /
    Concedii și Ieșiri / Tabel Semnături), фильтрами, пагинацией и печатью в PDF.
    """
    now_dt = now or settings.now()
    today_str = now_dt.date().isoformat()
    now_hm = now_dt.strftime("%H:%M")
    tz = settings.tz
    users_by_id = {u.id: u for u in users}

    # Группируем даты по месяцам (YYYY-MM)
    all_months_order: list[str] = []
    months_dates: dict[str, list[str]] = defaultdict(list)
    for d_str in dates:
        ym = d_str[:7]
        if ym not in months_dates:
            all_months_order.append(ym)
        months_dates[ym].append(d_str)

    # Оставляем только сотрудников и месяцы, по которым реально есть данные (без будущего и до регистрации)
    active_users = [
        u for u in users if any(matrix[u.id][d].has_data for d in dates)
    ]
    months_order = [
        ym
        for ym in all_months_order
        if any(matrix[u.id][d].has_data for u in active_users for d in months_dates[ym])
    ]

    is_single_day = len(dates) == 1
    is_full_year = (
        len(all_months_order) == 12
        and start_date.endswith("-01-01")
        and end_date.endswith("-12-31")
        and start_date[:4] == end_date[:4]
    )

    eff_end = min(end_date, today_str) if end_date > today_str else end_date
    if is_single_day:
        period_title = f"Raport Zilnic · {_dmy(start_date)}"
        period_badge = _dmy(start_date)
    elif is_full_year:
        yr = start_date[:4]
        period_title = f"Raport Anual · {yr}"
        if eff_end >= start_date:
            period_badge = f"Anul {yr} (date până la {_dmy(eff_end)})"
        else:
            period_badge = f"Anul {yr}"
    elif len(all_months_order) == 1:
        y_num, m_num = int(all_months_order[0][:4]), int(all_months_order[0][5:7])
        m_name = MONTHS_RO[m_num - 1]
        period_title = f"Raport Lunar · {m_name} {y_num}"
        period_badge = f"{_dmy(start_date)} – {_dmy(end_date)}"
    else:
        period_title = f"Raport de Pontaj · {_dmy(start_date)} – {_dmy(end_date)}"
        period_badge = f"{_dmy(start_date)} – {_dmy(end_date)}"

    # Подготовка компактного JSON-пейлоада для клиентской навигации по страницам
    months_meta = []
    for ym in months_order:
        y_num, m_num = int(ym[:4]), int(ym[5:7])
        m_dates = months_dates[ym]
        months_meta.append(
            {
                "ym": ym,
                "name": MONTHS_RO[m_num - 1],
                "short": MONTHS_RO_SHORT[m_num - 1],
                "label": f"{MONTHS_RO[m_num - 1]} {y_num}",
                "dates": m_dates,
            }
        )

    users_payload = [
        {
            "id": u.id,
            "name": u.full_name,
            "role": "Administrator" if u.is_admin else "Angajat",
            "reg_date": u.start_date,
            "reg_dmy": _dmy(u.start_date) if u.start_date else "—",
        }
        for u in active_users
    ]

    # Матрица в компактном виде (только дни с реальными данными!) + сводки + журнал приходов
    days_payload: dict[str, dict[str, dict[str, Any]]] = {}
    summary_rows: list[dict[str, Any]] = []
    arrival_rows: list[dict[str, Any]] = []

    kpi_total_worked_min = 0
    kpi_total_norm_min = 0
    kpi_total_deduct_min = 0
    kpi_present_days = 0
    kpi_remote_days = 0
    kpi_concediu_days = 0
    kpi_medical_days = 0
    kpi_absent_days = 0
    kpi_arrivals_count = 0
    kpi_daily_rows = 0
    active_workdays_set: set[str] = set()

    for u in active_users:
        u_key = str(u.id)
        u_days: dict[str, dict[str, Any]] = {}
        u_norm_weekdays = 0
        u_worked = 0
        u_office = 0
        u_remote = 0
        u_deduct = 0
        u_present_d = 0
        u_remote_d = 0
        u_concediu_d = 0
        u_medical_d = 0
        u_absent_d = 0
        u_arrivals = 0
        u_exits_cnt = 0
        u_arr_samples: list[int] = []
        u_monthly_min: dict[str, int | None] = {ym: None for ym in months_order}
        u_monthly_present: dict[str, int] = {ym: 0 for ym in months_order}

        for d_str in dates:
            rd = matrix[u.id][d_str]
            if not rd.has_data:
                continue

            ym = d_str[:7]
            kpi_daily_rows += 1
            if not rd.is_weekend and d_str <= today_str:
                u_norm_weekdays += 1
                active_workdays_set.add(d_str)

            u_worked += rd.worked_minutes
            u_deduct += rd.deducted_minutes
            if ym in u_monthly_min:
                u_monthly_min[ym] = (u_monthly_min[ym] or 0) + rd.worked_minutes

            if rd.status == "present" and d_str <= today_str:
                u_office += rd.worked_minutes
                u_present_d += 1
                if ym in u_monthly_present:
                    u_monthly_present[ym] += 1
            elif rd.status == "remote" and d_str <= today_str:
                u_remote += rd.worked_minutes
                u_remote_d += 1
                if ym in u_monthly_present:
                    u_monthly_present[ym] += 1
            elif rd.status == "concediu":
                u_concediu_d += 1
                if rd.worked_minutes > 0 and d_str <= today_str:
                    u_office += rd.worked_minutes
            elif rd.status == "medical":
                u_medical_d += 1
                if rd.worked_minutes > 0 and d_str <= today_str:
                    u_office += rd.worked_minutes
            elif rd.status == "absent":
                u_absent_d += 1

            dep_disp, dep_exact = _resolve_departure_ro(rd, settings, today_str, now_hm)
            ex_list = _format_exits_ro(rd.exits, settings)
            u_exits_cnt += len(ex_list)

            arr_disp = rd.arrival_display or ""
            arr_auto = (
                f"{settings.work_start_str} (auto)"
                if (not arr_disp and rd.status in ("present", "remote") and d_str <= today_str)
                else ""
            )
            arr_m: int | None = None
            if rd.arrival_time and ":" in rd.arrival_time:
                try:
                    _ah, _am = rd.arrival_time[:5].split(":", 1)
                    arr_m = int(_ah) * 60 + int(_am)
                    if d_str <= today_str:
                        u_arr_samples.append(arr_m)
                except ValueError:
                    arr_m = None
            sess_list = [
                {
                    "s": s.start_time,
                    "e": s.end_time or "",
                    "sb": s.start_marked_by,
                    "eb": s.end_marked_by or "",
                }
                for s in rd.sessions
            ]
            sess_disp = rd.sessions_display or ""

            if arr_disp:
                u_arrivals += 1
                kpi_arrivals_count += 1
            if arr_disp or rd.departure_time or sess_list:
                if rd.has_multiple_sessions:
                    row_mode = "Intervale multiple"
                    row_by = "Administrator" if rd.arrival_marked_by == "admin" else "Angajat"
                elif arr_disp:
                    row_mode = "Interval sosire" if rd.arrival_mode == "range" else "Oră exactă"
                    row_by = "Administrator" if rd.arrival_marked_by == "admin" else "Angajat"
                else:
                    if rd.departure_marked_by == "auto":
                        row_mode = "Auto-încheiere"
                        row_by = "Auto"
                    elif rd.departure_marked_by == "admin":
                        row_mode = "Plecare (admin)"
                        row_by = "Administrator"
                    else:
                        row_mode = "Plecare"
                        row_by = "Angajat"
                arrival_rows.append(
                    {
                        "d": d_str,
                        "dmy": _dmy(d_str),
                        "ym": ym,
                        "uid": u.id,
                        "name": u.full_name,
                        "arr": sess_disp or arr_disp or arr_auto or "—",
                        "mode": row_mode,
                        "by": row_by,
                        "st": rd.status,
                        "dep": dep_disp,
                        "wm": rd.worked_minutes,
                        "n": rd.note or "",
                    }
                )

            cell: dict[str, Any] = {
                "s": rd.status,
                "wm": rd.worked_minutes,
                "dm": rd.deducted_minutes,
                "dep": dep_disp,
            }
            if arr_disp:
                cell["a"] = arr_disp
                cell["am"] = rd.arrival_mode or "exact"
                cell["ab"] = rd.arrival_marked_by or "self"
            elif arr_auto:
                cell["aa"] = arr_auto
            if arr_m is not None:
                cell["arr_m"] = arr_m
            if sess_list:
                cell["ss"] = sess_list
                cell["sd"] = sess_disp
            if dep_exact:
                cell["de"] = 1
                cell["de_hm"] = rd.departure_time or dep_disp
            if rd.is_manual_override:
                cell["ov"] = 1
            if rd.note:
                cell["n"] = rd.note
            if ex_list:
                cell["ex"] = ex_list

            u_days[d_str] = cell

        days_payload[u_key] = u_days

        u_norm_min = u_norm_weekdays * settings.standard_work_minutes
        u_balance_min = u_worked - u_norm_min
        u_overtime_min = max(0, u_balance_min)
        u_avg_arr_m = (
            int(round(sum(u_arr_samples) / len(u_arr_samples)))
            if u_arr_samples
            else None
        )
        kpi_total_norm_min += u_norm_min
        kpi_total_worked_min += u_worked
        kpi_total_deduct_min += u_deduct
        kpi_present_days += u_present_d
        kpi_remote_days += u_remote_d
        kpi_concediu_days += u_concediu_d
        kpi_medical_days += u_medical_d
        kpi_absent_days += u_absent_d

        summary_rows.append(
            {
                "uid": u.id,
                "name": u.full_name,
                "role": "Administrator" if u.is_admin else "Angajat",
                "reg_date": u.start_date,
                "reg_dmy": _dmy(u.start_date) if u.start_date else "—",
                "norm_m": u_norm_min,
                "worked_m": u_worked,
                "balance_m": u_balance_min,
                "overtime_m": u_overtime_min,
                "office_m": u_office,
                "remote_m": u_remote,
                "deduct_m": u_deduct,
                "present_d": u_present_d,
                "remote_d": u_remote_d,
                "concediu_d": u_concediu_d,
                "medical_d": u_medical_d,
                "absent_d": u_absent_d,
                "arrivals": u_arrivals,
                "avg_arr_m": u_avg_arr_m,
                "exits": u_exits_cnt,
                "months_m": u_monthly_min,
                "months_p": u_monthly_present,
            }
        )

    leaves_payload = []
    for lv in leaves:
        u = users_by_id.get(lv.user_id)
        if u is None:
            continue
        d1 = date.fromisoformat(lv.start_date)
        d2 = date.fromisoformat(lv.end_date)
        span_days = max(1, (d2 - d1).days + 1)
        leaves_payload.append(
            {
                "uid": u.id,
                "name": u.full_name,
                "type": lv.event_type,
                "label": STATUS_RO_LABEL.get(lv.event_type, lv.event_type),
                "start": lv.start_date,
                "end": lv.end_date,
                "period": (
                    _dmy(lv.start_date)
                    if lv.start_date == lv.end_date
                    else f"{_dmy(lv.start_date)} – {_dmy(lv.end_date)}"
                ),
                "days": span_days,
                "ym": lv.start_date[:7],
                "comment": lv.comment or "",
            }
        )

    exits_payload = []
    for ex in exits:
        u = users_by_id.get(ex.user_id)
        if u is None:
            continue
        s_hm = format_hm(ex.start_time, tz)
        e_hm = format_hm(ex.end_time, tz) if ex.end_time else "în desfășurare"
        exits_payload.append(
            {
                "uid": u.id,
                "name": u.full_name,
                "date": ex.work_date,
                "dmy": _dmy(ex.work_date),
                "ym": ex.work_date[:7],
                "reason": ex.reason_type,
                "label": (
                    "În interes de serviciu"
                    if ex.reason_type == "business"
                    else "Motive personale"
                ),
                "ded": bool(ex.is_deductible),
                "interval": f"{s_hm} – {e_hm}",
                "dur_m": ex.duration_minutes or 0,
                "comment": ex.comment or "",
            }
        )

    if report_format == "brief":
        default_page = "sign"
    elif is_single_day:
        default_page = "daily"
    elif len(months_order) <= 1:
        default_page = "months" if months_order else "summary"
    else:
        default_page = "summary"

    payload = {
        "meta": {
            "title": period_title,
            "badge": period_badge,
            "start": start_date,
            "end": end_date,
            "today": today_str,
            "generated_at": now_dt.strftime("%d.%m.%Y %H:%M"),
            "work_start": settings.work_start_str,
            "work_end": settings.work_end_str,
            "std_hours": _hours_str(settings.standard_work_minutes),
            "std_minutes": settings.standard_work_minutes,
            "timezone": settings.timezone_name,
            "default_page": default_page,
            "is_single_day": is_single_day,
            "is_full_year": is_full_year,
            "report_format": report_format,
        },
        "kpis": {
            "employees": len(active_users),
            "total_days": len(dates),
            "workdays": len(active_workdays_set),
            "daily_rows": kpi_daily_rows,
            "worked_m": kpi_total_worked_min,
            "norm_m": kpi_total_norm_min,
            "deduct_m": kpi_total_deduct_min,
            "present_d": kpi_present_days,
            "remote_d": kpi_remote_days,
            "concediu_d": kpi_concediu_days,
            "medical_d": kpi_medical_days,
            "absent_d": kpi_absent_days,
            "arrivals": kpi_arrivals_count,
            "leaves_cnt": len(leaves_payload),
            "exits_cnt": len(exits_payload),
        },
        "months": months_meta,
        "users": users_payload,
        "summary": summary_rows,
        "days": days_payload,
        "arrivals": arrival_rows,
        "leaves": leaves_payload,
        "exits": exits_payload,
        "options": options or {},
    }

    safe_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )
    opts = options or {}
    safe_title = html.escape(period_title)
    safe_badge = html.escape(period_badge)
    safe_gen = html.escape(now_dt.strftime("%d.%m.%Y %H:%M"))
    safe_sched = html.escape(
        f"{settings.work_start_str} – {settings.work_end_str} ({_hours_str(settings.standard_work_minutes)} h/zi)"
    )
    safe_org_init = html.escape(
        " · ".join(p for p in (str(opts.get("company") or "").strip(), str(opts.get("department") or "").strip()) if p)
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="ro">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TimeTrack — {safe_title}</title>
  <style id="dynPrintPage">@page {{ size: A4 landscape; margin: 7mm 7mm 8mm 7mm; }}</style>
  <style>
    :root {{
      --bg: #f4f6fa;
      --surface: #ffffff;
      --surface-2: #f8fafc;
      --ink: #0f172a;
      --ink-2: #475569;
      --muted: #64748b;
      --border: #e2e8f0;
      --accent: #1e293b;
      --accent-dark: #0f172a;
      --accent-soft: #e2e8f0;
      --accent-grad: linear-gradient(135deg, #334155 0%, #0f172a 100%);
      --gold: #d97706;
      --gold-soft: #fef3c7;
      --gold-grad: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
      --emerald: #059669;
      --emerald-bg: #ecfdf5;
      --sky: #0284c7;
      --sky-bg: #e0f2fe;
      --amber: #b45309;
      --amber-bg: #fef3c7;
      --rose: #be123c;
      --rose-bg: #ffe4e6;
      --red: #b91c1c;
      --red-bg: #fee2e2;
      --gray-bg: #f1f5f9;
      --shadow: 0 10px 30px -12px rgba(15, 23, 42, 0.12);
      --radius: 16px;
      --font-scale: 1;
    }}
    html[data-accent="emerald"] {{ --accent: #065f46; --accent-dark: #064e3b; --accent-soft: #d1fae5; --accent-grad: linear-gradient(135deg, #059669 0%, #065f46 100%); }}
    html[data-accent="indigo"] {{ --accent: #3730a3; --accent-dark: #312e81; --accent-soft: #e0e7ff; --accent-grad: linear-gradient(135deg, #4f46e5 0%, #312e81 100%); }}
    html[data-accent="ocean"] {{ --accent: #075985; --accent-dark: #0c4a6e; --accent-soft: #e0f2fe; --accent-grad: linear-gradient(135deg, #0284c7 0%, #0c4a6e 100%); }}
    html[data-accent="burgundy"] {{ --accent: #881337; --accent-dark: #4c0519; --accent-soft: #ffe4e6; --accent-grad: linear-gradient(135deg, #be123c 0%, #881337 100%); }}
    html[data-accent="amber"] {{ --accent: #92400e; --accent-dark: #78350f; --accent-soft: #fef3c7; --accent-grad: linear-gradient(135deg, #d97706 0%, #92400e 100%); }}
    [data-theme="dark"] {{
      --bg: #0f1117;
      --surface: #181b24;
      --surface-2: #1f2430;
      --ink: #f1f5f9;
      --ink-2: #cbd5e1;
      --muted: #94a3b8;
      --border: #2a3142;
      --gold-soft: rgba(245, 158, 11, 0.16);
      --emerald-bg: rgba(16, 185, 129, 0.16);
      --sky-bg: rgba(56, 189, 248, 0.16);
      --amber-bg: rgba(245, 158, 11, 0.18);
      --rose-bg: rgba(244, 63, 94, 0.18);
      --red-bg: rgba(239, 68, 68, 0.18);
      --gray-bg: rgba(148, 163, 184, 0.12);
      --shadow: 0 12px 32px -12px rgba(0, 0, 0, 0.48);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
    }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-variant-numeric: tabular-nums; }}
    .wrap {{ max-width: 1480px; margin: 0 auto; padding: 18px 18px 48px; }}

    /* Header */
    .hero {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 20px 24px;
      box-shadow: var(--shadow);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 16px;
    }}
    .brand {{ display: flex; align-items: center; gap: 14px; }}
    .brand-icon {{
      width: 46px; height: 46px; border-radius: 14px;
      background: var(--gold-grad);
      color: #fff; font-weight: 800; font-size: 20px;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 8px 20px -6px rgba(217, 119, 6, 0.55);
      flex-shrink: 0;
    }}
    .brand h1 {{ margin: 0; font-size: 20px; font-weight: 800; letter-spacing: -0.02em; }}
    .brand-meta {{ margin: 4px 0 0; font-size: 13px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 10px; }}
    .badge-ro {{
      display: inline-flex; align-items: center; padding: 2px 8px; border-radius: 999px;
      background: var(--gold-soft); color: var(--gold); font-weight: 700; font-size: 11px;
    }}
    .hero-actions {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .btn {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink);
      padding: 9px 14px; border-radius: 12px; font-size: 13px; font-weight: 600;
      cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
      transition: all 0.16s ease;
    }}
    .btn:hover {{ border-color: var(--gold); color: var(--gold); }}
    .btn-gold {{
      background: var(--gold-grad); color: #fff; border-color: transparent;
      box-shadow: 0 6px 16px -6px rgba(217, 119, 6, 0.6);
    }}
    .btn-gold:hover {{ filter: brightness(1.05); color: #fff; }}

    /* Page Tabs Navigation */
    .page-nav {{
      display: flex; flex-wrap: wrap; gap: 8px;
      background: var(--surface); border: 1px solid var(--border);
      padding: 8px; border-radius: 16px; margin-bottom: 16px;
      box-shadow: var(--shadow);
    }}
    .page-tab {{
      border: 0; background: transparent; color: var(--ink-2);
      padding: 10px 16px; border-radius: 12px; font-size: 13.5px; font-weight: 700;
      cursor: pointer; transition: all 0.15s ease; display: inline-flex; align-items: center; gap: 6px;
    }}
    .page-tab:hover {{ background: var(--surface-2); color: var(--ink); }}
    .page-tab.active {{
      background: var(--gold-grad); color: #fff;
      box-shadow: 0 6px 14px -6px rgba(217, 119, 6, 0.55);
    }}
    .tab-cnt {{
      font-size: 11px; padding: 1px 6px; border-radius: 999px;
      background: rgba(15, 23, 42, 0.08); font-weight: 700;
    }}
    .page-tab.active .tab-cnt {{ background: rgba(255, 255, 255, 0.24); color: #fff; }}

    .page-panel {{ display: none; }}
    .page-panel.active {{ display: block; animation: fadeIn 0.2s ease; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}

    /* KPI Grid */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }}
    .kpi-card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 14px 16px; box-shadow: var(--shadow);
    }}
    .kpi-lbl {{ display: block; font-size: 12px; font-weight: 600; color: var(--muted); margin-bottom: 4px; }}
    .kpi-val {{ font-size: 22px; font-weight: 800; letter-spacing: -0.02em; }}
    .kpi-sub {{ display: block; font-size: 11.5px; color: var(--muted); margin-top: 2px; }}
    .c-emerald {{ color: var(--emerald); }}
    .c-sky {{ color: var(--sky); }}
    .c-amber {{ color: var(--amber); }}
    .c-rose {{ color: var(--rose); }}

    /* Card & Controls */
    .card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); padding: 16px 18px;
      box-shadow: var(--shadow); margin-bottom: 16px;
    }}
    .card-head {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 12px; margin-bottom: 12px;
    }}
    .card-title {{ margin: 0; font-size: 16px; font-weight: 800; }}
    .card-sub {{ margin: 2px 0 0; font-size: 12.5px; color: var(--muted); }}

    /* Month Page Pills */
    .month-pills {{
      display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px;
    }}
    .m-pill {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink-2);
      padding: 7px 12px; border-radius: 10px; font-size: 12.5px; font-weight: 700;
      cursor: pointer; transition: all 0.15s ease;
    }}
    .m-pill:hover {{ border-color: var(--gold); color: var(--gold); }}
    .m-pill.active {{ background: var(--gold-grad); border-color: transparent; color: #fff; }}

    /* Filters Bar */
    .filters {{
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px;
    }}
    .f-input, .f-select {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink);
      padding: 8px 11px; border-radius: 10px; font-size: 13px; outline: none;
    }}
    .f-input:focus, .f-select:focus {{ border-color: var(--gold); }}
    .f-input {{ min-width: 210px; flex: 1 1 210px; }}

    /* Tables */
    .table-scroll {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 12px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    th, td {{ padding: 8px 9px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: middle; }}
    thead th {{
      background: #1e293b; color: #f8fafc; font-weight: 700; font-size: 11.5px;
      text-transform: uppercase; letter-spacing: 0.03em; white-space: nowrap;
      position: sticky; top: 0; z-index: 2;
    }}
    thead th.wknd {{ background: #475569; }}
    tbody tr:nth-child(even) {{ background: var(--surface-2); }}
    tbody tr:hover {{ background: var(--gold-soft); }}
    td.num, th.num {{ text-align: center; }}
    .sticky-col {{
      position: sticky; left: 0; z-index: 1; background: var(--surface);
      font-weight: 700; min-width: 175px; border-right: 1px solid var(--border);
    }}
    tbody tr:nth-child(even) .sticky-col {{ background: var(--surface-2); }}
    thead th.sticky-col {{ z-index: 3; background: #1e293b; }}

    /* Interactive Matrix Cells */
    .m-cell {{
      cursor: pointer; text-align: center; min-width: 56px; padding: 5px 4px;
      border-left: 1px solid var(--border); transition: transform 0.1s ease, box-shadow 0.1s ease;
    }}
    .m-cell:hover {{ box-shadow: inset 0 0 0 2px var(--gold); }}
    .st-present {{ background: var(--emerald-bg); color: var(--emerald); }}
    .st-remote {{ background: var(--sky-bg); color: var(--sky); }}
    .st-concediu {{ background: var(--amber-bg); color: var(--amber); }}
    .st-medical {{ background: var(--rose-bg); color: var(--rose); }}
    .st-absent {{ background: var(--red-bg); color: var(--red); }}
    .st-day_off {{ background: var(--gray-bg); color: var(--muted); }}
    .st-no_data {{ background: var(--surface-2); color: var(--muted); opacity: 0.55; cursor: default; }}
    .st-no_data:hover {{ box-shadow: none; }}
    .mc-code {{ display: block; font-weight: 800; font-size: 12px; line-height: 1.15; }}
    .mc-hrs {{ display: block; font-size: 10.5px; opacity: 0.9; font-weight: 700; }}
    .mc-arr {{ display: block; font-size: 9.5px; opacity: 0.85; white-space: nowrap; }}
    .mc-dot {{ display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: var(--gold); margin-left: 2px; vertical-align: middle; }}

    /* Status Pill Badges */
    .pill {{
      display: inline-flex; align-items: center; gap: 4px; padding: 3px 9px;
      border-radius: 999px; font-size: 11.5px; font-weight: 700; white-space: nowrap;
    }}
    .pill-present {{ background: var(--emerald-bg); color: var(--emerald); }}
    .pill-remote {{ background: var(--sky-bg); color: var(--sky); }}
    .pill-concediu {{ background: var(--amber-bg); color: var(--amber); }}
    .pill-medical {{ background: var(--rose-bg); color: var(--rose); }}
    .pill-absent {{ background: var(--red-bg); color: var(--red); }}
    .pill-day_off {{ background: var(--gray-bg); color: var(--muted); }}
    .pill-no_data {{ background: var(--surface-2); color: var(--muted); }}
    .pill-admin {{ background: var(--gold-soft); color: var(--gold); font-size: 10.5px; padding: 1px 6px; }}

    .emp-link {{
      background: none; border: 0; color: var(--ink); font-weight: 700; font-size: 13px;
      cursor: pointer; padding: 0; text-align: left; text-decoration: underline dotted transparent;
    }}
    .emp-link:hover {{ color: var(--gold); text-decoration-color: var(--gold); }}

    /* Pagination Bar */
    .pager {{
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 10px; margin-top: 12px; font-size: 13px; color: var(--muted);
    }}
    .pager-btns {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
    .pg-btn {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink);
      padding: 6px 11px; border-radius: 8px; font-size: 12.5px; font-weight: 700; cursor: pointer;
    }}
    .pg-btn:disabled {{ opacity: 0.4; cursor: not-allowed; }}
    .pg-btn.active {{ background: var(--gold-grad); border-color: transparent; color: #fff; }}

    /* Legend */
    .legend {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; font-size: 12px; }}

    /* Signature Footer */
    .sign-footer {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 24px; margin-top: 24px; padding-top: 16px; border-top: 1px dashed var(--border);
      font-size: 13px; color: var(--ink-2);
    }}
    .sign-line {{ margin-top: 22px; border-bottom: 1px solid var(--muted); height: 2px; }}

    /* Day Inspector Modal */
    .modal-bg {{
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.58);
      display: none; align-items: center; justify-content: center; padding: 16px; z-index: 50;
    }}
    .modal-bg.open {{ display: flex; }}
    .modal-box {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 18px; width: min(520px, 100%); padding: 20px 22px;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.35);
    }}
    .modal-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 14px; }}
    .modal-head h3 {{ margin: 0; font-size: 17px; font-weight: 800; }}
    .modal-close {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink);
      width: 32px; height: 32px; border-radius: 10px; cursor: pointer; font-weight: 800;
    }}
    .detail-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px; }}
    .detail-box {{
      background: var(--surface-2); border: 1px solid var(--border);
      border-radius: 12px; padding: 10px 12px;
    }}
    .detail-k {{ display: block; font-size: 11px; color: var(--muted); font-weight: 600; }}
    .detail-v {{ display: block; font-size: 14px; font-weight: 700; margin-top: 2px; }}
    .ex-item {{
      padding: 8px 10px; border-radius: 10px; background: var(--surface-2);
      border: 1px solid var(--border); margin-top: 6px; font-size: 12.5px;
    }}
    .empty-msg {{ text-align: center; padding: 26px 12px; color: var(--muted); font-weight: 600; }}

    .grid-2 {{ display: grid; grid-template-columns: 1fr; gap: 16px; }}
    @media (min-width: 1080px) {{ .grid-2 {{ grid-template-columns: 1fr 1fr; }} }}

    .sign-day-cell {{ border-left: 1px solid var(--border); padding: 5px 3px; font-weight: 700; text-align: center; }}
    .sign-arr-sub {{ display: block; font-size: 9px; font-weight: 600; opacity: 0.85; white-space: nowrap; }}
    .col-sign-head {{ min-width: 125px; }}
    .col-sign-cell {{ border-left: 1px solid var(--border); }}
    .print-full-deck {{ display: none; }}

    @media print {{
      @page {{ size: A4 landscape; margin: 6mm 6mm 7mm 6mm; }}
      :root, [data-theme="dark"] {{
        --bg: #ffffff;
        --surface: #ffffff;
        --surface-2: #f8fafc;
        --ink: #0f172a;
        --ink-2: #334155;
        --muted: #64748b;
        --border: #94a3b8;
        --gold: #b45309;
        --gold-soft: #fef3c7;
        --emerald: #047857;
        --emerald-bg: #dcfce7;
        --sky: #0369a1;
        --sky-bg: #e0f2fe;
        --amber: #92400e;
        --amber-bg: #fef3c7;
        --rose: #be123c;
        --rose-bg: #ffe4e6;
        --red: #b91c1c;
        --red-bg: #fee2e2;
        --gray-bg: #f1f5f9;
        --shadow: none;
      }}
      * {{
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
      }}
      html, body {{
        background: #ffffff !important;
        color: #0f172a !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        font-size: 8.5pt !important;
      }}
      .wrap {{
        max-width: none !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
      }}
      body.printing-full .wrap {{ display: none !important; }}
      body.printing-full .print-full-deck {{ display: block !important; width: 100% !important; }}

      .page-nav, .hero-actions, .filters, .pager, .month-pills, .modal-bg,
      #sumSearch, #monthSearch {{ display: none !important; }}

      .hero {{
        padding: 8px 12px !important;
        margin-bottom: 8px !important;
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: none !important;
        break-inside: avoid !important;
      }}
      .brand-icon {{ width: 30px !important; height: 30px !important; font-size: 13px !important; border-radius: 8px !important; }}
      .brand h1 {{ font-size: 13pt !important; }}
      .brand-meta {{ font-size: 8pt !important; gap: 8px !important; }}

      .kpi-grid {{
        grid-template-columns: repeat(6, 1fr) !important;
        gap: 6px !important;
        margin-bottom: 8px !important;
        break-inside: avoid !important;
      }}
      .kpi-card {{
        padding: 6px 8px !important;
        border-radius: 6px !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: none !important;
        break-inside: avoid !important;
      }}
      .kpi-lbl {{ font-size: 7pt !important; margin-bottom: 2px !important; }}
      .kpi-val {{ font-size: 11.5pt !important; }}
      .kpi-sub {{ font-size: 6.5pt !important; }}

      .card {{
        padding: 8px 10px !important;
        margin-bottom: 8px !important;
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: none !important;
        background: #ffffff !important;
      }}
      .card-head {{ margin-bottom: 6px !important; gap: 6px !important; }}
      .card-title {{ font-size: 10.5pt !important; }}
      .card-sub {{ font-size: 7.5pt !important; }}
      .legend {{ gap: 4px !important; margin-bottom: 6px !important; }}
      .pill {{ font-size: 6.5pt !important; padding: 1.5px 5px !important; }}

      .table-scroll {{
        overflow: visible !important;
        border: 0 !important;
        border-radius: 0 !important;
        width: 100% !important;
      }}
      table {{
        width: 100% !important;
        border-collapse: collapse !important;
        font-size: 7.5pt !important;
      }}
      thead {{ display: table-header-group !important; }}
      tfoot {{ display: table-footer-group !important; }}
      tr {{
        break-inside: avoid !important;
        page-break-inside: avoid !important;
      }}
      thead th, .sticky-col {{
        position: static !important;
        left: auto !important;
        top: auto !important;
        z-index: auto !important;
      }}
      thead th {{
        background: #1e293b !important;
        color: #ffffff !important;
        border: 0.5pt solid #475569 !important;
        padding: 3px 2px !important;
        font-size: 6.5pt !important;
        line-height: 1.15 !important;
        white-space: normal !important;
        word-break: break-word !important;
      }}
      thead th.wknd {{ background: #475569 !important; }}
      tbody td {{
        border: 0.5pt solid #cbd5e1 !important;
        padding: 3px 3px !important;
        color: #0f172a !important;
      }}
      .sticky-col {{
        min-width: 0 !important;
        white-space: normal !important;
        word-break: break-word !important;
        font-weight: 700 !important;
        text-align: left !important;
      }}
      .emp-link {{
        color: #0f172a !important;
        font-size: inherit !important;
        text-decoration: none !important;
        white-space: normal !important;
        word-break: break-word !important;
      }}

      /* Exact A4 Landscape fit for wide Summary table (up to 12 months + 10 stats) */
      table.tbl-summary {{ table-layout: fixed !important; font-size: 6.6pt !important; }}
      table.tbl-summary th {{ padding: 2.5px 1.5px !important; font-size: 5.9pt !important; white-space: nowrap !important; overflow: hidden !important; }}
      table.tbl-summary td {{ padding: 2.5px 2px !important; font-size: 6.5pt !important; }}
      table.tbl-summary .col-no {{ width: 2.2% !important; }}
      table.tbl-summary .col-name {{ width: 13.0% !important; font-size: 6.9pt !important; }}
      table.tbl-summary .col-reg {{ width: 5.8% !important; }}
      table.tbl-summary .col-m {{ width: var(--m-w, 3.16%) !important; }}
      table.tbl-summary .col-stat {{ width: 4.1% !important; }}

      /* Exact A4 Landscape fit for 31-day Detailed Monthly Matrix */
      table.tbl-month {{ table-layout: fixed !important; }}
      table.tbl-month th, table.tbl-month td {{
        min-width: 0 !important;
        padding: 1.5px 1px !important;
        font-size: 6pt !important;
        line-height: 1.1 !important;
        overflow: hidden !important;
      }}
      table.tbl-month .col-no {{ width: 2.2% !important; }}
      table.tbl-month .col-name {{ width: 13.0% !important; font-size: 6.8pt !important; padding: 2px 3px !important; }}
      table.tbl-month .col-day {{ width: var(--day-w, 2.19%) !important; }}
      table.tbl-month .col-tot-h {{ width: 4.8% !important; }}
      table.tbl-month .col-tot-d {{ width: 4.2% !important; }}
      table.tbl-month .col-tot-c {{ width: 7.8% !important; }}
      table.tbl-month .mc-code {{ font-size: 6.2pt !important; line-height: 1.08 !important; }}
      table.tbl-month .mc-hrs {{ font-size: 5.4pt !important; line-height: 1.05 !important; }}
      table.tbl-month .mc-arr {{
        font-size: 4.4pt !important;
        letter-spacing: -0.04em !important;
        line-height: 1.0 !important;
        white-space: normal !important;
        word-break: break-word !important;
        overflow-wrap: anywhere !important;
        max-width: 100% !important;
      }}
      table.tbl-month .mc-dot {{ display: none !important; }}

      /* Exact A4 Landscape fit for 31-day Signature Timesheet */
      table.tbl-sign {{ table-layout: fixed !important; }}
      table.tbl-sign th, table.tbl-sign td {{
        min-width: 0 !important;
        padding: 2px 1px !important;
        font-size: 6.2pt !important;
        line-height: 1.12 !important;
        overflow: hidden !important;
      }}
      table.tbl-sign .col-no {{ width: 2.0% !important; }}
      table.tbl-sign .col-name {{ width: 12.5% !important; font-size: 6.8pt !important; padding: 2.5px 3px !important; }}
      table.tbl-sign .col-day {{ width: var(--day-w, 1.96%) !important; }}
      table.tbl-sign .col-stat {{ width: 2.3% !important; }}
      table.tbl-sign .col-tot-d {{ width: 3.2% !important; }}
      table.tbl-sign .col-tot-h {{ width: 4.1% !important; }}
      table.tbl-sign .col-sign-head, table.tbl-sign .col-sign-cell {{ width: 8.0% !important; min-width: 0 !important; }}
      table.tbl-sign .sign-arr-sub {{
        font-size: 4.3pt !important;
        letter-spacing: -0.04em !important;
        line-height: 1.0 !important;
        white-space: normal !important;
        word-break: break-word !important;
        overflow-wrap: anywhere !important;
        max-width: 100% !important;
      }}

      /* Fluid print fit for Daily, Arrivals & Events tables */
      table.tbl-daily, table.tbl-arrivals, table.tbl-events {{ table-layout: auto !important; }}
      table.tbl-daily th, table.tbl-daily td,
      table.tbl-arrivals th, table.tbl-arrivals td,
      table.tbl-events th, table.tbl-events td {{
        padding: 3px 4px !important;
        font-size: 7.2pt !important;
        white-space: normal !important;
        word-break: break-word !important;
      }}

      .grid-2 {{ display: block !important; }}
      .sign-footer {{
        margin-top: 12px !important;
        padding-top: 8px !important;
        gap: 16px !important;
        font-size: 8.5pt !important;
        break-inside: avoid !important;
      }}
      .sign-line {{ margin-top: 16px !important; }}
      .print-section {{ margin-bottom: 10px !important; }}
      .print-page-break {{ break-before: page !important; page-break-before: always !important; }}
      .print-deck-meta {{
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        border-bottom: 1.5pt solid #d97706 !important;
        padding-bottom: 5px !important;
        margin-bottom: 8px !important;
      }}
      .print-deck-meta h2 {{ margin: 0 !important; font-size: 12pt !important; }}
      .print-deck-meta span {{ font-size: 7.8pt !important; color: #475569 !important; }}
      .hr-drawer-backdrop, .hr-drawer, .sum-chips, .hr-no-print {{ display: none !important; }}
    }}

    /* === HR Customization Studio === */
    html {{ font-size: calc(14px * var(--font-scale, 1)); }}
    .brand-icon {{ background: var(--accent-grad) !important; }}
    .hero-org {{ font-size: 0.8rem; font-weight: 700; color: var(--accent); letter-spacing: 0.04em; text-transform: uppercase; margin-bottom: 2px; }}
    .hero-org:empty {{ display: none; }}
    html[data-density="compact"] th, html[data-density="compact"] td {{ padding: 4px 5px !important; font-size: 11px !important; }}
    html[data-density="spacious"] th, html[data-density="spacious"] td {{ padding: 10px 10px !important; font-size: 13px !important; }}
    html[data-zebra="1"] tbody tr:nth-child(even) td {{ background: color-mix(in srgb, var(--accent-soft) 24%, var(--surface)); }}
    html[data-sticky="0"] .sticky-col {{ position: static !important; box-shadow: none !important; }}
    html[data-wknd="0"] th.wknd, html[data-wknd="0"] td.st-day_off {{ background: transparent !important; }}
    .page-tab.active {{ background: var(--accent) !important; border-color: var(--accent) !important; color: #fff !important; }}
    .sum-chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
    .sum-chip {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink-2);
      border-radius: 999px; padding: 5px 11px; font-size: 12px; font-weight: 600; cursor: pointer;
      transition: all 0.15s ease;
    }}
    .sum-chip:hover {{ border-color: var(--accent); color: var(--ink); }}
    .sum-chip.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    th.sortable {{ cursor: pointer; user-select: none; white-space: nowrap; }}
    th.sortable:hover {{ background: color-mix(in srgb, var(--accent) 12%, var(--surface-2)); }}
    th.sortable .sort-ind {{ font-size: 10px; opacity: 0.55; margin-left: 3px; }}
    th.sortable.sorted .sort-ind {{ opacity: 1; color: var(--accent); }}
    .late-badge {{ display: inline-block; background: var(--rose-bg); color: var(--rose); font-size: 9.5px; font-weight: 700; padding: 0 4px; border-radius: 4px; margin-left: 2px; }}
    tr.row-late td:first-child {{ box-shadow: inset 3px 0 0 var(--rose); }}
    tr.row-overtime td:first-child {{ box-shadow: inset 3px 0 0 var(--emerald); }}
    tr.row-under td:first-child {{ box-shadow: inset 3px 0 0 var(--amber); }}
    .c-emerald {{ color: var(--emerald); }}
    .hr-charts-card {{ padding: 14px 16px; margin-bottom: 14px; }}
    .hr-charts-grid {{ display: grid; grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr); gap: 14px; align-items: stretch; }}
    .hr-chart-box {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 12px; padding: 12px; min-width: 0; }}
    .hr-chart-title {{ font-size: 12.5px; font-weight: 700; color: var(--ink); margin: 0 0 8px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .hr-chart-box svg {{ width: 100%; height: auto; display: block; }}
    .hr-punct-pill {{ background: var(--emerald-bg); color: var(--emerald); font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }}
    .hr-stack-legend {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; font-size: 11px; color: var(--ink-2); }}
    .hr-stack-legend span {{ display: inline-flex; align-items: center; gap: 4px; }}
    .hr-dot {{ width: 8px; height: 8px; border-radius: 2px; display: inline-block; }}
    .btn-accent {{ background: var(--accent) !important; color: #fff !important; border-color: var(--accent) !important; }}
    /* Hide matrix elements via data attributes */
    html[data-m-code="0"] .mc-code {{ display: none; }}
    html[data-m-hrs="0"] .mc-hrs {{ display: none; }}
    html[data-m-arr="0"] .mc-arr {{ display: none; }}
    html[data-m-ded="0"] .mc-dot {{ display: none; }}

    /* Slide-over Drawer */
    .hr-drawer-backdrop {{
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45);
      z-index: 950; opacity: 0; pointer-events: none; transition: opacity 0.2s ease;
    }}
    .hr-drawer-backdrop.open {{ opacity: 1; pointer-events: auto; }}
    .hr-drawer {{
      position: fixed; top: 0; right: 0; bottom: 0; width: min(410px, 100vw);
      background: var(--surface); border-left: 1px solid var(--border);
      box-shadow: -12px 0 40px rgba(15, 23, 42, 0.18); z-index: 960;
      display: flex; flex-direction: column;
      transform: translateX(100%); transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .hr-drawer.open {{ transform: translateX(0); }}
    .hr-drawer-head {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 14px 16px; border-bottom: 1px solid var(--border); flex: 0 0 auto;
    }}
    .hr-drawer-head h3 {{ margin: 0; font-size: 15px; display: flex; align-items: center; gap: 6px; }}
    .hr-drawer-body {{
      flex: 1 1 auto; overflow-y: auto; -webkit-overflow-scrolling: touch;
      padding: 14px 16px 24px; display: flex; flex-direction: column; gap: 12px;
    }}
    .hr-drawer-foot {{
      display: flex; gap: 8px; padding: 12px 16px; border-top: 1px solid var(--border);
      flex: 0 0 auto; background: var(--surface-2);
    }}
    .hr-preset-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }}
    .hr-preset-btn {{
      border: 1px solid var(--border); background: var(--surface-2); color: var(--ink);
      border-radius: 10px; padding: 7px 9px; font-size: 11.5px; font-weight: 700; cursor: pointer;
      text-align: left;
    }}
    .hr-preset-btn:hover {{ border-color: var(--accent); }}
    .hr-sec {{ border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; background: var(--surface-2); }}
    .hr-sec-title {{ font-size: 11.5px; font-weight: 800; color: var(--accent); text-transform: uppercase; letter-spacing: 0.04em; margin: 0 0 8px; }}
    .hr-field {{ display: flex; flex-direction: column; gap: 4px; margin-bottom: 8px; }}
    .hr-field:last-child {{ margin-bottom: 0; }}
    .hr-field label {{ font-size: 11.5px; font-weight: 600; color: var(--ink-2); }}
    .hr-field input[type="text"], .hr-field input[type="time"], .hr-field select {{
      width: 100%; box-sizing: border-box; padding: 7px 9px; border-radius: 8px;
      border: 1px solid var(--border); background: var(--surface); color: var(--ink); font-size: 13px;
    }}
    .hr-row-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }}
    .hr-swatches {{ display: flex; flex-wrap: wrap; gap: 7px; }}
    .hr-swatch {{
      width: 28px; height: 28px; border-radius: 8px; border: 2px solid transparent; cursor: pointer;
      display: inline-flex; align-items: center; justify-content: center; color: #fff; font-size: 12px;
    }}
    .hr-swatch.active {{ border-color: var(--ink); transform: scale(1.08); }}
    .hr-chk-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; }}
    .hr-chk {{ display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--ink); cursor: pointer; }}
    .hr-chk input {{ accent-color: var(--accent); width: 15px; height: 15px; }}
    .hr-sign-preview {{
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px;
      margin-top: 14px; padding-top: 12px; border-top: 1px dashed var(--border); font-size: 12.5px; color: var(--ink-2);
    }}

    /* Mobile responsive rules */
    html, body {{ overflow-x: clip; max-width: 100%; }}
    @media (max-width: 768px) {{
      .wrap {{ padding: 10px 10px 28px; }}
      .hero {{ flex-direction: column; align-items: stretch; gap: 12px; padding: 14px; }}
      .hero-actions {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px; width: 100%; }}
      .hero-actions .btn {{ width: 100%; justify-content: center; font-size: 12px; padding: 8px 8px; }}
      .page-nav {{ overflow-x: auto; flex-wrap: nowrap; -webkit-overflow-scrolling: touch; padding-bottom: 4px; gap: 6px; }}
      .page-tab {{ flex: 0 0 auto; white-space: nowrap; font-size: 12px; padding: 7px 11px; }}
      .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)) !important; gap: 8px; }}
      .hr-charts-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .card {{ padding: 12px; border-radius: 12px; }}
      .card-head {{ flex-direction: column; align-items: stretch; gap: 8px; }}
      .card-head .f-input {{ max-width: none !important; width: 100%; }}
      .filters {{ grid-template-columns: minmax(0, 1fr) !important; }}
      .filters > * {{ width: 100%; min-width: 0; }}
    }}
    @media (max-width: 480px) {{
      .hero h1 {{ font-size: 1.15rem; }}
      .kpi-val {{ font-size: 1.15rem; }}
      .brand-meta {{ flex-direction: column; gap: 3px; align-items: flex-start; }}
      .hr-chk-grid, .hr-row-2 {{ grid-template-columns: minmax(0, 1fr); }}
      .hr-drawer {{ width: 100vw; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="brand">
        <div class="brand-icon">TT</div>
        <div>
          <div class="hero-org" id="heroOrg">{safe_org_init}</div>
          <h1>{safe_title} <span class="badge-ro">RO</span></h1>
          <div class="brand-meta">
            <span>📅 Perioada: <strong>{safe_badge}</strong></span>
            <span>⏱ Program: <strong>{safe_sched}</strong></span>
            <span>🕒 Generat: <strong>{safe_gen}</strong></span>
          </div>
        </div>
      </div>
      <div class="hero-actions hr-no-print">
        <button type="button" class="btn btn-accent" id="btnOpenCust">⚙️ Personalizare HR</button>
        <button type="button" class="btn" id="btnExportCsv">📥 Export CSV (Excel)</button>
        <button type="button" class="btn" id="btnTheme">🌙 Mod întunecat</button>
        <button type="button" class="btn" id="btnPrintCurrent">🖨️ PDF (Pagina curentă)</button>
        <button type="button" class="btn btn-gold" id="btnPrintAll">📑 PDF Complet</button>
      </div>
    </header>

    <nav class="page-nav" id="pageNav" role="tablist">
      <button type="button" class="page-tab" data-page="summary">📊 Rezumat</button>
      <button type="button" class="page-tab" data-page="months">📅 Tabel pe Luni <span class="tab-cnt" id="cntMonths">0</span></button>
      <button type="button" class="page-tab" data-page="daily">📋 Detaliat pe Zile <span class="tab-cnt" id="cntDaily">0</span></button>
      <button type="button" class="page-tab" data-page="arrivals">🕘 Jurnal Sosiri <span class="tab-cnt" id="cntArrivals">0</span></button>
      <button type="button" class="page-tab" data-page="events">🌴 Concedii și Ieșiri <span class="tab-cnt" id="cntEvents">0</span></button>
      <button type="button" class="page-tab" data-page="sign">✍️ Tabel Semnături</button>
    </nav>

    <!-- Pagina 1: Rezumat General / Anual -->
    <section class="page-panel" id="page-summary">
      <div class="kpi-grid" id="kpiGrid"></div>
      <div class="card hr-charts-card" id="hrChartsCard">
        <div class="hr-charts-grid" id="hrChartsGrid"></div>
      </div>
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title" id="summaryTitle">Rezumat pe angajați</h2>
            <p class="card-sub">Apăsați pe numele unui angajat pentru detalii sau pe antetul unei coloane pentru sortare.</p>
          </div>
          <input type="search" class="f-input" style="max-width:260px" id="sumSearch" placeholder="Caută angajat..." />
        </div>
        <div class="sum-chips" id="sumChips">
          <button type="button" class="sum-chip active" data-sum-filter="all">Toți</button>
          <button type="button" class="sum-chip" data-sum-filter="late">Cu întârzieri</button>
          <button type="button" class="sum-chip" data-sum-filter="deduct">Cu deduceri</button>
          <button type="button" class="sum-chip" data-sum-filter="overtime">Ore suplimentare</button>
          <button type="button" class="sum-chip" data-sum-filter="under">Sub normă</button>
          <button type="button" class="sum-chip" data-sum-filter="leave">Cu concediu / medical</button>
        </div>
        <div class="table-scroll">
          <table id="summaryTable" class="tbl-summary">
            <thead id="summaryHead"></thead>
            <tbody id="summaryBody"></tbody>
          </table>
        </div>
        <div class="hr-sign-preview" id="summarySignPreview"></div>
      </div>
    </section>

    <!-- Pagina 2: Tabel pe Luni (fiecare zi din fiecare lună) -->
    <section class="page-panel" id="page-months">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title" id="monthMatrixTitle">Tabel pe luni</h2>
            <p class="card-sub">Selectați pagina lunii dorite. Apăsați pe orice zi pentru detalii complete (sosire, plecare, ieșiri, concediu).</p>
          </div>
          <input type="search" class="f-input" style="max-width:240px" id="monthSearch" placeholder="Caută angajat..." />
        </div>
        <div class="month-pills" id="monthPills"></div>
        <div class="legend">
          <span class="pill pill-present">P — Prezent</span>
          <span class="pill pill-remote">D — Lucru la distanță</span>
          <span class="pill pill-concediu">C — Concediu</span>
          <span class="pill pill-medical">M — Concediu medical</span>
          <span class="pill pill-absent">A — Absent</span>
          <span class="pill pill-day_off">L — Liber</span>
        </div>
        <div class="table-scroll">
          <table id="monthTable" class="tbl-month">
            <thead id="monthHead"></thead>
            <tbody id="monthBody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- Pagina 3: Detaliat pe Zile (cu filtre & paginare) -->
    <section class="page-panel" id="page-daily">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title">Detaliat pe fiecare zi</h2>
            <p class="card-sub">Ora exactă a sosirii, ora plecării, ieșirile din oficiu, concediile și orele lucrate pentru fiecare zi.</p>
          </div>
        </div>
        <div class="filters">
          <select class="f-select" id="fltMonth"></select>
          <input type="date" class="f-select" id="fltDay" title="Selectați o zi exactă" />
          <select class="f-select" id="fltEmp"></select>
          <select class="f-select" id="fltStatus">
            <option value="all">Toate statusurile</option>
            <option value="workdays">Doar zile lucrătoare</option>
            <option value="present">Prezent</option>
            <option value="remote">Lucru la distanță</option>
            <option value="concediu">Concediu</option>
            <option value="medical">Concediu medical</option>
            <option value="absent">Absent</option>
            <option value="has_arrival">Cu sosire marcată</option>
            <option value="has_exits">Cu ieșiri / deduceri</option>
          </select>
          <input type="search" class="f-input" id="fltQuery" placeholder="Caută după angajat, notă, motiv..." />
          <button type="button" class="btn" id="btnResetFilters">✕ Resetează</button>
        </div>
        <div class="table-scroll">
          <table class="tbl-daily">
            <thead>
              <tr>
                <th>Data</th>
                <th>Ziua</th>
                <th>Angajat</th>
                <th>Status</th>
                <th>Ora sosirii</th>
                <th>Ora plecării</th>
                <th>Ieșiri din oficiu</th>
                <th class="num">Deduceri</th>
                <th class="num">Ore lucrate</th>
                <th>Concediu / Notă</th>
              </tr>
            </thead>
            <tbody id="dailyBody"></tbody>
          </table>
        </div>
        <div class="pager" id="dailyPager"></div>
      </div>
    </section>

    <!-- Pagina 4: Jurnal Sosiri -->
    <section class="page-panel" id="page-arrivals">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title">Jurnal sosiri la oficiu</h2>
            <p class="card-sub">Toate marcările exacte și intervalele de sosire înregistrate de angajați sau administratori.</p>
          </div>
        </div>
        <div class="filters">
          <select class="f-select" id="arrFltMonth"></select>
          <select class="f-select" id="arrFltEmp"></select>
          <input type="search" class="f-input" id="arrFltQuery" placeholder="Caută în jurnalul sosirilor..." />
        </div>
        <div class="table-scroll">
          <table class="tbl-arrivals">
            <thead>
              <tr>
                <th>Data</th>
                <th>Angajat</th>
                <th>Ora / Interval sosirii</th>
                <th>Tip marcare</th>
                <th>Marcat de</th>
                <th>Ora plecării</th>
                <th>Status zi</th>
                <th class="num">Ore</th>
                <th>Comentariu</th>
              </tr>
            </thead>
            <tbody id="arrivalsBody"></tbody>
          </table>
        </div>
        <div class="pager" id="arrivalsPager"></div>
      </div>
    </section>

    <!-- Pagina 5: Concedii și Ieșiri din oficiu -->
    <section class="page-panel" id="page-events">
      <div class="grid-2">
        <div class="card">
          <div class="card-head">
            <div>
              <h2 class="card-title">🌴 Concedii, Medical și Lucru la distanță</h2>
              <p class="card-sub">Toate perioadele înregistrate în intervalul selectat.</p>
            </div>
          </div>
          <div class="table-scroll">
            <table class="tbl-events">
              <thead>
                <tr>
                  <th>Perioada</th>
                  <th class="num">Zile</th>
                  <th>Angajat</th>
                  <th>Tip</th>
                  <th>Comentariu</th>
                </tr>
              </thead>
              <tbody id="leavesBody"></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <div>
              <h2 class="card-title">🚪 Ieșiri din oficiu</h2>
              <p class="card-sub">Ieșirile în interes de serviciu (0 h deducere) și cele personale (scăzute din ore).</p>
            </div>
          </div>
          <div class="table-scroll">
            <table class="tbl-events">
              <thead>
                <tr>
                  <th>Data</th>
                  <th>Angajat</th>
                  <th>Motiv</th>
                  <th>Interval</th>
                  <th class="num">Deducere</th>
                  <th>Comentariu</th>
                </tr>
              </thead>
              <tbody id="exitsBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <!-- Pagina 6: Tabel Semnături (Tipărire HR) -->
    <section class="page-panel" id="page-sign">
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title" id="signTitle">Tabel de pontaj pentru semnătură</h2>
            <p class="card-sub">Format compact adaptat pentru tipărire A4 Landscape și semnarea de către angajați.</p>
          </div>
        </div>
        <div class="month-pills" id="signMonthPills"></div>
        <div class="table-scroll">
          <table id="signTable" class="tbl-sign">
            <thead id="signHead"></thead>
            <tbody id="signBody"></tbody>
          </table>
        </div>
        <div class="sign-footer">
          <div>
            <strong>Întocmit (HR / Responsabil pontaj):</strong>
            <div class="sign-line"></div>
          </div>
          <div>
            <strong>Aprobat (Director):</strong>
            <div class="sign-line"></div>
          </div>
        </div>
      </div>
    </section>
  </div>

  <!-- Deck complet pentru tipărire PDF (toți angajații și toate lunile) -->
  <div id="printFullDeck" class="print-full-deck" aria-hidden="true"></div>

  <!-- Modal Detalii Zi -->
  <div class="modal-bg" id="dayModal" role="dialog" aria-modal="true">
    <div class="modal-box">
      <div class="modal-head">
        <div>
          <h3 id="dmTitle">—</h3>
          <span class="card-sub" id="dmSub">—</span>
        </div>
        <button type="button" class="modal-close" id="dmClose">✕</button>
      </div>
      <div id="dmContent"></div>
    </div>
  </div>

  <!-- HR Customization Studio Drawer -->
  <div class="hr-drawer-backdrop" id="hrCustBackdrop"></div>
  <aside class="hr-drawer" id="hrCustDrawer" aria-label="Personalizare HR">
    <div class="hr-drawer-head">
      <h3>⚙️ Personalizare HR</h3>
      <button type="button" class="btn" id="btnCloseCust" style="padding:4px 10px">✕</button>
    </div>
    <div class="hr-drawer-body">
      <div class="hr-sec">
        <div class="hr-sec-title">Presetări rapide</div>
        <div class="hr-preset-grid">
          <button type="button" class="hr-preset-btn" data-preset="standard">📊 Standard HR</button>
          <button type="button" class="hr-preset-btn" data-preset="payroll">💰 Contabilitate / Salarizare</button>
          <button type="button" class="hr-preset-btn" data-preset="discipline">⏱ Control Disciplină</button>
          <button type="button" class="hr-preset-btn" data-preset="compact">📄 Compact A4</button>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">1. Antet &amp; Semnături</div>
        <div class="hr-field">
          <label for="optCompany">Companie</label>
          <input type="text" id="optCompany" placeholder="Ex: Crowe Moldova SRL" />
        </div>
        <div class="hr-field">
          <label for="optDept">Departament / Filială</label>
          <input type="text" id="optDept" placeholder="Ex: Audit &amp; Contabilitate" />
        </div>
        <div class="hr-row-2">
          <div class="hr-field">
            <label for="optHrSigner">Întocmit (HR)</label>
            <input type="text" id="optHrSigner" placeholder="Nume Prenume" />
          </div>
          <div class="hr-field">
            <label for="optDirSigner">Aprobat (Director)</label>
            <input type="text" id="optDirSigner" placeholder="Nume Prenume" />
          </div>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">2. Temă &amp; Aspect</div>
        <div class="hr-field">
          <label>Culoare accent</label>
          <div class="hr-swatches" id="optSwatches">
            <button type="button" class="hr-swatch" data-accent-pick="slate" style="background:#1e293b" title="Slate"></button>
            <button type="button" class="hr-swatch" data-accent-pick="emerald" style="background:#065f46" title="Emerald"></button>
            <button type="button" class="hr-swatch" data-accent-pick="indigo" style="background:#3730a3" title="Indigo"></button>
            <button type="button" class="hr-swatch" data-accent-pick="ocean" style="background:#075985" title="Ocean"></button>
            <button type="button" class="hr-swatch" data-accent-pick="burgundy" style="background:#881337" title="Burgundy"></button>
            <button type="button" class="hr-swatch" data-accent-pick="amber" style="background:#92400e" title="Amber"></button>
          </div>
        </div>
        <div class="hr-row-2">
          <div class="hr-field">
            <label for="optDensity">Densitate tabel</label>
            <select id="optDensity">
              <option value="compact">Compact</option>
              <option value="normal">Standard</option>
              <option value="spacious">Spațiat</option>
            </select>
          </div>
          <div class="hr-field">
            <label for="optFontScale">Mărime font</label>
            <select id="optFontScale">
              <option value="0.9">90%</option>
              <option value="1">100%</option>
              <option value="1.1">110%</option>
            </select>
          </div>
        </div>
        <div class="hr-chk-grid">
          <label class="hr-chk"><input type="checkbox" id="optZebra" /> Rânduri zebră</label>
          <label class="hr-chk"><input type="checkbox" id="optHighlightWknd" /> Evidențiază weekend</label>
          <label class="hr-chk"><input type="checkbox" id="optSticky" /> Nume fix (sticky)</label>
          <label class="hr-chk"><input type="checkbox" id="optDark" /> Mod întunecat</label>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">3. Format Ore &amp; Celule Matrice</div>
        <div class="hr-row-2" style="margin-bottom:8px">
          <div class="hr-field">
            <label for="optHourFmt">Format ore</label>
            <select id="optHourFmt">
              <option value="dec">Zecimal (8.5 h)</option>
              <option value="hm">Ore și minute (8h 30m)</option>
            </select>
          </div>
          <div class="hr-field" style="justify-content:flex-end">
            <label class="hr-chk" style="padding-bottom:8px"><input type="checkbox" id="optHideWeekends" /> Ascunde weekend</label>
          </div>
        </div>
        <div class="hr-chk-grid">
          <label class="hr-chk"><input type="checkbox" id="optMCode" /> Cod status (P/D/C)</label>
          <label class="hr-chk"><input type="checkbox" id="optMHrs" /> Ore în celulă</label>
          <label class="hr-chk"><input type="checkbox" id="optMArr" /> Sosire / plecare</label>
          <label class="hr-chk"><input type="checkbox" id="optMDed" /> Indicator deducere</label>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">4. Praguri HR &amp; Analitică</div>
        <div class="hr-row-2" style="margin-bottom:8px">
          <div class="hr-field">
            <label for="optLateAfter">Întârziere după</label>
            <input type="time" id="optLateAfter" value="09:10" />
          </div>
          <div class="hr-field" style="justify-content:flex-end">
            <label class="hr-chk" style="padding-bottom:8px"><input type="checkbox" id="optShowCharts" /> Grafice SVG</label>
          </div>
        </div>
        <div class="hr-chk-grid">
          <label class="hr-chk"><input type="checkbox" id="optHlLate" /> Evidențiază întârzieri</label>
          <label class="hr-chk"><input type="checkbox" id="optHlOvertime" /> Evidențiază ore supl.</label>
          <label class="hr-chk"><input type="checkbox" id="optHlUnder" /> Evidențiază sub normă</label>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">5. Coloane Vizibile (Rezumat)</div>
        <div class="hr-chk-grid" id="optSumCols">
          <label class="hr-chk"><input type="checkbox" data-col="reg" /> Din data</label>
          <label class="hr-chk"><input type="checkbox" data-col="norm" /> Normă</label>
          <label class="hr-chk"><input type="checkbox" data-col="worked" /> Lucrat</label>
          <label class="hr-chk"><input type="checkbox" data-col="balance" /> Sold (±)</label>
          <label class="hr-chk"><input type="checkbox" data-col="office" /> Oficiu</label>
          <label class="hr-chk"><input type="checkbox" data-col="remote" /> Distanță</label>
          <label class="hr-chk"><input type="checkbox" data-col="deduct" /> Deduceri</label>
          <label class="hr-chk"><input type="checkbox" data-col="present" /> Zile Prezent</label>
          <label class="hr-chk"><input type="checkbox" data-col="concediu" /> Concediu</label>
          <label class="hr-chk"><input type="checkbox" data-col="medical" /> Medical</label>
          <label class="hr-chk"><input type="checkbox" data-col="arrivals" /> Sosiri</label>
          <label class="hr-chk"><input type="checkbox" data-col="avg_arr" /> Medie sosire</label>
          <label class="hr-chk"><input type="checkbox" data-col="late" /> Întârzieri</label>
          <label class="hr-chk"><input type="checkbox" data-col="exits" /> Ieșiri</label>
        </div>
      </div>

      <div class="hr-sec">
        <div class="hr-sec-title">6. Print / PDF</div>
        <div class="hr-field">
          <label for="optOrient">Orientare pagină A4</label>
          <select id="optOrient">
            <option value="landscape">Landscape (Peisaj — recomandat)</option>
            <option value="portrait">Portrait (Portret)</option>
          </select>
        </div>
      </div>
    </div>
    <div class="hr-drawer-foot">
      <button type="button" class="btn" id="btnResetCust" style="flex:1">↺ Resetare</button>
      <button type="button" class="btn btn-accent" id="btnDoneCust" style="flex:1">✓ Aplică</button>
    </div>
  </aside>

  <script id="reportData" type="application/json">{safe_json}</script>
  <script>
  (() => {{
    const DATA = JSON.parse(document.getElementById("reportData").textContent);
    const PREFS_KEY = "crowe_hr_report_prefs_v1";
    const SRV_OPTS = DATA.options || {{}};
    const ST_LABEL = {{
      present: "Prezent",
      remote: "Lucru la distanță",
      concediu: "Concediu",
      medical: "Concediu medical",
      absent: "Absent",
      day_off: "Liber",
      no_data: "Fără date"
    }};
    const ST_CODE = {{ present: "P", remote: "D", concediu: "C", medical: "M", absent: "A", day_off: "L", no_data: "—" }};
    const WD_SHORT = ["Lu", "Ma", "Mi", "Jo", "Vi", "Sâ", "Du"];

    const DEFAULT_COLS = {{
      reg: true, norm: true, worked: true, balance: true, office: true, remote: true,
      deduct: true, present: true, concediu: true, medical: true, arrivals: true,
      avg_arr: true, late: true, exits: true
    }};
    const DEFAULT_PREFS = {{
      company: SRV_OPTS.company || "",
      department: SRV_OPTS.department || "",
      hrSigner: SRV_OPTS.hr_signer || "",
      dirSigner: SRV_OPTS.director_signer || "",
      accent: SRV_OPTS.theme || "slate",
      density: SRV_OPTS.density || "normal",
      fontScale: SRV_OPTS.font_scale || "1",
      zebra: true,
      highlightWknd: true,
      sticky: true,
      dark: false,
      hourFmt: SRV_OPTS.hour_fmt || "dec",
      hideWeekends: Boolean(SRV_OPTS.hide_weekends),
      mCode: true,
      mHrs: true,
      mArr: true,
      mDed: true,
      lateAfter: SRV_OPTS.late_after || "09:10",
      showCharts: true,
      hlLate: true,
      hlOvertime: true,
      hlUnder: false,
      orientation: SRV_OPTS.orientation || "landscape",
      cols: {{ ...DEFAULT_COLS }}
    }};

    function loadPrefs() {{
      try {{
        const raw = localStorage.getItem(PREFS_KEY);
        if (!raw) return {{ ...DEFAULT_PREFS, cols: {{ ...DEFAULT_COLS }} }};
        const saved = JSON.parse(raw);
        const merged = {{ ...DEFAULT_PREFS, ...saved, cols: {{ ...DEFAULT_COLS, ...(saved.cols || {{}}) }} }};
        // Respect explicit server-passed export options when present
        if (SRV_OPTS.company) merged.company = SRV_OPTS.company;
        if (SRV_OPTS.department) merged.department = SRV_OPTS.department;
        if (SRV_OPTS.hr_signer) merged.hrSigner = SRV_OPTS.hr_signer;
        if (SRV_OPTS.director_signer) merged.dirSigner = SRV_OPTS.director_signer;
        if (SRV_OPTS.theme) merged.accent = SRV_OPTS.theme;
        if (SRV_OPTS.hour_fmt) merged.hourFmt = SRV_OPTS.hour_fmt;
        if (SRV_OPTS.late_after) merged.lateAfter = SRV_OPTS.late_after;
        if (typeof SRV_OPTS.hide_weekends === "boolean") merged.hideWeekends = SRV_OPTS.hide_weekends;
        if (SRV_OPTS.orientation) merged.orientation = SRV_OPTS.orientation;
        return merged;
      }} catch (_e) {{
        return {{ ...DEFAULT_PREFS, cols: {{ ...DEFAULT_COLS }} }};
      }}
    }}
    let prefs = loadPrefs();
    function savePrefs() {{
      try {{ localStorage.setItem(PREFS_KEY, JSON.stringify(prefs)); }} catch (_e) {{}}
    }}

    const $ = (id) => document.getElementById(id);
    const esc = (s) => String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

    const parseHmMin = (hm) => {{
      if (!hm || !hm.includes(":")) return 9 * 60 + 10;
      const [h, m] = hm.split(":").map((x) => parseInt(x, 10));
      if (Number.isNaN(h) || Number.isNaN(m)) return 9 * 60 + 10;
      return h * 60 + m;
    }};
    const fmtClockMin = (min) => {{
      if (min == null || Number.isNaN(Number(min))) return "—";
      const v = ((Math.round(Number(min)) % 1440) + 1440) % 1440;
      return `${{String(Math.floor(v / 60)).padStart(2, "0")}}:${{String(v % 60).padStart(2, "0")}}`;
    }};
    const fmtH = (min, signed = false) => {{
      const raw = Number(min) || 0;
      const neg = raw < 0;
      const absM = Math.abs(raw);
      const sign = neg ? "−" : (signed && raw > 0 ? "+" : "");
      if (prefs.hourFmt === "hm") {{
        const h = Math.floor(absM / 60);
        const m = Math.round(absM % 60);
        if (h === 0 && m === 0) return "0h";
        if (m === 0) return `${{sign}}${{h}}h`;
        if (h === 0) return `${{sign}}${{m}}m`;
        return `${{sign}}${{h}}h ${{String(m).padStart(2, "0")}}m`;
      }}
      const h = Math.round((absM / 60) * 100) / 100;
      return `${{sign}}${{Number.isInteger(h) ? String(h) : String(h)}}`;
    }};
    const dmy = (iso) => iso ? `${{iso.slice(8, 10)}}.${{iso.slice(5, 7)}}.${{iso.slice(0, 4)}}` : "—";
    const wdOf = (iso) => {{
      const d = new Date(iso + "T00:00:00");
      return WD_SHORT[(d.getDay() + 6) % 7];
    }};
    const isWknd = (iso) => {{
      const g = new Date(iso + "T00:00:00").getDay();
      return g === 0 || g === 6;
    }};
    const visibleDates = (datesArr) => {{
      if (!prefs.hideWeekends) return datesArr;
      const filtered = datesArr.filter((d) => !isWknd(d));
      return filtered.length ? filtered : datesArr;
    }};
    const statusPill = (st) => `<span class="pill pill-${{esc(st)}}">${{esc(ST_LABEL[st] || st)}}</span>`;

    function computeLateMap() {{
      const threshold = parseHmMin(prefs.lateAfter);
      const byUid = {{}};
      let totalArrivals = 0;
      let totalLate = 0;
      const todayIso = DATA.meta.today || "9999-12-31";
      Object.entries(DATA.days || {{}}).forEach(([uidKey, dayMap]) => {{
        let cnt = 0;
        Object.entries(dayMap || {{}}).forEach(([dStr, cell]) => {{
          if (dStr > todayIso) return;
          if (cell && typeof cell.arr_m === "number") {{
            totalArrivals++;
            if (cell.arr_m > threshold) {{
              cnt++;
              totalLate++;
            }}
          }}
        }});
        byUid[uidKey] = cnt;
      }});
      return {{ byUid, totalArrivals, totalLate, threshold }};
    }}

    const todayYm = (DATA.meta.today || "").slice(0, 7);
    const initialMonthIdx = Math.max(0, DATA.months.findIndex((m) => m.ym === todayYm));

    const state = {{
      page: DATA.meta.default_page || "summary",
      monthIdx: initialMonthIdx,
      signMonthIdx: initialMonthIdx,
      sumQuery: "",
      sumFilter: "all",
      sumSortKey: "name",
      sumSortDir: "asc",
      monthQuery: "",
      dailyMonth: "all",
      dailyDay: "",
      dailyEmp: "all",
      dailyStatus: "all",
      dailyQuery: "",
      dailyPage: 1,
      dailySize: 50,
      arrMonth: "all",
      arrEmp: "all",
      arrQuery: "",
      arrPage: 1,
      arrSize: 50
    }};

    function applyPrefsToDom() {{
      const root = document.documentElement;
      root.setAttribute("data-accent", prefs.accent || "slate");
      root.setAttribute("data-density", prefs.density || "normal");
      root.style.setProperty("--font-scale", String(prefs.fontScale || "1"));
      root.setAttribute("data-zebra", prefs.zebra ? "1" : "0");
      root.setAttribute("data-wknd", prefs.highlightWknd ? "1" : "0");
      root.setAttribute("data-sticky", prefs.sticky ? "1" : "0");
      root.setAttribute("data-m-code", prefs.mCode ? "1" : "0");
      root.setAttribute("data-m-hrs", prefs.mHrs ? "1" : "0");
      root.setAttribute("data-m-arr", prefs.mArr ? "1" : "0");
      root.setAttribute("data-m-ded", prefs.mDed ? "1" : "0");
      if (prefs.dark) root.setAttribute("data-theme", "dark");
      else root.removeAttribute("data-theme");
      $("btnTheme").textContent = prefs.dark ? "☀️ Mod luminos" : "🌙 Mod întunecat";

      const orgText = [prefs.company, prefs.department].map((x) => String(x || "").trim()).filter(Boolean).join(" · ");
      const heroOrg = $("heroOrg");
      if (heroOrg) heroOrg.textContent = orgText;

      const orient = prefs.orientation === "portrait" ? "portrait" : "landscape";
      const dyn = $("dynPrintPage");
      if (dyn) dyn.textContent = `@page {{ size: A4 ${{orient}}; margin: 7mm 7mm 8mm 7mm; }}`;

      const signEl = $("summarySignPreview");
      if (signEl) {{
        const hrTxt = String(prefs.hrSigner || "").trim() || "______________________";
        const dirTxt = String(prefs.dirSigner || "").trim() || "______________________";
        signEl.innerHTML = `<span>Întocmit (HR): <strong>${{esc(hrTxt)}}</strong></span><span>Aprobat (Director): <strong>${{esc(dirTxt)}}</strong></span>`;
      }}

      const chartsCard = $("hrChartsCard");
      if (chartsCard) chartsCard.style.display = prefs.showCharts ? "" : "none";
    }}

    function syncDrawerControls() {{
      $("optCompany").value = prefs.company || "";
      $("optDept").value = prefs.department || "";
      $("optHrSigner").value = prefs.hrSigner || "";
      $("optDirSigner").value = prefs.dirSigner || "";
      $("optDensity").value = prefs.density || "normal";
      $("optFontScale").value = String(prefs.fontScale || "1");
      $("optZebra").checked = Boolean(prefs.zebra);
      $("optHighlightWknd").checked = Boolean(prefs.highlightWknd);
      $("optSticky").checked = Boolean(prefs.sticky);
      $("optDark").checked = Boolean(prefs.dark);
      $("optHourFmt").value = prefs.hourFmt || "dec";
      $("optHideWeekends").checked = Boolean(prefs.hideWeekends);
      $("optMCode").checked = Boolean(prefs.mCode);
      $("optMHrs").checked = Boolean(prefs.mHrs);
      $("optMArr").checked = Boolean(prefs.mArr);
      $("optMDed").checked = Boolean(prefs.mDed);
      $("optLateAfter").value = prefs.lateAfter || "09:10";
      $("optShowCharts").checked = Boolean(prefs.showCharts);
      $("optHlLate").checked = Boolean(prefs.hlLate);
      $("optHlOvertime").checked = Boolean(prefs.hlOvertime);
      $("optHlUnder").checked = Boolean(prefs.hlUnder);
      $("optOrient").value = prefs.orientation || "landscape";
      document.querySelectorAll("#optSwatches .hr-swatch").forEach((sw) => {{
        sw.classList.toggle("active", sw.dataset.accentPick === prefs.accent);
      }});
      document.querySelectorAll("#optSumCols input[data-col]").forEach((cb) => {{
        cb.checked = prefs.cols[cb.dataset.col] !== false;
      }});
    }}

    // Theme quick toggle
    $("btnTheme").addEventListener("click", () => {{
      prefs.dark = !prefs.dark;
      savePrefs();
      applyPrefsToDom();
      syncDrawerControls();
    }});

    // Top counters
    $("cntMonths").textContent = String(DATA.months.length);
    const totalDailyRows = DATA.kpis.daily_rows != null
      ? DATA.kpis.daily_rows
      : Object.values(DATA.days || {{}}).reduce((a, m) => a + Object.keys(m || {{}}).length, 0);
    $("cntDaily").textContent = String(totalDailyRows);
    $("cntArrivals").textContent = String(DATA.arrivals.length);
    $("cntEvents").textContent = String(DATA.leaves.length + DATA.exits.length);

    // Populate filter dropdowns
    const fillSelect = (sel, items, firstLabel) => {{
      sel.innerHTML = `<option value="all">${{esc(firstLabel)}}</option>` +
        items.map((it) => `<option value="${{esc(it.val)}}">${{esc(it.lbl)}}</option>`).join("");
    }};
    fillSelect($("fltMonth"), DATA.months.map((m) => ({{ val: m.ym, lbl: m.label }})), "Toate lunile");
    fillSelect($("fltEmp"), DATA.users.map((u) => ({{ val: String(u.id), lbl: u.name }})), "Toți angajații");
    fillSelect($("arrFltMonth"), DATA.months.map((m) => ({{ val: m.ym, lbl: m.label }})), "Toate lunile");
    fillSelect($("arrFltEmp"), DATA.users.map((u) => ({{ val: String(u.id), lbl: u.name }})), "Toți angajații");

    $("fltDay").min = DATA.meta.start;
    $("fltDay").max = DATA.meta.end;

    // Navigation
    function switchPage(pg) {{
      state.page = pg;
      document.querySelectorAll("#pageNav .page-tab").forEach((b) => b.classList.toggle("active", b.dataset.page === pg));
      document.querySelectorAll(".page-panel").forEach((p) => p.classList.toggle("active", p.id === "page-" + pg));
      if (pg === "summary") renderSummary();
      else if (pg === "months") renderMonthMatrix();
      else if (pg === "daily") renderDaily();
      else if (pg === "arrivals") renderArrivals();
      else if (pg === "events") renderEvents();
      else if (pg === "sign") renderSignTable();
    }}
    document.querySelectorAll("#pageNav .page-tab").forEach((b) => {{
      b.addEventListener("click", () => switchPage(b.dataset.page));
    }});

    function renderCharts() {{
      const grid = $("hrChartsGrid");
      if (!grid || !prefs.showCharts) return;
      const lateInfo = computeLateMap();
      const k = DATA.kpis;
      const top = [...DATA.summary].sort((a, b) => (b.worked_m || 0) - (a.worked_m || 0)).slice(0, 8);
      const maxMin = Math.max(60, ...top.map((r) => Math.max(r.worked_m || 0, r.norm_m || 0)));
      const rowH = 26;
      const svgH = Math.max(80, top.length * rowH + 14);
      const bars = top.map((r, i) => {{
        const y = 8 + i * rowH;
        const wWork = Math.round(((r.worked_m || 0) / maxMin) * 230);
        const wNorm = Math.round(((r.norm_m || 0) / maxMin) * 230);
        const shortName = r.name.length > 18 ? r.name.slice(0, 17) + "…" : r.name;
        const fill = (r.worked_m || 0) >= (r.norm_m || 0) ? "#059669" : "#d97706";
        return `
          <text x="0" y="${{y + 13}}" font-size="11" fill="currentColor" opacity="0.85">${{esc(shortName)}}</text>
          <rect x="132" y="${{y + 3}}" width="${{Math.max(2, wNorm)}}" height="14" rx="4" fill="currentColor" opacity="0.12"></rect>
          <rect x="132" y="${{y + 3}}" width="${{Math.max(2, wWork)}}" height="14" rx="4" fill="${{fill}}"></rect>
          <text x="368" y="${{y + 13}}" font-size="10.5" fill="currentColor" font-weight="700">${{esc(fmtH(r.worked_m))}}</text>
        `;
      }}).join("");

      const totDays = Math.max(1, k.present_d + k.remote_d + k.concediu_d + k.medical_d + k.absent_d);
      const segs = [
        {{ lbl: "Oficiu", v: k.present_d, c: "#059669" }},
        {{ lbl: "Distanță", v: k.remote_d, c: "#0284c7" }},
        {{ lbl: "Concediu", v: k.concediu_d, c: "#d97706" }},
        {{ lbl: "Medical", v: k.medical_d, c: "#be123c" }},
        {{ lbl: "Absent", v: k.absent_d, c: "#b91c1c" }},
      ];
      let xOff = 0;
      const stackRects = segs.map((s) => {{
        if (!s.v) return "";
        const w = (s.v / totDays) * 300;
        const out = `<rect x="${{xOff.toFixed(1)}}" y="0" width="${{w.toFixed(1)}}" height="22" fill="${{s.c}}"><title>${{esc(s.lbl)}}: ${{s.v}}</title></rect>`;
        xOff += w;
        return out;
      }}).join("");
      const punctPct = lateInfo.totalArrivals > 0
        ? Math.round(((lateInfo.totalArrivals - lateInfo.totalLate) / lateInfo.totalArrivals) * 100)
        : 100;

      grid.innerHTML = `
        <div class="hr-chart-box">
          <div class="hr-chart-title"><span>Ore lucrate vs. Normă (Top 8)</span><span style="font-size:10.5px;color:var(--muted)">bara gri = normă</span></div>
          <svg viewBox="0 0 430 ${{svgH}}" role="img" aria-label="Ore lucrate vs normă">${{bars || '<text x="10" y="30" font-size="12" fill="currentColor" opacity="0.6">Fără date</text>'}}</svg>
        </div>
        <div class="hr-chart-box" style="display:flex;flex-direction:column;justify-content:space-between">
          <div>
            <div class="hr-chart-title"><span>Distribuție statusuri</span><span class="hr-punct-pill">Punctualitate: ${{punctPct}}%</span></div>
            <svg viewBox="0 0 300 22" style="border-radius:8px;overflow:hidden" role="img" aria-label="Distribuție statusuri">${{stackRects}}</svg>
            <div class="hr-stack-legend">
              ${{segs.map((s) => `<span><i class="hr-dot" style="background:${{s.c}}"></i>${{esc(s.lbl)}}: <strong>${{s.v}}</strong></span>`).join("")}}
            </div>
          </div>
          <div style="margin-top:10px;font-size:11.5px;color:var(--ink-2)">
            Prag întârziere: <strong>${{esc(prefs.lateAfter)}}</strong> · Întârzieri detectate: <strong class="c-rose">${{lateInfo.totalLate}}</strong> / ${{lateInfo.totalArrivals}} sosiri
          </div>
        </div>
      `;
    }}

    // Reusable HTML builders for both interactive screens and Full PDF print
    function buildKpiCardsHtml() {{
      const k = DATA.kpis;
      const lateInfo = computeLateMap();
      const bal = (k.worked_m || 0) - (k.norm_m || 0);
      return `
        <div class="kpi-card"><span class="kpi-lbl">Angajați</span><strong class="kpi-val mono">${{k.employees}}</strong><span class="kpi-sub">${{k.workdays}} zile lucrătoare active</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Ore lucrate total</span><strong class="kpi-val mono c-emerald">${{fmtH(k.worked_m)}}${{prefs.hourFmt === 'dec' ? ' h' : ''}}</strong><span class="kpi-sub">Normă: ${{fmtH(k.norm_m)}}${{prefs.hourFmt === 'dec' ? ' h' : ''}} (sold ${{fmtH(bal, true)}})</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Zile Prezent / Distanță</span><strong class="kpi-val mono c-sky">${{k.present_d}} / ${{k.remote_d}}</strong><span class="kpi-sub">Total zile active: ${{k.present_d + k.remote_d}}</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Concediu / Medical</span><strong class="kpi-val mono c-amber">${{k.concediu_d}} / ${{k.medical_d}}</strong><span class="kpi-sub">Cereri: ${{k.leaves_cnt}} · Absent: ${{k.absent_d}}</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Sosiri / Întârzieri</span><strong class="kpi-val mono">${{k.arrivals}} / <span class="${{lateInfo.totalLate > 0 ? 'c-rose' : ''}}">${{lateInfo.totalLate}}</span></strong><span class="kpi-sub">Prag: ${{esc(prefs.lateAfter)}}</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Deduceri personale</span><strong class="kpi-val mono c-rose">−${{fmtH(k.deduct_m)}}${{prefs.hourFmt === 'dec' ? ' h' : ''}}</strong><span class="kpi-sub">Ieșiri din oficiu: ${{k.exits_cnt}}</span></div>
      `;
    }}

    function getFilteredSortedSummary(queryStr, applyFilter) {{
      const lateInfo = computeLateMap();
      const q = (queryStr || "").trim().toLowerCase();
      let rows = DATA.summary.map((r) => ({{
        ...r,
        late_cnt: lateInfo.byUid[String(r.uid)] || 0,
        balance_m: typeof r.balance_m === "number" ? r.balance_m : ((r.worked_m || 0) - (r.norm_m || 0)),
        overtime_m: typeof r.overtime_m === "number" ? r.overtime_m : Math.max(0, (r.worked_m || 0) - (r.norm_m || 0)),
      }})).filter((r) => !q || r.name.toLowerCase().includes(q));

      if (applyFilter) {{
        if (state.sumFilter === "late") rows = rows.filter((r) => r.late_cnt > 0);
        else if (state.sumFilter === "deduct") rows = rows.filter((r) => (r.deduct_m || 0) > 0);
        else if (state.sumFilter === "overtime") rows = rows.filter((r) => r.balance_m > 0);
        else if (state.sumFilter === "under") rows = rows.filter((r) => r.balance_m < 0);
        else if (state.sumFilter === "leave") rows = rows.filter((r) => (r.concediu_d || 0) + (r.medical_d || 0) > 0);
      }}

      const key = state.sumSortKey;
      const dir = state.sumSortDir === "desc" ? -1 : 1;
      rows.sort((a, b) => {{
        if (key === "name") return a.name.localeCompare(b.name, "ro") * dir;
        const av = a[key] == null ? (dir === 1 ? 999999 : -999999) : Number(a[key]);
        const bv = b[key] == null ? (dir === 1 ? 999999 : -999999) : Number(b[key]);
        return (av - bv) * dir;
      }});
      return rows;
    }}

    function buildSummaryParts(queryStr, interactive) {{
      const multiMonth = DATA.months.length > 1;
      const mW = multiMonth ? (34.0 / DATA.months.length).toFixed(3) + "%" : "0%";
      const colOn = (c) => prefs.cols[c] !== false;
      const sortTh = (label, key, cls = "num col-stat") => {{
        if (!interactive) return `<th class="${{cls}}">${{esc(label)}}</th>`;
        const isSorted = state.sumSortKey === key;
        const ind = isSorted ? (state.sumSortDir === "asc" ? "▲" : "▼") : "⇅";
        return `<th class="${{cls}} sortable ${{isSorted ? 'sorted' : ''}}" data-sort-key="${{key}}">${{esc(label)}}<span class="sort-ind">${{ind}}</span></th>`;
      }};
      const mCols = multiMonth
        ? DATA.months.map((m, idx) => `<th class="num col-m" ${{interactive ? 'style="cursor:pointer" data-jump-month="' + idx + '"' : ''}} title="Deschide luna ${{esc(m.label)}}">${{esc(m.short)}}</th>`).join("")
        : "";
      const headHtml = `<tr>
        <th class="num col-no">№</th>
        ${{sortTh("Angajat", "name", "sticky-col col-name")}}
        ${{colOn("reg") ? '<th class="num col-reg">Din data</th>' : ''}}
        ${{mCols}}
        ${{colOn("norm") ? sortTh("Normă", "norm_m") : ''}}
        ${{colOn("worked") ? sortTh("Lucrat", "worked_m") : ''}}
        ${{colOn("balance") ? sortTh("Sold ±", "balance_m") : ''}}
        ${{colOn("office") ? sortTh("Oficiu", "office_m") : ''}}
        ${{colOn("remote") ? sortTh("Dist.", "remote_m") : ''}}
        ${{colOn("deduct") ? sortTh("Deduc.", "deduct_m") : ''}}
        ${{colOn("present") ? sortTh("Prez.", "present_d") : ''}}
        ${{colOn("concediu") ? sortTh("Conc.", "concediu_d") : ''}}
        ${{colOn("medical") ? sortTh("Med.", "medical_d") : ''}}
        ${{colOn("arrivals") ? sortTh("Sosiri", "arrivals") : ''}}
        ${{colOn("avg_arr") ? sortTh("Med. sos.", "avg_arr_m") : ''}}
        ${{colOn("late") ? sortTh("Întârz.", "late_cnt") : ''}}
        ${{colOn("exits") ? sortTh("Ieșiri", "exits") : ''}}
      </tr>`;

      const rows = getFilteredSortedSummary(queryStr, interactive);
      if (!rows.length) {{
        return {{
          mW,
          headHtml,
          bodyHtml: `<tr><td colspan="30" class="empty-msg">Nu există date înregistrate pentru filtrul selectat.</td></tr>`,
        }};
      }}
      const bodyHtml = rows.map((r, i) => {{
        const mCells = multiMonth
          ? DATA.months.map((m) => {{
              const mv = r.months_m[m.ym];
              return mv == null
                ? `<td class="num mono col-m" style="color:var(--muted)">—</td>`
                : `<td class="num mono col-m">${{fmtH(mv)}}</td>`;
            }}).join("")
          : "";
        const nameCell = interactive
          ? `<button type="button" class="emp-link" data-emp-jump="${{r.uid}}">${{esc(r.name)}}</button>`
          : esc(r.name);
        const rowCls = [
          (prefs.hlLate && r.late_cnt > 0) ? "row-late" : "",
          (prefs.hlOvertime && r.balance_m > 0) ? "row-overtime" : "",
          (prefs.hlUnder && r.balance_m < 0) ? "row-under" : "",
        ].filter(Boolean).join(" ");
        const balCls = r.balance_m > 0 ? "c-emerald" : (r.balance_m < 0 ? "c-rose" : "");
        return `<tr class="${{rowCls}}">
          <td class="num mono col-no">${{i + 1}}</td>
          <td class="sticky-col col-name">${{nameCell}}</td>
          ${{colOn("reg") ? `<td class="num mono col-reg" style="color:var(--muted)">${{esc(r.reg_dmy || "—")}}</td>` : ''}}
          ${{mCells}}
          ${{colOn("norm") ? `<td class="num mono col-stat">${{fmtH(r.norm_m)}}</td>` : ''}}
          ${{colOn("worked") ? `<td class="num mono col-stat"><strong>${{fmtH(r.worked_m)}}</strong></td>` : ''}}
          ${{colOn("balance") ? `<td class="num mono col-stat ${{balCls}}"><strong>${{fmtH(r.balance_m, true)}}</strong></td>` : ''}}
          ${{colOn("office") ? `<td class="num mono col-stat">${{fmtH(r.office_m)}}</td>` : ''}}
          ${{colOn("remote") ? `<td class="num mono col-stat">${{fmtH(r.remote_m)}}</td>` : ''}}
          ${{colOn("deduct") ? `<td class="num mono col-stat ${{r.deduct_m > 0 ? 'c-rose' : ''}}">${{r.deduct_m > 0 ? '−' + fmtH(r.deduct_m) : '0'}}</td>` : ''}}
          ${{colOn("present") ? `<td class="num mono col-stat">${{r.present_d}}</td>` : ''}}
          ${{colOn("concediu") ? `<td class="num mono col-stat">${{r.concediu_d}}</td>` : ''}}
          ${{colOn("medical") ? `<td class="num mono col-stat">${{r.medical_d}}</td>` : ''}}
          ${{colOn("arrivals") ? `<td class="num mono col-stat">${{r.arrivals}}</td>` : ''}}
          ${{colOn("avg_arr") ? `<td class="num mono col-stat">${{fmtClockMin(r.avg_arr_m)}}</td>` : ''}}
          ${{colOn("late") ? `<td class="num mono col-stat ${{r.late_cnt > 0 ? 'c-rose' : ''}}">${{r.late_cnt}}</td>` : ''}}
          ${{colOn("exits") ? `<td class="num mono col-stat">${{r.exits}}</td>` : ''}}
        </tr>`;
      }}).join("");
      return {{ mW, headHtml, bodyHtml }};
    }}

    // Render KPIs + Charts + Summary Page
    function renderSummary() {{
      $("kpiGrid").innerHTML = buildKpiCardsHtml();
      renderCharts();

      const multiMonth = DATA.months.length > 1;
      $("summaryTitle").textContent = multiMonth
        ? `Rezumat pe angajați (${{DATA.months.length}} luni cu date · ${{DATA.summary.length}} angajați)`
        : `Rezumat pe angajați (${{DATA.summary.length}} angajați)`;

      const parts = buildSummaryParts(state.sumQuery, true);
      $("summaryTable").style.setProperty("--m-w", parts.mW);
      $("summaryHead").innerHTML = parts.headHtml;
      $("summaryBody").innerHTML = parts.bodyHtml;

      $("summaryHead").querySelectorAll("[data-jump-month]").forEach((th) => {{
        th.addEventListener("click", () => {{
          state.monthIdx = Number(th.dataset.jumpMonth) || 0;
          switchPage("months");
        }});
      }});
      $("summaryHead").querySelectorAll("[data-sort-key]").forEach((th) => {{
        th.addEventListener("click", () => {{
          const k = th.dataset.sortKey;
          if (state.sumSortKey === k) {{
            state.sumSortDir = state.sumSortDir === "asc" ? "desc" : "asc";
          }} else {{
            state.sumSortKey = k;
            state.sumSortDir = k === "name" ? "asc" : "desc";
          }}
          renderSummary();
        }});
      }});

      $("summaryBody").querySelectorAll("[data-emp-jump]").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          state.dailyEmp = btn.dataset.empJump;
          $("fltEmp").value = state.dailyEmp;
          state.dailyPage = 1;
          switchPage("daily");
        }});
      }});
    }}

    // Month Matrix Page
    function renderMonthPills(containerId, activeIdx, onPick) {{
      const el = $(containerId);
      if (DATA.months.length <= 1) {{
        el.innerHTML = "";
        return;
      }}
      el.innerHTML = DATA.months.map((m, idx) =>
        `<button type="button" class="m-pill ${{idx === activeIdx ? 'active' : ''}}" data-mi="${{idx}}">${{esc(m.name)}}</button>`
      ).join("");
      el.querySelectorAll(".m-pill").forEach((b) => {{
        b.addEventListener("click", () => onPick(Number(b.dataset.mi)));
      }});
    }}

    function buildMonthMatrixParts(m, queryStr) {{
      const mDates = visibleDates(m.dates);
      const dayW = (68.0 / Math.max(1, mDates.length)).toFixed(3) + "%";
      const dayHeads = mDates.map((d) =>
        `<th class="num col-day ${{isWknd(d) ? 'wknd' : ''}}">${{d.slice(8, 10)}}<br>${{wdOf(d)}}</th>`
      ).join("");
      const headHtml = `<tr>
        <th class="num col-no">№</th>
        <th class="sticky-col col-name">Angajat</th>
        ${{dayHeads}}
        <th class="num col-tot-h">Ore</th>
        <th class="num col-tot-d">Ded.</th>
        <th class="num col-tot-c">P/D/C/M</th>
      </tr>`;

      const todayIso = DATA.meta.today || "9999-12-31";
      const lateThreshold = parseHmMin(prefs.lateAfter);
      const q = (queryStr || "").trim().toLowerCase();
      const us = DATA.users.filter((u) => {{
        if (q && !u.name.toLowerCase().includes(q)) return false;
        const uMap = DATA.days[String(u.id)] || {{}};
        return mDates.some((d) => Boolean(uMap[d]));
      }});
      if (!us.length) {{
        return {{
          dayW,
          count: 0,
          headHtml,
          bodyHtml: `<tr><td colspan="${{mDates.length + 5}}" class="empty-msg">Nu există date pentru luna selectată.</td></tr>`,
        }};
      }}
      const bodyHtml = us.map((u, idx) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        let wm = 0, dm = 0, cp = 0, cd = 0, cc = 0, cm = 0;
        const cells = mDates.map((d) => {{
          const c = uMap[d];
          if (!c || c.s === "no_data") {{
            return `<td class="m-cell col-day st-no_data"><span class="mc-code">—</span></td>`;
          }}
          wm += c.wm || 0;
          dm += c.dm || 0;
          if (c.s === "present" && d <= todayIso) cp++;
          else if (c.s === "remote" && d <= todayIso) cd++;
          else if (c.s === "concediu") cc++;
          else if (c.s === "medical") cm++;

          const code = ST_CODE[c.s] || c.s;
          const isLate = prefs.hlLate && typeof c.arr_m === "number" && c.arr_m > lateThreshold && d <= todayIso;
          const hrsHtml = (c.wm > 0)
            ? `<span class="mc-hrs mono">${{fmtH(c.wm)}}${{prefs.hourFmt === 'dec' ? 'h' : ''}}</span>`
            : `<span class="mc-hrs">—</span>`;
          const arrLabel = (c.sd && c.ss && c.ss.length > 1)
            ? c.sd
            : (c.a ? (c.de_hm ? `${{c.a}}→${{c.de_hm}}` : c.a) : (c.sd || ""));
          const lateMark = isLate ? `<span class="late-badge" title="Întârziere">!</span>` : "";
          const arrHtml = arrLabel ? `<span class="mc-arr mono" title="${{esc(arrLabel)}}">${{esc(arrLabel)}}</span>` : "";
          const dot = (c.ov || (c.ex && c.ex.length)) ? `<span class="mc-dot" title="Detalii / ieșiri / editare"></span>` : "";
          return `<td class="m-cell col-day st-${{esc(c.s)}}" data-uid="${{u.id}}" data-date="${{d}}">
            <span class="mc-code">${{esc(code)}}${{c.dm > 0 ? '*' : ''}}${{lateMark}}${{dot}}</span>
            ${{hrsHtml}}${{arrHtml}}
          </td>`;
        }}).join("");

        return `<tr>
          <td class="num mono col-no">${{idx + 1}}</td>
          <td class="sticky-col col-name">${{esc(u.name)}}</td>
          ${{cells}}
          <td class="num mono col-tot-h"><strong>${{fmtH(wm)}}</strong></td>
          <td class="num mono col-tot-d ${{dm > 0 ? 'c-rose' : ''}}">${{dm > 0 ? '−' + fmtH(dm) + 'h' : '0'}}</td>
          <td class="num mono col-tot-c">${{cp}}/${{cd}}/${{cc}}/${{cm}}</td>
        </tr>`;
      }}).join("");
      return {{ dayW, count: us.length, headHtml, bodyHtml }};
    }}

    function renderMonthMatrix() {{
      renderMonthPills("monthPills", state.monthIdx, (idx) => {{
        state.monthIdx = idx;
        renderMonthMatrix();
      }});
      const m = DATA.months[state.monthIdx] || DATA.months[0];
      if (!m) {{
        $("monthMatrixTitle").textContent = "Tabel zilnic";
        $("monthHead").innerHTML = "";
        $("monthBody").innerHTML = `<tr><td class="empty-msg">Nu există date înregistrate pentru această perioadă.</td></tr>`;
        return;
      }}
      const parts = buildMonthMatrixParts(m, state.monthQuery);
      $("monthMatrixTitle").textContent = `Tabel zilnic — ${{m.label}} (${{m.dates.length}} zile · ${{parts.count}} angajați)`;
      $("monthTable").style.setProperty("--day-w", parts.dayW);
      $("monthHead").innerHTML = parts.headHtml;
      $("monthBody").innerHTML = parts.bodyHtml;

      $("monthBody").querySelectorAll(".m-cell[data-uid]").forEach((td) => {{
        td.addEventListener("click", () => openDayModal(Number(td.dataset.uid), td.dataset.date));
      }});
    }}

    // Day Modal
    function openDayModal(uid, dIso) {{
      const u = DATA.users.find((x) => x.id === uid);
      const c = (DATA.days[String(uid)] || {{}})[dIso];
      if (!u || !c) return;
      $("dmTitle").textContent = u.name;
      $("dmSub").textContent = `${{dmy(dIso)}} (${{wdOf(dIso)}}) · ${{ST_LABEL[c.s] || c.s}}`;
      const arrVal = c.a
        ? `${{esc(c.a)}} <span class="pill pill-admin">${{c.ab === "admin" ? "Administrator" : "Angajat"}}</span>`
        : (c.aa ? esc(c.aa) : "—");
      const sessionsHtml = (c.ss && c.ss.length)
        ? `<div style="margin-top:10px"><strong style="font-size:12.5px">Intervale de prezență în oficiu:</strong>` +
          c.ss.map((sess, idx) => {{
            const endLbl = sess.e ? esc(sess.e) : "în desfășurare";
            return `<div class="ex-item"><strong class="mono">#${{idx + 1}} · ${{esc(sess.s)}} – ${{endLbl}}</strong></div>`;
          }}).join("") + `</div>`
        : "";
      const exitsHtml = (c.ex && c.ex.length)
        ? `<div style="margin-top:10px"><strong style="font-size:12.5px">Ieșiri din oficiu:</strong>` +
          c.ex.map((e) => {{
            const typ = e.r === "business" ? "În interes de serviciu (0 h)" : `Motive personale (−${{fmtH(e.dm)}} h)`;
            return `<div class="ex-item"><strong class="mono">${{esc(e.s)}} – ${{esc(e.e)}}</strong> · ${{esc(typ)}}${{e.c ? ' · ' + esc(e.c) : ''}}</div>`;
          }}).join("") + `</div>`
        : "";
      const noteHtml = c.n
        ? `<div class="ex-item" style="margin-top:10px"><strong>Notă / Comentariu:</strong> ${{esc(c.n)}}</div>`
        : "";
      $("dmContent").innerHTML = `
        <div class="detail-grid">
          <div class="detail-box"><span class="detail-k">Status zi</span><span class="detail-v">${{statusPill(c.s)}}</span></div>
          <div class="detail-box"><span class="detail-k">Ore lucrate / Deduceri</span><span class="detail-v mono">${{fmtH(c.wm)}} h${{c.dm > 0 ? ' (ded. −' + fmtH(c.dm) + ' h)' : ''}}</span></div>
          <div class="detail-box"><span class="detail-k">Ora sosirii</span><span class="detail-v mono">${{arrVal}}</span></div>
          <div class="detail-box"><span class="detail-k">Ora plecării</span><span class="detail-v mono">${{esc(c.dep || "—")}}</span></div>
        </div>
        ${{c.ov ? '<span class="pill pill-admin">✎ Modificat manual de administrator</span>' : ''}}
        ${{sessionsHtml}}
        ${{exitsHtml}}
        ${{noteHtml}}
      `;
      $("dayModal").classList.add("open");
    }}
    $("dmClose").addEventListener("click", () => $("dayModal").classList.remove("open"));
    $("dayModal").addEventListener("click", (e) => {{ if (e.target === $("dayModal")) $("dayModal").classList.remove("open"); }});

    // Pagination helper
    function renderPager(el, total, page, size, onPage, onSize) {{
      const pages = size === 0 ? 1 : Math.max(1, Math.ceil(total / size));
      const cur = Math.min(Math.max(1, page), pages);
      const from = total === 0 ? 0 : (size === 0 ? 1 : (cur - 1) * size + 1);
      const to = total === 0 ? 0 : (size === 0 ? total : Math.min(total, cur * size));

      el.innerHTML = `
        <span>Afișate <strong>${{from}}–${{to}}</strong> din <strong>${{total}}</strong> înregistrări</span>
        <div class="pager-btns">
          <select class="f-select" style="padding:5px 8px;font-size:12px" data-pg-size>
            <option value="25" ${{size === 25 ? 'selected' : ''}}>25 / pagină</option>
            <option value="50" ${{size === 50 ? 'selected' : ''}}>50 / pagină</option>
            <option value="100" ${{size === 100 ? 'selected' : ''}}>100 / pagină</option>
            <option value="0" ${{size === 0 ? 'selected' : ''}}>Toate</option>
          </select>
          <button type="button" class="pg-btn" data-go="1" ${{cur <= 1 ? 'disabled' : ''}}>«</button>
          <button type="button" class="pg-btn" data-go="${{cur - 1}}" ${{cur <= 1 ? 'disabled' : ''}}>‹</button>
          <span style="padding:0 6px;font-weight:700">Pagina ${{cur}} / ${{pages}}</span>
          <button type="button" class="pg-btn" data-go="${{cur + 1}}" ${{cur >= pages ? 'disabled' : ''}}>›</button>
          <button type="button" class="pg-btn" data-go="${{pages}}" ${{cur >= pages ? 'disabled' : ''}}>»</button>
        </div>
      `;
      el.querySelectorAll("[data-go]").forEach((b) => {{
        b.addEventListener("click", () => onPage(Number(b.dataset.go)));
      }});
      el.querySelector("[data-pg-size]").addEventListener("change", (e) => onSize(Number(e.target.value)));
    }}

    // Daily Detailed Page (with filters + pagination)
    function getFilteredDailyRows(ignoreFilters = false) {{
      const rows = [];
      const q = ignoreFilters ? "" : state.dailyQuery.trim().toLowerCase();
      const targetMonths = (ignoreFilters || state.dailyMonth === "all")
        ? DATA.months
        : DATA.months.filter((m) => m.ym === state.dailyMonth);
      const targetUsers = (ignoreFilters || state.dailyEmp === "all")
        ? DATA.users
        : DATA.users.filter((u) => String(u.id) === state.dailyEmp);

      for (const m of targetMonths) {{
        for (const d of m.dates) {{
          if (!ignoreFilters && state.dailyDay && d !== state.dailyDay) continue;
          const wknd = isWknd(d);
          for (const u of targetUsers) {{
            const c = (DATA.days[String(u.id)] || {{}})[d];
            if (!c || c.s === "no_data") continue;
            if (!ignoreFilters) {{
              if (state.dailyStatus === "workdays" && wknd && c.wm === 0 && c.s === "day_off") continue;
              else if (state.dailyStatus === "has_arrival" && !(c.a || c.sd || (c.ss && c.ss.length))) continue;
              else if (state.dailyStatus === "has_exits" && !(c.dm > 0 || (c.ex && c.ex.length))) continue;
              else if (!["all", "workdays", "has_arrival", "has_exits"].includes(state.dailyStatus) && c.s !== state.dailyStatus) continue;
            }}

            const exText = (c.ex || []).map((e) =>
              `${{e.s}}–${{e.e}} (${{e.r === "business" ? "Serviciu" : "Personal, −" + fmtH(e.dm) + "h"}}${{e.c ? ": " + e.c : ""}})`
            ).join("; ");

            if (q) {{
              const hay = `${{u.name}} ${{dmy(d)}} ${{ST_LABEL[c.s] || ""}} ${{c.a || ""}} ${{c.sd || ""}} ${{c.dep || ""}} ${{c.n || ""}} ${{exText}}`.toLowerCase();
              if (!hay.includes(q)) continue;
            }}
            rows.push({{ d, u, c, exText }});
          }}
        }}
      }}
      return rows;
    }}

    function renderDailyRowsHtml(rows) {{
      if (!rows.length) {{
        return `<tr><td colspan="10" class="empty-msg">Nu există înregistrări pentru filtrele selectate.</td></tr>`;
      }}
      return rows.map((r) => {{
        const c = r.c;
        const arrCell = c.sd && c.ss && c.ss.length > 1
          ? `<strong class="mono">${{esc(c.sd)}}</strong> <span class="pill pill-present">${{c.ss.length}}×</span>`
          : (c.a
            ? `<strong class="mono">${{esc(c.a)}}</strong> <span class="pill pill-admin">${{c.ab === "admin" ? "admin" : "angajat"}}</span>`
            : (c.aa ? `<span class="mono" style="color:var(--muted)">${{esc(c.aa)}}</span>` : "—"));
        const noteCell = `${{c.ov ? '<span class="pill pill-admin">✎ admin</span> ' : ''}}${{esc(c.n || "")}}`;
        return `<tr>
          <td class="mono">${{dmy(r.d)}}</td>
          <td>${{wdOf(r.d)}}</td>
          <td><strong>${{esc(r.u.name)}}</strong></td>
          <td>${{statusPill(c.s)}}</td>
          <td>${{arrCell}}</td>
          <td class="mono">${{esc(c.dep || "—")}}</td>
          <td>${{esc(r.exText || "—")}}</td>
          <td class="num mono ${{c.dm > 0 ? 'c-rose' : ''}}">${{c.dm > 0 ? '−' + fmtH(c.dm) + ' h' : '—'}}</td>
          <td class="num mono"><strong>${{fmtH(c.wm)}} h</strong></td>
          <td>${{noteCell || "—"}}</td>
        </tr>`;
      }}).join("");
    }}

    function renderDaily() {{
      const allRows = getFilteredDailyRows(false);
      const size = state.dailySize;
      const pages = size === 0 ? 1 : Math.max(1, Math.ceil(allRows.length / size));
      if (state.dailyPage > pages) state.dailyPage = pages;
      const slice = size === 0 ? allRows : allRows.slice((state.dailyPage - 1) * size, state.dailyPage * size);

      $("dailyBody").innerHTML = renderDailyRowsHtml(slice);

      renderPager($("dailyPager"), allRows.length, state.dailyPage, state.dailySize,
        (p) => {{ state.dailyPage = p; renderDaily(); }},
        (s) => {{ state.dailySize = s; state.dailyPage = 1; renderDaily(); }}
      );
    }}

    // Arrivals Log Page
    function renderArrivalsRowsHtml(rows) {{
      if (!rows.length) {{
        return `<tr><td colspan="9" class="empty-msg">Nu sunt înregistrate marcări de sosire pentru filtrul selectat.</td></tr>`;
      }}
      return rows.map((a) => `<tr>
        <td class="mono">${{esc(a.dmy)}}</td>
        <td><strong>${{esc(a.name)}}</strong></td>
        <td class="mono"><strong>${{esc(a.arr)}}</strong></td>
        <td>${{esc(a.mode)}}</td>
        <td><span class="pill ${{a.by === 'Administrator' ? 'pill-admin' : 'pill-present'}}">${{esc(a.by)}}</span></td>
        <td class="mono">${{esc(a.dep || "—")}}</td>
        <td>${{statusPill(a.st)}}</td>
        <td class="num mono"><strong>${{fmtH(a.wm)}} h</strong></td>
        <td>${{esc(a.n || "—")}}</td>
      </tr>`).join("");
    }}

    function renderArrivals() {{
      const q = state.arrQuery.trim().toLowerCase();
      const rows = DATA.arrivals.filter((a) => {{
        if (state.arrMonth !== "all" && a.ym !== state.arrMonth) return false;
        if (state.arrEmp !== "all" && String(a.uid) !== state.arrEmp) return false;
        if (q && !`${{a.name}} ${{a.dmy}} ${{a.arr}} ${{a.by}} ${{a.n}}`.toLowerCase().includes(q)) return false;
        return true;
      }});
      const size = state.arrSize;
      const pages = size === 0 ? 1 : Math.max(1, Math.ceil(rows.length / size));
      if (state.arrPage > pages) state.arrPage = pages;
      const slice = size === 0 ? rows : rows.slice((state.arrPage - 1) * size, state.arrPage * size);

      $("arrivalsBody").innerHTML = renderArrivalsRowsHtml(slice);
      renderPager($("arrivalsPager"), rows.length, state.arrPage, state.arrSize,
        (p) => {{ state.arrPage = p; renderArrivals(); }},
        (s) => {{ state.arrSize = s; state.arrPage = 1; renderArrivals(); }}
      );
    }}

    // Leaves & Exits Page
    function renderLeavesRowsHtml() {{
      if (!DATA.leaves.length) {{
        return `<tr><td colspan="5" class="empty-msg">Nu există concedii sau cereri în această perioadă.</td></tr>`;
      }}
      return DATA.leaves.map((l) => `<tr>
        <td class="mono">${{esc(l.period)}}</td>
        <td class="num mono"><strong>${{l.days}}</strong></td>
        <td><strong>${{esc(l.name)}}</strong></td>
        <td>${{statusPill(l.type)}}</td>
        <td>${{esc(l.comment || "—")}}</td>
      </tr>`).join("");
    }}

    function renderExitsRowsHtml() {{
      if (!DATA.exits.length) {{
        return `<tr><td colspan="6" class="empty-msg">Nu există ieșiri din oficiu în această perioadă.</td></tr>`;
      }}
      return DATA.exits.map((e) => `<tr>
        <td class="mono">${{esc(e.dmy)}}</td>
        <td><strong>${{esc(e.name)}}</strong></td>
        <td><span class="pill ${{e.ded ? 'pill-concediu' : 'pill-remote'}}">${{esc(e.label)}}</span></td>
        <td class="mono"><strong>${{esc(e.interval)}}</strong></td>
        <td class="num mono ${{e.ded && e.dur_m > 0 ? 'c-rose' : ''}}">${{e.ded && e.dur_m > 0 ? '−' + fmtH(e.dur_m) + ' h' : '0 h'}}</td>
        <td>${{esc(e.comment || "—")}}</td>
      </tr>`).join("");
    }}

    function renderEvents() {{
      $("leavesBody").innerHTML = renderLeavesRowsHtml();
      $("exitsBody").innerHTML = renderExitsRowsHtml();
    }}

    // Printable Signature Timesheet Page
    function buildSignTableParts(m) {{
      const dayW = (61.0 / Math.max(1, m.dates.length)).toFixed(3) + "%";
      const dHeads = m.dates.map((d) =>
        `<th class="num col-day ${{isWknd(d) ? 'wknd' : ''}}">${{d.slice(8, 10)}}<br>${{wdOf(d)}}</th>`
      ).join("");
      const headHtml = `<tr>
        <th class="num col-no">№</th>
        <th class="sticky-col col-name">Angajat (Nume, Prenume)</th>
        ${{dHeads}}
        <th class="num col-stat">P</th>
        <th class="num col-stat">D</th>
        <th class="num col-stat">C</th>
        <th class="num col-stat">M</th>
        <th class="num col-tot-d">Zile</th>
        <th class="num col-tot-h">Ore</th>
        <th class="col-sign-head">Semnătura</th>
      </tr>`;

      const todayIso = DATA.meta.today || "9999-12-31";
      const mUsers = DATA.users.filter((u) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        return m.dates.some((d) => Boolean(uMap[d]));
      }});
      if (!mUsers.length) {{
        return {{
          dayW,
          count: 0,
          headHtml,
          bodyHtml: `<tr><td colspan="${{m.dates.length + 9}}" class="empty-msg">Nu există date pentru luna selectată.</td></tr>`,
        }};
      }}
      const bodyHtml = mUsers.map((u, idx) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        let cp = 0, cd = 0, cc = 0, cm = 0, wm = 0;
        const cells = m.dates.map((d) => {{
          const c = uMap[d];
          if (!c || c.s === "no_data") {{
            return `<td class="num col-day sign-day-cell st-no_data">—</td>`;
          }}
          wm += c.wm || 0;
          if (c.s === "present" && d <= todayIso) cp++;
          else if (c.s === "remote" && d <= todayIso) cd++;
          else if (c.s === "concediu") cc++;
          else if (c.s === "medical") cm++;
          const code = (ST_CODE[c.s] || c.s) + (c.dm > 0 && (c.s === "present" || c.s === "remote") ? "*" : "");
          const signTime = (c.sd && c.ss && c.ss.length > 1)
            ? c.sd
            : (c.a ? (c.dep_exact ? `${{c.a}}→${{c.dep_exact}}` : c.a) : (c.sd || ""));
          const arr = signTime ? `<span class="sign-arr-sub">${{esc(signTime)}}</span>` : "";
          return `<td class="num col-day sign-day-cell st-${{esc(c.s)}}">${{esc(code)}}${{arr}}</td>`;
        }}).join("");

        return `<tr>
          <td class="num mono col-no">${{idx + 1}}</td>
          <td class="sticky-col col-name">${{esc(u.name)}}</td>
          ${{cells}}
          <td class="num mono col-stat">${{cp}}</td>
          <td class="num mono col-stat">${{cd}}</td>
          <td class="num mono col-stat">${{cc}}</td>
          <td class="num mono col-stat">${{cm}}</td>
          <td class="num mono col-tot-d"><strong>${{cp + cd}}</strong></td>
          <td class="num mono col-tot-h"><strong>${{fmtH(wm)}}</strong></td>
          <td class="col-sign-cell"></td>
        </tr>`;
      }}).join("");
      return {{ dayW, count: mUsers.length, headHtml, bodyHtml }};
    }}

    function renderSignTable() {{
      renderMonthPills("signMonthPills", state.signMonthIdx, (idx) => {{
        state.signMonthIdx = idx;
        renderSignTable();
      }});
      const m = DATA.months[state.signMonthIdx] || DATA.months[0];
      if (!m) {{
        $("signTitle").textContent = "Tabel de pontaj pentru semnătură";
        $("signHead").innerHTML = "";
        $("signBody").innerHTML = `<tr><td class="empty-msg">Nu există date înregistrate pentru această perioadă.</td></tr>`;
        return;
      }}
      const parts = buildSignTableParts(m);
      $("signTitle").textContent = `Tabel de pontaj pentru semnătură — ${{m.label}} (${{parts.count}} angajați)`;
      $("signTable").style.setProperty("--day-w", parts.dayW);
      $("signHead").innerHTML = parts.headHtml;
      $("signBody").innerHTML = parts.bodyHtml;
    }}

    // Full PDF Print Deck (ALL employees & ALL active months cleanly fitted to A4 Landscape)
    function buildFullPrintDeck() {{
      const deck = $("printFullDeck");
      const meta = DATA.meta;
      const sections = [];

      const sumParts = buildSummaryParts("", false);
      sections.push(`
        <section class="print-section">
          <div class="print-deck-meta">
            <h2>TimeTrack — ${{esc(meta.title)}} (Raport Complet · ${{DATA.users.length}} angajați)</h2>
            <span>Perioada: <strong>${{esc(meta.badge)}}</strong> · Program: <strong>${{esc(meta.work_start)}}–${{esc(meta.work_end)}} (${{esc(meta.std_hours)}} h/zi)</strong> · Generat: <strong>${{esc(meta.generated_at)}}</strong></span>
          </div>
          <div class="kpi-grid">${{buildKpiCardsHtml()}}</div>
          <div class="card">
            <div class="card-head"><h3 class="card-title">1. Rezumat general — toți angajații (${{DATA.summary.length}})</h3></div>
            <table class="tbl-summary" style="--m-w:${{sumParts.mW}}">
              <thead>${{sumParts.headHtml}}</thead>
              <tbody>${{sumParts.bodyHtml}}</tbody>
            </table>
          </div>
        </section>
      `);

      for (const m of DATA.months) {{
        const mp = buildMonthMatrixParts(m, "");
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Tabel zilnic detaliat — ${{esc(m.label)}} (${{mp.count}} angajați)</h2>
              <span>P=Prezent · D=Distanță · C=Concediu · M=Medical · A=Absent · L=Liber · —=Fără date</span>
            </div>
            <table class="tbl-month" style="--day-w:${{mp.dayW}}">
              <thead>${{mp.headHtml}}</thead>
              <tbody>${{mp.bodyHtml}}</tbody>
            </table>
          </section>
        `);
      }}

      for (const m of DATA.months) {{
        const sp = buildSignTableParts(m);
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Tabel de pontaj pentru semnătură — ${{esc(m.label)}} (${{sp.count}} angajați)</h2>
              <span>Perioada: ${{esc(meta.badge)}} · Program: ${{esc(meta.work_start)}}–${{esc(meta.work_end)}}</span>
            </div>
            <table class="tbl-sign" style="--day-w:${{sp.dayW}}">
              <thead>${{sp.headHtml}}</thead>
              <tbody>${{sp.bodyHtml}}</tbody>
            </table>
            <div class="sign-footer">
              <div><strong>Întocmit (HR / Responsabil pontaj):</strong><div class="sign-line"></div></div>
              <div><strong>Aprobat (Director):</strong><div class="sign-line"></div></div>
            </div>
          </section>
        `);
      }}

      if (DATA.arrivals.length) {{
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Jurnal sosiri la oficiu (${{DATA.arrivals.length}} înregistrări)</h2>
              <span>${{esc(meta.badge)}}</span>
            </div>
            <table class="tbl-arrivals">
              <thead><tr>
                <th>Data</th><th>Angajat</th><th>Ora / Interval sosirii</th><th>Tip marcare</th>
                <th>Marcat de</th><th>Ora plecării</th><th>Status zi</th><th class="num">Ore</th><th>Comentariu</th>
              </tr></thead>
              <tbody>${{renderArrivalsRowsHtml(DATA.arrivals)}}</tbody>
            </table>
          </section>
        `);
      }}

      if (DATA.leaves.length || DATA.exits.length) {{
        const leavesBlock = DATA.leaves.length ? `
          <div class="card">
            <div class="card-head"><h3 class="card-title">Concedii, Medical și Lucru la distanță (${{DATA.leaves.length}})</h3></div>
            <table class="tbl-events">
              <thead><tr><th>Perioada</th><th class="num">Zile</th><th>Angajat</th><th>Tip</th><th>Comentariu</th></tr></thead>
              <tbody>${{renderLeavesRowsHtml()}}</tbody>
            </table>
          </div>` : "";
        const exitsBlock = DATA.exits.length ? `
          <div class="card">
            <div class="card-head"><h3 class="card-title">Ieșiri din oficiu (${{DATA.exits.length}})</h3></div>
            <table class="tbl-events">
              <thead><tr><th>Data</th><th>Angajat</th><th>Motiv</th><th>Interval</th><th class="num">Deducere</th><th>Comentariu</th></tr></thead>
              <tbody>${{renderExitsRowsHtml()}}</tbody>
            </table>
          </div>` : "";
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Concedii și Ieșiri din oficiu</h2>
              <span>${{esc(meta.badge)}}</span>
            </div>
            ${{leavesBlock}}${{exitsBlock}}
          </section>
        `);
      }}

      const allDaily = getFilteredDailyRows(true);
      if (allDaily.length && (DATA.meta.is_single_day || allDaily.length <= 150)) {{
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Detaliat pe fiecare zi (${{allDaily.length}} înregistrări)</h2>
              <span>${{esc(meta.badge)}}</span>
            </div>
            <table class="tbl-daily">
              <thead><tr>
                <th>Data</th><th>Ziua</th><th>Angajat</th><th>Status</th><th>Ora sosirii</th>
                <th>Ora plecării</th><th>Ieșiri din oficiu</th><th class="num">Deduceri</th>
                <th class="num">Ore lucrate</th><th>Concediu / Notă</th>
              </tr></thead>
              <tbody>${{renderDailyRowsHtml(allDaily)}}</tbody>
            </table>
          </section>
        `);
      }} else if (allDaily.length > 150) {{
        sections.push(`
          <section class="print-section print-page-break">
            <div class="print-deck-meta">
              <h2>Detaliat pe fiecare zi (${{allDaily.length}} înregistrări)</h2>
              <span>Notă: tabelul extins pe zile (${{allDaily.length}} rânduri) este omis din versiunea compactă PDF; utilizați fila „Detaliat pe zile” + „Printează fila curentă” pentru a-l tipări integral.</span>
            </div>
          </section>
        `);
      }}

      deck.innerHTML = sections.join("");
    }}

    // Smart print hooks: never cut off paginated rows or search-hidden employees when printing!
    let printSnapshot = null;
    function expandForCurrentPrint() {{
      if (document.body.classList.contains("printing-full")) return;
      if (printSnapshot) return;
      printSnapshot = {{
        dailySize: state.dailySize,
        arrSize: state.arrSize,
        sumQuery: state.sumQuery,
        monthQuery: state.monthQuery,
      }};
      state.dailySize = 0;
      state.arrSize = 0;
      state.sumQuery = "";
      state.monthQuery = "";
      if (state.page === "summary") renderSummary();
      else if (state.page === "months") renderMonthMatrix();
      else if (state.page === "daily") renderDaily();
      else if (state.page === "arrivals") renderArrivals();
      else if (state.page === "sign") renderSignTable();
    }}

    function restoreAfterPrint() {{
      if (document.body.classList.contains("printing-full")) {{
        document.body.classList.remove("printing-full");
        $("printFullDeck").innerHTML = "";
      }}
      if (printSnapshot) {{
        state.dailySize = printSnapshot.dailySize;
        state.arrSize = printSnapshot.arrSize;
        state.sumQuery = printSnapshot.sumQuery;
        state.monthQuery = printSnapshot.monthQuery;
        printSnapshot = null;
        if (state.page === "summary") renderSummary();
        else if (state.page === "months") renderMonthMatrix();
        else if (state.page === "daily") renderDaily();
        else if (state.page === "arrivals") renderArrivals();
      }}
    }}

    window.addEventListener("beforeprint", expandForCurrentPrint);
    window.addEventListener("afterprint", restoreAfterPrint);

    $("btnPrintCurrent").addEventListener("click", () => {{
      expandForCurrentPrint();
      window.print();
    }});
    $("btnPrintAll").addEventListener("click", () => {{
      buildFullPrintDeck();
      document.body.classList.add("printing-full");
      window.print();
    }});
    window.__buildFullPrintDeck = () => {{
      buildFullPrintDeck();
      document.body.classList.add("printing-full");
    }};
    window.__restoreAfterPrint = restoreAfterPrint;

    // Bind filter events
    $("sumSearch").addEventListener("input", (e) => {{ state.sumQuery = e.target.value; renderSummary(); }});
    $("monthSearch").addEventListener("input", (e) => {{ state.monthQuery = e.target.value; renderMonthMatrix(); }});
    $("fltMonth").addEventListener("change", (e) => {{ state.dailyMonth = e.target.value; state.dailyDay = ""; $("fltDay").value = ""; state.dailyPage = 1; renderDaily(); }});
    $("fltDay").addEventListener("change", (e) => {{ state.dailyDay = e.target.value; if (e.target.value) {{ state.dailyMonth = "all"; $("fltMonth").value = "all"; }} state.dailyPage = 1; renderDaily(); }});
    $("fltEmp").addEventListener("change", (e) => {{ state.dailyEmp = e.target.value; state.dailyPage = 1; renderDaily(); }});
    $("fltStatus").addEventListener("change", (e) => {{ state.dailyStatus = e.target.value; state.dailyPage = 1; renderDaily(); }});
    $("fltQuery").addEventListener("input", (e) => {{ state.dailyQuery = e.target.value; state.dailyPage = 1; renderDaily(); }});
    $("btnResetFilters").addEventListener("click", () => {{
      state.dailyMonth = "all"; $("fltMonth").value = "all";
      state.dailyDay = ""; $("fltDay").value = "";
      state.dailyEmp = "all"; $("fltEmp").value = "all";
      state.dailyStatus = "all"; $("fltStatus").value = "all";
      state.dailyQuery = ""; $("fltQuery").value = "";
      state.dailyPage = 1;
      renderDaily();
    }});
    $("arrFltMonth").addEventListener("change", (e) => {{ state.arrMonth = e.target.value; state.arrPage = 1; renderArrivals(); }});
    $("arrFltEmp").addEventListener("change", (e) => {{ state.arrEmp = e.target.value; state.arrPage = 1; renderArrivals(); }});
    $("arrFltQuery").addEventListener("input", (e) => {{ state.arrQuery = e.target.value; state.arrPage = 1; renderArrivals(); }});

    // Quick HR filter chips on Summary
    document.querySelectorAll("#sumChips .sum-chip").forEach((chip) => {{
      chip.addEventListener("click", () => {{
        state.sumFilter = chip.dataset.sumFilter || "all";
        document.querySelectorAll("#sumChips .sum-chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderSummary();
      }});
    }});

    // HR Customization Studio Drawer
    const PRESETS = {{
      standard: {{
        accent: "slate", density: "normal", fontScale: "1", zebra: true, highlightWknd: true,
        sticky: true, hourFmt: "dec", hideWeekends: false, mCode: true, mHrs: true, mArr: true, mDed: true,
        showCharts: true, hlLate: true, hlOvertime: true, hlUnder: false, orientation: "landscape",
        cols: {{ ...DEFAULT_COLS }}
      }},
      payroll: {{
        accent: "emerald", density: "normal", fontScale: "1", zebra: true, highlightWknd: false,
        sticky: true, hourFmt: "dec", hideWeekends: true, mCode: true, mHrs: true, mArr: false, mDed: true,
        showCharts: true, hlLate: false, hlOvertime: true, hlUnder: true, orientation: "landscape",
        cols: {{ reg: true, norm: true, worked: true, balance: true, office: true, remote: true, deduct: true, present: true, concediu: true, medical: true, arrivals: false, avg_arr: false, late: false, exits: true }}
      }},
      discipline: {{
        accent: "burgundy", density: "compact", fontScale: "1", zebra: true, highlightWknd: true,
        sticky: true, hourFmt: "hm", hideWeekends: true, mCode: true, mHrs: true, mArr: true, mDed: true,
        showCharts: true, hlLate: true, hlOvertime: false, hlUnder: true, orientation: "landscape",
        cols: {{ reg: false, norm: true, worked: true, balance: true, office: false, remote: false, deduct: true, present: true, concediu: false, medical: false, arrivals: true, avg_arr: true, late: true, exits: true }}
      }},
      compact: {{
        accent: "indigo", density: "compact", fontScale: "0.9", zebra: false, highlightWknd: true,
        sticky: true, hourFmt: "dec", hideWeekends: false, mCode: true, mHrs: false, mArr: false, mDed: true,
        showCharts: false, hlLate: false, hlOvertime: false, hlUnder: false, orientation: "landscape",
        cols: {{ reg: false, norm: true, worked: true, balance: true, office: false, remote: false, deduct: true, present: true, concediu: true, medical: true, arrivals: false, avg_arr: false, late: false, exits: false }}
      }}
    }};

    function openCustDrawer() {{
      syncDrawerControls();
      $("hrCustBackdrop").classList.add("open");
      $("hrCustDrawer").classList.add("open");
    }}
    function closeCustDrawer() {{
      $("hrCustBackdrop").classList.remove("open");
      $("hrCustDrawer").classList.remove("open");
    }}
    function refreshCurrentView() {{
      applyPrefsToDom();
      if (state.page === "summary") renderSummary();
      else if (state.page === "months") renderMonthMatrix();
      else if (state.page === "daily") renderDaily();
      else if (state.page === "arrivals") renderArrivals();
      else if (state.page === "events") renderEvents();
      else if (state.page === "sign") renderSignTable();
    }}

    $("btnOpenCust").addEventListener("click", openCustDrawer);
    $("btnCloseCust").addEventListener("click", closeCustDrawer);
    $("btnDoneCust").addEventListener("click", closeCustDrawer);
    $("hrCustBackdrop").addEventListener("click", closeCustDrawer);

    document.querySelectorAll("[data-preset]").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const p = PRESETS[btn.dataset.preset];
        if (!p) return;
        prefs = {{
          ...prefs,
          ...p,
          cols: {{ ...DEFAULT_COLS, ...p.cols }}
        }};
        savePrefs();
        syncDrawerControls();
        refreshCurrentView();
      }});
    }});

    $("btnResetCust").addEventListener("click", () => {{
      prefs = {{ ...DEFAULT_PREFS, cols: {{ ...DEFAULT_COLS }} }};
      try {{ localStorage.removeItem(PREFS_KEY); }} catch (_e) {{}}
      syncDrawerControls();
      refreshCurrentView();
    }});

    const bindVal = (id, key, ev = "input") => {{
      $(id).addEventListener(ev, (e) => {{
        prefs[key] = e.target.value;
        savePrefs();
        refreshCurrentView();
      }});
    }};
    const bindChk = (id, key) => {{
      $(id).addEventListener("change", (e) => {{
        prefs[key] = Boolean(e.target.checked);
        savePrefs();
        refreshCurrentView();
      }});
    }};
    bindVal("optCompany", "company");
    bindVal("optDept", "department");
    bindVal("optHrSigner", "hrSigner");
    bindVal("optDirSigner", "dirSigner");
    bindVal("optDensity", "density", "change");
    bindVal("optFontScale", "fontScale", "change");
    bindVal("optHourFmt", "hourFmt", "change");
    bindVal("optLateAfter", "lateAfter", "change");
    bindVal("optOrient", "orientation", "change");
    bindChk("optZebra", "zebra");
    bindChk("optHighlightWknd", "highlightWknd");
    bindChk("optSticky", "sticky");
    bindChk("optDark", "dark");
    bindChk("optHideWeekends", "hideWeekends");
    bindChk("optMCode", "mCode");
    bindChk("optMHrs", "mHrs");
    bindChk("optMArr", "mArr");
    bindChk("optMDed", "mDed");
    bindChk("optShowCharts", "showCharts");
    bindChk("optHlLate", "hlLate");
    bindChk("optHlOvertime", "hlOvertime");
    bindChk("optHlUnder", "hlUnder");

    document.querySelectorAll("#optSwatches .hr-swatch").forEach((sw) => {{
      sw.addEventListener("click", () => {{
        prefs.accent = sw.dataset.accentPick || "slate";
        savePrefs();
        syncDrawerControls();
        refreshCurrentView();
      }});
    }});
    document.querySelectorAll("#optSumCols input[data-col]").forEach((cb) => {{
      cb.addEventListener("change", () => {{
        prefs.cols[cb.dataset.col] = Boolean(cb.checked);
        savePrefs();
        if (state.page === "summary") renderSummary();
      }});
    }});

    // UTF-8 BOM CSV export (Excel compatible)
    function csvCell(v) {{
      const s = String(v == null ? "" : v);
      if (/[;"\\n\\r,]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
      return s;
    }}
    $("btnExportCsv").addEventListener("click", () => {{
      let headers = [];
      let rows = [];
      let nameTag = state.page || "summary";

      if (state.page === "arrivals") {{
        headers = ["Data", "Angajat", "Sosire / Interval", "Tip marcare", "Marcat de", "Plecare", "Status", "Ore", "Notă"];
        rows = (DATA.arrivals || []).map((a) => [a.dmy, a.name, a.arr, a.mode, a.by, a.dep, ST_LABEL[a.st] || a.st, fmtH(a.wm), a.n || ""]);
      }} else if (state.page === "events") {{
        headers = ["Tip", "Data / Perioada", "Angajat", "Detalii", "Deducere", "Notă"];
        rows = [
          ...(DATA.leaves || []).map((lv) => [lv.title || lv.type, lv.period, lv.name, lv.days + " zile", "0", lv.comment || ""]),
          ...(DATA.exits || []).map((ex) => [ex.reason, ex.dmy, ex.name, ex.interval, ex.ded_h || "0", ex.comment || ""]),
        ];
      }} else if (state.page === "daily") {{
        headers = ["Data", "Angajat", "Status", "Sosire", "Plecare", "Ore lucrate", "Deduceri", "Notă"];
        DATA.users.forEach((u) => {{
          const uMap = DATA.days[String(u.id)] || {{}};
          Object.keys(uMap).sort().forEach((d) => {{
            const c = uMap[d];
            if (!c || c.s === "no_data") return;
            rows.push([dmy(d), u.name, ST_LABEL[c.s] || c.s, c.sd || c.a || c.aa || "—", c.dep || "—", fmtH(c.wm), fmtH(c.dm), c.n || ""]);
          }});
        }});
      }} else {{
        nameTag = "rezumat";
        headers = ["Angajat", "Din data", "Normă", "Lucrat", "Sold", "Oficiu", "Distanță", "Deduceri", "Prezent (z)", "Concediu (z)", "Medical (z)", "Sosiri", "Medie sosire", "Întârzieri", "Ieșiri"];
        rows = getFilteredSortedSummary(state.sumQuery, true).map((r) => [
          r.name, r.reg_dmy || "—", fmtH(r.norm_m), fmtH(r.worked_m), fmtH(r.balance_m, true),
          fmtH(r.office_m), fmtH(r.remote_m), fmtH(r.deduct_m),
          r.present_d, r.concediu_d, r.medical_d, r.arrivals, fmtClockMin(r.avg_arr_m), r.late_cnt, r.exits
        ]);
      }}

      const lines = [headers.map(csvCell).join(";"), ...rows.map((r) => r.map(csvCell).join(";"))];
      const csv = "\\uFEFF" + lines.join("\\r\\n");
      const blob = new Blob([csv], {{ type: "text/csv;charset=utf-8;" }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `raport_hr_${{nameTag}}_${{DATA.meta.start}}_${{DATA.meta.end}}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }});

    applyPrefsToDom();
    syncDrawerControls();
    switchPage(state.page);
  }})();
  </script>
</body>
</html>
"""
    return html_doc.encode("utf-8")
