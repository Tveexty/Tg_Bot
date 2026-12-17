from __future__ import annotations

import asyncio
import base64
from datetime import date, datetime, timedelta
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

GEMINI_MODEL = "gemini-4-hydrogen"
GEMINI_FAST_MODEL = "gemini-3.5-flash-lite"
GEMINI_COMPAT_MODEL = "gemini-2.5-flash-lite"
GEMINI_ENDPOINT = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
)
GEMINI_FAST_ENDPOINT = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_FAST_MODEL}:generateContent"
)
GEMINI_COMPAT_ENDPOINT = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_COMPAT_MODEL}:generateContent"
)
GEMINI_TRANSCRIBE_MODEL = "gemini-transcribe-1"
GEMINI_INTERACTIONS_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/interactions"
)
ALLOWED_AUDIO_MIMES = frozenset(
    {
        "audio/webm",
        "audio/ogg",
        "audio/opus",
        "audio/mp4",
        "audio/mpeg",
        "audio/mp3",
        "audio/wav",
        "audio/x-wav",
        "audio/flac",
        "audio/aac",
        "audio/x-m4a",
        "audio/m4a",
    }
)
MAX_AUDIO_BASE64_LEN = 5_500_000

ALLOWED_ACTIONS = frozenset(
    {
        "record_leave",
        "cancel_leave",
        "create_exit",
        "return_exit",
        "check_in",
        "check_out",
        "undo_check_out",
        "status_info",
        "clarify",
    }
)
ALLOWED_LEAVE_TYPES = frozenset({"concediu", "medical", "remote"})
ALLOWED_EXIT_REASONS = frozenset({"business", "personal"})
ALLOWED_EXIT_MODES = frozenset({"now", "hours", "interval"})

_WEEKDAY_PATTERNS: list[tuple[int, str]] = [
    (0, r"понедельник\w*|пн\b|luni\b|lunea\b|monday\b|mon\b"),
    (1, r"вторник\w*|вт\b|mar[țt]i\b|mar[țt]ea\b|tuesday\b|tue\b"),
    (2, r"сред[уыаеё]\w*|ср\b|miercuri\b|miercurea\b|wednesday\b|wed\b"),
    (3, r"четверг\w*|чт\b|joi\b|joia\b|thursday\b|thu\b"),
    (4, r"пятниц\w*|пт\b|vineri\b|vinerea\b|friday\b|fri\b"),
    (5, r"суббот\w*|сб\b|s[âa]mb[ăa]t[ăa]\b|saturday\b|sat\b"),
    (6, r"воскресен\w*|вс\b|duminic[ăa]\b|sunday\b|sun\b"),
]

_MONTH_PATTERNS: list[tuple[int, str]] = [
    (1, r"январ\w*|ianuari\w*|ian\b|january\b|jan\b"),
    (2, r"феврал\w*|februari\w*|feb\b|february\b"),
    (3, r"март\w*|marti\w*|mar\b|march\b"),
    (4, r"апрел\w*|aprili\w*|apr\b|april\b"),
    (5, r"ма[яйею]\b|mai\b|may\b"),
    (6, r"июн\w*|iuni\w*|iun\b|june\b|jun\b"),
    (7, r"июл\w*|iuli\w*|iul\b|july\b|jul\b"),
    (8, r"август\w*|august\b|aug\b"),
    (9, r"сентябр\w*|septembri\w*|sep\b|september\b"),
    (10, r"октябр\w*|octombri\w*|oct\b|october\b"),
    (11, r"ноябр\w*|noiembri\w*|nov\b|november\b"),
    (12, r"декабр\w*|decembri\w*|dec\b|december\b"),
]


class AssistantApiError(RuntimeError):
    """Raised when the configured Gemini API returns an upstream error."""


def resolve_weekday_date(
    anchor: date,
    target_weekday: int,
    *,
    strictly_after: bool = False,
) -> date:
    """Resolve the next occurrence of target_weekday (0=Mon..6=Sun) from anchor."""
    diff = (target_weekday - anchor.weekday()) % 7
    if diff == 0 and strictly_after:
        diff = 7
    return anchor + timedelta(days=diff)


def _format_dmy(iso_date: str) -> str:
    try:
        return date.fromisoformat(iso_date).strftime("%d.%m.%Y")
    except ValueError:
        return iso_date


def _fmt_dur_simple(minutes: int, lang: str) -> str:
    m = max(0, int(minutes))
    h, rem = divmod(m, 60)
    u_h = "ч" if lang == "ru" else "h"
    u_m = "мин" if lang == "ru" else "min"
    if h and rem:
        return f"{h} {u_h} {rem} {u_m}"
    if h:
        return f"{h} {u_h}"
    return f"{rem} {u_m}"


