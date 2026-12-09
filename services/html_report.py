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
            elif rd.status == "medical":
                u_medical_d += 1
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

            if arr_disp:
                u_arrivals += 1
                kpi_arrivals_count += 1
                arrival_rows.append(
                    {
                        "d": d_str,
                        "dmy": _dmy(d_str),
                        "ym": ym,
                        "uid": u.id,
                        "name": u.full_name,
                        "arr": arr_disp,
                        "mode": "Interval sosire" if rd.arrival_mode == "range" else "Oră exactă",
                        "by": "Administrator" if rd.arrival_marked_by == "admin" else "Angajat",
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
            if dep_exact:
                cell["de"] = 1
            if rd.is_manual_override:
                cell["ov"] = 1
            if rd.note:
                cell["n"] = rd.note
            if ex_list:
                cell["ex"] = ex_list

            u_days[d_str] = cell

        days_payload[u_key] = u_days

        u_norm_min = u_norm_weekdays * settings.standard_work_minutes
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
                "office_m": u_office,
                "remote_m": u_remote,
                "deduct_m": u_deduct,
                "present_d": u_present_d,
                "remote_d": u_remote_d,
                "concediu_d": u_concediu_d,
                "medical_d": u_medical_d,
                "absent_d": u_absent_d,
                "arrivals": u_arrivals,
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
    }

    safe_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )
    safe_title = html.escape(period_title)
    safe_badge = html.escape(period_badge)
    safe_gen = html.escape(now_dt.strftime("%d.%m.%Y %H:%M"))
    safe_sched = html.escape(
        f"{settings.work_start_str} – {settings.work_end_str} ({_hours_str(settings.standard_work_minutes)} h/zi)"
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="ro">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TimeTrack — {safe_title}</title>
  <style>
    :root {{
      --bg: #f4f6fa;
      --surface: #ffffff;
      --surface-2: #f8fafc;
      --ink: #0f172a;
      --ink-2: #475569;
      --muted: #64748b;
      --border: #e2e8f0;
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
    }}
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

    @media print {{
      body {{ background: #fff; color: #000; }}
      .page-nav, .hero-actions, .filters, .pager, .month-pills, .modal-bg {{ display: none !important; }}
      .card, .hero {{ box-shadow: none; border-color: #cbd5e1; }}
      .table-scroll {{ overflow: visible; border: 0; }}
      @page {{ size: A4 landscape; margin: 10mm; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="brand">
        <div class="brand-icon">TT</div>
        <div>
          <h1>{safe_title} <span class="badge-ro">RO</span></h1>
          <div class="brand-meta">
            <span>📅 Perioada: <strong>{safe_badge}</strong></span>
            <span>⏱ Program: <strong>{safe_sched}</strong></span>
            <span>🕒 Generat: <strong>{safe_gen}</strong></span>
          </div>
        </div>
      </div>
      <div class="hero-actions">
        <button type="button" class="btn" id="btnTheme">🌙 Mod întunecat</button>
        <button type="button" class="btn btn-gold" onclick="window.print()">🖨️ Tipărește / PDF</button>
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
      <div class="card">
        <div class="card-head">
          <div>
            <h2 class="card-title" id="summaryTitle">Rezumat pe angajați</h2>
            <p class="card-sub">Apăsați pe numele unui angajat pentru a vedea toate zilele lui în pagina «Detaliat pe Zile».</p>
          </div>
          <input type="search" class="f-input" style="max-width:260px" id="sumSearch" placeholder="Caută angajat..." />
        </div>
        <div class="table-scroll">
          <table id="summaryTable">
            <thead id="summaryHead"></thead>
            <tbody id="summaryBody"></tbody>
          </table>
        </div>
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
          <table id="monthTable">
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
          <table>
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
          <table>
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
            <table>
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
            <table>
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
          <table>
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

  <script id="reportData" type="application/json">{safe_json}</script>
  <script>
  (() => {{
    const DATA = JSON.parse(document.getElementById("reportData").textContent);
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

    const $ = (id) => document.getElementById(id);
    const esc = (s) => String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

    const fmtH = (min) => {{
      const h = Math.round((Math.max(0, Number(min) || 0) / 60) * 100) / 100;
      return Number.isInteger(h) ? String(h) : String(h);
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
    const statusPill = (st) => `<span class="pill pill-${{esc(st)}}">${{esc(ST_LABEL[st] || st)}}</span>`;

    const todayYm = (DATA.meta.today || "").slice(0, 7);
    const initialMonthIdx = Math.max(0, DATA.months.findIndex((m) => m.ym === todayYm));

    const state = {{
      page: DATA.meta.default_page || "summary",
      monthIdx: initialMonthIdx,
      signMonthIdx: initialMonthIdx,
      sumQuery: "",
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

    // Theme toggle
    const btnTheme = $("btnTheme");
    btnTheme.addEventListener("click", () => {{
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      if (dark) {{
        document.documentElement.removeAttribute("data-theme");
        btnTheme.textContent = "🌙 Mod întunecat";
      }} else {{
        document.documentElement.setAttribute("data-theme", "dark");
        btnTheme.textContent = "☀️ Mod luminos";
      }}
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

    // Render KPIs + Summary Page
    function renderSummary() {{
      const k = DATA.kpis;
      $("kpiGrid").innerHTML = `
        <div class="kpi-card"><span class="kpi-lbl">Angajați</span><strong class="kpi-val mono">${{k.employees}}</strong><span class="kpi-sub">${{k.workdays}} zile lucrătoare active</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Ore lucrate total</span><strong class="kpi-val mono c-emerald">${{fmtH(k.worked_m)}} h</strong><span class="kpi-sub">Normă: ${{fmtH(k.norm_m)}} h</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Zile Prezent / Distanță</span><strong class="kpi-val mono c-sky">${{k.present_d}} / ${{k.remote_d}}</strong><span class="kpi-sub">Total zile active: ${{k.present_d + k.remote_d}}</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Concediu / Medical</span><strong class="kpi-val mono c-amber">${{k.concediu_d}} / ${{k.medical_d}}</strong><span class="kpi-sub">Cereri: ${{k.leaves_cnt}} · Absent: ${{k.absent_d}}</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Sosiri marcate</span><strong class="kpi-val mono">${{k.arrivals}}</strong><span class="kpi-sub">Confirmări angajat / admin</span></div>
        <div class="kpi-card"><span class="kpi-lbl">Deduceri personale</span><strong class="kpi-val mono c-rose">−${{fmtH(k.deduct_m)}} h</strong><span class="kpi-sub">Ieșiri din oficiu: ${{k.exits_cnt}}</span></div>
      `;

      const multiMonth = DATA.months.length > 1;
      $("summaryTitle").textContent = multiMonth
        ? `Rezumat pe angajați (${{DATA.months.length}} luni cu date)`
        : "Rezumat pe angajați";

      const mCols = multiMonth
        ? DATA.months.map((m, idx) => `<th class="num" style="cursor:pointer" data-jump-month="${{idx}}" title="Deschide luna ${{esc(m.label)}}">${{esc(m.short)}} (h)</th>`).join("")
        : "";
      $("summaryHead").innerHTML = `<tr>
        <th class="num">№</th>
        <th class="sticky-col">Angajat</th>
        <th class="num">Din data</th>
        ${{mCols}}
        <th class="num">Normă (h)</th>
        <th class="num">Lucrat (h)</th>
        <th class="num">Oficiu (h)</th>
        <th class="num">Distanță (h)</th>
        <th class="num">Deduceri (h)</th>
        <th class="num">Prezent (z)</th>
        <th class="num">Concediu (z)</th>
        <th class="num">Medical (z)</th>
        <th class="num">Sosiri</th>
        <th class="num">Ieșiri</th>
      </tr>`;

      $("summaryHead").querySelectorAll("[data-jump-month]").forEach((th) => {{
        th.addEventListener("click", () => {{
          state.monthIdx = Number(th.dataset.jumpMonth) || 0;
          switchPage("months");
        }});
      }});

      const q = state.sumQuery.trim().toLowerCase();
      const rows = DATA.summary.filter((r) => !q || r.name.toLowerCase().includes(q));
      if (!rows.length) {{
        $("summaryBody").innerHTML = `<tr><td colspan="26" class="empty-msg">Nu există date înregistrate pentru această perioadă.</td></tr>`;
        return;
      }}
      $("summaryBody").innerHTML = rows.map((r, i) => {{
        const mCells = multiMonth
          ? DATA.months.map((m) => {{
              const mv = r.months_m[m.ym];
              return mv == null
                ? `<td class="num mono" style="color:var(--muted)">—</td>`
                : `<td class="num mono">${{fmtH(mv)}}</td>`;
            }}).join("")
          : "";
        return `<tr>
          <td class="num mono">${{i + 1}}</td>
          <td class="sticky-col"><button type="button" class="emp-link" data-emp-jump="${{r.uid}}">${{esc(r.name)}}</button></td>
          <td class="num mono" style="color:var(--muted)">${{esc(r.reg_dmy || "—")}}</td>
          ${{mCells}}
          <td class="num mono">${{fmtH(r.norm_m)}}</td>
          <td class="num mono"><strong>${{fmtH(r.worked_m)}}</strong></td>
          <td class="num mono">${{fmtH(r.office_m)}}</td>
          <td class="num mono">${{fmtH(r.remote_m)}}</td>
          <td class="num mono ${{r.deduct_m > 0 ? 'c-rose' : ''}}">${{r.deduct_m > 0 ? '−' + fmtH(r.deduct_m) : '0'}}</td>
          <td class="num mono">${{r.present_d}}</td>
          <td class="num mono">${{r.concediu_d}}</td>
          <td class="num mono">${{r.medical_d}}</td>
          <td class="num mono">${{r.arrivals}}</td>
          <td class="num mono">${{r.exits}}</td>
        </tr>`;
      }}).join("");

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
      $("monthMatrixTitle").textContent = `Tabel zilnic — ${{m.label}} (${{m.dates.length}} zile)`;

      const dayHeads = m.dates.map((d) =>
        `<th class="num ${{isWknd(d) ? 'wknd' : ''}}">${{d.slice(8, 10)}}<br>${{wdOf(d)}}</th>`
      ).join("");
      $("monthHead").innerHTML = `<tr>
        <th class="num">№</th>
        <th class="sticky-col">Angajat</th>
        ${{dayHeads}}
        <th class="num">Lucrat (h)</th>
        <th class="num">Deduceri</th>
        <th class="num">P / D / C / M</th>
      </tr>`;

      const todayIso = DATA.meta.today || "9999-12-31";
      const q = state.monthQuery.trim().toLowerCase();
      const us = DATA.users.filter((u) => {{
        if (q && !u.name.toLowerCase().includes(q)) return false;
        const uMap = DATA.days[String(u.id)] || {{}};
        return m.dates.some((d) => Boolean(uMap[d]));
      }});
      if (!us.length) {{
        $("monthBody").innerHTML = `<tr><td colspan="${{m.dates.length + 5}}" class="empty-msg">Nu există date pentru luna selectată.</td></tr>`;
        return;
      }}
      $("monthBody").innerHTML = us.map((u, idx) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        let wm = 0, dm = 0, cp = 0, cd = 0, cc = 0, cm = 0;
        const cells = m.dates.map((d) => {{
          const c = uMap[d];
          if (!c || c.s === "no_data") {{
            return `<td class="m-cell st-no_data"><span class="mc-code">—</span></td>`;
          }}
          wm += c.wm || 0;
          dm += c.dm || 0;
          if (c.s === "present" && d <= todayIso) cp++;
          else if (c.s === "remote" && d <= todayIso) cd++;
          else if (c.s === "concediu") cc++;
          else if (c.s === "medical") cm++;

          const code = ST_CODE[c.s] || c.s;
          const hrsHtml = (c.wm > 0)
            ? `<span class="mc-hrs mono">${{fmtH(c.wm)}}h</span>`
            : `<span class="mc-hrs">—</span>`;
          const arrHtml = c.a ? `<span class="mc-arr mono">${{esc(c.a)}}</span>` : "";
          const dot = (c.ov || (c.ex && c.ex.length)) ? `<span class="mc-dot" title="Detalii / ieșiri / editare"></span>` : "";
          return `<td class="m-cell st-${{esc(c.s)}}" data-uid="${{u.id}}" data-date="${{d}}">
            <span class="mc-code">${{esc(code)}}${{c.dm > 0 ? '*' : ''}}${{dot}}</span>
            ${{hrsHtml}}${{arrHtml}}
          </td>`;
        }}).join("");

        return `<tr>
          <td class="num mono">${{idx + 1}}</td>
          <td class="sticky-col">${{esc(u.name)}}</td>
          ${{cells}}
          <td class="num mono"><strong>${{fmtH(wm)}}</strong></td>
          <td class="num mono ${{dm > 0 ? 'c-rose' : ''}}">${{dm > 0 ? '−' + fmtH(dm) + 'h' : '0'}}</td>
          <td class="num mono">${{cp}} / ${{cd}} / ${{cc}} / ${{cm}}</td>
        </tr>`;
      }}).join("");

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
    function getFilteredDailyRows() {{
      const rows = [];
      const q = state.dailyQuery.trim().toLowerCase();
      const targetMonths = state.dailyMonth === "all"
        ? DATA.months
        : DATA.months.filter((m) => m.ym === state.dailyMonth);
      const targetUsers = state.dailyEmp === "all"
        ? DATA.users
        : DATA.users.filter((u) => String(u.id) === state.dailyEmp);

      for (const m of targetMonths) {{
        for (const d of m.dates) {{
          if (state.dailyDay && d !== state.dailyDay) continue;
          const wknd = isWknd(d);
          for (const u of targetUsers) {{
            const c = (DATA.days[String(u.id)] || {{}})[d];
            if (!c || c.s === "no_data") continue;
            if (state.dailyStatus === "workdays" && wknd && c.wm === 0 && c.s === "day_off") continue;
            else if (state.dailyStatus === "has_arrival" && !c.a) continue;
            else if (state.dailyStatus === "has_exits" && !(c.dm > 0 || (c.ex && c.ex.length))) continue;
            else if (!["all", "workdays", "has_arrival", "has_exits"].includes(state.dailyStatus) && c.s !== state.dailyStatus) continue;

            const exText = (c.ex || []).map((e) =>
              `${{e.s}}–${{e.e}} (${{e.r === "business" ? "Serviciu" : "Personal, −" + fmtH(e.dm) + "h"}}${{e.c ? ": " + e.c : ""}})`
            ).join("; ");

            if (q) {{
              const hay = `${{u.name}} ${{dmy(d)}} ${{ST_LABEL[c.s] || ""}} ${{c.a || ""}} ${{c.n || ""}} ${{exText}}`.toLowerCase();
              if (!hay.includes(q)) continue;
            }}
            rows.push({{ d, u, c, exText }});
          }}
        }}
      }}
      return rows;
    }}

    function renderDaily() {{
      const allRows = getFilteredDailyRows();
      const size = state.dailySize;
      const pages = size === 0 ? 1 : Math.max(1, Math.ceil(allRows.length / size));
      if (state.dailyPage > pages) state.dailyPage = pages;
      const slice = size === 0 ? allRows : allRows.slice((state.dailyPage - 1) * size, state.dailyPage * size);

      if (!slice.length) {{
        $("dailyBody").innerHTML = `<tr><td colspan="10" class="empty-msg">Nu există înregistrări pentru filtrele selectate.</td></tr>`;
      }} else {{
        $("dailyBody").innerHTML = slice.map((r) => {{
          const c = r.c;
          const arrCell = c.a
            ? `<strong class="mono">${{esc(c.a)}}</strong> <span class="pill pill-admin">${{c.ab === "admin" ? "admin" : "angajat"}}</span>`
            : (c.aa ? `<span class="mono" style="color:var(--muted)">${{esc(c.aa)}}</span>` : "—");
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

      renderPager($("dailyPager"), allRows.length, state.dailyPage, state.dailySize,
        (p) => {{ state.dailyPage = p; renderDaily(); }},
        (s) => {{ state.dailySize = s; state.dailyPage = 1; renderDaily(); }}
      );
    }}

    // Arrivals Log Page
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

      if (!slice.length) {{
        $("arrivalsBody").innerHTML = `<tr><td colspan="9" class="empty-msg">Nu sunt înregistrate marcări de sosire pentru filtrul selectat.</td></tr>`;
      }} else {{
        $("arrivalsBody").innerHTML = slice.map((a) => `<tr>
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
      renderPager($("arrivalsPager"), rows.length, state.arrPage, state.arrSize,
        (p) => {{ state.arrPage = p; renderArrivals(); }},
        (s) => {{ state.arrSize = s; state.arrPage = 1; renderArrivals(); }}
      );
    }}

    // Leaves & Exits Page
    function renderEvents() {{
      if (!DATA.leaves.length) {{
        $("leavesBody").innerHTML = `<tr><td colspan="5" class="empty-msg">Nu există concedii sau cereri în această perioadă.</td></tr>`;
      }} else {{
        $("leavesBody").innerHTML = DATA.leaves.map((l) => `<tr>
          <td class="mono">${{esc(l.period)}}</td>
          <td class="num mono"><strong>${{l.days}}</strong></td>
          <td><strong>${{esc(l.name)}}</strong></td>
          <td>${{statusPill(l.type)}}</td>
          <td>${{esc(l.comment || "—")}}</td>
        </tr>`).join("");
      }}

      if (!DATA.exits.length) {{
        $("exitsBody").innerHTML = `<tr><td colspan="6" class="empty-msg">Nu există ieșiri din oficiu în această perioadă.</td></tr>`;
      }} else {{
        $("exitsBody").innerHTML = DATA.exits.map((e) => `<tr>
          <td class="mono">${{esc(e.dmy)}}</td>
          <td><strong>${{esc(e.name)}}</strong></td>
          <td><span class="pill ${{e.ded ? 'pill-concediu' : 'pill-remote'}}">${{esc(e.label)}}</span></td>
          <td class="mono"><strong>${{esc(e.interval)}}</strong></td>
          <td class="num mono ${{e.ded && e.dur_m > 0 ? 'c-rose' : ''}}">${{e.ded && e.dur_m > 0 ? '−' + fmtH(e.dur_m) + ' h' : '0 h'}}</td>
          <td>${{esc(e.comment || "—")}}</td>
        </tr>`).join("");
      }}
    }}

    // Printable Signature Timesheet Page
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
      $("signTitle").textContent = `Tabel de pontaj pentru semnătură — ${{m.label}}`;

      const dHeads = m.dates.map((d) =>
        `<th class="num ${{isWknd(d) ? 'wknd' : ''}}">${{d.slice(8, 10)}}<br>${{wdOf(d)}}</th>`
      ).join("");
      $("signHead").innerHTML = `<tr>
        <th class="num">№</th>
        <th class="sticky-col">Angajat (Nume, Prenume)</th>
        ${{dHeads}}
        <th class="num">P</th>
        <th class="num">D</th>
        <th class="num">C</th>
        <th class="num">M</th>
        <th class="num">Total zile</th>
        <th class="num">Total ore</th>
        <th style="min-width:135px">Semnătura</th>
      </tr>`;

      const todayIso = DATA.meta.today || "9999-12-31";
      const mUsers = DATA.users.filter((u) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        return m.dates.some((d) => Boolean(uMap[d]));
      }});
      $("signBody").innerHTML = mUsers.map((u, idx) => {{
        const uMap = DATA.days[String(u.id)] || {{}};
        let cp = 0, cd = 0, cc = 0, cm = 0, wm = 0;
        const cells = m.dates.map((d) => {{
          const c = uMap[d];
          if (!c || c.s === "no_data") {{
            return `<td class="num st-no_data" style="border-left:1px solid var(--border);padding:5px 3px">—</td>`;
          }}
          wm += c.wm || 0;
          if (c.s === "present" && d <= todayIso) cp++;
          else if (c.s === "remote" && d <= todayIso) cd++;
          else if (c.s === "concediu") cc++;
          else if (c.s === "medical") cm++;
          const code = (ST_CODE[c.s] || c.s) + (c.dm > 0 && (c.s === "present" || c.s === "remote") ? "*" : "");
          const arr = c.a ? `<br><span style="font-size:9px">${{esc(c.a)}}</span>` : "";
          return `<td class="num st-${{esc(c.s)}}" style="border-left:1px solid var(--border);padding:5px 3px;font-weight:700">${{esc(code)}}${{arr}}</td>`;
        }}).join("");

        return `<tr>
          <td class="num mono">${{idx + 1}}</td>
          <td class="sticky-col">${{esc(u.name)}}</td>
          ${{cells}}
          <td class="num mono">${{cp}}</td>
          <td class="num mono">${{cd}}</td>
          <td class="num mono">${{cc}}</td>
          <td class="num mono">${{cm}}</td>
          <td class="num mono"><strong>${{cp + cd}}</strong></td>
          <td class="num mono"><strong>${{fmtH(wm)}}</strong></td>
          <td style="border-left:1px solid var(--border)"></td>
        </tr>`;
      }}).join("");
    }}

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

    switchPage(state.page);
  }})();
  </script>
</body>
</html>
"""
    return html_doc.encode("utf-8")
