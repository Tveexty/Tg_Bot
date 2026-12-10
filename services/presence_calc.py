from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence


def hm_to_minutes(hm: str | None) -> int | None:
    """Преобразует строку HH:MM в минуты с начала суток (0..1439)."""
    if not hm:
        return None
    s = str(hm).strip()
    if len(s) < 5 or ":" not in s:
        return None
    parts = s[:5].split(":")
    if len(parts) != 2:
        return None
    try:
        h = int(parts[0])
        m = int(parts[1])
    except ValueError:
        return None
    if not (0 <= h <= 23 and 0 <= m <= 59):
        return None
    return h * 60 + m


def minutes_to_hm(total_minutes: int) -> str:
    clamped = max(0, min(23 * 60 + 59, int(total_minutes)))
    return f"{clamped // 60:02d}:{clamped % 60:02d}"


def extract_hm(value: str | None) -> str | None:
    """Извлекает HH:MM из ISO-строки даты-времени или строки HH:MM."""
    if not value:
        return None
    s = str(value).strip()
    if len(s) >= 16 and ("T" in s or " " in s):
        sep = "T" if "T" in s else " "
        time_part = s.split(sep, 1)[1]
        hm = time_part[:5]
        return hm if hm_to_minutes(hm) is not None else None
    hm = s[:5]
    return hm if hm_to_minutes(hm) is not None else None


@dataclass(frozen=True, slots=True)
class SessionSlice:
    start_time: str
    end_time: str | None = None
    start_marked_by: str = "self"
    end_marked_by: str | None = None


@dataclass(frozen=True, slots=True)
class ExitSlice:
    is_deductible: bool
    start_hm: str | None = None
    end_hm: str | None = None
    duration_minutes: int | None = None


