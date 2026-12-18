from __future__ import annotations

import logging
import re
import sys
from typing import Any

activity_logger = logging.getLogger("crowe.activity")

# Разрешённые символы слова ФИО: кириллица, латиница (включая румынские диакритики ăâîșț),
# одиночный дефис или апостроф внутри двойного имени/фамилии (Ana-Maria, O'Neil).
_NAME_WORD_RE = re.compile(
    r"^[A-Za-zÀ-ÖØ-öø-ÿĂăÂâÎîȘșȚțŞşŢţА-Яа-яЁёІіЇїЄєҐґ]+"
    r"(?:[-'’][A-Za-zÀ-ÖØ-öø-ÿĂăÂâÎîȘșȚțŞşŢţА-Яа-яЁёІіЇїЄєҐґ]+)*$"
)
_REPEATED_CHAR_RE = re.compile(r"(.)\1{3,}", re.IGNORECASE)
_FORBIDDEN_TOKENS = frozenset(
    {
        "test",
        "testing",
        "tester",
        "user",
        "admin",
        "administrator",
        "guest",
        "bot",
        "nick",
        "nickname",
        "qwerty",
        "asdf",
        "zxcv",
        "anon",
        "anonymous",
        "unknown",
        "none",
        "null",
        "name",
        "surname",
        "fio",
        "demo",
        "тест",
        "тестер",
        "юзер",
        "админ",
        "администратор",
        "гость",
        "бот",
        "ник",
        "никнейм",
        "имя",
        "фамилия",
        "фио",
        "йцукен",
        "фыва",
        "демо",
        "utilizator",
        "nume",
        "prenume",
    }
)


def _title_word(word: str) -> str:
    if "-" in word:
        return "-".join(_title_word(p) for p in word.split("-") if p)
    if "'" in word:
        return "'".join(_title_word(p) for p in word.split("'") if p)
    if "’" in word:
        return "’".join(_title_word(p) for p in word.split("’") if p)
    return word[0].upper() + word[1:].lower() if word else ""


def validate_and_normalize_fio(raw_text: str | None) -> tuple[bool, str]:
    """
    Строгая проверка реального ФИО (только Фамилия Имя [Отчество], без никнеймов,
    цифр, @username, ссылок, символов и случайного набора букв).
    Возвращает (is_valid, normalized_title_case_name).
    """
    cleaned = " ".join(str(raw_text or "").strip().split())
    if not cleaned or len(cleaned) < 5 or len(cleaned) > 100:
        return False, ""
    lowered = cleaned.lower()
    if (
        cleaned.startswith("/")
        or "@" in cleaned
        or "http" in lowered
        or "t.me" in lowered
        or ".com" in lowered
        or ".ru" in lowered
        or ".md" in lowered
        or "_" in cleaned
    ):
        return False, ""
    if any(ch.isdigit() for ch in cleaned):
        return False, ""

    parts = cleaned.split(" ")
    if len(parts) < 2 or len(parts) > 4:
        return False, ""

    normalized_parts: list[str] = []
    for part in parts:
        letters_only = re.sub(r"[-'’]", "", part)
        if len(letters_only) < 2 or len(letters_only) > 36:
            return False, ""
        if not _NAME_WORD_RE.match(part):
            return False, ""
        if _REPEATED_CHAR_RE.search(part):
            return False, ""
        if part.lower() in _FORBIDDEN_TOKENS:
            return False, ""
        normalized_parts.append(_title_word(part))

    # Запрещаем дублирование одинаковых слов вроде «Иван Иван»
    if len({p.lower() for p in normalized_parts}) < 2:
        return False, ""

    return True, " ".join(normalized_parts)


def is_valid_fio(raw_text: str | None) -> bool:
    ok, _ = validate_and_normalize_fio(raw_text)
    return ok


def configure_console_logging() -> None:
    """
    Настраивает чистый и читаемый вывод консоли для бот-хостинга:
    с чёткими метками времени, без лишнего шума от сторонних библиотек.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
        force=True,
    )
    # Приглушаем технический спам, чтобы в консоли были видны реальные действия сотрудников и HR
    logging.getLogger("aiohttp.access").setLevel(logging.WARNING)
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    logging.getLogger("aiosqlite").setLevel(logging.WARNING)


def _format_actor(user: Any | None, actor: str | None, department: str) -> str:
    if actor:
        return actor
    if user is None:
        return "Система"
    name = getattr(user, "full_name", None) or str(user)
    dept = department or getattr(user, "department_key", "") or ""
    tg_id = getattr(user, "telegram_id", None)
    uid = getattr(user, "id", None)
    meta_parts: list[str] = []
    if dept:
        meta_parts.append(str(dept))
    if tg_id is not None:
        meta_parts.append(f"tg:{tg_id}")
    elif uid is not None:
        meta_parts.append(f"id:{uid}")
    if meta_parts:
        return f"{name} ({', '.join(meta_parts)})"
    return str(name)


def log_activity(
    source: str,
    action: str,
    *,
    user: Any | None = None,
    actor: str | None = None,
    department: str = "",
    details: str = "",
) -> None:
    """
    Пишет понятную однострочную запись в консоль хостинга:
    [ГДЕ] КТО -> ЧТО СДЕЛАЛ | ПОДРОБНОСТИ
    """
    src = str(source or "SYSTEM").strip().upper()
    tag = f"[{src:<8}]"
    icon = {
        "BOT": "🤖",
        "MINI APP": "📱",
        "HR ADMIN": "🛡️",
        "PORTAL": "🌐",
        "SYSTEM": "⚙️",
    }.get(src, "•")
    who = _format_actor(user, actor, department)
    tail = f" | {details}" if details else ""
    activity_logger.info("%s %s %s → %s%s", tag, icon, who, action, tail)