def _extract_date_tokens(text: str, today: date) -> list[tuple[int, str, Any]]:
    """
    Extract ordered date mentions from natural text.
    Returns list of (char_pos, kind, value):
      - kind == 'date': value is datetime.date
      - kind == 'weekday': value is tuple(weekday_int, is_next_hint)
    """
    lower = text.lower()
    found: list[tuple[int, int, str, Any]] = []

    def add_match(start: int, end: int, kind: str, val: Any) -> None:
        for s, e, _, _ in found:
            if not (end <= s or start >= e):
                return
        found.append((start, end, kind, val))

    # 1. ISO dates YYYY-MM-DD
    for m in re.finditer(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", lower):
        try:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            add_match(m.start(), m.end(), "date", d)
        except ValueError:
            pass

    # 2. DD.MM.YYYY or DD.MM (also DD/MM)
    for m in re.finditer(r"\b(\d{1,2})[./](\d{1,2})(?:[./](20\d{2}|\d{2}))?\b", lower):
        day_i = int(m.group(1))
        mon_i = int(m.group(2))
        yr_raw = m.group(3)
        if not (1 <= day_i <= 31 and 1 <= mon_i <= 12):
            continue
        if yr_raw:
            yr_i = int(yr_raw)
            if yr_i < 100:
                yr_i += 2000
        else:
            yr_i = today.year
            try:
                cand = date(yr_i, mon_i, day_i)
                if cand < today - timedelta(days=30):
                    yr_i += 1
            except ValueError:
                continue
        try:
            add_match(m.start(), m.end(), "date", date(yr_i, mon_i, day_i))
        except ValueError:
            pass

    # 3. "15 декабря" / "15 decembrie" / "Dec 15"
    for mon_num, mon_rx in _MONTH_PATTERNS:
        for m in re.finditer(rf"\b(\d{{1,2}})\s+(?:{mon_rx})(?:\s+(20\d{{2}}))?", lower):
            day_i = int(m.group(1))
            yr_i = int(m.group(2)) if m.group(2) else today.year
            try:
                cand = date(yr_i, mon_num, day_i)
                if not m.group(2) and cand < today - timedelta(days=30):
                    cand = date(yr_i + 1, mon_num, day_i)
                add_match(m.start(), m.end(), "date", cand)
            except ValueError:
                pass
        for m in re.finditer(rf"\b(?:{mon_rx})\s+(\d{{1,2}})(?:,?\s+(20\d{{2}}))?", lower):
            day_i = int(m.group(1))
            yr_i = int(m.group(2)) if m.group(2) else today.year
            try:
                cand = date(yr_i, mon_num, day_i)
                if not m.group(2) and cand < today - timedelta(days=30):
                    cand = date(yr_i + 1, mon_num, day_i)
                add_match(m.start(), m.end(), "date", cand)
            except ValueError:
                pass

    # 4. Relative words (handles common Russian typos like "завтрешнего", "послезавтрешнего")
    rel_patterns = [
        (r"послезавтр\w*|poim[âa]ine\b|day\s+after\s+tomorrow\b", 2),
        (r"завтр\w*|завтреш\w*|m[âa]ine\b|tomorrow\b", 1),
        (r"сегодн\w*|azi\b|ast[ăa]zi\b|today\b", 0),
    ]
    for rx, offset in rel_patterns:
        for m in re.finditer(rx, lower):
            add_match(m.start(), m.end(), "date", today + timedelta(days=offset))

    # 5. Weekday names (with optional "следующего" / "viitor" / "next" prefix)
    next_prefix = r"(?:следующ\w*|ближайш\w*|viitor\w*|urm[ăa]tor\w*|next)\s+"
    for wd_idx, wd_rx in _WEEKDAY_PATTERNS:
        for m in re.finditer(rf"(?:({next_prefix}))?(?:{wd_rx})", lower):
            has_next = bool(m.group(1))
            add_match(m.start(), m.end(), "weekday", (wd_idx, has_next))

    found.sort(key=lambda item: item[0])
    return [(pos, kind, val) for pos, _, kind, val in found]


_SPOKEN_NUM_BEFORE_UNIT: list[tuple[str, str]] = [
    (r"\b(?:полтора|полторы|o\s+or[ăa]\s+[șs]i\s+jum[ăa]tate|one\s+and\s+a\s+half|an?\s+hour\s+and\s+a\s+half)\b", "1.5"),
    (r"\b(?:два\s+с\s+половиной|dou[ăa]\s+ore\s+[șs]i\s+jum[ăa]tate|two\s+and\s+a\s+half)\b", "2.5"),
    (r"\b(?:один|одна|одну|одного|unu|una|un|o|one|an|a)\b", "1"),
    (r"\b(?:два|две|пару|doi|dou[ăa]|two|couple(?:\s+of)?)\b", "2"),
    (r"\b(?:три|trei|three)\b", "3"),
    (r"\b(?:четыре|patru|four)\b", "4"),
    (r"\b(?:пять|cinci|five)\b", "5"),
    (r"\b(?:шесть|[șs]ase|six)\b", "6"),
    (r"\b(?:семь|[șs]apte|seven)\b", "7"),
    (r"\b(?:восемь|opt|eight)\b", "8"),
    (r"\b(?:девять|nou[ăa]|nine)\b", "9"),
    (r"\b(?:десять|zece|ten)\b", "10"),
]

_TIME_DATE_UNIT_LOOKAHEAD = (
    r"(?=\s+(?:час\w*|ч\b|минут\w*|мин\b|дн\w*|день\b|недел\w*|"
    r"or[ăa]\b|ore\b|minute\b|min\b|zi\b|zile\b|s[ăa]pt[ăa]m[âa]n\w*|"
    r"hours?\b|hrs?\b|minutes?\b|days?\b|weeks?\b))"
)


def _normalize_spoken_numbers(lower: str) -> str:
    """Convert spoken Russian/Romanian/English number words before time/date units into digits."""
    out = re.sub(
        r"\b(?:o\s+or[ăa]\s+[șs]i\s+jum[ăa]tate|an?\s+hour\s+and\s+a\s+half)\b",
        "1.5 hours",
        lower,
    )
    out = re.sub(
        r"\b(?:dou[ăa]\s+ore\s+[șs]i\s+jum[ăa]tate|two\s+hours?\s+and\s+a\s+half)\b",
        "2.5 hours",
        out,
    )
    for num_rx, digit in _SPOKEN_NUM_BEFORE_UNIT:
        out = re.sub(f"{num_rx}{_TIME_DATE_UNIT_LOOKAHEAD}", digit, out)
    return out


def _resolve_date_range(text: str, today: date) -> tuple[date, date, bool]:
    """
    Resolve (start_date, end_date, explicit_found) from natural language text.
    Handles ranges like:
      - "с завтрашнего дня до следующего понедельника"
      - "с 12.12 по 16.12"
      - "на 3 дня с завтра" / "на три дня с завтра"
      - "на следующую неделю"
    """
    lower = _normalize_spoken_numbers(text.lower())
    tokens = _extract_date_tokens(text, today)

    # Check explicit duration phrases: "на 3 дня" / "на 2 недели" / "pe 3 zile" / "pentru 3 zile" / "for 3 days"
    dur_days: int | None = None
    m_weeks = re.search(
        r"(?:на|pe|pentru|for)\s+(\d+)\s*(?:недел\w*|s[ăa]pt[ăa]m[âa]n\w*|weeks?)",
        lower,
    )
    if m_weeks:
        dur_days = max(1, min(60, int(m_weeks.group(1)) * 7))
    elif re.search(
        r"(?:на|pe|pentru|for)\s+(?:недел[юя]|o\s+s[ăa]pt[ăa]m[âa]n[ăa]|a\s+week|1\s+week)",
        lower,
    ):
        dur_days = 7
    else:
        m_days = re.search(
            r"(?:на|pe|pentru|for)\s+(\d+)\s*(?:дн\w*|день|zile|zi|days?)",
            lower,
        )
        if m_days:
            dur_days = max(1, min(60, int(m_days.group(1))))
        elif re.search(r"(?:на|pe|pentru|for)\s+(?:день\b|zi\b|day\b)", lower):
            dur_days = 1

    if not tokens:
        if dur_days is not None:
            return today, today + timedelta(days=dur_days - 1), True
        return today, today, False

    def materialize(kind: str, val: Any, anchor: date, strictly_after: bool) -> date:
        if kind == "date":
            return val
        wd_idx, has_next = val
        return resolve_weekday_date(anchor, wd_idx, strictly_after=(strictly_after or has_next))

    if len(tokens) == 1:
        _, kind, val = tokens[0]
        # Check if user said "до <date>" meaning from today until <date>
        has_until = bool(re.search(r"\b(?:до|по|p[âa]n[ăa]\s+la|until|to)\b", lower))
        has_from = bool(re.search(r"\b(?:с|со|от|de\s+la|din|from|starting)\b", lower))
        if has_until and not has_from:
            end_d = materialize(kind, val, today, strictly_after=True)
            start_d = today
            if end_d < start_d:
                start_d = end_d
            return start_d, end_d, True
        start_d = materialize(kind, val, today, strictly_after=False)
        if dur_days is not None:
            return start_d, start_d + timedelta(days=dur_days - 1), True
        return start_d, start_d, True

    # Two or more date mentions -> take first as start, second as end
    _, k1, v1 = tokens[0]
    _, k2, v2 = tokens[1]
    start_d = materialize(k1, v1, today, strictly_after=False)
    end_d = materialize(k2, v2, start_d, strictly_after=True)
    if end_d < start_d:
        if k2 == "weekday":
            end_d = resolve_weekday_date(start_d, v2[0], strictly_after=True)
        else:
            start_d, end_d = end_d, start_d
    return start_d, end_d, True


def _extract_hm_interval(text: str) -> tuple[str | None, str | None]:
    matches = re.findall(r"\b([01]?\d|2[0-3])[:.]([0-5]\d)\b", text)
    if len(matches) >= 2:
        s_hm = f"{int(matches[0][0]):02d}:{int(matches[0][1]):02d}"
        e_hm = f"{int(matches[1][0]):02d}:{int(matches[1][1]):02d}"
        return s_hm, e_hm
    return None, None


def _extract_duration_minutes(text: str) -> int | None:
    lower = _normalize_spoken_numbers(text.lower())
    # "1.5 часа" / "1,5 ч" / "2 часа" / "два часа" / "1 hour" / "două ore"
    m_hr = re.search(
        r"(\d+(?:[.,]\d+)?)\s*(?:час\w*|ч\b|ore\b|or[ăa]\b|hours?\b|hrs?\b|h\b)",
        lower,
    )
    m_min = re.search(
        r"(\d+)\s*(?:минут\w*|мин\b|м\b|minute\b|min\b|minutes?\b)",
        lower,
    )
    if re.search(r"полчаса|jum[ăa]tate\s+de\s+or[ăa]|half\s+an?\s+hour", lower) and not m_hr:
        return 30
    total = 0
    found = False
    if m_hr:
        total += int(round(float(m_hr.group(1).replace(",", ".")) * 60))
        found = True
    elif re.search(r"\b(?:на|pe|pentru|for)\s+(?:час|or[ăa]|hour)\b", lower):
        total += 60
        found = True
    if m_min:
        total += int(m_min.group(1))
        found = True
    if found and total > 0:
        return max(5, min(16 * 60, total))
    return None


def _clean_comment(text: str) -> str:
    cleaned = " ".join(text.strip().split())
    return cleaned[:140]


def parse_local_command(
    message: str,
    *,
    today: date,
    lang: str = "ru",
    has_open_exit: bool = False,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """
    Deterministic multi-language (RU / RO / EN) command parser.
    Works offline / without GEMINI_API_KEY and supports simple multi-turn follow-ups.
    """
    raw = (message or "").strip()
    lower = raw.lower()
    if not raw:
        return {"action": "clarify", "reason": "empty"}

    # 1. Return from office exit ("вернулся", "я вернулся", "am revenit", "i'm back")
    if re.search(
        r"вернул\w*|на\s+месте\s+уже|уже\s+в\s+офисе|am\s+revenit|m-?am\s+[îi]ntors|"
        r"\bi['’]?m\s+back\b|\bback\s+in\s+office\b|\breturned\b",
        lower,
    ) and not re.search(r"отпуск|больнич|удален|удалён|concedi|medical|remote|vacation", lower):
        return {"action": "return_exit"}

    # 2. Undo check-out ("ещё на работе", "вернуть присутствие", "still working")
    if re.search(
        r"ещ[ёе]\s+на\s+работе|не\s+уш[ёе]л|отмен\w*\s+уход|верн\w*\s+присутств|"
        r"[îi]nc[ăa]\s+lucrez|still\s+working|undo\s+check\s*-?\s*out",
        lower,
    ):
        return {"action": "undo_check_out"}

    # 3. Check-out ("я ушёл домой", "завершить день", "am plecat acasă", "leaving for the day")
    if re.search(
        r"(?:я\s+)?уш[ёе]л\s*(?:домой|с\s+работы)?\b|ухожу\s+(?:домой|с\s+работы)|"
        r"заверш\w*\s+(?:рабочий\s+)?день|закончил\w*\s+работ|"
        r"am\s+plecat(?:\s+acas[ăa])?|plec\s+acas[ăa]|[îi]nchei\w*\s+ziua|"
        r"check\s*-?\s*out|end\s+(?:my\s+)?(?:work\s*)?day|leaving\s+(?:work|for\s+the\s+day)|going\s+home",
        lower,
    ) and not re.search(r"отпуск|больнич|выход\s+из\s+офис|врач|клиник|банк|мед|клиент|встреч|concedi|medical|medic", lower):
        return {"action": "check_out"}

    # 4. Check-in ("я пришёл", "я на работе", "присутствую", "sunt la oficiu", "check in")
    if re.search(
        r"(?:я\s+)?(?:приш[ёе]л|пришла)(?:\s+на\s+работу|\s+в\s+офис)?\b|"
        r"я\s+(?:на\s+работе|в\s+офисе|на\s+месте)|"
        r"присутству\w*|отмет\w*\s+приход|"
        r"sunt\s+(?:prezent\w*|la\s+oficiu|la\s+birou|la\s+munc[ăa])|am\s+(?:venit|ajuns)\s+la|"
        r"check\s*-?\s*in|i['’]?m\s+(?:at\s+work|in\s+the\s+office|here)|arrived\s+at\s+(?:work|the\s+office)",
        lower,
    ) and not re.search(r"отпуск|больнич|удален|удалён|выход|вышел|concedi|medical|remote", lower):
        return {"action": "check_in"}

    # 5. Cancel leave ("отмени отпуск", "удали больничный", "anulează concediul", "cancel vacation")
    if re.search(r"отмен\w*|удали\w*|убер\w*|убрат\w*|anuleaz\w*|șterg\w*|sterg\w*|cancel\b|remove\b|delete\b", lower):
        ev_type = None
        if re.search(r"отпуск|concedi|vacation|leave", lower):
            ev_type = "concediu"
        elif re.search(r"больнич|medical|sick", lower):
            ev_type = "medical"
        elif re.search(r"удал[ёе]н|из\s+дома|distan[țt]|remote|wfh", lower):
            ev_type = "remote"
        if ev_type or re.search(r"запис|брон|вс[ёе]|last|последн", lower):
            return {"action": "cancel_leave", "event_type": ev_type}

    # 6. Status query ("сколько часов", "мой статус", "сводка", "status", "how many hours")
    if re.search(
        r"мой\s+статус|какой\s+статус|сколько\s+(?:часов|дней|отработал)|сводк|итого|"
        r"statusul\s+meu|c[âa]te\s+ore|my\s+status|what['’]?s\s+my\s+status|how\s+many\s+hours|summary",
        lower,
    ):
        return {"action": "status_info"}

    # 7. Office exit ("вышел", "выхожу", "отойду", "по делам", "к врачу", "step out")
    is_exit_verb = bool(
        re.search(
            r"выхож\w*|вышел\b|вышла\b|выйти\b|выйду\b|отойд\w*|отош[ёе]л|отошла|"
            r"отлуч\w*|ies\s+(?:din\s+(?:oficiu|birou)|pu[țt]in|pentru|la\s+medic|la\s+banc)|"
            r"plec\s+(?:din\s+(?:oficiu|birou)|pu[țt]in)|step(?:ping)?\s+(?:out|away)|"
            r"pop\s+out|going\s+out\s+for",
            lower,
        )
    )
    is_short_errand = bool(
        re.search(
            r"к\s+врачу|в\s+банк|в\s+аптек|в\s+поликлиник|по\s+мед\w*\s+причин|"
            r"к\s+клиент|на\s+встреч|по\s+рабоч\w*\s+дел|по\s+личн\w*\s+дел|"
            r"interes\s+de\s+serviciu|motive\s+personale|la\s+medic|work\s+business|personal\s+errand",
            lower,
        )
    )
    has_leave_keyword = bool(
        re.search(
            r"отпуск\w*|concedi\w*|vacation\b|pto\b|больнич\w*|sick\s*leave|concediu\s+medical|"
            r"удал[ёе]н\w*|работа\w*\s+из\s+дома|из\s+дома|distan[țt]\w*|de\s+acas[ăa]|remote\b|work(?:ing)?\s+from\s+home|\bwfh\b",
            lower,
        )
    )

    if (is_exit_verb or is_short_errand) and not has_leave_keyword:
        is_business = bool(
            re.search(
                r"по\s+работ|рабоч\w*\s+дел|клиент|встреч\w*\s+с\s+клиент|документ|"
                r"serviciu|work\s+business|client\s+meeting|for\s+work",
                lower,
            )
        )
        reason_type = "business" if is_business else "personal"
        s_hm, e_hm = _extract_hm_interval(raw)
        dur_min = _extract_duration_minutes(raw)
        if reason_type == "business":
            mode = "now"
        elif s_hm and e_hm:
            mode = "interval"
        elif dur_min is not None:
            mode = "hours"
        else:
            mode = "now"
        return {
            "action": "create_exit",
            "reason_type": reason_type,
            "mode": mode,
            "duration_minutes": dur_min,
            "start_hm": s_hm,
            "end_hm": e_hm,
            "comment": _clean_comment(raw),
        }

    # 8. Leave / Sick / Remote ("отпуск", "больничный", "удалёнка")
    event_type: str | None = None
    if re.search(r"больнич\w*|заболел\w*|болею|температур|concediu\s+medical|sunt\s+bolnav\w*|am\s+febr[ăa]|medical\b|sick\b", lower):
        event_type = "medical"
    elif re.search(
        r"удал[ёе]н\w*|работа\w*\s+из\s+дома|из\s+дома|дома\s+работа|"
        r"la\s+distan[țt]\w*|de\s+acas[ăa]|remote\b|work(?:ing)?\s+from\s+home|\bwfh\b",
        lower,
    ):
        event_type = "remote"
    elif re.search(r"отпуск\w*|в\s+отгул|concedi\w*|vacation\b|holiday\b|day\s+off|time\s+off|\bpto\b", lower):
        event_type = "concediu"

    if event_type is not None:
        start_d, end_d, _ = _resolve_date_range(raw, today)
        return {
            "action": "record_leave",
            "event_type": event_type,
            "start_date": start_d.isoformat(),
            "end_date": end_d.isoformat(),
            "comment": "",
        }

    if history:
        recent_user_msgs = [
            str(item.get("text") or "").strip()
            for item in reversed(history)
            if isinstance(item, dict) and item.get("role") == "user" and str(item.get("text") or "").strip()
        ]
        # Follow-up cancellation ("отмени это", "удали последнее", "anulează asta", "cancel that")
        if re.search(
            r"отмен\w*\s+(?:эт\w*|то|его|её|последн\w*)|удал\w*\s+(?:эт\w*|то|последн\w*)|"
            r"anuleaz\w*\s+(?:asta|aceasta|ultim\w*)|șterg\w*\s+(?:asta|ultim\w*)|"
            r"cancel\s+(?:that|it|this|last)|undo\s+(?:that|last)",
            lower,
        ):
            for prev_item in reversed(history[-8:]):
                if not isinstance(prev_item, dict):
                    continue
                prev_blob = f"{prev_item.get('text') or ''} {prev_item.get('summary') or ''}".lower()
                if re.search(r"отпуск|concedi|vacation", prev_blob):
                    return {"action": "cancel_leave", "event_type": "concediu"}
                if re.search(r"больнич|medical|sick", prev_blob):
                    return {"action": "cancel_leave", "event_type": "medical"}
                if re.search(r"удал[ёе]н|distan[țt]|remote|wfh|acas[ăa]", prev_blob):
                    return {"action": "cancel_leave", "event_type": "remote"}
            return {"action": "cancel_leave", "event_type": None}

        # Follow-up date / duration / interval modification referring to an earlier turn
        has_followup_detail = bool(
            _extract_date_tokens(raw, today)
            or _extract_hm_interval(raw)[0]
            or _extract_duration_minutes(raw) is not None
        )
        if has_followup_detail:
            for prev_user in recent_user_msgs[:4]:
                if prev_user.lower() == lower:
                    continue
                combined = parse_local_command(
                    f"{prev_user} {raw}",
                    today=today,
                    lang=lang,
                    has_open_exit=has_open_exit,
                    history=None,
                )
                if combined.get("action") != "clarify":
                    return combined

    return {"action": "clarify", "reason": "unknown"}


def validate_assistant_plan(plan: dict[str, Any], *, today: date) -> dict[str, Any]:
    """Strictly validate and sanitize any plan (from Gemini or local parser)."""
    if not isinstance(plan, dict):
        return {"action": "clarify"}
    action = str(plan.get("action") or "clarify").strip()
    if action not in ALLOWED_ACTIONS:
        return {"action": "clarify"}

    out: dict[str, Any] = {"action": action}
    if plan.get("reply"):
        out["reply"] = str(plan["reply"]).strip()[:400]

    if action == "record_leave":
        ev = str(plan.get("event_type") or "").strip().lower()
        if ev not in ALLOWED_LEAVE_TYPES:
            return {"action": "clarify"}
        raw_s = str(plan.get("start_date") or today.isoformat()).strip()
        raw_e = str(plan.get("end_date") or raw_s).strip()
        try:
            d_s = date.fromisoformat(raw_s)
            d_e = date.fromisoformat(raw_e)
        except ValueError:
            return {"action": "clarify"}
        if d_e < d_s:
            d_s, d_e = d_e, d_s
        if (d_e - d_s).days > 90:
            d_e = d_s + timedelta(days=90)
        out["event_type"] = ev
        out["start_date"] = d_s.isoformat()
        out["end_date"] = d_e.isoformat()
        out["comment"] = _clean_comment(str(plan.get("comment") or ""))

    elif action == "cancel_leave":
        ev = str(plan.get("event_type") or "").strip().lower()
        out["event_type"] = ev if ev in ALLOWED_LEAVE_TYPES else None
        raw_id = plan.get("event_id")
        try:
            out["event_id"] = int(raw_id) if raw_id not in (None, "", 0) else None
        except (TypeError, ValueError):
            out["event_id"] = None

    elif action == "create_exit":
        reason = str(plan.get("reason_type") or "personal").strip().lower()
        if reason not in ALLOWED_EXIT_REASONS:
            reason = "personal"
        mode = str(plan.get("mode") or "now").strip().lower()
        if mode not in ALLOWED_EXIT_MODES:
            mode = "now"
        out["reason_type"] = reason
        out["mode"] = mode
        out["comment"] = _clean_comment(str(plan.get("comment") or ""))
        if mode == "interval":
            s_hm = str(plan.get("start_hm") or "").strip()
            e_hm = str(plan.get("end_hm") or "").strip()
            if re.match(r"^\d{2}:\d{2}$", s_hm) and re.match(r"^\d{2}:\d{2}$", e_hm):
                out["start_hm"] = s_hm
                out["end_hm"] = e_hm
            else:
                out["mode"] = "now"
        elif mode == "hours":
            try:
                dur = int(plan.get("duration_minutes") or 60)
            except (TypeError, ValueError):
                dur = 60
            out["duration_minutes"] = max(5, min(16 * 60, dur))

    return out


def _gemini_response_schema() -> dict[str, Any]:
    return {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "enum": sorted(ALLOWED_ACTIONS),
            },
            "event_type": {
                "type": "STRING",
                "enum": ["concediu", "medical", "remote"],
            },
            "start_date": {"type": "STRING"},
            "end_date": {"type": "STRING"},
            "reason_type": {
                "type": "STRING",
                "enum": ["business", "personal"],
            },
            "mode": {
                "type": "STRING",
                "enum": ["now", "hours", "interval"],
            },
            "duration_minutes": {"type": "INTEGER"},
            "start_hm": {"type": "STRING"},
            "end_hm": {"type": "STRING"},
            "comment": {"type": "STRING"},
            "reply": {"type": "STRING"},
        },
        "required": ["action"],
    }