def _merge_intervals(intervals: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    cleaned = sorted((s, e) for s, e in intervals if e > s)
    if not cleaned:
        return []
    merged: list[tuple[int, int]] = [cleaned[0]]
    for s, e in cleaned[1:]:
        ps, pe = merged[-1]
        if s <= pe:
            merged[-1] = (ps, max(pe, e))
        else:
            merged.append((s, e))
    return merged


def _overlap_minutes(
    a_start: int,
    a_end: int,
    intervals: Sequence[tuple[int, int]],
) -> int:
    total = 0
    for b_start, b_end in intervals:
        s = max(a_start, b_start)
        e = min(a_end, b_end)
        if e > s:
            total += e - s
    return total


def format_sessions_display(
    sessions: Sequence[SessionSlice],
    *,
    open_suffix: str = "...",
    separator: str = ", ",
) -> str:
    """Форматирует все интервалы прихода/ухода за день: '09:00–12:00, 15:00–18:00'."""
    parts: list[str] = []
    for sess in sessions:
        st = extract_hm(sess.start_time) or sess.start_time
        if sess.end_time:
            en = extract_hm(sess.end_time) or sess.end_time
            parts.append(f"{st}–{en}")
        else:
            parts.append(f"{st}–{open_suffix}")
    return separator.join(parts)


def earliest_session_start(sessions: Sequence[SessionSlice]) -> str | None:
    starts = [
        (hm_to_minutes(s.start_time), extract_hm(s.start_time))
        for s in sessions
    ]
    valid = [(m, hm) for m, hm in starts if m is not None and hm is not None]
    if not valid:
        return None
    valid.sort(key=lambda x: x[0])
    return valid[0][1]


def latest_closed_departure(sessions: Sequence[SessionSlice]) -> tuple[str | None, str | None]:
    """Возвращает (end_time, end_marked_by) последнего закрытого интервала, если все закрыты."""
    if not sessions:
        return None, None
    if any(s.end_time is None for s in sessions):
        return None, None
    last = sessions[-1]
    return extract_hm(last.end_time), last.end_marked_by


def compute_sessions_worked_minutes(
    sessions: Sequence[SessionSlice],
    *,
    status: str,
    std_minutes: int,
    deducted_minutes: int,
    work_end_hm: str,
    work_date: str,
    today_date: str,
    now_hm: str | None = None,
    exits: Sequence[ExitSlice] = (),
    worked_minutes_override: int | None = None,
    is_manual_override: bool = False,
) -> int | None:
    """
    Рассчитывает фактическое отработанное время в офисе (в минутах) по списку
    сессий присутствия (приход -> уход -> повторный приход -> ...).

    Возвращает None, если день должен считаться по стандартной презумпции
    присутствия (например, нет сессий или 1 открытая сессия без раннего ухода).
    """
    if worked_minutes_override is not None:
        return max(0, int(worked_minutes_override))
    if not sessions:
        return None

    work_end_min = hm_to_minutes(work_end_hm)
    if work_end_min is None:
        work_end_min = 18 * 60
    now_min = hm_to_minutes(now_hm)

    # Случай 1: Обычный рабочий день (present/remote) с ОДНОЙ сессией, которая:
    # - ещё открыта (человек пришёл и работает, ещё не уходил), ИЛИ
    # - была закрыта авто-сбросом (например, в 22:00, когда забыл нажать «Я ушёл»).
    # В этом случае сохраняем стандартную презумпцию присутствия (9ч - вычеты).
    if status in ("present", "remote") and len(sessions) == 1:
        only = sessions[0]
        if only.end_time is None:
            return None
        if only.end_marked_by == "auto":
            return None

    # Случай 2: Статус выходной/отпуск/больничный/отсутствие — считаем офисное время
    # только если за этот день действительно были закрытые интервалы присутствия
    # (например, пришёл в 09:00, ушёл в 12:00 на больничный -> 3 часа в офисе сохраняются).
    if status not in ("present", "remote"):
        closed_only = [s for s in sessions if s.end_time is not None]
        if not closed_only:
            return None
        effective_sessions: Sequence[SessionSlice] = closed_only
    else:
        effective_sessions = sessions

    raw_intervals: list[tuple[int, int]] = []
    for idx, sess in enumerate(effective_sessions):
        s_min = hm_to_minutes(sess.start_time)
        if s_min is None:
            continue
        is_last = idx == len(effective_sessions) - 1
        if sess.end_time is not None:
            e_min = hm_to_minutes(sess.end_time)
            if e_min is None:
                continue
            # Если последнюю сессию из нескольких закрыл авто-сброс (например, в 22:00),
            # считаем окончание смены по концу рабочего дня (18:00), чтобы не начислять лишние часы.
            if sess.end_marked_by == "auto" and is_last and e_min > work_end_min:
                e_min = max(s_min, work_end_min)
        else:
            # Открытый повторный интервал (например, 09:00–12:00 и 15:00–...):
            # считаем от повторного прихода до конца рабочего дня (18:00),
            # либо до текущего времени, если сотрудник работает после конца рабочего дня.
            if work_date == today_date and now_min is not None and now_min > work_end_min:
                e_min = max(s_min, now_min)
            else:
                e_min = max(s_min, work_end_min)
        if e_min > s_min:
            raw_intervals.append((s_min, e_min))

    merged = _merge_intervals(raw_intervals)
    gross_minutes = sum(e - s for s, e in merged)

    # Вычитаем личные выходы так, чтобы не было двойного вычета:
    # - если у выхода есть точный интервал (start_hm..end_hm), вычитаем только перекрытие с офисными сессиями;
    # - если выход задан только длительностью (без интервала), вычитаем его duration_minutes;
    # - если есть ручной deducted_minutes (manual_override) без выходов — используем его.
    ded_to_subtract = 0
    if exits:
        for ex in exits:
            if not ex.is_deductible or not ex.duration_minutes:
                continue
            ex_s = hm_to_minutes(ex.start_hm)
            ex_e = hm_to_minutes(ex.end_hm)
            if ex_s is not None and ex_e is not None and ex_e > ex_s:
                ov = _overlap_minutes(ex_s, ex_e, merged)
                ded_to_subtract += min(int(ex.duration_minutes), ov)
            else:
                ded_to_subtract += max(0, int(ex.duration_minutes))
    elif is_manual_override and deducted_minutes > 0:
        ded_to_subtract = max(0, int(deducted_minutes))

    return max(0, gross_minutes - ded_to_subtract)


def filter_auto_clear_user_ids(
    all_user_ids: Iterable[int],
    *,
    scope: str = "all",
    selected_user_ids: Iterable[int] = (),
) -> set[int]:
    """Возвращает множество user_id, на которые распространяется авто-сброс."""
    all_set = {int(uid) for uid in all_user_ids}
    if str(scope or "all").strip().lower() != "selected":
        return all_set
    selected_set = {int(uid) for uid in selected_user_ids}
    return all_set & selected_set
