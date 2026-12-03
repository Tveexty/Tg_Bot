from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_admin_ids(raw: str) -> frozenset[int]:
    ids: set[int] = set()
    for part in raw.split(","):
        cleaned = part.strip()
        if not cleaned:
            continue
        try:
            ids.add(int(cleaned))
        except ValueError as exc:
            raise ValueError(
                f"Некорректный ADMIN_IDS в .env: '{cleaned}' не является целым числом."
            ) from exc
    return frozenset(ids)


def _parse_hhmm(raw: str, env_name: str) -> time:
    try:
        parts = raw.strip().split(":")
        if len(parts) != 2:
            raise ValueError
        return time(hour=int(parts[0]), minute=int(parts[1]))
    except ValueError as exc:
        raise ValueError(
            f"Некорректное время {env_name}='{raw}' в .env. Ожидается формат HH:MM."
        ) from exc


def _parse_int(raw: str, env_name: str, minimum: int = 0) -> int:
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(
            f"Некорректное значение {env_name}='{raw}' в .env. Ожидается целое число."
        ) from exc
    if value < minimum:
        raise ValueError(f"Значение {env_name} должно быть >= {minimum}.")
    return value


def _load_timezone(tz_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(tz_name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"Часовой пояс '{tz_name}' не найден. Установите пакет 'tzdata' "
            f"(pip install tzdata) и проверьте TIMEZONE в .env."
        ) from exc


@dataclass(frozen=True, slots=True)
class Settings:
    bot_token: str
    admin_ids: frozenset[int]
    work_start: time
    work_end: time
    timezone_name: str
    tz: ZoneInfo
    db_path: Path
    lunch_free_minutes: int
    reminder_grace_minutes: int
    reminder_check_interval_seconds: int

    def now(self) -> datetime:
        return datetime.now(self.tz)

    def today(self) -> date:
        return self.now().date()

    def today_str(self) -> str:
        return self.today().isoformat()

    def work_start_dt(self, target_date: date | str) -> datetime:
        d = date.fromisoformat(target_date) if isinstance(target_date, str) else target_date
        return datetime.combine(d, self.work_start, tzinfo=self.tz)

    def work_end_dt(self, target_date: date | str) -> datetime:
        d = date.fromisoformat(target_date) if isinstance(target_date, str) else target_date
        return datetime.combine(d, self.work_end, tzinfo=self.tz)

    def is_admin_id(self, telegram_id: int) -> bool:
        return telegram_id in self.admin_ids

    @property
    def work_start_str(self) -> str:
        return self.work_start.strftime("%H:%M")

    @property
    def work_end_str(self) -> str:
        return self.work_end.strftime("%H:%M")


def load_settings(*, require_token: bool = True) -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if require_token and (not bot_token or "replace_with_your_bot_token" in bot_token):
        raise ValueError(
            "Переменная BOT_TOKEN не задана в .env. "
            "Скопируйте .env.example в .env и укажите реальный токен от @BotFather."
        )

    admin_ids = _parse_admin_ids(os.getenv("ADMIN_IDS", ""))
    work_start = _parse_hhmm(os.getenv("WORK_START", "09:00"), "WORK_START")
    work_end = _parse_hhmm(os.getenv("WORK_END", "18:00"), "WORK_END")
    timezone_name = os.getenv("TIMEZONE", "Europe/Chisinau").strip() or "Europe/Chisinau"
    tz = _load_timezone(timezone_name)

    raw_db_path = os.getenv("DB_PATH", "attendance.db").strip() or "attendance.db"
    db_path = Path(raw_db_path)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    lunch_free_minutes = _parse_int(
        os.getenv("LUNCH_FREE_MINUTES", "30"), "LUNCH_FREE_MINUTES", minimum=0
    )
    reminder_grace_minutes = _parse_int(
        os.getenv("REMINDER_GRACE_MINUTES", "5"), "REMINDER_GRACE_MINUTES", minimum=0
    )
    reminder_check_interval = _parse_int(
        os.getenv("REMINDER_CHECK_INTERVAL_SECONDS", "60"),
        "REMINDER_CHECK_INTERVAL_SECONDS",
        minimum=5,
    )

    return Settings(
        bot_token=bot_token,
        admin_ids=admin_ids,
        work_start=work_start,
        work_end=work_end,
        timezone_name=timezone_name,
        tz=tz,
        db_path=db_path,
        lunch_free_minutes=lunch_free_minutes,
        reminder_grace_minutes=reminder_grace_minutes,
        reminder_check_interval_seconds=reminder_check_interval,
    )


def parse_iso_dt(value: str, tz: ZoneInfo) -> datetime:
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def format_hm(value: str | datetime | None, tz: ZoneInfo) -> str:
    if value is None:
        return "—"
    dt = parse_iso_dt(value, tz) if isinstance(value, str) else value.astimezone(tz)
    return dt.strftime("%H:%M")


def calc_minutes(start: datetime, end: datetime) -> int:
    seconds = (end - start).total_seconds()
    if seconds <= 0:
        return 0
    return int(round(seconds / 60))


def format_duration(minutes: int) -> str:
    minutes = max(0, int(minutes))
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"{hours} ч {mins} мин"
    if hours:
        return f"{hours} ч 00 мин"
    return f"{mins} мин"