async def call_gemini_assistant(
    message: str,
    *,
    api_key: str,
    today: date,
    now_hm: str,
    tz_name: str,
    lang: str,
    open_exit_info: str,
    upcoming_leaves_info: str,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Call Gemini 4 Hydrogen with structured JSON intent parsing, multi-turn context, and retry."""
    import aiohttp

    wd_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    lang_full = {"ro": "Romanian", "ru": "Russian", "en": "English"}.get(lang, "Russian")
    system_text = (
        "You are the TimeTrack workplace assistant inside Telegram (bot chat and Mini App). "
        "Parse the employee's natural-language request (typed or voice-transcribed in Russian, Romanian, or English, "
        "possibly with minor speech-to-text quirks or spoken numbers) into ONE structured action for THEIR OWN account.\n"
        f"Current date: {today.isoformat()} ({wd_names[today.weekday()]}), time: {now_hm}, timezone: {tz_name}.\n"
        f"Selected assistant language: {lang_full} ({lang}). ALWAYS write the 'reply' field strictly in {lang_full}.\n"
        f"Active open office exit: {open_exit_info}.\n"
        f"Upcoming leave entries: {upcoming_leaves_info}.\n"
        "Rules:\n"
        "- For 'отпуск'/'concediu'/'vacation' -> action='record_leave', event_type='concediu'.\n"
        "- For 'больничный'/'medical'/'sick leave' -> action='record_leave', event_type='medical'.\n"
        "- For 'удалёнка'/'la distanță'/'remote'/'WFH' -> action='record_leave', event_type='remote'.\n"
        "- Convert relative dates accurately to YYYY-MM-DD (e.g. 'с завтрашнего дня до следующего понедельника' -> "
        "start_date = tomorrow, end_date = the Monday strictly after start_date).\n"
        "- For stepping out of office -> action='create_exit', reason_type='business' (work/client) or 'personal' "
        "(doctor/bank/personal). Use mode='now' if they are leaving now without a fixed duration, mode='hours' if "
        "a duration is given, mode='interval' if HH:MM–HH:MM is given.\n"
        "- For returning to office -> action='return_exit'.\n"
        "- For arriving at work -> action='check_in'; leaving work for the day -> action='check_out'; "
        "undoing departure -> action='undo_check_out'.\n"
        "- For cancelling a leave/vacation/remote -> action='cancel_leave'.\n"
        "- For asking about today's hours/status -> action='status_info'.\n"
        "- You have persistent conversation memory across sessions. Remember prior requests, dates, reasons, and "
        "completed actions from earlier turns so follow-ups like 'cancel that', 'make it 2 days', 'move it to Friday', "
        "or questions about what was just scheduled work seamlessly.\n"
        "- If the request is ambiguous or unrelated to time tracking -> action='clarify' with a short, helpful reply in "
        f"{lang_full}.\n"
        "- Never invent admin actions or modify other employees."
    )

    history_lines: list[str] = []
    if history:
        for item in history[-12:]:
            if not isinstance(item, dict):
                continue
            speaker = "Assistant" if item.get("role") in ("bot", "model", "assistant") else "Employee"
            txt = str(item.get("text") or "").strip()[:300]
            summary = str(item.get("summary") or "").strip()[:140]
            if summary and speaker == "Assistant":
                txt = f"{txt} [Recorded: {summary}]".strip()
            if txt:
                history_lines.append(f"- {speaker}: {txt}")
    if history_lines:
        system_text = (
            system_text
            + "\nRecent conversation history (oldest to newest):\n"
            + "\n".join(history_lines)
        )

    contents: list[dict[str, Any]] = [
        {"role": "user", "parts": [{"text": message}]}
    ]

    base_payload = {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": contents,
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": _gemini_response_schema(),
        },
    }
    hydrogen_payload = {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": contents,
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": _gemini_response_schema(),
            "thinkingConfig": {"thinkingLevel": "LOW"},
        },
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    timeout = aiohttp.ClientTimeout(total=15)
    retryable_statuses = {429, 500, 502, 503, 504}
    data: dict[str, Any] | None = None
    last_error: str = "Gemini request failed"

    def _extract_err_summary(raw_body: str, status_code: int) -> str:
        detail = ""
        try:
            obj = json.loads(raw_body)
            detail = str(obj.get("error", {}).get("message") or "").strip()[:120]
        except Exception:
            detail = raw_body.strip()[:120]
        return f"HTTP {status_code}: {detail}" if detail else f"HTTP {status_code}"

    async with aiohttp.ClientSession(timeout=timeout) as session:
        endpoints = (
            (GEMINI_MODEL, GEMINI_ENDPOINT, hydrogen_payload, 2),
            (GEMINI_FAST_MODEL, GEMINI_FAST_ENDPOINT, base_payload, 2),
            (GEMINI_COMPAT_MODEL, GEMINI_COMPAT_ENDPOINT, base_payload, 1),
        )
        for model_name, endpoint_url, req_payload, max_attempts in endpoints:
            stop_all = False
            for attempt in range(max_attempts):
                try:
                    async with session.post(endpoint_url, json=req_payload, headers=headers) as resp:
                        raw_text = await resp.text()
                        if resp.status in retryable_statuses and attempt < max_attempts - 1:
                            logger.warning(
                                "Gemini %s transient HTTP %s (attempt %s/%s): %s",
                                model_name,
                                resp.status,
                                attempt + 1,
                                max_attempts,
                                raw_text[:200],
                            )
                            await asyncio.sleep(0.5 * (attempt + 1))
                            continue
                        if resp.status == 401:
                            logger.warning("Gemini auth error %s on %s: %s", resp.status, model_name, raw_text[:300])
                            last_error = f"Gemini {model_name} {_extract_err_summary(raw_text, resp.status)}"
                            stop_all = True
                            break
                        if resp.status >= 400:
                            logger.warning("Gemini API error %s on %s: %s", resp.status, model_name, raw_text[:300])
                            last_error = f"Gemini {model_name} {_extract_err_summary(raw_text, resp.status)}"
                            break
                        data = json.loads(raw_text)
                        break
                except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                    last_error = f"Gemini connection error ({model_name}): {exc}"
                    if attempt < max_attempts - 1:
                        logger.warning(
                            "Gemini %s network error (attempt %s/%s): %s",
                            model_name,
                            attempt + 1,
                            max_attempts,
                            exc,
                        )
                        await asyncio.sleep(0.5 * (attempt + 1))
                        continue
                    break
            if data is not None or stop_all:
                break

    if data is None:
        raise AssistantApiError(last_error)

    try:
        candidates = data.get("candidates") or []
        parts = candidates[0]["content"]["parts"]
        text_out = "".join(str(p.get("text") or "") for p in parts if not p.get("thought")).strip()
        if not text_out:
            text_out = "".join(str(p.get("text") or "") for p in parts).strip()
        parsed = json.loads(text_out)
        if not isinstance(parsed, dict):
            raise ValueError("Non-object JSON")
        return parsed
    except Exception as exc:
        logger.warning("Gemini JSON parse failure: %s", exc)
        raise AssistantApiError("Invalid response from Gemini assistant") from exc


def validate_audio_payload(audio_base64: str, mime_type: str) -> tuple[str, str]:
    """Validate and normalize base64 audio payload & MIME type before transcription."""
    raw_b64 = str(audio_base64 or "").strip()
    if raw_b64.startswith("data:") and "," in raw_b64:
        raw_b64 = raw_b64.split(",", 1)[1].strip()
    if not raw_b64:
        raise ValueError("Audio data is required")
    if len(raw_b64) > MAX_AUDIO_BASE64_LEN:
        raise ValueError("Audio clip is too large (max ~4 MB)")

    clean_mime = str(mime_type or "audio/webm").split(";", 1)[0].strip().lower()
    mime_aliases = {
        "audio/x-m4a": "audio/mp4",
        "audio/m4a": "audio/mp4",
        "video/mp4": "audio/mp4",
        "video/webm": "audio/webm",
        "application/ogg": "audio/ogg",
        "audio/x-wav": "audio/wav",
        "audio/wave": "audio/wav",
    }
    clean_mime = mime_aliases.get(clean_mime, clean_mime)
    if clean_mime not in ALLOWED_AUDIO_MIMES:
        raise ValueError(f"Unsupported audio format: {clean_mime}")

    try:
        decoded = base64.b64decode(raw_b64, validate=True)
    except Exception as exc:
        raise ValueError("Invalid base64 audio payload") from exc
    if len(decoded) < 32:
        raise ValueError("Audio clip is empty")

    return raw_b64, clean_mime


def _extract_interaction_text(data: dict[str, Any]) -> str:
    """Extract plain transcript text from a v1beta Interactions API JSON payload."""
    direct = data.get("output_text")
    if isinstance(direct, str) and direct.strip():
        return direct.strip()
    outputs = data.get("outputs")
    if isinstance(outputs, list):
        chunks: list[str] = []
        for item in outputs:
            if isinstance(item, dict) and item.get("type") == "text":
                txt = str(item.get("text") or "").strip()
                if txt:
                    chunks.append(txt)
        if chunks:
            return " ".join(chunks).strip()
    steps = data.get("steps")
    if isinstance(steps, list):
        step_chunks: list[str] = []
        for step in steps:
            if not isinstance(step, dict):
                continue
            content_list = step.get("content")
            if isinstance(content_list, list):
                for part in content_list:
                    if isinstance(part, dict):
                        txt = str(part.get("text") or "").strip()
                        if txt:
                            step_chunks.append(txt)
        if step_chunks:
            return " ".join(step_chunks).strip()
    return ""


def _extract_generate_content_text(data: dict[str, Any]) -> str:
    """Extract plain text from a generateContent response payload (skipping thought parts)."""
    candidates = data.get("candidates")
    if isinstance(candidates, list) and candidates:
        content = candidates[0].get("content") if isinstance(candidates[0], dict) else None
        parts = content.get("parts") if isinstance(content, dict) else None
        if isinstance(parts, list):
            chunks = [
                str(p.get("text") or "").strip()
                for p in parts
                if isinstance(p, dict) and not p.get("thought")
            ]
            if not any(chunks):
                chunks = [str(p.get("text") or "").strip() for p in parts if isinstance(p, dict)]
            return " ".join(c for c in chunks if c).strip()
    return ""


def _sanitize_transcript(raw_text: str) -> str:
    cleaned = " ".join(str(raw_text or "").split()).strip()
    if len(cleaned) >= 2 and cleaned[0] in ('"', "'", "«") and cleaned[-1] in ('"', "'", "»"):
        cleaned = cleaned[1:-1].strip()
    if cleaned.lower() in ("", "none", "null", "[silence]", "(silence)", "[inaudible]", "(inaudible)"):
        return ""
    return cleaned[:500]


async def transcribe_voice_command(
    *,
    audio_base64: str,
    mime_type: str,
    api_key: str,
    lang: str = "ru",
    is_partial: bool = False,
) -> str:
    """
    Transcribe a short employee voice command in Russian, Romanian, or English.
    4-tier reliable chain:
      1. Gemini Transcribe 1 (`gemini-transcribe-1`) via v1beta Interactions API (audio-only, verbatim, 93-lang auto-detect).
      2. Gemini 3.5 Flash-Lite (`gemini-3.5-flash-lite`) multimodal generateContent (default MINIMAL thinking).
      3. Gemini 2.5 Flash-Lite (`gemini-2.5-flash-lite`) multimodal generateContent (GA broad-compat fallback).
      4. Gemini 4 Hydrogen (`gemini-4-hydrogen`) multimodal generateContent (final fallback).
    """
    import aiohttp

    clean_b64, clean_mime = validate_audio_payload(audio_base64, mime_type)
    if not api_key:
        raise AssistantApiError("Voice transcription requires GEMINI_API_KEY")

    # Gemini Transcribe 1 lists audio/m4a (not audio/mp4) for AAC/MP4 recordings
    transcribe_mime = "audio/m4a" if clean_mime == "audio/mp4" else clean_mime

    lang_full = {"ro": "Romanian", "ru": "Russian", "en": "English"}.get(lang, "Russian")
    prompt = (
        "Listen carefully to this short employee workplace attendance voice command. "
        f"The speaker may speak in Russian, Romanian, or English (UI language hint: {lang_full}). "
        "Transcribe the exact spoken words verbatim in the language actually spoken "
        "(keep Russian Cyrillic, Romanian diacritics ă/â/î/ș/ț, or English spelling accurately). "
        "Output ONLY the spoken text with no quotes, labels, timestamps, or commentary. "
        "If no human speech is audible, output an empty string."
    )

    # Tier 1: dedicated ASR model takes audio-only input (verbatim default so commands like "delete"/"cancel" aren't voice-edited)
    interactions_payload = {
        "model": GEMINI_TRANSCRIBE_MODEL,
        "input": [
            {
                "type": "audio",
                "data": clean_b64,
                "mime_type": transcribe_mime,
            }
        ],
        "store": False,
    }
    base_audio_contents = [
        {
            "role": "user",
            "parts": [
                {
                    "inlineData": {
                        "mimeType": transcribe_mime,
                        "data": clean_b64,
                    }
                },
                {"text": prompt},
            ],
        }
    ]
    plain_generate_payload = {
        "contents": base_audio_contents,
    }
    hydrogen_generate_payload = {
        "contents": base_audio_contents,
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "LOW"},
        },
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    tier_timeout = aiohttp.ClientTimeout(total=8 if is_partial else 12)
    retryable_statuses = {429, 500, 502, 503, 504}
    last_error = "Voice transcription failed"
    max_attempts = 1 if is_partial else 2
    had_valid_empty = False

    def _extract_err_summary(raw_body: str, status_code: int) -> str:
        detail = ""
        try:
            obj = json.loads(raw_body)
            detail = str(obj.get("error", {}).get("message") or "").strip()[:120]
        except Exception:
            detail = raw_body.strip()[:120]
        return f"HTTP {status_code}: {detail}" if detail else f"HTTP {status_code}"

    async with aiohttp.ClientSession(timeout=tier_timeout) as session:
        # Tier 1: v1beta/interactions with gemini-transcribe-1 (audio-only, verbatim)
        for attempt in range(max_attempts):
            try:
                async with session.post(
                    GEMINI_INTERACTIONS_ENDPOINT,
                    json=interactions_payload,
                    headers=headers,
                ) as resp:
                    raw_text = await resp.text()
                    if resp.status in retryable_statuses and attempt < max_attempts - 1:
                        logger.warning(
                            "Gemini transcribe-1 transient HTTP %s: %s",
                            resp.status,
                            raw_text[:200],
                        )
                        await asyncio.sleep(0.35)
                        continue
                    if resp.status == 401:
                        logger.warning("Gemini transcribe auth error %s: %s", resp.status, raw_text[:300])
                        raise AssistantApiError(f"Transcribe-1 {_extract_err_summary(raw_text, resp.status)}")
                    if resp.status < 400:
                        data = json.loads(raw_text)
                        transcript = _sanitize_transcript(_extract_interaction_text(data))
                        if transcript:
                            return transcript
                        had_valid_empty = True
                        break
                    last_error = f"Transcribe-1 {_extract_err_summary(raw_text, resp.status)}"
                    logger.warning("Gemini transcribe-1 error %s: %s", resp.status, raw_text[:300])
                    break
            except AssistantApiError:
                raise
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as exc:
                last_error = f"Transcribe-1 error: {exc}"
                if attempt < max_attempts - 1:
                    await asyncio.sleep(0.35)
                    continue
                break

        # Tiers 2-4: multimodal generateContent fallbacks
        fallback_tiers: list[tuple[str, str, dict[str, Any]]] = [
            (GEMINI_FAST_MODEL, GEMINI_FAST_ENDPOINT, plain_generate_payload),
        ]
        if not is_partial:
            fallback_tiers.append((GEMINI_COMPAT_MODEL, GEMINI_COMPAT_ENDPOINT, plain_generate_payload))
            fallback_tiers.append((GEMINI_MODEL, GEMINI_ENDPOINT, hydrogen_generate_payload))

        for model_name, endpoint_url, payload in fallback_tiers:
            for attempt in range(max_attempts):
                try:
                    async with session.post(
                        endpoint_url,
                        json=payload,
                        headers=headers,
                    ) as resp:
                        raw_text = await resp.text()
                        if resp.status in retryable_statuses and attempt < max_attempts - 1:
                            logger.warning(
                                "Gemini %s transcribe transient HTTP %s: %s",
                                model_name,
                                resp.status,
                                raw_text[:200],
                            )
                            await asyncio.sleep(0.35)
                            continue
                        if resp.status == 401:
                            logger.warning("Gemini %s auth error %s: %s", model_name, resp.status, raw_text[:300])
                            raise AssistantApiError(f"{model_name} {_extract_err_summary(raw_text, resp.status)}")
                        if resp.status >= 400:
                            last_error = f"{model_name} {_extract_err_summary(raw_text, resp.status)}"
                            logger.warning("Gemini %s transcribe error %s: %s", model_name, resp.status, raw_text[:300])
                            break
                        data = json.loads(raw_text)
                        transcript = _sanitize_transcript(_extract_generate_content_text(data))
                        if transcript:
                            return transcript
                        had_valid_empty = True
                        break
                except AssistantApiError:
                    raise
                except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as exc:
                    last_error = f"{model_name} error: {exc}"
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(0.35)
                        continue
                    break

    if had_valid_empty:
        return ""
    raise AssistantApiError(last_error)


async def diagnose_gemini_voice(api_key: str) -> dict[str, str]:
    """Quick admin diagnostic probing Gemini API connectivity & model availability (never leaks key)."""
    if not api_key:
        return {"key": "MISSING (GEMINI_API_KEY not set)"}

    import aiohttp
    import struct

    # Build a tiny valid 0.25s 16kHz 16-bit mono WAV clip (silent PCM) for end-to-end probe
    sample_rate = 16000
    num_samples = 4000
    data_size = num_samples * 2
    wav_header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        1,
        1,
        sample_rate,
        sample_rate * 2,
        2,
        16,
        b"data",
        data_size,
    )
    wav_b64 = base64.b64encode(wav_header + b"\x00" * data_size).decode("ascii")
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    timeout = aiohttp.ClientTimeout(total=10)
    results: dict[str, str] = {"key": f"SET (len={len(api_key)})"}

    probes = [
        (
            GEMINI_TRANSCRIBE_MODEL,
            GEMINI_INTERACTIONS_ENDPOINT,
            {
                "model": GEMINI_TRANSCRIBE_MODEL,
                "input": [{"type": "audio", "data": wav_b64, "mime_type": "audio/wav"}],
                "store": False,
            },
        ),
        (
            GEMINI_FAST_MODEL,
            GEMINI_FAST_ENDPOINT,
            {
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {"inlineData": {"mimeType": "audio/wav", "data": wav_b64}},
                            {"text": "Reply OK"},
                        ],
                    }
                ]
            },
        ),
        (
            GEMINI_COMPAT_MODEL,
            GEMINI_COMPAT_ENDPOINT,
            {
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {"inlineData": {"mimeType": "audio/wav", "data": wav_b64}},
                            {"text": "Reply OK"},
                        ],
                    }
                ]
            },
        ),
        (
            GEMINI_MODEL,
            GEMINI_ENDPOINT,
            {
                "contents": [{"role": "user", "parts": [{"text": "Reply OK"}]}],
                "generationConfig": {"thinkingConfig": {"thinkingLevel": "LOW"}},
            },
        ),
    ]
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for name, url, body in probes:
            try:
                async with session.post(url, json=body, headers=headers) as resp:
                    txt = await resp.text()
                    if resp.status < 400:
                        results[name] = f"OK ({resp.status})"
                    else:
                        msg = ""
                        try:
                            err_obj = json.loads(txt)
                            msg = str(err_obj.get("error", {}).get("message") or "")[:90]
                        except Exception:
                            msg = txt[:90]
                        results[name] = f"HTTP {resp.status}: {msg}"
            except Exception as exc:
                results[name] = f"ERR: {exc}"
    return results


def format_clarify_reply(lang: str) -> str:
    if lang == "ro":
        return (
            "Nu am înțeles complet cererea. Încercați, de exemplu:\n"
            "• «Merg în concediu de mâine până lunea viitoare»\n"
            "• «Lucrez la distanță mâine»\n"
            "• «Ies din oficiu la medic» sau «Am revenit»"
        )
    if lang == "en":
        return (
            "I didn't fully catch that. Try saying, for example:\n"
            "• \"I'm taking vacation from tomorrow until next Monday\"\n"
            "• \"Working remote tomorrow\"\n"
            "• \"Stepping out for a doctor visit\" or \"I'm back in the office\""
        )
    return (
        "Не совсем понял запрос. Напишите, например:\n"
        "• «Ухожу в отпуск с завтрашнего дня до следующего понедельника»\n"
        "• «Завтра работаю на удалёнке»\n"
        "• «Вышел по мед. причинам» или «Я вернулся»"
    )


async def handle_assistant_message(
    *,
    message: str,
    user: Any,
    db: Any,
    settings: Any,
    report_service: Any,
    lang: str | None = None,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """
    Interpret and execute an employee's natural-language command strictly on user.id.
    Returns dict: {reply, action_taken, summary, needs_clarification, month_param}.
    """
    from config import calc_minutes
    from i18n import normalize_lang, t

    eff_lang = normalize_lang(lang or getattr(user, "language", None) or "ru")
    lang = eff_lang
    now = settings.now()
    today = now.date()
    today_str = today.isoformat()
    now_hm = now.strftime("%H:%M")

    open_exit = await db.get_open_office_exit(user.id)
    leaves = await db.list_user_leave_events(user.id, from_date=today_str, limit=10)

    if settings.gemini_api_key:
        open_info = (
            f"yes, since {open_exit.start_time} ({open_exit.reason_type})"
            if open_exit
            else "none"
        )
        leaves_info = (
            ", ".join(f"{lv.event_type} {lv.start_date}..{lv.end_date}" for lv in leaves[:5])
            if leaves
            else "none"
        )
        try:
            raw_plan = await call_gemini_assistant(
                message,
                api_key=settings.gemini_api_key,
                today=today,
                now_hm=now_hm,
                tz_name=settings.timezone_name,
                lang=lang,
                open_exit_info=open_info,
                upcoming_leaves_info=leaves_info,
                history=history,
            )
        except AssistantApiError as exc:
            fallback_plan = parse_local_command(
                message,
                today=today,
                lang=lang,
                has_open_exit=open_exit is not None,
                history=history,
            )
            if fallback_plan.get("action") != "clarify":
                logger.warning(
                    "Gemini assistant failed (%s); falling back to local parser -> %s",
                    exc,
                    fallback_plan.get("action"),
                )
                raw_plan = fallback_plan
            else:
                raise
    else:
        raw_plan = parse_local_command(
            message,
            today=today,
            lang=lang,
            has_open_exit=open_exit is not None,
            history=history,
        )

    plan = validate_assistant_plan(raw_plan, today=today)
    action = plan["action"]

    if action == "record_leave":
        ev_type = plan["event_type"]
        s_date = plan["start_date"]
        e_date = plan["end_date"]
        comment = plan.get("comment") or ""
        await db.record_leave_or_remote(
            user.id,
            event_type=ev_type,
            start_date=s_date,
            end_date=e_date,
            comment=comment,
            actor_telegram_id=user.telegram_id,
        )
        title = t(f"leave_title_{ev_type}", lang)
        period = (
            _format_dmy(s_date)
            if s_date == e_date
            else f"{_format_dmy(s_date)} – {_format_dmy(e_date)}"
        )
        if lang == "ro":
            reply = f"Gata! Am înregistrat {title}: {period}."
        elif lang == "en":
            reply = f"Done! Scheduled {title}: {period}."
        else:
            reply = f"Готово! Оформил «{title}»: {period}."
        return {
            "reply": reply,
            "action_taken": "record_leave",
            "summary": f"{title} · {period}",
            "needs_clarification": False,
            "month_param": s_date[:7],
        }

    if action == "cancel_leave":
        all_leaves = await db.list_user_leave_events(user.id, limit=25)
        target_ev = None
        req_id = plan.get("event_id")
        req_type = plan.get("event_type")
        if req_id is not None:
            target_ev = next((lv for lv in all_leaves if lv.id == req_id), None)
        if target_ev is None and req_type:
            target_ev = next((lv for lv in all_leaves if lv.event_type == req_type), None)
        if target_ev is None and all_leaves:
            target_ev = all_leaves[0]
        if target_ev is None:
            msg_none = (
                "Nu am găsit nicio înregistrare activă de anulat."
                if lang == "ro"
                else ("No scheduled leave entries found to cancel." if lang == "en" else "Активных записей отпуска, больничного или удалёнки не найдено.")
            )
            return {
                "reply": msg_none,
                "action_taken": "none",
                "summary": "",
                "needs_clarification": False,
                "month_param": None,
            }
        await db.cancel_leave_event(target_ev.id, user_id=user.id)
        title = t(f"leave_title_{target_ev.event_type}", lang)
        period = (
            _format_dmy(target_ev.start_date)
            if target_ev.start_date == target_ev.end_date
            else f"{_format_dmy(target_ev.start_date)} – {_format_dmy(target_ev.end_date)}"
        )
        if lang == "ro":
            reply = f"Am anulat {title} ({period})."
        elif lang == "en":
            reply = f"Cancelled {title} ({period})."
        else:
            reply = f"Отменил «{title}» ({period})."
        return {
            "reply": reply,
            "action_taken": "cancel_leave",
            "summary": f"{title} · {period}",
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "create_exit":
        reason_type = plan["reason_type"]
        mode = plan["mode"]
        comment = plan.get("comment") or ""
        start_iso = now.isoformat()
        end_iso: str | None = None
        duration_minutes: int | None = None
        expected_minutes: int | None = None

        if reason_type == "business":
            end_iso = None
            duration_minutes = None
        elif mode == "now":
            end_iso = None
            duration_minutes = None
            expected_minutes = 60
        elif mode == "interval" and plan.get("start_hm") and plan.get("end_hm"):
            sh, sm = map(int, plan["start_hm"].split(":"))
            eh, em = map(int, plan["end_hm"].split(":"))
            dt1 = datetime(today.year, today.month, today.day, sh, sm, tzinfo=settings.tz)
            dt2 = datetime(today.year, today.month, today.day, eh, em, tzinfo=settings.tz)
            if dt2 > dt1:
                start_iso = dt1.isoformat()
                end_iso = dt2.isoformat()
                duration_minutes = max(5, calc_minutes(dt1, dt2))
            else:
                mode = "now"
        else:
            duration_minutes = max(5, min(16 * 60, int(plan.get("duration_minutes") or 60)))

        await db.create_office_exit(
            user.id,
            work_date=today_str,
            reason_type=reason_type,
            start_time=start_iso,
            end_time=end_iso,
            duration_minutes=duration_minutes,
            expected_minutes=expected_minutes,
            comment=comment,
            now=now,
        )

        if reason_type == "business":
            if lang == "ro":
                reply = f"Am înregistrat ieșirea în interes de serviciu de la {now_hm}. Când reveniți, apăsați «Revin»."
                summary = f"Serviciu · {now_hm}"
            elif lang == "en":
                reply = f"Logged work-business exit from {now_hm}. Tap «Return» when you're back."
                summary = f"Work business · {now_hm}"
            else:
                reply = f"Зафиксировал выход по рабочим делам с {now_hm}. Когда вернётесь, нажмите «Вернуться»."
                summary = f"По работе · {now_hm}"
        elif duration_minutes is not None:
            dur_txt = _fmt_dur_simple(duration_minutes, lang)
            if lang == "ro":
                reply = f"Am înregistrat ieșirea personală ({dur_txt}). Dacă vă rețineți, apăsați «Revin» la întoarcere."
                summary = f"Personal · −{dur_txt}"
            elif lang == "en":
                reply = f"Logged personal exit ({dur_txt}). If you get delayed, tap «Return» when you're back."
                summary = f"Personal · −{dur_txt}"
            else:
                reply = f"Зафиксировал личный выход ({dur_txt}). Когда вернётесь, можно нажать «Вернуться» — фактическое время сохранится."
                summary = f"Личный выход · −{dur_txt}"
        else:
            if lang == "ro":
                reply = f"Am înregistrat ieșirea personală de la {now_hm}. Apăsați «Revin» când vă întoarceți — durata se va salva."
                summary = f"Personal · de la {now_hm}"
            elif lang == "en":
                reply = f"Logged personal exit from {now_hm}. Tap «Return» when you're back to save the exact duration."
                summary = f"Personal · since {now_hm}"
            else:
                reply = f"Зафиксировал личный выход с {now_hm}. Когда вернётесь — нажмите «Вернуться», и время отсутствия сохранится."
                summary = f"Личный выход · с {now_hm}"

        return {
            "reply": reply,
            "action_taken": "create_exit",
            "summary": summary,
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "return_exit":
        try:
            closed = await db.close_open_office_exit(user.id, now=now)
        except ValueError:
            msg_no_open = (
                "Nu aveți nicio ieșire activă de închis acum."
                if lang == "ro"
                else ("You don't have an active office exit to close right now." if lang == "en" else "Сейчас нет открытого выхода из офиса.")
            )
            return {
                "reply": msg_no_open,
                "action_taken": "none",
                "summary": "",
                "needs_clarification": False,
                "month_param": None,
            }
        dur_txt = _fmt_dur_simple(closed.duration_minutes or 0, lang)
        if lang == "ro":
            reply = f"Bine ați revenit! Întoarcerea la {now_hm} a fost salvată (absență: {dur_txt})."
            summary = f"Revenire {now_hm} · {dur_txt}"
        elif lang == "en":
            reply = f"Welcome back! Return at {now_hm} saved (away: {dur_txt})."
            summary = f"Returned {now_hm} · {dur_txt}"
        else:
            reply = f"С возвращением! Возврат в {now_hm} зафиксирован, время отсутствия ({dur_txt}) сохранено."
            summary = f"Возврат {now_hm} · {dur_txt}"
        return {
            "reply": reply,
            "action_taken": "return_exit",
            "summary": summary,
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "check_in":
        await db.record_arrival(
            user.id,
            today_str,
            arrival_mode="exact",
            arrival_time=now_hm,
            marked_by="self",
            actor_telegram_id=user.telegram_id,
            force_present=True,
            now=now,
        )
        if lang == "ro":
            reply = f"Prezența confirmată! Sosirea la {now_hm} a fost salvată."
            summary = f"Sosire · {now_hm}"
        elif lang == "en":
            reply = f"Checked in! Arrival at {now_hm} saved."
            summary = f"Checked in · {now_hm}"
        else:
            reply = f"Отметил ваш приход на рабочее место в {now_hm}."
            summary = f"Приход · {now_hm}"
        return {
            "reply": reply,
            "action_taken": "check_in",
            "summary": summary,
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "check_out":
        await db.record_departure(
            user.id,
            today_str,
            departure_time=now_hm,
            marked_by="self",
            actor_telegram_id=user.telegram_id,
            now=now,
        )
        if lang == "ro":
            reply = f"Ziua de lucru a fost încheiată la {now_hm}. Seară frumoasă!"
            summary = f"Plecare · {now_hm}"
        elif lang == "en":
            reply = f"Workday ended at {now_hm}. Have a great evening!"
            summary = f"Checked out · {now_hm}"
        else:
            reply = f"Зафиксировал уход в {now_hm}. Хорошего отдыха!"
            summary = f"Уход · {now_hm}"
        return {
            "reply": reply,
            "action_taken": "check_out",
            "summary": summary,
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "undo_check_out":
        await db.clear_departure(user.id, today_str, now=now)
        if lang == "ro":
            reply = "Prezența de azi a fost restabilită — sunteți din nou activ."
        elif lang == "en":
            reply = "Today's departure cleared — you are active at work again."
        else:
            reply = "Отметку ухода снял — вы снова в статусе присутствия."
        return {
            "reply": reply,
            "action_taken": "undo_check_out",
            "summary": "",
            "needs_clarification": False,
            "month_param": None,
        }

    if action == "status_info":
        rd = await report_service.timesheet.resolve_user_day(user.id, today_str)
        from i18n import ts_status_label
        from services.timesheet_service import format_hours_str

        st_lbl = ts_status_label(rd.status, lang)
        hrs = format_hours_str(rd.worked_minutes)
        ded = format_hours_str(rd.deducted_minutes)
        sess_part = ""
        if getattr(rd, "sessions_display", ""):
            if lang == "ro":
                sess_part = f" · Intervale: {rd.sessions_display}"
            elif lang == "en":
                sess_part = f" · Intervals: {rd.sessions_display}"
            else:
                sess_part = f" · В офисе: {rd.sessions_display}"
        if lang == "ro":
            reply = f"Astăzi ({_format_dmy(today_str)}): {st_lbl}, {hrs} h" + (f" (deducere −{ded} h)" if rd.deducted_minutes else "") + sess_part + "."
        elif lang == "en":
            reply = f"Today ({_format_dmy(today_str)}): {st_lbl}, {hrs} h" + (f" (deducted −{ded} h)" if rd.deducted_minutes else "") + sess_part + "."
        else:
            reply = f"Сегодня ({_format_dmy(today_str)}): {st_lbl}, засчитано {hrs} ч" + (f" (вычет −{ded} ч)" if rd.deducted_minutes else "") + sess_part + "."
        return {
            "reply": reply,
            "action_taken": "status_info",
            "summary": f"{st_lbl} · {hrs}",
            "needs_clarification": False,
            "month_param": None,
        }

    return {
        "reply": plan.get("reply") or format_clarify_reply(lang),
        "action_taken": "clarify",
        "summary": "",
        "needs_clarification": True,
        "month_param": None,
    }
