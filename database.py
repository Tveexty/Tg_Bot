from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import json
import re
from typing import Any
import unicodedata

import aiosqlite

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from i18n import DEFAULT_LANGUAGE, normalize_lang, t
from services.presence_calc import hm_to_minutes

VALID_TIMESHEET_STATUSES: tuple[str, ...] = (
    "present",
    "remote",
    "concediu",
    "medical",
    "absent",
    "day_off",
)
VALID_LEAVE_TYPES: tuple[str, ...] = ("concediu", "medical", "remote", "absent")
VALID_DAY_SCOPES: tuple[str, ...] = ("full", "partial", "rest_of_day")
VALID_EXIT_REASONS: tuple[str, ...] = ("business", "personal")
VALID_AFTER_EXIT_MODES: tuple[str, ...] = ("return", "remote_rest", "absent_rest")
VALID_ARRIVAL_MODES: tuple[str, ...] = ("exact", "range")
VALID_CHECKIN_STATUSES: tuple[str, ...] = ("auto", "on_time", "late")
VALID_ARRIVAL_MARKERS: tuple[str, ...] = ("self", "admin", "auto")
VALID_DEPARTURE_MARKERS: tuple[str, ...] = ("self", "admin", "auto")
VALID_AUTO_CLEAR_SCOPES: tuple[str, ...] = ("all", "selected")
DEFAULT_AUTO_CLEAR_ENABLED: bool = True
DEFAULT_AUTO_CLEAR_TIME: str = "22:00"
DEFAULT_AUTO_CLEAR_SCOPE: str = "all"


def _normalize_name_tokens(raw: str) -> list[str]:
    """Нормализует имя/фамилию в нижний регистр без диакритики для сопоставления дубликатов."""
    cleaned = str(raw or "").strip().lower().replace("ё", "е")
    decomposed = unicodedata.normalize("NFD", cleaned)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    tokens = re.findall(r"[^\W\d_]+", stripped, flags=re.UNICODE)
    return [tok for tok in tokens if len(tok) >= 2]


def normalize_arrival_hhmm(raw: str) -> str:
    """Нормализует время прихода ('9', '9.10', '09:10') в строгий формат 'HH:MM'."""
    cleaned = str(raw or "").strip().replace(".", ":")
    m = re.match(r"^(\d{1,2})(?::(\d{1,2}))?$", cleaned)
    if not m:
        raise ValueError(f"Invalid arrival time format: '{raw}' (expected HH:MM)")
    hh = int(m.group(1))
    mm = int(m.group(2)) if m.group(2) is not None else 0
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError(f"Invalid arrival time range: '{raw}'")
    return f"{hh:02d}:{mm:02d}"


class DomainError(ValueError):
    """Бизнес-ошибка с кодом локализации из i18n."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(t(code, DEFAULT_LANGUAGE))


ABSENCE_TYPE_LABELS: dict[str, str] = {
    "short_break": "Вышел на 15 мин",
    "personal": "Личные дела",
    "work_trip": "Выезд по работе",
    "lunch": "Обед",
    "late": "Опоздание",
}


@dataclass(frozen=True, slots=True)
class User:
    id: int
    telegram_id: int | None
    full_name: str
    role: str
    created_at: str
    language: str = DEFAULT_LANGUAGE
    registered_date: str | None = None
    department_key: str = ""
    position_key: str = ""
    auto_clear_time: str | None = None

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_linked(self) -> bool:
        return self.telegram_id is not None

    @property
    def start_date(self) -> str:
        if self.registered_date and len(self.registered_date) >= 10:
            return self.registered_date[:10]
        if self.created_at and len(self.created_at) >= 10:
            return self.created_at[:10]
        return ""


@dataclass(frozen=True, slots=True)
class WorkDay:
    id: int
    user_id: int
    work_date: str
    current_status: str
    current_mode: str | None
    first_start_time: str | None
    office_first_arrival: str | None
    end_time: str | None
    late_minutes: int
    had_office: bool
    had_remote: bool


@dataclass(frozen=True, slots=True)
class WorkSegment:
    id: int
    work_day_id: int
    user_id: int
    work_date: str
    mode: str
    start_time: str
    end_time: str | None
    duration_minutes: int | None
    comment: str


@dataclass(frozen=True, slots=True)
class Absence:
    id: int
    work_day_id: int
    user_id: int
    work_date: str
    absence_type: str
    reason: str
    expected_minutes: int | None
    during_mode: str | None
    start_time: str
    end_time: str | None
    duration_minutes: int | None
    is_lunch: bool
    reminded: bool


@dataclass(frozen=True, slots=True)
class OverdueAbsence:
    absence: Absence
    telegram_id: int
    full_name: str
    elapsed_minutes: int
    language: str = DEFAULT_LANGUAGE


@dataclass(frozen=True, slots=True)
class StartOfficeResult:
    work_day: WorkDay
    late_minutes: int
    closed_late_absence: Absence | None
    switched_from_remote: bool
    resumed: bool
    already_in_office: bool = False


@dataclass(frozen=True, slots=True)
class StartRemoteResult:
    work_day: WorkDay
    switched_from_office: bool
    resumed: bool
    closed_late_absence: Absence | None
    already_remote: bool = False


@dataclass(frozen=True, slots=True)
class LateNoticeResult:
    work_day: WorkDay
    absence: Absence


@dataclass(frozen=True, slots=True)
class StartAbsenceResult:
    work_day: WorkDay
    absence: Absence


@dataclass(frozen=True, slots=True)
class ReturnResult:
    work_day: WorkDay
    absence: Absence
    returned_mode: str


@dataclass(frozen=True, slots=True)
class FinishDayResult:
    work_day: WorkDay
    closed_absence: Absence | None
    closed_segment: WorkSegment | None


@dataclass(frozen=True, slots=True)
class OpenWorkDayInfo:
    work_day: WorkDay
    user: User
    open_absence: Absence | None


@dataclass(frozen=True, slots=True)
class DailyTimesheet:
    id: int
    user_id: int
    work_date: str
    status: str
    deducted_minutes: int
    worked_minutes_override: int | None
    note: str
    is_manual_override: bool
    updated_by_telegram_id: int | None
    updated_at: str
    arrival_mode: str | None = None
    arrival_time: str | None = None
    arrival_time_end: str | None = None
    arrival_marked_by: str | None = None
    arrival_marked_by_id: int | None = None
    departure_time: str | None = None
    departure_marked_by: str | None = None
    departure_marked_by_id: int | None = None
    checkin_status: str | None = None
    expected_arrival_time: str | None = None


@dataclass(frozen=True, slots=True)
class LeaveEvent:
    id: int
    user_id: int
    event_type: str
    start_date: str
    end_date: str
    comment: str
    created_by_telegram_id: int | None
    created_at: str
    day_scope: str = "full"  # full | partial | rest_of_day
    start_time: str | None = None  # HH:MM
    end_time: str | None = None  # HH:MM
    duration_minutes: int | None = None


@dataclass(frozen=True, slots=True)
class OfficeExit:
    id: int
    user_id: int
    work_date: str
    reason_type: str
    is_deductible: bool
    start_time: str
    end_time: str | None
    duration_minutes: int | None
    expected_minutes: int | None
    comment: str
    reminded: bool
    created_at: str
    returned_at: str | None = None
    will_return: bool = True
    after_exit_mode: str = "return"  # return | remote_rest | absent_rest


@dataclass(frozen=True, slots=True)
class ExtraHourEntry:
    id: int
    user_id: int
    work_date: str
    minutes: int
    start_time: str | None
    end_time: str | None
    comment: str
    created_by_telegram_id: int | None
    created_at: str


@dataclass(frozen=True, slots=True)
class CalendarNote:
    id: int
    user_id: int
    note_date: str
    text: str
    created_at: str


@dataclass(frozen=True, slots=True)
class OverdueOfficeExit:
    exit_event: OfficeExit
    telegram_id: int
    full_name: str
    elapsed_minutes: int
    language: str = DEFAULT_LANGUAGE


@dataclass(frozen=True, slots=True)
class PresenceSession:
    id: int
    user_id: int
    work_date: str
    start_time: str
    end_time: str | None
    start_marked_by: str
    end_marked_by: str | None
    note: str
    created_at: str


class Database:
    """Асинхронный слой доступа к локальной базе данных SQLite."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._conn: aiosqlite.Connection | None = None
        self._lock = asyncio.Lock()

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("База данных не инициализирована. Вызовите connect().")
        return self._conn

    async def connect(self) -> None:
        self.settings.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.settings.db_path, timeout=30.0)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON;")
        await self._conn.execute("PRAGMA journal_mode = WAL;")
        await self._init_schema()

    async def ping(self) -> bool:
        if self._conn is None:
            return False
        row = await self._fetchone("SELECT 1;")
        return row is not None

    async def _fetchone(
        self,
        sql: str,
        params: tuple[Any, ...] = (),
    ) -> aiosqlite.Row | None:
        async with self._lock:
            async with self.conn.execute(sql, params) as cur:
                return await cur.fetchone()

    async def _fetchall(
        self,
        sql: str,
        params: tuple[Any, ...] = (),
    ) -> list[aiosqlite.Row]:
        async with self._lock:
            async with self.conn.execute(sql, params) as cur:
                return list(await cur.fetchall())

    async def close(self) -> None:
        if self._conn is not None:
            async with self._lock:
                with contextlib.suppress(Exception):
                    await self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
                await self._conn.close()
                self._conn = None

    async def _init_schema(self) -> None:
        async with self._lock:
            await self.conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'employee',
                    created_at TEXT NOT NULL,
                    language TEXT NOT NULL DEFAULT 'ru',
                    registered_date TEXT,
                    department_key TEXT NOT NULL DEFAULT '',
                    position_key TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS work_days (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    current_status TEXT NOT NULL,
                    current_mode TEXT,
                    first_start_time TEXT,
                    office_first_arrival TEXT,
                    end_time TEXT,
                    late_minutes INTEGER NOT NULL DEFAULT 0,
                    had_office INTEGER NOT NULL DEFAULT 0,
                    had_remote INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(user_id, work_date)
                );

                CREATE TABLE IF NOT EXISTS work_segments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    work_day_id INTEGER NOT NULL REFERENCES work_days(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    duration_minutes INTEGER,
                    comment TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS absences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    work_day_id INTEGER NOT NULL REFERENCES work_days(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    absence_type TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    expected_minutes INTEGER,
                    during_mode TEXT,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    duration_minutes INTEGER,
                    is_lunch INTEGER NOT NULL DEFAULT 0,
                    reminded INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS daily_timesheets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'present',
                    deducted_minutes INTEGER NOT NULL DEFAULT 0,
                    worked_minutes_override INTEGER,
                    note TEXT NOT NULL DEFAULT '',
                    is_manual_override INTEGER NOT NULL DEFAULT 0,
                    updated_by_telegram_id INTEGER,
                    updated_at TEXT NOT NULL,
                    arrival_mode TEXT,
                    arrival_time TEXT,
                    arrival_time_end TEXT,
                    arrival_marked_by TEXT,
                    arrival_marked_by_id INTEGER,
                    departure_time TEXT,
                    departure_marked_by TEXT,
                    departure_marked_by_id INTEGER,
                    checkin_status TEXT,
                    expected_arrival_time TEXT,
                    UNIQUE(user_id, work_date)
                );

                CREATE TABLE IF NOT EXISTS leave_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    event_type TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    comment TEXT NOT NULL DEFAULT '',
                    created_by_telegram_id INTEGER,
                    created_at TEXT NOT NULL,
                    day_scope TEXT NOT NULL DEFAULT 'full',
                    start_time TEXT,
                    end_time TEXT,
                    duration_minutes INTEGER
                );

                CREATE TABLE IF NOT EXISTS office_exits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    reason_type TEXT NOT NULL,
                    is_deductible INTEGER NOT NULL DEFAULT 0,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    duration_minutes INTEGER,
                    expected_minutes INTEGER,
                    comment TEXT NOT NULL DEFAULT '',
                    reminded INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    returned_at TEXT,
                    will_return INTEGER NOT NULL DEFAULT 1,
                    after_exit_mode TEXT NOT NULL DEFAULT 'return'
                );

                CREATE TABLE IF NOT EXISTS extra_hours (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    minutes INTEGER NOT NULL,
                    start_time TEXT,
                    end_time TEXT,
                    comment TEXT NOT NULL DEFAULT '',
                    created_by_telegram_id INTEGER,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS calendar_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    note_date TEXT NOT NULL,
                    text TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_calendar_notes_user_date
                    ON calendar_notes(user_id, note_date);

                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS fsm_states (
                    key TEXT PRIMARY KEY,
                    state TEXT,
                    data TEXT NOT NULL DEFAULT '{}'
                );

                CREATE TABLE IF NOT EXISTS presence_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    start_marked_by TEXT NOT NULL DEFAULT 'self',
                    end_marked_by TEXT,
                    note TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS assistant_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    role TEXT NOT NULL,
                    text TEXT NOT NULL,
                    summary TEXT NOT NULL DEFAULT '',
                    action_taken TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_work_days_date
                    ON work_days(work_date);
                CREATE INDEX IF NOT EXISTS idx_work_days_user_status
                    ON work_days(user_id, current_status);
                CREATE INDEX IF NOT EXISTS idx_work_segments_day
                    ON work_segments(work_day_id);
                CREATE INDEX IF NOT EXISTS idx_work_segments_date
                    ON work_segments(work_date);
                CREATE INDEX IF NOT EXISTS idx_absences_day
                    ON absences(work_day_id);
                CREATE INDEX IF NOT EXISTS idx_absences_date
                    ON absences(work_date);
                CREATE INDEX IF NOT EXISTS idx_absences_open
                    ON absences(end_time, reminded);

                CREATE INDEX IF NOT EXISTS idx_daily_timesheets_date
                    ON daily_timesheets(work_date);
                CREATE INDEX IF NOT EXISTS idx_daily_timesheets_user_date
                    ON daily_timesheets(user_id, work_date);
                CREATE INDEX IF NOT EXISTS idx_leave_events_dates
                    ON leave_events(start_date, end_date);
                CREATE INDEX IF NOT EXISTS idx_leave_events_user
                    ON leave_events(user_id, start_date);
                CREATE INDEX IF NOT EXISTS idx_office_exits_user_date
                    ON office_exits(user_id, work_date);
                CREATE INDEX IF NOT EXISTS idx_office_exits_date
                    ON office_exits(work_date);
                CREATE INDEX IF NOT EXISTS idx_office_exits_open
                    ON office_exits(end_time, reminded);
                CREATE INDEX IF NOT EXISTS idx_presence_sessions_user_date
                    ON presence_sessions(user_id, work_date, id);
                CREATE INDEX IF NOT EXISTS idx_presence_sessions_date
                    ON presence_sessions(work_date);
                CREATE INDEX IF NOT EXISTS idx_assistant_messages_user
                    ON assistant_messages(user_id, id);
                CREATE INDEX IF NOT EXISTS idx_extra_hours_user_date
                    ON extra_hours(user_id, work_date);
                CREATE INDEX IF NOT EXISTS idx_extra_hours_date
                    ON extra_hours(work_date);

                CREATE TABLE IF NOT EXISTS daily_broadcast_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    work_date TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    sent_at TEXT NOT NULL,
                    UNIQUE(work_date, kind, user_id)
                );
                CREATE INDEX IF NOT EXISTS idx_daily_broadcast_date_kind
                    ON daily_broadcast_log(work_date, kind);

                CREATE TABLE IF NOT EXISTS extra_tracking_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    work_date TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    start_hm TEXT NOT NULL,
                    next_prompt_at TEXT NOT NULL,
                    prompts_sent INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'active',
                    ended_at TEXT,
                    saved_extra_id INTEGER,
                    UNIQUE(user_id, work_date)
                );
                CREATE INDEX IF NOT EXISTS idx_extra_sessions_active
                    ON extra_tracking_sessions(status, next_prompt_at);
                """
            )
            cursor = await self.conn.execute("PRAGMA table_info(users);")
            user_col_rows = await cursor.fetchall()
            await cursor.close()
            user_cols = {str(r["name"]): r for r in user_col_rows}
            if "language" not in user_cols:
                await self.conn.execute(
                    "ALTER TABLE users ADD COLUMN language TEXT NOT NULL DEFAULT 'ru';"
                )
            if "registered_date" not in user_cols:
                await self.conn.execute("ALTER TABLE users ADD COLUMN registered_date TEXT;")
            if "department_key" not in user_cols:
                await self.conn.execute(
                    "ALTER TABLE users ADD COLUMN department_key TEXT NOT NULL DEFAULT '';"
                )
            if "position_key" not in user_cols:
                await self.conn.execute(
                    "ALTER TABLE users ADD COLUMN position_key TEXT NOT NULL DEFAULT '';"
                )
            if "auto_clear_time" not in user_cols:
                await self.conn.execute(
                    "ALTER TABLE users ADD COLUMN auto_clear_time TEXT;"
                )

            # Миграция старых БД: снимаем NOT NULL с users.telegram_id для профилей, добавленных админом
            tg_col = user_cols.get("telegram_id")
            if tg_col is not None and int(tg_col["notnull"]) == 1:
                await self.conn.commit()
                await self.conn.execute("PRAGMA foreign_keys = OFF;")
                try:
                    await self.conn.execute(
                        """
                        CREATE TABLE users_new (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            telegram_id INTEGER UNIQUE,
                            full_name TEXT NOT NULL,
                            role TEXT NOT NULL DEFAULT 'employee',
                            created_at TEXT NOT NULL,
                            language TEXT NOT NULL DEFAULT 'ru',
                            registered_date TEXT,
                            department_key TEXT NOT NULL DEFAULT '',
                            position_key TEXT NOT NULL DEFAULT ''
                        );
                        """
                    )
                    await self.conn.execute(
                        """
                        INSERT INTO users_new (
                            id, telegram_id, full_name, role, created_at, language, registered_date,
                            department_key, position_key
                        )
                        SELECT
                            id, telegram_id, full_name, role, created_at, language,
                            COALESCE(registered_date, substr(created_at, 1, 10)),
                            COALESCE(department_key, ''),
                            COALESCE(position_key, '')
                        FROM users;
                        """
                    )
                    await self.conn.execute("DROP TABLE users;")
                    await self.conn.execute("ALTER TABLE users_new RENAME TO users;")
                    await self.conn.commit()
                finally:
                    await self.conn.execute("PRAGMA foreign_keys = ON;")

            await self.conn.execute(
                """
                UPDATE users
                SET registered_date = substr(created_at, 1, 10)
                WHERE registered_date IS NULL OR trim(registered_date) = ''
                """
            )

            ts_cursor = await self.conn.execute("PRAGMA table_info(daily_timesheets);")
            ts_cols = {str(r["name"]) for r in await ts_cursor.fetchall()}
            await ts_cursor.close()
            for col_name, col_type in (
                ("arrival_mode", "TEXT"),
                ("arrival_time", "TEXT"),
                ("arrival_time_end", "TEXT"),
                ("arrival_marked_by", "TEXT"),
                ("arrival_marked_by_id", "INTEGER"),
                ("departure_time", "TEXT"),
                ("departure_marked_by", "TEXT"),
                ("departure_marked_by_id", "INTEGER"),
                ("checkin_status", "TEXT"),
                ("expected_arrival_time", "TEXT"),
            ):
                if col_name not in ts_cols:
                    await self.conn.execute(
                        f"ALTER TABLE daily_timesheets ADD COLUMN {col_name} {col_type};"
                    )

            ex_cursor = await self.conn.execute("PRAGMA table_info(office_exits);")
            ex_cols = {str(r["name"]) for r in await ex_cursor.fetchall()}
            await ex_cursor.close()
            if "returned_at" not in ex_cols:
                await self.conn.execute(
                    "ALTER TABLE office_exits ADD COLUMN returned_at TEXT;"
                )
            if "will_return" not in ex_cols:
                await self.conn.execute(
                    "ALTER TABLE office_exits ADD COLUMN will_return INTEGER NOT NULL DEFAULT 1;"
                )
            if "after_exit_mode" not in ex_cols:
                await self.conn.execute(
                    "ALTER TABLE office_exits ADD COLUMN after_exit_mode TEXT NOT NULL DEFAULT 'return';"
                )

            lv_cursor = await self.conn.execute("PRAGMA table_info(leave_events);")
            lv_cols = {str(r["name"]) for r in await lv_cursor.fetchall()}
            await lv_cursor.close()
            if "day_scope" not in lv_cols:
                await self.conn.execute(
                    "ALTER TABLE leave_events ADD COLUMN day_scope TEXT NOT NULL DEFAULT 'full';"
                )
            if "start_time" not in lv_cols:
                await self.conn.execute(
                    "ALTER TABLE leave_events ADD COLUMN start_time TEXT;"
                )
            if "end_time" not in lv_cols:
                await self.conn.execute(
                    "ALTER TABLE leave_events ADD COLUMN end_time TEXT;"
                )
            if "duration_minutes" not in lv_cols:
                await self.conn.execute(
                    "ALTER TABLE leave_events ADD COLUMN duration_minutes INTEGER;"
                )
            mig_cur = await self.conn.execute(
                "SELECT value FROM app_settings WHERE key = 'daily_broadcasts_v1_migrated'"
            )
            mig_row = await mig_cur.fetchone()
            await mig_cur.close()
            if mig_row is None:
                pc_cur = await self.conn.execute(
                    "SELECT value FROM app_settings WHERE key = 'portal_customization'"
                )
                pc_row = await pc_cur.fetchone()
                await pc_cur.close()
                if pc_row is not None and pc_row["value"]:
                    try:
                        parsed_pc = json.loads(str(pc_row["value"]))
                        if isinstance(parsed_pc, dict):
                            parsed_pc["morning_reminder_enabled"] = True
                            parsed_pc["evening_reminder_enabled"] = True
                            parsed_pc["require_exit_comment"] = True
                            await self.conn.execute(
                                """
                                INSERT INTO app_settings (key, value) VALUES ('portal_customization', ?)
                                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                                """,
                                (json.dumps(parsed_pc, ensure_ascii=False),),
                            )
                    except Exception:
                        pass
                await self.conn.execute(
                    """
                    INSERT INTO app_settings (key, value) VALUES ('daily_broadcasts_v1_migrated', '1')
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value
                    """
                )
            await self.conn.commit()

    # ------------------------------------------------------------------
    # Row mappers
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_user(row: aiosqlite.Row) -> User:
        keys = row.keys()
        raw_lang = row["language"] if "language" in keys else DEFAULT_LANGUAGE
        raw_tg = row["telegram_id"]
        raw_reg = row["registered_date"] if "registered_date" in keys else None
        dept_key = str(row["department_key"] or "") if "department_key" in keys else ""
        pos_key = str(row["position_key"] or "") if "position_key" in keys else ""
        raw_ac = row["auto_clear_time"] if "auto_clear_time" in keys else None
        ac_time = str(raw_ac).strip() if raw_ac and str(raw_ac).strip() else None
        return User(
            id=int(row["id"]),
            telegram_id=int(raw_tg) if raw_tg is not None else None,
            full_name=str(row["full_name"]),
            role=str(row["role"]),
            created_at=str(row["created_at"]),
            language=normalize_lang(raw_lang),
            registered_date=str(raw_reg)[:10] if raw_reg else None,
            department_key=dept_key,
            position_key=pos_key,
            auto_clear_time=ac_time,
        )

    @staticmethod
    def _row_to_work_day(row: aiosqlite.Row) -> WorkDay:
        return WorkDay(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            current_status=str(row["current_status"]),
            current_mode=row["current_mode"],
            first_start_time=row["first_start_time"],
            office_first_arrival=row["office_first_arrival"],
            end_time=row["end_time"],
            late_minutes=int(row["late_minutes"]),
            had_office=bool(row["had_office"]),
            had_remote=bool(row["had_remote"]),
        )

    @staticmethod
    def _row_to_segment(row: aiosqlite.Row) -> WorkSegment:
        return WorkSegment(
            id=int(row["id"]),
            work_day_id=int(row["work_day_id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            mode=str(row["mode"]),
            start_time=str(row["start_time"]),
            end_time=row["end_time"],
            duration_minutes=(
                int(row["duration_minutes"])
                if row["duration_minutes"] is not None
                else None
            ),
            comment=str(row["comment"] or ""),
        )

    @staticmethod
    def _row_to_absence(row: aiosqlite.Row) -> Absence:
        return Absence(
            id=int(row["id"]),
            work_day_id=int(row["work_day_id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            absence_type=str(row["absence_type"]),
            reason=str(row["reason"]),
            expected_minutes=(
                int(row["expected_minutes"])
                if row["expected_minutes"] is not None
                else None
            ),
            during_mode=row["during_mode"],
            start_time=str(row["start_time"]),
            end_time=row["end_time"],
            duration_minutes=(
                int(row["duration_minutes"])
                if row["duration_minutes"] is not None
                else None
            ),
            is_lunch=bool(row["is_lunch"]),
            reminded=bool(row["reminded"]),
        )

    # ------------------------------------------------------------------
    # Users CRUD
    # ------------------------------------------------------------------

    async def get_user_by_telegram_id(self, telegram_id: int) -> User | None:
        row = await self._fetchone(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        return self._row_to_user(row) if row else None

    async def get_user_by_id(self, user_id: int) -> User | None:
        row = await self._fetchone(
            "SELECT * FROM users WHERE id = ?",
            (user_id,),
        )
        return self._row_to_user(row) if row else None

    async def list_users(self) -> list[User]:
        rows = await self._fetchall(
            "SELECT * FROM users ORDER BY full_name COLLATE NOCASE ASC"
        )
        return [self._row_to_user(r) for r in rows]

    async def register_user(
        self,
        telegram_id: int,
        full_name: str,
        *,
        language: str = DEFAULT_LANGUAGE,
        registered_date: str | None = None,
        department_key: str = "",
        position_key: str = "",
    ) -> User:
        role = "admin" if self.settings.is_admin_id(telegram_id) else "employee"
        now_dt = self.settings.now()
        created_at = now_dt.isoformat()
        reg_date = (
            date.fromisoformat(registered_date).isoformat()
            if registered_date
            else now_dt.date().isoformat()
        )
        lang_code = normalize_lang(language)
        d_key = str(department_key or "").strip().lower()
        p_key = str(position_key or "").strip().lower()
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO users (
                    telegram_id, full_name, role, created_at, language, registered_date,
                    department_key, position_key
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    full_name = excluded.full_name,
                    role = excluded.role,
                    language = excluded.language,
                    department_key = CASE WHEN excluded.department_key != '' THEN excluded.department_key ELSE users.department_key END,
                    position_key = CASE WHEN excluded.position_key != '' THEN excluded.position_key ELSE users.position_key END
                """,
                (telegram_id, full_name.strip(), role, created_at, lang_code, reg_date, d_key, p_key),
            )
            await self.conn.commit()
        user = await self.get_user_by_telegram_id(telegram_id)
        assert user is not None
        return user

    async def admin_create_user(
        self,
        full_name: str,
        *,
        language: str = DEFAULT_LANGUAGE,
        registered_date: str | None = None,
        department_key: str = "",
        position_key: str = "",
    ) -> User:
        """Создаёт профиль сотрудника администратором до его входа в Telegram-бот."""
        cleaned_name = " ".join(str(full_name or "").split())
        if len(cleaned_name) < 2:
            raise ValueError("Invalid full name")
        now_dt = self.settings.now()
        reg_date = (
            date.fromisoformat(registered_date).isoformat()
            if registered_date
            else now_dt.date().isoformat()
        )
        created_at = now_dt.isoformat()
        lang_code = normalize_lang(language)
        d_key = str(department_key or "").strip().lower()
        p_key = str(position_key or "").strip().lower()
        async with self._lock:
            cur = await self.conn.execute(
                """
                INSERT INTO users (
                    telegram_id, full_name, role, created_at, language, registered_date,
                    department_key, position_key
                )
                VALUES (NULL, ?, 'employee', ?, ?, ?, ?, ?)
                """,
                (cleaned_name, created_at, lang_code, reg_date, d_key, p_key),
            )
            new_id = int(cur.lastrowid)
            await self.conn.commit()
        user = await self.get_user_by_id(new_id)
        assert user is not None
        return user

    async def find_matching_unlinked_users(
        self,
        full_name: str,
        *,
        limit: int = 5,
    ) -> list[User]:
        """
        Ищет непривязанные (добавленные админом) профили с совпадающим именем или фамилией.
        Возвращает кандидатов, отсортированных по точности совпадения (полное -> частичное).
        """
        in_tokens = _normalize_name_tokens(full_name)
        if not in_tokens:
            return []
        in_set = set(in_tokens)

        cur = await self.conn.execute(
            """
            SELECT * FROM users
            WHERE telegram_id IS NULL AND role != 'admin'
            ORDER BY id ASC
            """
        )
        rows = await cur.fetchall()

        scored: list[tuple[int, int, User]] = []
        for row in rows:
            u = self._row_to_user(row)
            cand_tokens = _normalize_name_tokens(u.full_name)
            if not cand_tokens:
                continue
            cand_set = set(cand_tokens)
            overlap = len(in_set & cand_set)
            if overlap == 0:
                continue
            if in_set == cand_set:
                score = 3
            elif overlap >= 2:
                score = 2
            else:
                score = 1
            scored.append((score, -u.id, u))

        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [item[2] for item in scored[:limit]]

    async def claim_unlinked_user(
        self,
        user_id: int,
        telegram_id: int,
        *,
        language: str | None = None,
        department_key: str | None = None,
        position_key: str | None = None,
    ) -> User | None:
        """
        Привязывает Telegram-аккаунт сотрудника к заранее созданному администратором профилю.
        Сохраняет имя, registered_date и всю историю табелей/отпусков профиля.
        """
        role = "admin" if self.settings.is_admin_id(telegram_id) else "employee"
        async with self._lock:
            existing_tg = await self.conn.execute(
                "SELECT id FROM users WHERE telegram_id = ?",
                (telegram_id,),
            )
            if await existing_tg.fetchone() is not None:
                return None

            cur = await self.conn.execute(
                "SELECT * FROM users WHERE id = ? AND telegram_id IS NULL AND role != 'admin'",
                (user_id,),
            )
            row = await cur.fetchone()
            if row is None:
                return None

            lang_code = normalize_lang(language) if language else normalize_lang(row["language"])
            cur_dept = str(row["department_key"] or "") if "department_key" in row.keys() else ""
            cur_pos = str(row["position_key"] or "") if "position_key" in row.keys() else ""
            eff_dept = str(department_key or "").strip().lower() or cur_dept
            eff_pos = str(position_key or "").strip().lower() or cur_pos
            await self.conn.execute(
                """
                UPDATE users
                SET telegram_id = ?, role = ?, language = ?, department_key = ?, position_key = ?
                WHERE id = ? AND telegram_id IS NULL
                """,
                (telegram_id, role, lang_code, eff_dept, eff_pos, user_id),
            )
            await self.conn.commit()
        return await self.get_user_by_id(user_id)

    async def sync_user_role(self, user: User) -> User:
        if user.telegram_id is None:
            return user
        expected_role = "admin" if self.settings.is_admin_id(user.telegram_id) else "employee"
        if user.role == expected_role:
            return user
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET role = ? WHERE id = ?",
                (expected_role, user.id),
            )
            await self.conn.commit()
        updated = await self.get_user_by_id(user.id)
        assert updated is not None
        return updated

    async def sync_all_admin_roles(self) -> int:
        """Синхронизирует роли всех привязанных пользователей с текущим списком settings.admin_ids."""
        changed = 0
        async with self._lock:
            cur = await self.conn.execute(
                "SELECT id, telegram_id, role FROM users WHERE telegram_id IS NOT NULL"
            )
            rows = await cur.fetchall()
            for row in rows:
                expected_role = (
                    "admin" if self.settings.is_admin_id(int(row["telegram_id"])) else "employee"
                )
                if row["role"] != expected_role:
                    await self.conn.execute(
                        "UPDATE users SET role = ? WHERE id = ?",
                        (expected_role, int(row["id"])),
                    )
                    changed += 1
            if changed:
                await self.conn.commit()
        return changed

    async def update_user_full_name(self, user_id: int, new_full_name: str) -> User | None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET full_name = ? WHERE id = ?",
                (new_full_name.strip(), user_id),
            )
            await self.conn.commit()
        return await self.get_user_by_id(user_id)

    async def update_user_name(self, user_id: int, new_full_name: str) -> User | None:
        return await self.update_user_full_name(user_id, new_full_name)

    async def update_user_registered_date(
        self,
        user_id: int,
        registered_date: str,
    ) -> User | None:
        reg_iso = date.fromisoformat(registered_date).isoformat()
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET registered_date = ? WHERE id = ?",
                (reg_iso, user_id),
            )
            await self.conn.commit()
        return await self.get_user_by_id(user_id)

    async def update_user_language(self, user_id: int, language: str) -> User | None:
        lang_code = normalize_lang(language)
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET language = ? WHERE id = ?",
                (lang_code, user_id),
            )
            await self.conn.commit()
        return await self.get_user_by_id(user_id)

    async def update_user_org(
        self,
        user_id: int,
        department_key: str,
        position_key: str,
    ) -> User | None:
        """Обновляет департамент и должность сотрудника (например, при переводе HR-админом)."""
        d_key = str(department_key or "").strip().lower()
        p_key = str(position_key or "").strip().lower()
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET department_key = ?, position_key = ? WHERE id = ?",
                (d_key, p_key, user_id),
            )
            await self.conn.commit()
        return await self.get_user_by_id(user_id)

    async def get_org_catalog(self) -> list[dict[str, Any]]:
        """Возвращает актуальный каталог департаментов и должностей (базовые + env + БД)."""
        from org_structure import build_org_catalog

        db_custom_json = await self.get_app_setting("custom_org_catalog")
        return build_org_catalog(
            env_extra_json=getattr(self.settings, "extra_departments_json", ""),
            db_custom_json=db_custom_json,
        )

    async def add_custom_org_department(
        self,
        *,
        key: str = "",
        name_ru: str,
        name_ro: str,
        name_en: str = "",
        positions: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Добавляет или расширяет отдел/должности (например, Stagiari / Стажёры) в app_settings."""
        from org_structure import parse_extra_departments_json, slugify_org_key

        clean_ru = " ".join(str(name_ru or "").split())[:120]
        clean_ro = " ".join(str(name_ro or "").split())[:120]
        clean_en = " ".join(str(name_en or clean_ro or clean_ru).split())[:120]
        if not clean_ru and not clean_ro:
            raise ValueError("Department name is required")
        if not clean_ru:
            clean_ru = clean_ro
        if not clean_ro:
            clean_ro = clean_ru

        dept_key = slugify_org_key(key or clean_ro or clean_ru, fallback="dept")
        norm_positions: list[dict[str, Any]] = []
        for p in positions:
            if isinstance(p, str):
                lbl = " ".join(p.split())[:120]
                if lbl:
                    norm_positions.append(
                        {
                            "key": slugify_org_key(lbl, fallback="role"),
                            "names": {"ru": lbl, "ro": lbl, "en": lbl},
                        }
                    )
            elif isinstance(p, dict):
                p_ru = " ".join(str(p.get("name_ru") or p.get("name") or p.get("name_ro") or "").split())[:120]
                p_ro = " ".join(str(p.get("name_ro") or p.get("name") or p.get("name_ru") or "").split())[:120]
                p_en = " ".join(str(p.get("name_en") or p_ro or p_ru).split())[:120]
                if p_ru or p_ro:
                    norm_positions.append(
                        {
                            "key": slugify_org_key(str(p.get("key") or p_en or p_ro or p_ru), fallback="role"),
                            "names": {"ru": p_ru or p_ro, "ro": p_ro or p_ru, "en": p_en or p_ro or p_ru},
                        }
                    )
        if not norm_positions:
            raise ValueError("At least one position is required")

        raw_existing = await self.get_app_setting("custom_org_catalog")
        existing = parse_extra_departments_json(raw_existing)
        found = False
        for item in existing:
            if item["key"] == dept_key:
                item["names"] = {"ru": clean_ru, "ro": clean_ro, "en": clean_en}
                item["short_names"] = {"ru": clean_ru, "ro": clean_ro, "en": clean_en}
                pos_keys = {p["key"] for p in item["positions"]}
                for np in norm_positions:
                    if np["key"] not in pos_keys:
                        item["positions"].append(np)
                        pos_keys.add(np["key"])
                found = True
                break
        if not found:
            existing.append(
                {
                    "key": dept_key,
                    "names": {"ru": clean_ru, "ro": clean_ro, "en": clean_en},
                    "short_names": {"ru": clean_ru, "ro": clean_ro, "en": clean_en},
                    "positions": norm_positions,
                }
            )
        await self.set_app_setting("custom_org_catalog", json.dumps(existing, ensure_ascii=False))
        return await self.get_org_catalog()

    async def add_position_to_org_department(
        self,
        *,
        department_key: str,
        name_ru: str,
        name_ro: str = "",
        name_en: str = "",
    ) -> list[dict[str, Any]]:
        """Быстро добавляет должность в любой существующий отдел (базовый или пользовательский)."""
        from org_structure import parse_extra_departments_json, slugify_org_key

        d_key = str(department_key or "").strip().lower()
        clean_ru = " ".join(str(name_ru or "").split())[:120]
        clean_ro = " ".join(str(name_ro or clean_ru).split())[:120]
        clean_en = " ".join(str(name_en or clean_ro or clean_ru).split())[:120]
        if not d_key or (not clean_ru and not clean_ro):
            raise ValueError("Department key and position name are required")
        if not clean_ru:
            clean_ru = clean_ro

        catalog = await self.get_org_catalog()
        target_dept = next((d for d in catalog if d["key"] == d_key), None)
        if target_dept is None:
            raise ValueError("Department not found")

        pos_entry = {
            "key": slugify_org_key(clean_en or clean_ro or clean_ru, fallback="role"),
            "names": {"ru": clean_ru, "ro": clean_ro, "en": clean_en},
        }

        raw_existing = await self.get_app_setting("custom_org_catalog")
        existing = parse_extra_departments_json(raw_existing)
        found = False
        for item in existing:
            if item["key"] == d_key:
                if not any(p["key"] == pos_entry["key"] for p in item["positions"]):
                    item["positions"].append(pos_entry)
                found = True
                break
        if not found:
            existing.append(
                {
                    "key": d_key,
                    "names": dict(target_dept["names"]),
                    "short_names": dict(target_dept["short_names"]),
                    "positions": [pos_entry],
                }
            )
        await self.set_app_setting("custom_org_catalog", json.dumps(existing, ensure_ascii=False))
        return await self.get_org_catalog()

    async def delete_custom_org_department(self, department_key: str) -> list[dict[str, Any]]:
        """Удаляет пользовательский отдел из custom_org_catalog (базовые отделы остаются нетронутыми)."""
        from org_structure import DEFAULT_ORG_DEPARTMENTS, parse_extra_departments_json

        d_key = str(department_key or "").strip().lower()
        default_keys = {d["key"] for d in DEFAULT_ORG_DEPARTMENTS}
        if not d_key or d_key in default_keys:
            raise ValueError("Cannot delete default department")

        raw_existing = await self.get_app_setting("custom_org_catalog")
        existing = parse_extra_departments_json(raw_existing)
        filtered = [item for item in existing if item["key"] != d_key]
        await self.set_app_setting("custom_org_catalog", json.dumps(filtered, ensure_ascii=False))
        return await self.get_org_catalog()

    async def get_portal_customization(self) -> dict[str, Any]:
        """Возвращает расширенные настройки кастомизации HR-портала и правил учёта."""
        defaults: dict[str, Any] = {
            # Branding & theme
            "company_name": getattr(self.settings, "company_name", "Crowe Portal") or "Crowe Portal",
            "portal_subtitle": "HR · Учёт рабочего времени",
            "sidebar_accent": "navy",        # navy | royal | slate | cobalt | indigo
            "brand_accent": "gold",          # gold | emerald | sky | coral
            "default_theme": "light",        # light | dark
            "default_lang": "ru",            # ru | ro | en
            # Table & UI
            "table_density": "comfortable",  # comfortable | compact | spacious
            "default_sort": "name",          # name | dept | status | hours
            "show_kpi_strip": True,
            "show_avatars": True,
            "show_dept_col": True,
            "show_exits_col": True,
            "show_partial_col": True,
            "show_extra_col": True,
            "highlight_late": True,
            # Work schedule & rules
            "work_start": self.settings.work_start_str,
            "work_end": self.settings.work_end_str,
            "work_hours": float(self.settings.standard_work_hours),
            "lunch_free_minutes": int(getattr(self.settings, "lunch_free_minutes", 30) or 30),
            "late_grace_minutes": int(getattr(self.settings, "reminder_grace_minutes", 10) or 10),
            "work_days": [1, 2, 3, 4, 5],
            "hours_rounding": "exact",       # exact | 15m | 30m
            # Policies & notifications
            "allow_partial_day": True,
            "allow_remote_rest": True,
            "allow_extra_hours": True,
            "require_exit_comment": True,
            "enable_calendar_notes": True,
            "morning_reminder_enabled": True,
            "morning_reminder_time": self.settings.work_start_str,
            "evening_reminder_enabled": True,
            "evening_reminder_time": self.settings.work_end_str,
            # Reports, PDF & Print
            "report_default_format": "detailed",  # brief | detailed
            "report_lang": "auto",                # auto | ru | ro | en
            "pdf_orientation": "landscape",       # landscape | portrait
            "report_include_extra": True,
            "report_include_signatures": True,
            "report_signer_hr": "HR Manager",
            "report_signer_director": "Managing Partner",
        }
        raw = await self.get_app_setting("portal_customization")
        if raw:
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, dict):
                    defaults = self._merge_portal_customization(defaults, parsed)
            except Exception:
                pass
        return defaults

    @staticmethod
    def _merge_portal_customization(base: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
        out = dict(base)

        def _clean_str(val: Any, max_len: int) -> str | None:
            if not isinstance(val, str):
                return None
            cleaned = " ".join(val.split())[:max_len]
            return cleaned if cleaned else None

        def _clean_hm(val: Any) -> str | None:
            if not isinstance(val, str):
                return None
            s = val.strip()
            if len(s) == 5 and s[2] == ":" and s[:2].isdigit() and s[3:].isdigit():
                hh, mm = int(s[:2]), int(s[3:])
                if 0 <= hh <= 23 and 0 <= mm <= 59:
                    return f"{hh:02d}:{mm:02d}"
            return None

        # Aliases from frontend or older payloads
        normalized = dict(updates)
        if "show_extra_column" in normalized and "show_extra_col" not in normalized:
            normalized["show_extra_col"] = normalized["show_extra_column"]
        if "show_partial_column" in normalized and "show_partial_col" not in normalized:
            normalized["show_partial_col"] = normalized["show_partial_column"]
        if "standard_work_hours" in normalized and "work_hours" not in normalized:
            normalized["work_hours"] = normalized["standard_work_hours"]

        for str_key, limit in (
            ("company_name", 60),
            ("portal_subtitle", 90),
            ("report_signer_hr", 80),
            ("report_signer_director", 80),
        ):
            v = _clean_str(normalized.get(str_key), limit)
            if v is not None:
                out[str_key] = v

        enums: dict[str, tuple[str, ...]] = {
            "sidebar_accent": ("navy", "royal", "slate", "cobalt", "indigo"),
            "brand_accent": ("gold", "emerald", "sky", "coral"),
            "default_theme": ("light", "dark"),
            "default_lang": ("ru", "ro", "en"),
            "table_density": ("comfortable", "compact", "spacious"),
            "default_sort": ("name", "dept", "status", "hours"),
            "hours_rounding": ("exact", "15m", "30m"),
            "report_default_format": ("brief", "detailed"),
            "report_lang": ("auto", "ru", "ro", "en"),
            "pdf_orientation": ("landscape", "portrait"),
        }
        for ek, allowed in enums.items():
            if normalized.get(ek) in allowed:
                out[ek] = normalized[ek]

        bool_keys = (
            "show_kpi_strip",
            "show_avatars",
            "show_dept_col",
            "show_exits_col",
            "show_partial_col",
            "show_extra_col",
            "highlight_late",
            "allow_partial_day",
            "allow_remote_rest",
            "allow_extra_hours",
            "require_exit_comment",
            "enable_calendar_notes",
            "morning_reminder_enabled",
            "evening_reminder_enabled",
            "report_include_extra",
            "report_include_signatures",
        )
        for bk in bool_keys:
            if isinstance(normalized.get(bk), bool):
                out[bk] = normalized[bk]

        for tk in ("work_start", "work_end", "morning_reminder_time", "evening_reminder_time"):
            hm = _clean_hm(normalized.get(tk))
            if hm is not None:
                out[tk] = hm

        if normalized.get("work_hours") is not None:
            try:
                wh = float(normalized["work_hours"])
                if 1.0 <= wh <= 16.0:
                    out["work_hours"] = round(wh, 2)
            except (TypeError, ValueError):
                pass

        for int_key, lo, hi in (("lunch_free_minutes", 0, 180), ("late_grace_minutes", 0, 120)):
            if normalized.get(int_key) is not None:
                try:
                    iv = int(normalized[int_key])
                    if lo <= iv <= hi:
                        out[int_key] = iv
                except (TypeError, ValueError):
                    pass

        if isinstance(normalized.get("work_days"), list):
            days = sorted({int(x) for x in normalized["work_days"] if isinstance(x, int) and 1 <= x <= 7})
            if days:
                out["work_days"] = days

        return out

    async def save_portal_customization(self, updates: dict[str, Any]) -> dict[str, Any]:
        """Сохраняет валидированные расширенные настройки кастомизации портала в app_settings."""
        current = await self.get_portal_customization()
        merged = self._merge_portal_customization(current, updates if isinstance(updates, dict) else {})
        await self.set_app_setting("portal_customization", json.dumps(merged, ensure_ascii=False))
        return merged

    async def set_user_auto_clear_time(
        self,
        user_id: int,
        auto_clear_time: str | None,
    ) -> User | None:
        """Устанавливает индивидуальное время авто-сброса (раньше/позже общего) или сбрасывает на общее (None)."""
        cleaned = str(auto_clear_time or "").strip()
        norm_val: str | None = None
        if cleaned:
            norm_val = normalize_arrival_hhmm(cleaned)
        async with self._lock:
            cursor = await self.conn.execute(
                "UPDATE users SET auto_clear_time = ? WHERE id = ?",
                (norm_val, user_id),
            )
            await self.conn.commit()
            if cursor.rowcount <= 0:
                return None
        return await self.get_user_by_id(user_id)

    async def delete_user(self, user_id: int) -> bool:
        """
        Полностью удаляет учётную запись сотрудника и сбрасывает его FSM-состояние в Telegram,
        чтобы при повторном входе он обязан был пройти регистрацию заново.
        """
        target = await self.get_user_by_id(user_id)
        if target is None:
            return False
        async with self._lock:
            cursor = await self.conn.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,),
            )
            if target.telegram_id is not None:
                tg_str = str(target.telegram_id)
                await self.conn.execute(
                    "DELETE FROM fsm_states WHERE key LIKE ? OR key LIKE ?",
                    (f"%:{tg_str}:%", f"%:{tg_str}"),
                )
            await self.conn.commit()
            return cursor.rowcount > 0

    async def get_custom_auto_clear_ran_ids(self, work_date: str) -> set[int]:
        raw = await self.get_app_setting("auto_clear_custom_runs")
        if not raw:
            return set()
        try:
            data = json.loads(raw)
        except Exception:
            return set()
        if not isinstance(data, dict) or data.get("date") != work_date:
            return set()
        ids = data.get("user_ids") or []
        return {int(x) for x in ids if isinstance(x, (int, str)) and str(x).isdigit()}

    async def mark_custom_auto_clear_ran(self, work_date: str, user_ids: list[int] | set[int]) -> None:
        existing = await self.get_custom_auto_clear_ran_ids(work_date)
        merged = sorted(existing | {int(uid) for uid in user_ids if int(uid) > 0})
        await self.set_app_setting(
            "auto_clear_custom_runs",
            json.dumps({"date": work_date, "user_ids": merged}),
        )

    # ------------------------------------------------------------------
    # Daily workday broadcasts & hourly Extra tracking sessions
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_extra_session(row: aiosqlite.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "user_id": int(row["user_id"]),
            "work_date": str(row["work_date"]),
            "started_at": str(row["started_at"]),
            "start_hm": str(row["start_hm"]),
            "next_prompt_at": str(row["next_prompt_at"]),
            "prompts_sent": int(row["prompts_sent"] or 0),
            "status": str(row["status"]),
            "ended_at": str(row["ended_at"]) if row["ended_at"] else None,
            "saved_extra_id": int(row["saved_extra_id"]) if row["saved_extra_id"] is not None else None,
        }

    async def get_daily_broadcast_sent_user_ids(self, work_date: str, kind: str) -> set[int]:
        cur = await self.conn.execute(
            "SELECT user_id FROM daily_broadcast_log WHERE work_date = ? AND kind = ?",
            (work_date, kind),
        )
        rows = await cur.fetchall()
        await cur.close()
        return {int(r["user_id"]) for r in rows}

    async def mark_daily_broadcast_sent(
        self,
        work_date: str,
        kind: str,
        user_id: int,
        sent_at: str,
    ) -> None:
        async with self._lock:
            await self.conn.execute(
                """
                INSERT OR IGNORE INTO daily_broadcast_log (work_date, kind, user_id, sent_at)
                VALUES (?, ?, ?, ?)
                """,
                (work_date, kind, int(user_id), sent_at),
            )
            await self.conn.commit()

    async def start_extra_tracking_session(
        self,
        user_id: int,
        work_date: str,
        *,
        started_at: datetime,
        start_hm: str,
        next_prompt_at: datetime,
    ) -> dict[str, Any]:
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO extra_tracking_sessions (
                    user_id, work_date, started_at, start_hm, next_prompt_at,
                    prompts_sent, status, ended_at, saved_extra_id
                )
                VALUES (?, ?, ?, ?, ?, 0, 'active', NULL, NULL)
                ON CONFLICT(user_id, work_date) DO UPDATE SET
                    started_at = excluded.started_at,
                    start_hm = excluded.start_hm,
                    next_prompt_at = excluded.next_prompt_at,
                    prompts_sent = 0,
                    status = 'active',
                    ended_at = NULL,
                    saved_extra_id = NULL
                """,
                (int(user_id), work_date, started_at.isoformat(), start_hm, next_prompt_at.isoformat()),
            )
            await self.conn.commit()
            cur = await self.conn.execute(
                "SELECT * FROM extra_tracking_sessions WHERE user_id = ? AND work_date = ?",
                (int(user_id), work_date),
            )
            row = await cur.fetchone()
            await cur.close()
            assert row is not None
            return self._row_to_extra_session(row)

    async def get_extra_tracking_session(
        self,
        user_id: int,
        work_date: str,
    ) -> dict[str, Any] | None:
        cur = await self.conn.execute(
            "SELECT * FROM extra_tracking_sessions WHERE user_id = ? AND work_date = ?",
            (int(user_id), work_date),
        )
        row = await cur.fetchone()
        await cur.close()
        return self._row_to_extra_session(row) if row is not None else None

    async def get_due_extra_tracking_sessions(self, now_iso: str) -> list[dict[str, Any]]:
        cur = await self.conn.execute(
            """
            SELECT s.*, u.telegram_id, u.full_name, u.language
            FROM extra_tracking_sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.status = 'active'
              AND u.telegram_id IS NOT NULL
              AND s.next_prompt_at <= ?
            ORDER BY s.next_prompt_at ASC
            """,
            (now_iso,),
        )
        rows = await cur.fetchall()
        await cur.close()
        out: list[dict[str, Any]] = []
        for row in rows:
            item = self._row_to_extra_session(row)
            item["telegram_id"] = int(row["telegram_id"])
            item["full_name"] = str(row["full_name"])
            item["language"] = normalize_lang(row["language"])
            out.append(item)
        return out

    async def advance_extra_tracking_session(
        self,
        session_id: int,
        *,
        next_prompt_at: datetime,
    ) -> None:
        async with self._lock:
            await self.conn.execute(
                """
                UPDATE extra_tracking_sessions
                SET prompts_sent = prompts_sent + 1, next_prompt_at = ?
                WHERE id = ?
                """,
                (next_prompt_at.isoformat(), int(session_id)),
            )
            await self.conn.commit()

    async def reschedule_extra_tracking_session(
        self,
        user_id: int,
        work_date: str,
        *,
        next_prompt_at: datetime,
    ) -> dict[str, Any] | None:
        async with self._lock:
            cur = await self.conn.execute(
                """
                UPDATE extra_tracking_sessions
                SET status = 'active', next_prompt_at = ?, ended_at = NULL
                WHERE user_id = ? AND work_date = ?
                """,
                (next_prompt_at.isoformat(), int(user_id), work_date),
            )
            await self.conn.commit()
            if cur.rowcount <= 0:
                return None
            sel = await self.conn.execute(
                "SELECT * FROM extra_tracking_sessions WHERE user_id = ? AND work_date = ?",
                (int(user_id), work_date),
            )
            row = await sel.fetchone()
            await sel.close()
            return self._row_to_extra_session(row) if row is not None else None

    async def set_extra_tracking_status(
        self,
        user_id: int,
        work_date: str,
        *,
        status: str,
        ended_at: datetime | None = None,
        saved_extra_id: int | None = None,
    ) -> dict[str, Any] | None:
        async with self._lock:
            await self.conn.execute(
                """
                UPDATE extra_tracking_sessions
                SET status = ?,
                    ended_at = COALESCE(?, ended_at),
                    saved_extra_id = COALESCE(?, saved_extra_id)
                WHERE user_id = ? AND work_date = ?
                """,
                (
                    status,
                    ended_at.isoformat() if ended_at is not None else None,
                    saved_extra_id,
                    int(user_id),
                    work_date,
                ),
            )
            await self.conn.commit()
            sel = await self.conn.execute(
                "SELECT * FROM extra_tracking_sessions WHERE user_id = ? AND work_date = ?",
                (int(user_id), work_date),
            )
            row = await sel.fetchone()
            await sel.close()
            return self._row_to_extra_session(row) if row is not None else None

    async def close_active_extra_sessions_for_users(
        self,
        user_ids: set[int] | list[int],
        work_date: str,
        *,
        ended_at: datetime,
        status: str = "auto_closed",
    ) -> int:
        ids = [int(uid) for uid in user_ids if int(uid) > 0]
        if not ids:
            return 0
        placeholders = ",".join("?" for _ in ids)
        async with self._lock:
            cur = await self.conn.execute(
                f"""
                UPDATE extra_tracking_sessions
                SET status = ?, ended_at = ?
                WHERE work_date = ?
                  AND status IN ('active', 'finishing')
                  AND user_id IN ({placeholders})
                """,
                (status, ended_at.isoformat(), work_date, *ids),
            )
            await self.conn.commit()
            return int(cur.rowcount or 0)

    # ------------------------------------------------------------------
    # Queries for work days, segments, absences
    # ------------------------------------------------------------------

    async def get_work_day(self, user_id: int, work_date: str) -> WorkDay | None:
        cursor = await self.conn.execute(
            "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
            (user_id, work_date),
        )
        row = await cursor.fetchone()
        return self._row_to_work_day(row) if row else None

    async def get_work_day_by_id(self, work_day_id: int) -> WorkDay | None:
        cursor = await self.conn.execute(
            "SELECT * FROM work_days WHERE id = ?",
            (work_day_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_work_day(row) if row else None

    async def get_today_work_day(self, user_id: int) -> WorkDay | None:
        return await self.get_work_day(user_id, self.settings.today_str())

    async def get_open_absence(self, work_day_id: int) -> Absence | None:
        cursor = await self.conn.execute(
            """
            SELECT * FROM absences
            WHERE work_day_id = ? AND end_time IS NULL
            ORDER BY id DESC LIMIT 1
            """,
            (work_day_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_absence(row) if row else None

    async def get_absence_by_id(self, absence_id: int) -> Absence | None:
        cursor = await self.conn.execute(
            "SELECT * FROM absences WHERE id = ?",
            (absence_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_absence(row) if row else None

    async def get_open_segment(self, work_day_id: int) -> WorkSegment | None:
        cursor = await self.conn.execute(
            """
            SELECT * FROM work_segments
            WHERE work_day_id = ? AND end_time IS NULL
            ORDER BY id DESC LIMIT 1
            """,
            (work_day_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_segment(row) if row else None

    async def get_segments_for_day(self, work_day_id: int) -> list[WorkSegment]:
        cursor = await self.conn.execute(
            "SELECT * FROM work_segments WHERE work_day_id = ? ORDER BY start_time ASC, id ASC",
            (work_day_id,),
        )
        rows = await cursor.fetchall()
        return [self._row_to_segment(r) for r in rows]

    async def get_absences_for_day(self, work_day_id: int) -> list[Absence]:
        cursor = await self.conn.execute(
            "SELECT * FROM absences WHERE work_day_id = ? ORDER BY start_time ASC, id ASC",
            (work_day_id,),
        )
        rows = await cursor.fetchall()
        return [self._row_to_absence(r) for r in rows]

    async def get_work_days_range(self, start_date: str, end_date: str) -> list[WorkDay]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM work_days
            WHERE work_date BETWEEN ? AND ?
            ORDER BY work_date ASC, user_id ASC
            """,
            (start_date, end_date),
        )
        rows = await cursor.fetchall()
        return [self._row_to_work_day(r) for r in rows]

    async def get_segments_range(self, start_date: str, end_date: str) -> list[WorkSegment]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM work_segments
            WHERE work_date BETWEEN ? AND ?
            ORDER BY work_date ASC, start_time ASC, id ASC
            """,
            (start_date, end_date),
        )
        rows = await cursor.fetchall()
        return [self._row_to_segment(r) for r in rows]

    async def get_absences_range(self, start_date: str, end_date: str) -> list[Absence]:
        cursor = await self.conn.execute(
            """
            SELECT * FROM absences
            WHERE work_date BETWEEN ? AND ?
            ORDER BY work_date ASC, start_time ASC, id ASC
            """,
            (start_date, end_date),
        )
        rows = await cursor.fetchall()
        return [self._row_to_absence(r) for r in rows]

    async def list_open_work_days(self, user_id: int | None = None) -> list[OpenWorkDayInfo]:
        query = """
            SELECT
                wd.id AS wd_id, wd.user_id AS wd_user_id, wd.work_date AS wd_work_date,
                wd.current_status AS wd_current_status, wd.current_mode AS wd_current_mode,
                wd.first_start_time AS wd_first_start_time,
                wd.office_first_arrival AS wd_office_first_arrival,
                wd.end_time AS wd_end_time, wd.late_minutes AS wd_late_minutes,
                wd.had_office AS wd_had_office, wd.had_remote AS wd_had_remote,
                u.id AS u_id, u.telegram_id AS u_telegram_id,
                u.full_name AS u_full_name, u.role AS u_role,
                u.created_at AS u_created_at, u.language AS u_language,
                u.registered_date AS u_registered_date
            FROM work_days wd
            JOIN users u ON u.id = wd.user_id
            WHERE wd.current_status != 'finished'
        """
        params: list[Any] = []
        if user_id is not None:
            query += " AND wd.user_id = ?"
            params.append(user_id)
        query += " ORDER BY wd.work_date DESC, u.full_name COLLATE NOCASE ASC"

        cursor = await self.conn.execute(query, params)
        rows = await cursor.fetchall()

        result: list[OpenWorkDayInfo] = []
        for row in rows:
            wd = WorkDay(
                id=int(row["wd_id"]),
                user_id=int(row["wd_user_id"]),
                work_date=str(row["wd_work_date"]),
                current_status=str(row["wd_current_status"]),
                current_mode=row["wd_current_mode"],
                first_start_time=row["wd_first_start_time"],
                office_first_arrival=row["wd_office_first_arrival"],
                end_time=row["wd_end_time"],
                late_minutes=int(row["wd_late_minutes"]),
                had_office=bool(row["wd_had_office"]),
                had_remote=bool(row["wd_had_remote"]),
            )
            raw_u_tg = row["u_telegram_id"]
            raw_u_reg = row["u_registered_date"]
            user = User(
                id=int(row["u_id"]),
                telegram_id=int(raw_u_tg) if raw_u_tg is not None else None,
                full_name=str(row["u_full_name"]),
                role=str(row["u_role"]),
                created_at=str(row["u_created_at"]),
                language=normalize_lang(row["u_language"]),
                registered_date=str(raw_u_reg)[:10] if raw_u_reg else None,
            )
            open_abs = await self.get_open_absence(wd.id)
            result.append(OpenWorkDayInfo(work_day=wd, user=user, open_absence=open_abs))
        return result

    # ------------------------------------------------------------------
    # Internal helpers (must be called while holding self._lock)
    # ------------------------------------------------------------------

    async def _close_open_segments_unlocked(
        self, work_day_id: int, close_dt: datetime
    ) -> WorkSegment | None:
        cursor = await self.conn.execute(
            """
            SELECT * FROM work_segments
            WHERE work_day_id = ? AND end_time IS NULL
            ORDER BY id ASC
            """,
            (work_day_id,),
        )
        rows = await cursor.fetchall()
        last_closed: WorkSegment | None = None
        for row in rows:
            seg = self._row_to_segment(row)
            start_dt = parse_iso_dt(seg.start_time, self.settings.tz)
            effective_end = max(close_dt, start_dt)
            duration = calc_minutes(start_dt, effective_end)
            await self.conn.execute(
                """
                UPDATE work_segments
                SET end_time = ?, duration_minutes = ?
                WHERE id = ?
                """,
                (effective_end.isoformat(), duration, seg.id),
            )
            last_closed = WorkSegment(
                id=seg.id,
                work_day_id=seg.work_day_id,
                user_id=seg.user_id,
                work_date=seg.work_date,
                mode=seg.mode,
                start_time=seg.start_time,
                end_time=effective_end.isoformat(),
                duration_minutes=duration,
                comment=seg.comment,
            )
        return last_closed

    async def _close_open_absences_unlocked(
        self,
        work_day_id: int,
        close_dt: datetime,
        *,
        only_type: str | None = None,
    ) -> Absence | None:
        if only_type is not None:
            cursor = await self.conn.execute(
                """
                SELECT * FROM absences
                WHERE work_day_id = ? AND end_time IS NULL AND absence_type = ?
                ORDER BY id ASC
                """,
                (work_day_id, only_type),
            )
        else:
            cursor = await self.conn.execute(
                """
                SELECT * FROM absences
                WHERE work_day_id = ? AND end_time IS NULL
                ORDER BY id ASC
                """,
                (work_day_id,),
            )
        rows = await cursor.fetchall()
        last_closed: Absence | None = None
        for row in rows:
            absence = self._row_to_absence(row)
            start_dt = parse_iso_dt(absence.start_time, self.settings.tz)
            if absence.absence_type == "late" and close_dt <= start_dt:
                # Пришёл вовремя или раньше начала рабочего дня — опоздания нет.
                await self.conn.execute("DELETE FROM absences WHERE id = ?", (absence.id,))
                continue
            effective_end = max(close_dt, start_dt)
            if absence.absence_type == "late":
                duration = max(0, int((effective_end - start_dt).total_seconds() // 60))
                if duration == 0:
                    await self.conn.execute(
                        "DELETE FROM absences WHERE id = ?", (absence.id,)
                    )
                    continue
            else:
                duration = calc_minutes(start_dt, effective_end)
            await self.conn.execute(
                """
                UPDATE absences
                SET end_time = ?, duration_minutes = ?
                WHERE id = ?
                """,
                (effective_end.isoformat(), duration, absence.id),
            )
            last_closed = Absence(
                id=absence.id,
                work_day_id=absence.work_day_id,
                user_id=absence.user_id,
                work_date=absence.work_date,
                absence_type=absence.absence_type,
                reason=absence.reason,
                expected_minutes=absence.expected_minutes,
                during_mode=absence.during_mode,
                start_time=absence.start_time,
                end_time=effective_end.isoformat(),
                duration_minutes=duration,
                is_lunch=absence.is_lunch,
                reminded=absence.reminded,
            )
        return last_closed

    async def _fetch_work_day_unlocked(self, work_day_id: int) -> WorkDay:
        cursor = await self.conn.execute(
            "SELECT * FROM work_days WHERE id = ?",
            (work_day_id,),
        )
        row = await cursor.fetchone()
        assert row is not None
        return self._row_to_work_day(row)

    # ------------------------------------------------------------------
    # Attendance state transitions (atomic)
    # ------------------------------------------------------------------

    async def register_late_notice(
        self,
        user_id: int,
        expected_minutes: int = 15,
        now: datetime | None = None,
        *,
        lang: str = DEFAULT_LANGUAGE,
        reason_detail: str | None = None,
    ) -> LateNoticeResult:
        now_dt = now or self.settings.now()
        work_date = now_dt.date().isoformat()
        work_start_dt = self.settings.work_start_dt(work_date)

        # Интервал опоздания считается от начала рабочего дня (например, 09:00).
        # Если нажали уже после 09:00, сдвигаем ожидаемое время, чтобы напоминание
        # сработало через (expected_minutes + grace) от момента нажатия.
        if now_dt > work_start_dt:
            already_late = int((now_dt - work_start_dt).total_seconds() // 60)
            effective_expected = already_late + expected_minutes
        else:
            effective_expected = expected_minutes

        reason = t(
            "absence_late_notice_reason",
            lang,
            hm=format_hm(now_dt, self.settings.tz),
            expected=expected_minutes,
        )
        cleaned_detail = " ".join((reason_detail or "").split())[:120]
        if cleaned_detail:
            reason = f"{reason} — {cleaned_detail}"

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing_row = await cursor.fetchone()
            if existing_row is not None:
                wd = self._row_to_work_day(existing_row)
                if wd.current_status != "late_notice":
                    raise DomainError("err_day_already_started")
                open_abs = await self.get_open_absence(wd.id)
                if open_abs is not None:
                    await self.conn.execute(
                        """
                        UPDATE absences
                        SET reason = ?, expected_minutes = ?, reminded = 0
                        WHERE id = ?
                        """,
                        (reason, effective_expected, open_abs.id),
                    )
                    await self.conn.commit()
                    updated_abs = await self.get_absence_by_id(open_abs.id)
                    assert updated_abs is not None
                    return LateNoticeResult(work_day=wd, absence=updated_abs)
                work_day_id = wd.id
            else:
                cur = await self.conn.execute(
                    """
                    INSERT INTO work_days (
                        user_id, work_date, current_status, current_mode,
                        first_start_time, office_first_arrival, end_time,
                        late_minutes, had_office, had_remote
                    )
                    VALUES (?, ?, 'late_notice', NULL, NULL, NULL, NULL, 0, 0, 0)
                    """,
                    (user_id, work_date),
                )
                work_day_id = int(cur.lastrowid)

            abs_cur = await self.conn.execute(
                """
                INSERT INTO absences (
                    work_day_id, user_id, work_date, absence_type, reason,
                    expected_minutes, during_mode, start_time, end_time,
                    duration_minutes, is_lunch, reminded
                )
                VALUES (?, ?, ?, 'late', ?, ?, NULL, ?, NULL, NULL, 0, 0)
                """,
                (
                    work_day_id,
                    user_id,
                    work_date,
                    reason,
                    effective_expected,
                    work_start_dt.isoformat(),
                ),
            )
            absence_id = int(abs_cur.lastrowid)
            await self.conn.commit()

            wd = await self._fetch_work_day_unlocked(work_day_id)
            absence = await self.get_absence_by_id(absence_id)
            assert absence is not None
            return LateNoticeResult(work_day=wd, absence=absence)

    async def start_office(
        self,
        user_id: int,
        now: datetime | None = None,
        *,
        lang: str = DEFAULT_LANGUAGE,
    ) -> StartOfficeResult:
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        work_date = now_dt.date().isoformat()
        work_start_dt = self.settings.work_start_dt(work_date)

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing_row = await cursor.fetchone()

            closed_late: Absence | None = None
            switched_from_remote = False
            resumed = False
            late_minutes = 0

            if existing_row is None:
                # Первый вход за день — сразу в офис
                if now_dt > work_start_dt:
                    late_minutes = max(0, int((now_dt - work_start_dt).total_seconds() // 60))

                cur = await self.conn.execute(
                    """
                    INSERT INTO work_days (
                        user_id, work_date, current_status, current_mode,
                        first_start_time, office_first_arrival, end_time,
                        late_minutes, had_office, had_remote
                    )
                    VALUES (?, ?, 'office', 'office', ?, ?, NULL, ?, 1, 0)
                    """,
                    (user_id, work_date, now_iso, now_iso, late_minutes),
                )
                work_day_id = int(cur.lastrowid)

                if late_minutes > 0:
                    await self.conn.execute(
                        """
                        INSERT INTO absences (
                            work_day_id, user_id, work_date, absence_type, reason,
                            expected_minutes, during_mode, start_time, end_time,
                            duration_minutes, is_lunch, reminded
                        )
                        VALUES (?, ?, ?, 'late', ?, NULL, NULL, ?, ?, ?, 0, 1)
                        """,
                        (
                            work_day_id,
                            user_id,
                            work_date,
                            t(
                                "absence_late_arrival_reason",
                                lang,
                                hm=format_hm(now_dt, self.settings.tz),
                            ),
                            work_start_dt.isoformat(),
                            now_iso,
                            late_minutes,
                        ),
                    )

                await self.conn.execute(
                    """
                    INSERT INTO work_segments (
                        work_day_id, user_id, work_date, mode,
                        start_time, end_time, duration_minutes, comment
                    )
                    VALUES (?, ?, ?, 'office', ?, NULL, NULL, 'Начало рабочего дня в офисе')
                    """,
                    (work_day_id, user_id, work_date, now_iso),
                )
            else:
                wd = self._row_to_work_day(existing_row)
                work_day_id = wd.id

                if wd.current_status == "office":
                    return StartOfficeResult(
                        work_day=wd,
                        late_minutes=wd.late_minutes,
                        closed_late_absence=None,
                        switched_from_remote=False,
                        resumed=False,
                        already_in_office=True,
                    )

                if wd.current_status == "late_notice":
                    closed_late = await self._close_open_absences_unlocked(
                        work_day_id, now_dt, only_type="late"
                    )
                    if closed_late is not None and closed_late.duration_minutes:
                        late_minutes = closed_late.duration_minutes
                    elif now_dt > work_start_dt:
                        late_minutes = max(
                            0, int((now_dt - work_start_dt).total_seconds() // 60)
                        )
                    await self.conn.execute(
                        """
                        UPDATE work_days
                        SET current_status = 'office',
                            current_mode = 'office',
                            first_start_time = COALESCE(first_start_time, ?),
                            office_first_arrival = COALESCE(office_first_arrival, ?),
                            end_time = NULL,
                            late_minutes = ?,
                            had_office = 1
                        WHERE id = ?
                        """,
                        (now_iso, now_iso, late_minutes, work_day_id),
                    )
                    await self.conn.execute(
                        """
                        INSERT INTO work_segments (
                            work_day_id, user_id, work_date, mode,
                            start_time, end_time, duration_minutes, comment
                        )
                        VALUES (?, ?, ?, 'office', ?, NULL, NULL, 'Приход в офис после предупреждения об опоздании')
                        """,
                        (work_day_id, user_id, work_date, now_iso),
                    )
                else:
                    # Переход с дистанционки, возврат из отлучки с переходом в офис,
                    # либо возобновление завершённого дня.
                    if wd.current_status == "absent":
                        await self._close_open_absences_unlocked(work_day_id, now_dt)
                    if wd.current_mode == "remote" or wd.current_status == "remote":
                        switched_from_remote = True
                    if wd.current_status == "finished":
                        resumed = True

                    # Закрываем предыдущий открытый сегмент (если был 'remote' или любой другой)
                    await self._close_open_segments_unlocked(work_day_id, now_dt)

                    late_minutes = wd.late_minutes
                    comment = (
                        "Переход с удалённой работы в офис"
                        if switched_from_remote
                        else ("Возобновление работы в офисе" if resumed else "Работа в офисе")
                    )

                    await self.conn.execute(
                        """
                        UPDATE work_days
                        SET current_status = 'office',
                            current_mode = 'office',
                            first_start_time = COALESCE(first_start_time, ?),
                            office_first_arrival = COALESCE(office_first_arrival, ?),
                            end_time = NULL,
                            had_office = 1
                        WHERE id = ?
                        """,
                        (now_iso, now_iso, work_day_id),
                    )
                    await self.conn.execute(
                        """
                        INSERT INTO work_segments (
                            work_day_id, user_id, work_date, mode,
                            start_time, end_time, duration_minutes, comment
                        )
                        VALUES (?, ?, ?, 'office', ?, NULL, NULL, ?)
                        """,
                        (work_day_id, user_id, work_date, now_iso, comment),
                    )

            await self.conn.commit()
            updated_wd = await self._fetch_work_day_unlocked(work_day_id)
            return StartOfficeResult(
                work_day=updated_wd,
                late_minutes=late_minutes,
                closed_late_absence=closed_late,
                switched_from_remote=switched_from_remote,
                resumed=resumed,
            )

    async def start_remote(
        self,
        user_id: int,
        now: datetime | None = None,
    ) -> StartRemoteResult:
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        work_date = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing_row = await cursor.fetchone()

            switched_from_office = False
            resumed = False
            closed_late: Absence | None = None

            if existing_row is None:
                cur = await self.conn.execute(
                    """
                    INSERT INTO work_days (
                        user_id, work_date, current_status, current_mode,
                        first_start_time, office_first_arrival, end_time,
                        late_minutes, had_office, had_remote
                    )
                    VALUES (?, ?, 'remote', 'remote', ?, NULL, NULL, 0, 0, 1)
                    """,
                    (user_id, work_date, now_iso),
                )
                work_day_id = int(cur.lastrowid)
                await self.conn.execute(
                    """
                    INSERT INTO work_segments (
                        work_day_id, user_id, work_date, mode,
                        start_time, end_time, duration_minutes, comment
                    )
                    VALUES (?, ?, ?, 'remote', ?, NULL, NULL, 'Начало удалённой работы')
                    """,
                    (work_day_id, user_id, work_date, now_iso),
                )
            else:
                wd = self._row_to_work_day(existing_row)
                work_day_id = wd.id

                if wd.current_status == "remote":
                    return StartRemoteResult(
                        work_day=wd,
                        switched_from_office=False,
                        resumed=False,
                        closed_late_absence=None,
                        already_remote=True,
                    )

                if wd.current_status == "late_notice":
                    closed_late = await self._close_open_absences_unlocked(
                        work_day_id, now_dt, only_type="late"
                    )
                    late_mins = (
                        closed_late.duration_minutes
                        if closed_late and closed_late.duration_minutes
                        else 0
                    )
                    await self.conn.execute(
                        """
                        UPDATE work_days
                        SET current_status = 'remote',
                            current_mode = 'remote',
                            first_start_time = COALESCE(first_start_time, ?),
                            end_time = NULL,
                            late_minutes = ?,
                            had_remote = 1
                        WHERE id = ?
                        """,
                        (now_iso, late_mins, work_day_id),
                    )
                    comment = "Переход на удалённую работу"
                else:
                    if wd.current_status == "absent":
                        await self._close_open_absences_unlocked(work_day_id, now_dt)
                    if wd.current_mode == "office" or wd.current_status == "office":
                        switched_from_office = True
                    if wd.current_status == "finished":
                        resumed = True

                    await self._close_open_segments_unlocked(work_day_id, now_dt)
                    await self.conn.execute(
                        """
                        UPDATE work_days
                        SET current_status = 'remote',
                            current_mode = 'remote',
                            first_start_time = COALESCE(first_start_time, ?),
                            end_time = NULL,
                            had_remote = 1
                        WHERE id = ?
                        """,
                        (now_iso, work_day_id),
                    )
                    comment = (
                        "Переход из офиса на удалённую работу"
                        if switched_from_office
                        else (
                            "Возобновление удалённой работы"
                            if resumed
                            else "Удалённая работа"
                        )
                    )

                await self.conn.execute(
                    """
                    INSERT INTO work_segments (
                        work_day_id, user_id, work_date, mode,
                        start_time, end_time, duration_minutes, comment
                    )
                    VALUES (?, ?, ?, 'remote', ?, NULL, NULL, ?)
                    """,
                    (work_day_id, user_id, work_date, now_iso, comment),
                )

            await self.conn.commit()
            updated_wd = await self._fetch_work_day_unlocked(work_day_id)
            return StartRemoteResult(
                work_day=updated_wd,
                switched_from_office=switched_from_office,
                resumed=resumed,
                closed_late_absence=closed_late,
            )

    async def start_absence(
        self,
        user_id: int,
        absence_type: str,
        reason: str,
        expected_minutes: int | None = None,
        is_lunch: bool = False,
        now: datetime | None = None,
    ) -> StartAbsenceResult:
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        work_date = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            row = await cursor.fetchone()
            if row is None:
                raise DomainError("err_start_day_first")

            wd = self._row_to_work_day(row)
            if wd.current_status not in ("office", "remote"):
                if wd.current_status == "absent":
                    raise DomainError("err_already_absent")
                if wd.current_status == "late_notice":
                    raise DomainError("err_not_started_mode")
                raise DomainError("err_day_already_finished")

            during_mode = wd.current_mode or wd.current_status
            cur = await self.conn.execute(
                """
                INSERT INTO absences (
                    work_day_id, user_id, work_date, absence_type, reason,
                    expected_minutes, during_mode, start_time, end_time,
                    duration_minutes, is_lunch, reminded
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, ?, 0)
                """,
                (
                    wd.id,
                    user_id,
                    work_date,
                    absence_type,
                    reason.strip(),
                    expected_minutes,
                    during_mode,
                    now_iso,
                    1 if is_lunch else 0,
                ),
            )
            absence_id = int(cur.lastrowid)
            await self.conn.execute(
                "UPDATE work_days SET current_status = 'absent' WHERE id = ?",
                (wd.id,),
            )
            await self.conn.commit()

            updated_wd = await self._fetch_work_day_unlocked(wd.id)
            absence = await self.get_absence_by_id(absence_id)
            assert absence is not None
            return StartAbsenceResult(work_day=updated_wd, absence=absence)

    async def update_absence_reason(self, absence_id: int, new_reason: str) -> Absence | None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE absences SET reason = ? WHERE id = ?",
                (new_reason.strip(), absence_id),
            )
            await self.conn.commit()
        return await self.get_absence_by_id(absence_id)

    async def return_from_absence(
        self,
        user_id: int,
        now: datetime | None = None,
    ) -> ReturnResult:
        now_dt = now or self.settings.now()
        work_date = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            row = await cursor.fetchone()
            if row is None:
                raise DomainError("err_day_not_started_today")

            wd = self._row_to_work_day(row)
            if wd.current_status != "absent":
                raise DomainError("err_no_active_absence")

            closed_absence = await self._close_open_absences_unlocked(wd.id, now_dt)
            if closed_absence is None:
                raise DomainError("err_no_absence_to_close")

            returned_mode = wd.current_mode or closed_absence.during_mode or "office"
            await self.conn.execute(
                "UPDATE work_days SET current_status = ?, current_mode = ? WHERE id = ?",
                (returned_mode, returned_mode, wd.id),
            )
            await self.conn.commit()

            updated_wd = await self._fetch_work_day_unlocked(wd.id)
            return ReturnResult(
                work_day=updated_wd,
                absence=closed_absence,
                returned_mode=returned_mode,
            )

    async def finish_work_day(
        self,
        user_id: int,
        now: datetime | None = None,
    ) -> FinishDayResult:
        now_dt = now or self.settings.now()
        work_date = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            row = await cursor.fetchone()
            if row is None:
                raise DomainError("err_day_not_started_today")

            wd = self._row_to_work_day(row)
            if wd.current_status == "finished":
                raise DomainError("err_day_already_finished")

            return await self._finish_work_day_by_record_unlocked(wd, now_dt)

    async def _finish_work_day_by_record_unlocked(
        self,
        wd: WorkDay,
        close_dt: datetime,
    ) -> FinishDayResult:
        closed_absence = await self._close_open_absences_unlocked(wd.id, close_dt)
        closed_segment = await self._close_open_segments_unlocked(wd.id, close_dt)
        await self.conn.execute(
            """
            UPDATE work_days
            SET current_status = 'finished',
                end_time = ?
            WHERE id = ?
            """,
            (close_dt.isoformat(), wd.id),
        )
        await self.conn.commit()
        updated_wd = await self._fetch_work_day_unlocked(wd.id)
        return FinishDayResult(
            work_day=updated_wd,
            closed_absence=closed_absence,
            closed_segment=closed_segment,
        )

    # ------------------------------------------------------------------
    # Admin force-close actions
    # ------------------------------------------------------------------

    async def force_close_work_day(
        self,
        work_day_id: int,
        now: datetime | None = None,
    ) -> FinishDayResult:
        now_dt = now or self.settings.now()
        today_str = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE id = ?",
                (work_day_id,),
            )
            row = await cursor.fetchone()
            if row is None:
                raise DomainError("err_shift_not_found")
            wd = self._row_to_work_day(row)
            if wd.current_status == "finished":
                raise DomainError("err_shift_already_closed")

            # Для прошлых дней закрываем по концу рабочего дня (например, 18:00),
            # но не раньше времени последнего открытого события.
            if wd.work_date < today_str:
                close_dt = self.settings.work_end_dt(wd.work_date)
                open_seg = await self.get_open_segment(wd.id)
                if open_seg is not None:
                    close_dt = max(close_dt, parse_iso_dt(open_seg.start_time, self.settings.tz))
                open_abs = await self.get_open_absence(wd.id)
                if open_abs is not None:
                    close_dt = max(close_dt, parse_iso_dt(open_abs.start_time, self.settings.tz))
            else:
                close_dt = now_dt

            return await self._finish_work_day_by_record_unlocked(wd, close_dt)

    async def force_close_absence(
        self,
        work_day_id: int,
        now: datetime | None = None,
    ) -> ReturnResult:
        now_dt = now or self.settings.now()
        today_str = now_dt.date().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                "SELECT * FROM work_days WHERE id = ?",
                (work_day_id,),
            )
            row = await cursor.fetchone()
            if row is None:
                raise DomainError("err_shift_not_found")
            wd = self._row_to_work_day(row)
            open_abs = await self.get_open_absence(wd.id)
            if open_abs is None:
                raise DomainError("err_employee_no_open_absence")

            if wd.work_date < today_str:
                start_dt = parse_iso_dt(open_abs.start_time, self.settings.tz)
                close_dt = max(self.settings.work_end_dt(wd.work_date), start_dt)
            else:
                close_dt = now_dt

            closed_absence = await self._close_open_absences_unlocked(wd.id, close_dt)
            assert closed_absence is not None

            if wd.current_status == "late_notice":
                # Если админ закрыл «опоздание», считаем смену завершённой или не начатой
                await self.conn.execute(
                    "UPDATE work_days SET current_status = 'finished', end_time = ? WHERE id = ?",
                    (close_dt.isoformat(), wd.id),
                )
                returned_mode = "finished"
            else:
                returned_mode = wd.current_mode or closed_absence.during_mode or "office"
                await self.conn.execute(
                    "UPDATE work_days SET current_status = ?, current_mode = ? WHERE id = ?",
                    (returned_mode, returned_mode, wd.id),
                )
            await self.conn.commit()
            updated_wd = await self._fetch_work_day_unlocked(wd.id)
            return ReturnResult(
                work_day=updated_wd,
                absence=closed_absence,
                returned_mode=returned_mode,
            )

    # ------------------------------------------------------------------
    # Background reminders
    # ------------------------------------------------------------------

    async def get_overdue_absences(
        self,
        now: datetime | None = None,
    ) -> list[OverdueAbsence]:
        now_dt = now or self.settings.now()
        grace = self.settings.reminder_grace_minutes
        today_str = now_dt.date().isoformat()

        cursor = await self.conn.execute(
            """
            SELECT a.*, u.telegram_id AS u_telegram_id,
                   u.full_name AS u_full_name, u.language AS u_language
            FROM absences a
            JOIN users u ON u.id = a.user_id
            WHERE a.end_time IS NULL
              AND a.reminded = 0
              AND a.expected_minutes IS NOT NULL
              AND a.work_date = ?
              AND u.telegram_id IS NOT NULL
            """,
            (today_str,),
        )
        rows = await cursor.fetchall()
        overdue: list[OverdueAbsence] = []

        for row in rows:
            absence = self._row_to_absence(row)
            start_dt = parse_iso_dt(absence.start_time, self.settings.tz)
            elapsed = int((now_dt - start_dt).total_seconds() // 60)
            assert absence.expected_minutes is not None
            threshold = absence.expected_minutes + grace
            if elapsed >= threshold:
                overdue.append(
                    OverdueAbsence(
                        absence=absence,
                        telegram_id=int(row["u_telegram_id"]),
                        full_name=str(row["u_full_name"]),
                        elapsed_minutes=elapsed,
                        language=normalize_lang(row["u_language"]),
                    )
                )
        return overdue

    async def mark_absence_reminded(self, absence_id: int) -> None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE absences SET reminded = 1 WHERE id = ?",
                (absence_id,),
            )
            await self.conn.commit()

    # ==================================================================
    # Presumption of Presence: daily_timesheets, leave_events, office_exits
    # ==================================================================

    @staticmethod
    def _row_to_timesheet(row: aiosqlite.Row) -> DailyTimesheet:
        keys = row.keys()
        return DailyTimesheet(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            status=str(row["status"]),
            deducted_minutes=int(row["deducted_minutes"] or 0),
            worked_minutes_override=(
                int(row["worked_minutes_override"])
                if row["worked_minutes_override"] is not None
                else None
            ),
            note=str(row["note"] or ""),
            is_manual_override=bool(row["is_manual_override"]),
            updated_by_telegram_id=(
                int(row["updated_by_telegram_id"])
                if row["updated_by_telegram_id"] is not None
                else None
            ),
            updated_at=str(row["updated_at"]),
            arrival_mode=(row["arrival_mode"] if "arrival_mode" in keys else None),
            arrival_time=(row["arrival_time"] if "arrival_time" in keys else None),
            arrival_time_end=(row["arrival_time_end"] if "arrival_time_end" in keys else None),
            arrival_marked_by=(row["arrival_marked_by"] if "arrival_marked_by" in keys else None),
            arrival_marked_by_id=(
                int(row["arrival_marked_by_id"])
                if ("arrival_marked_by_id" in keys and row["arrival_marked_by_id"] is not None)
                else None
            ),
            departure_time=(row["departure_time"] if "departure_time" in keys else None),
            departure_marked_by=(
                row["departure_marked_by"] if "departure_marked_by" in keys else None
            ),
            departure_marked_by_id=(
                int(row["departure_marked_by_id"])
                if ("departure_marked_by_id" in keys and row["departure_marked_by_id"] is not None)
                else None
            ),
            checkin_status=(
                str(row["checkin_status"])
                if ("checkin_status" in keys and row["checkin_status"] is not None)
                else None
            ),
            expected_arrival_time=(
                str(row["expected_arrival_time"])
                if ("expected_arrival_time" in keys and row["expected_arrival_time"] is not None)
                else None
            ),
        )

    @staticmethod
    def _row_to_leave_event(row: aiosqlite.Row) -> LeaveEvent:
        keys = row.keys()
        raw_scope = str(row["day_scope"] or "full") if "day_scope" in keys else "full"
        if raw_scope not in VALID_DAY_SCOPES:
            raw_scope = "full"
        raw_dur = row["duration_minutes"] if "duration_minutes" in keys else None
        return LeaveEvent(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            event_type=str(row["event_type"]),
            start_date=str(row["start_date"]),
            end_date=str(row["end_date"]),
            comment=str(row["comment"] or ""),
            created_by_telegram_id=(
                int(row["created_by_telegram_id"])
                if row["created_by_telegram_id"] is not None
                else None
            ),
            created_at=str(row["created_at"]),
            day_scope=raw_scope,
            start_time=(str(row["start_time"]) if ("start_time" in keys and row["start_time"]) else None),
            end_time=(str(row["end_time"]) if ("end_time" in keys and row["end_time"]) else None),
            duration_minutes=(int(raw_dur) if raw_dur is not None else None),
        )

    @staticmethod
    def _row_to_office_exit(row: aiosqlite.Row) -> OfficeExit:
        keys = row.keys()
        will_return = bool(row["will_return"]) if ("will_return" in keys and row["will_return"] is not None) else True
        after_mode = (
            str(row["after_exit_mode"] or "return")
            if "after_exit_mode" in keys
            else "return"
        )
        if after_mode not in VALID_AFTER_EXIT_MODES:
            after_mode = "return"
        return OfficeExit(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            reason_type=str(row["reason_type"]),
            is_deductible=bool(row["is_deductible"]),
            start_time=str(row["start_time"]),
            end_time=row["end_time"],
            duration_minutes=(
                int(row["duration_minutes"])
                if row["duration_minutes"] is not None
                else None
            ),
            expected_minutes=(
                int(row["expected_minutes"])
                if row["expected_minutes"] is not None
                else None
            ),
            comment=str(row["comment"] or ""),
            reminded=bool(row["reminded"]),
            created_at=str(row["created_at"]),
            returned_at=row["returned_at"] if "returned_at" in keys else None,
            will_return=will_return,
            after_exit_mode=after_mode,
        )

    @staticmethod
    def _row_to_extra_hour(row: aiosqlite.Row) -> ExtraHourEntry:
        return ExtraHourEntry(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            start_time=str(row["start_time"]) if row["start_time"] else None,
            end_time=str(row["end_time"]) if row["end_time"] else None,
            minutes=int(row["minutes"] or 0),
            comment=str(row["comment"] or ""),
            created_by_telegram_id=(
                int(row["created_by_telegram_id"])
                if row["created_by_telegram_id"] is not None
                else None
            ),
            created_at=str(row["created_at"]),
        )

    @staticmethod
    def _hm_to_minutes(hm: str) -> int:
        norm = normalize_arrival_hhmm(hm)
        hh, mm = norm.split(":")
        return int(hh) * 60 + int(mm)

    def _compute_remaining_work_minutes(self, from_hm: str) -> int:
        """Вычисляет оставшиеся рабочие минуты с from_hm до конца рабочего дня с учётом обеденного окна."""
        std_min = self.settings.standard_work_minutes
        ws_min = self._hm_to_minutes(self.settings.work_start_str)
        we_min = self._hm_to_minutes(self.settings.work_end_str)
        cur_min = self._hm_to_minutes(from_hm)
        if cur_min >= we_min:
            return 0
        eff_cur = max(cur_min, ws_min)
        raw_rem = max(0, we_min - eff_cur)
        span = max(0, we_min - ws_min)
        break_min = max(0, span - std_min)
        if break_min > 0:
            # Стандартное обеденное окно 13:00–(13:00+break_min)
            lunch_start = max(ws_min, 13 * 60)
            lunch_end = min(we_min, lunch_start + break_min)
            overlap = max(0, min(we_min, lunch_end) - max(eff_cur, lunch_start))
            raw_rem = max(0, raw_rem - overlap)
        return min(std_min, max(0, raw_rem))

    @staticmethod
    def _expand_dates(start_iso: str, end_iso: str) -> list[str]:
        start_d = date.fromisoformat(start_iso)
        end_d = date.fromisoformat(end_iso)
        if end_d < start_d:
            raise DomainError("err_invalid_date_range")
        span = (end_d - start_d).days + 1
        if span > 95:
            raise DomainError("err_date_range_too_long")
        all_days = [start_d + timedelta(days=i) for i in range(span)]
        if span == 1:
            return [start_d.isoformat()]
        # Для диапазона дат отмечаем рабочие дни (Пн–Пт); если выбран только уикенд — отмечаем его.
        weekdays = [d.isoformat() for d in all_days if d.weekday() < 5]
        return weekdays if weekdays else [d.isoformat() for d in all_days]

    async def _recompute_day_deductions_unlocked(
        self,
        user_id: int,
        work_date: str,
        now_iso: str,
    ) -> None:
        cur = await self.conn.execute(
            """
            SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
            FROM office_exits
            WHERE user_id = ? AND work_date = ?
              AND is_deductible = 1 AND duration_minutes IS NOT NULL
            """,
            (user_id, work_date),
        )
        row = await cur.fetchone()
        total_deducted = max(0, int(row["total_deducted"] or 0)) if row else 0

        ts_cur = await self.conn.execute(
            "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
            (user_id, work_date),
        )
        ts_row = await ts_cur.fetchone()

        if ts_row is None:
            if total_deducted > 0:
                await self.conn.execute(
                    """
                    INSERT INTO daily_timesheets (
                        user_id, work_date, status, deducted_minutes,
                        worked_minutes_override, note, is_manual_override,
                        updated_by_telegram_id, updated_at
                    )
                    VALUES (?, ?, 'present', ?, NULL, '', 0, NULL, ?)
                    """,
                    (user_id, work_date, total_deducted, now_iso),
                )
            return

        status = str(ts_row["status"])
        note = str(ts_row["note"] or "")
        is_manual = bool(ts_row["is_manual_override"])
        override_mins = ts_row["worked_minutes_override"]
        arrival_time = ts_row["arrival_time"] if "arrival_time" in ts_row.keys() else None
        departure_time = ts_row["departure_time"] if "departure_time" in ts_row.keys() else None

        if (
            not is_manual
            and status == "present"
            and total_deducted == 0
            and override_mins is None
            and not note
            and not arrival_time
            and not departure_time
        ):
            await self.conn.execute(
                "DELETE FROM daily_timesheets WHERE id = ?",
                (int(ts_row["id"]),),
            )
            return

        await self.conn.execute(
            """
            UPDATE daily_timesheets
            SET deducted_minutes = ?, updated_at = ?
            WHERE id = ?
            """,
            (total_deducted, now_iso, int(ts_row["id"])),
        )

    async def record_leave_or_remote(
        self,
        user_id: int,
        *,
        event_type: str,
        start_date: str,
        end_date: str,
        comment: str = "",
        actor_telegram_id: int | None = None,
        day_scope: str = "full",
        start_time: str | None = None,
        end_time: str | None = None,
        duration_minutes: int | None = None,
        now: datetime | None = None,
    ) -> tuple[LeaveEvent, list[str]]:
        if event_type not in VALID_LEAVE_TYPES:
            raise ValueError(f"Invalid leave event type: {event_type}")
        scope = str(day_scope or "full").strip().lower()
        if scope not in VALID_DAY_SCOPES:
            raise ValueError(f"Invalid day scope: {day_scope}")
        target_dates = self._expand_dates(start_date, end_date)
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        now_hm = now_dt.strftime("%H:%M")
        cleaned_comment = " ".join(comment.split())[:200]
        std_min = self.settings.standard_work_minutes

        norm_start: str | None = None
        norm_end: str | None = None
        resolved_dur: int | None = None

        if scope == "partial":
            if start_time and end_time:
                norm_start = normalize_arrival_hhmm(start_time)
                norm_end = normalize_arrival_hhmm(end_time)
                s_m = self._hm_to_minutes(norm_start)
                e_m = self._hm_to_minutes(norm_end)
                if e_m <= s_m:
                    raise ValueError("Partial day end time must be after start time")
                resolved_dur = min(std_min, max(1, e_m - s_m))
            elif duration_minutes is not None:
                resolved_dur = min(std_min, max(1, int(duration_minutes)))
                if start_time:
                    norm_start = normalize_arrival_hhmm(start_time)
            else:
                raise ValueError("Partial day requires start_time/end_time or duration_minutes")
        elif scope == "rest_of_day":
            norm_start = normalize_arrival_hhmm(start_time) if start_time else now_hm
            norm_end = normalize_arrival_hhmm(end_time) if end_time else self.settings.work_end_str
            if duration_minutes is not None:
                resolved_dur = min(std_min, max(0, int(duration_minutes)))
            else:
                resolved_dur = self._compute_remaining_work_minutes(norm_start)
                if resolved_dur == 0:
                    s_m = self._hm_to_minutes(norm_start)
                    e_m = self._hm_to_minutes(norm_end)
                    if e_m > s_m:
                        resolved_dur = min(std_min, e_m - s_m)

        async with self._lock:
            cur = await self.conn.execute(
                """
                INSERT INTO leave_events (
                    user_id, event_type, start_date, end_date,
                    comment, created_by_telegram_id, created_at,
                    day_scope, start_time, end_time, duration_minutes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    event_type,
                    start_date,
                    end_date,
                    cleaned_comment,
                    actor_telegram_id,
                    now_iso,
                    scope,
                    norm_start,
                    norm_end,
                    resolved_dur,
                ),
            )
            event_id = int(cur.lastrowid)

            today_str = now_dt.date().isoformat()
            if scope == "full":
                for d_str in target_dates:
                    if event_type in ("medical", "concediu", "absent"):
                        # Убираем неподтверждённый авто-старт (09:00), чтобы больничный/отпуск не считался отработанными часами
                        await self.conn.execute(
                            """
                            DELETE FROM presence_sessions
                            WHERE user_id = ? AND work_date = ?
                              AND start_marked_by = 'auto' AND end_time IS NULL
                            """,
                            (user_id, d_str),
                        )
                    # Если сотрудник отработал часть сегодняшнего дня в офисе, а затем ушёл на больничный/отпуск —
                    # закрываем открытую сессию присутствия на текущем времени, чтобы отработанные часы сохранились.
                    if event_type in ("medical", "concediu") and d_str == today_str:
                        await self._close_open_sessions_on_leave_unlocked(
                            user_id,
                            d_str,
                            close_hm=now_hm,
                            now_iso=now_iso,
                        )
                    if event_type in ("medical", "concediu", "absent"):
                        await self.conn.execute(
                            """
                            INSERT INTO daily_timesheets (
                                user_id, work_date, status, deducted_minutes,
                                worked_minutes_override, note, is_manual_override,
                                updated_by_telegram_id, updated_at,
                                checkin_status, expected_arrival_time
                            )
                            VALUES (?, ?, ?, 0, NULL, ?, 0, ?, ?, NULL, NULL)
                            ON CONFLICT(user_id, work_date) DO UPDATE SET
                                status = excluded.status,
                                worked_minutes_override = NULL,
                                note = CASE
                                    WHEN excluded.note != '' THEN excluded.note
                                    ELSE daily_timesheets.note
                                END,
                                is_manual_override = 0,
                                updated_by_telegram_id = excluded.updated_by_telegram_id,
                                updated_at = excluded.updated_at,
                                checkin_status = NULL,
                                expected_arrival_time = NULL,
                                arrival_mode = CASE WHEN daily_timesheets.arrival_marked_by = 'auto' THEN NULL ELSE daily_timesheets.arrival_mode END,
                                arrival_time = CASE WHEN daily_timesheets.arrival_marked_by = 'auto' THEN NULL ELSE daily_timesheets.arrival_time END,
                                arrival_time_end = CASE WHEN daily_timesheets.arrival_marked_by = 'auto' THEN NULL ELSE daily_timesheets.arrival_time_end END,
                                arrival_marked_by = CASE WHEN daily_timesheets.arrival_marked_by = 'auto' THEN NULL ELSE daily_timesheets.arrival_marked_by END,
                                arrival_marked_by_id = CASE WHEN daily_timesheets.arrival_marked_by = 'auto' THEN NULL ELSE daily_timesheets.arrival_marked_by_id END
                            """,
                            (
                                user_id,
                                d_str,
                                event_type,
                                cleaned_comment,
                                actor_telegram_id,
                                now_iso,
                            ),
                        )
                    else:
                        await self.conn.execute(
                            """
                            INSERT INTO daily_timesheets (
                                user_id, work_date, status, deducted_minutes,
                                worked_minutes_override, note, is_manual_override,
                                updated_by_telegram_id, updated_at,
                                checkin_status, expected_arrival_time
                            )
                            VALUES (?, ?, ?, 0, NULL, ?, 0, ?, ?, NULL, NULL)
                            ON CONFLICT(user_id, work_date) DO UPDATE SET
                                status = excluded.status,
                                worked_minutes_override = NULL,
                                note = CASE
                                    WHEN excluded.note != '' THEN excluded.note
                                    ELSE daily_timesheets.note
                                END,
                                is_manual_override = 0,
                                updated_by_telegram_id = excluded.updated_by_telegram_id,
                                updated_at = excluded.updated_at,
                                checkin_status = NULL,
                                expected_arrival_time = NULL
                            """,
                            (
                                user_id,
                                d_str,
                                event_type,
                                cleaned_comment,
                                actor_telegram_id,
                                now_iso,
                            ),
                        )
            else:
                # Для части дня / остатка дня не перетираем полный статус дня на 0 часов —
                # гарантируем наличие строки 'present' (или сохраняем текущий статус),
                # а точный расчёт часов выполняет TimesheetService.resolve_day по leave_events.
                for d_str in target_dates:
                    if cleaned_comment:
                        await self.conn.execute(
                            """
                            INSERT INTO daily_timesheets (
                                user_id, work_date, status, deducted_minutes,
                                worked_minutes_override, note, is_manual_override,
                                updated_by_telegram_id, updated_at
                            )
                            VALUES (?, ?, 'present', 0, NULL, ?, 0, ?, ?)
                            ON CONFLICT(user_id, work_date) DO UPDATE SET
                                note = CASE
                                    WHEN daily_timesheets.note = '' THEN excluded.note
                                    ELSE daily_timesheets.note
                                END,
                                updated_at = excluded.updated_at
                            """,
                            (user_id, d_str, cleaned_comment, actor_telegram_id, now_iso),
                        )

            await self.conn.commit()
            ev_cur = await self.conn.execute(
                "SELECT * FROM leave_events WHERE id = ?",
                (event_id,),
            )
            ev_row = await ev_cur.fetchone()
            assert ev_row is not None
            return self._row_to_leave_event(ev_row), target_dates

    async def cancel_leave_event(
        self,
        event_id: int,
        *,
        user_id: int | None = None,
        now: datetime | None = None,
    ) -> LeaveEvent | None:
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        today_str = now_dt.date().isoformat()
        async with self._lock:
            async with self.conn.execute(
                "SELECT * FROM leave_events WHERE id = ?",
                (event_id,),
            ) as cur:
                row = await cur.fetchone()
            if row is None:
                return None
            ev = self._row_to_leave_event(row)
            if user_id is not None and ev.user_id != user_id:
                return None

            await self.conn.execute("DELETE FROM leave_events WHERE id = ?", (event_id,))

            if ev.day_scope == "full":
                affected_dates = self._expand_dates(ev.start_date, ev.end_date)
                for d_str in affected_dates:
                    # Проверяем, нет ли другого полнодневного leave_event на эту дату
                    async with self.conn.execute(
                        """
                        SELECT event_type, comment FROM leave_events
                        WHERE user_id = ? AND start_date <= ? AND end_date >= ?
                          AND COALESCE(day_scope, 'full') = 'full'
                        ORDER BY id DESC LIMIT 1
                        """,
                        (ev.user_id, d_str, d_str),
                    ) as other_cur:
                        other_row = await other_cur.fetchone()
                    async with self.conn.execute(
                        "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                        (ev.user_id, d_str),
                    ) as ts_cur:
                        ts_row = await ts_cur.fetchone()
                    if ts_row is None or bool(ts_row["is_manual_override"]):
                        continue
                    if other_row is not None:
                        await self.conn.execute(
                            """
                            UPDATE daily_timesheets
                            SET status = ?, note = ?, updated_at = ?
                            WHERE id = ?
                            """,
                            (
                                str(other_row["event_type"]),
                                str(other_row["comment"] or ""),
                                now_iso,
                                int(ts_row["id"]),
                            ),
                        )
                    else:
                        await self.conn.execute(
                            """
                            UPDATE daily_timesheets
                            SET status = 'present', note = '', updated_at = ?
                            WHERE id = ?
                            """,
                            (now_iso, int(ts_row["id"])),
                        )
                        # Если сегодня отменяется больничный/отпуск, а уход не отмечен —
                        # переоткрываем сессию присутствия, которая была закрыта при оформлении отпуска/больничного.
                        if (
                            ev.event_type in ("medical", "concediu")
                            and d_str == today_str
                            and not ts_row["departure_time"]
                        ):
                            sessions = await self._get_presence_sessions_unlocked(ev.user_id, d_str)
                            if sessions and sessions[-1].end_time is not None:
                                await self.conn.execute(
                                    """
                                    UPDATE presence_sessions
                                    SET end_time = NULL, end_marked_by = NULL
                                    WHERE id = ?
                                    """,
                                    (sessions[-1].id,),
                                )
                        await self._recompute_day_deductions_unlocked(
                            ev.user_id, d_str, now_iso
                        )

            await self.conn.commit()
            return ev

    async def list_user_leave_events(
        self,
        user_id: int,
        *,
        from_date: str | None = None,
        limit: int = 30,
    ) -> list[LeaveEvent]:
        if from_date is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM leave_events
                WHERE user_id = ? AND end_date >= ?
                ORDER BY start_date ASC, id DESC
                LIMIT ?
                """,
                (user_id, from_date, limit),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM leave_events
                WHERE user_id = ?
                ORDER BY start_date DESC, id DESC
                LIMIT ?
                """,
                (user_id, limit),
            )
        return [self._row_to_leave_event(r) for r in rows]

    async def get_leave_events_range(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> list[LeaveEvent]:
        if user_id is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM leave_events
                WHERE user_id = ? AND start_date <= ? AND end_date >= ?
                ORDER BY start_date ASC, id ASC
                """,
                (user_id, end_date, start_date),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM leave_events
                WHERE start_date <= ? AND end_date >= ?
                ORDER BY start_date ASC, id ASC
                """,
                (end_date, start_date),
            )
        return [self._row_to_leave_event(r) for r in rows]

    async def create_office_exit(
        self,
        user_id: int,
        *,
        work_date: str,
        reason_type: str,
        start_time: str | None = None,
        end_time: str | None = None,
        duration_minutes: int | None = None,
        expected_minutes: int | None = None,
        comment: str = "",
        will_return: bool = True,
        after_exit_mode: str = "return",
        now: datetime | None = None,
    ) -> OfficeExit:
        if reason_type not in VALID_EXIT_REASONS:
            raise ValueError(f"Invalid exit reason: {reason_type}")
        eff_mode = str(after_exit_mode or "return").strip().lower()
        if eff_mode not in VALID_AFTER_EXIT_MODES:
            eff_mode = "return"
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        start_iso = start_time or now_iso
        is_deductible = reason_type == "personal" and eff_mode != "remote_rest"
        cleaned_comment = " ".join(comment.split())[:200]

        resolved_duration = duration_minutes
        resolved_end = end_time
        if resolved_duration is not None:
            resolved_duration = max(0, min(24 * 60, int(resolved_duration)))
            if resolved_end is None:
                start_dt = parse_iso_dt(start_iso, self.settings.tz)
                resolved_end = (start_dt + timedelta(minutes=resolved_duration)).isoformat()
        elif resolved_end is not None:
            start_dt = parse_iso_dt(start_iso, self.settings.tz)
            end_dt = parse_iso_dt(resolved_end, self.settings.tz)
            resolved_duration = max(1, calc_minutes(start_dt, end_dt))

        async with self._lock:
            # Если открываем «живой» выход, проверяем нет ли уже открытого сегодня
            if resolved_end is None:
                open_cur = await self.conn.execute(
                    """
                    SELECT id FROM office_exits
                    WHERE user_id = ? AND work_date = ? AND end_time IS NULL
                    LIMIT 1
                    """,
                    (user_id, work_date),
                )
                if await open_cur.fetchone() is not None:
                    raise DomainError("err_already_exit_open")

            cur = await self.conn.execute(
                """
                INSERT INTO office_exits (
                    user_id, work_date, reason_type, is_deductible,
                    start_time, end_time, duration_minutes, expected_minutes,
                    comment, reminded, created_at, will_return, after_exit_mode
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
                """,
                (
                    user_id,
                    work_date,
                    reason_type,
                    1 if is_deductible else 0,
                    start_iso,
                    resolved_end,
                    resolved_duration,
                    expected_minutes,
                    cleaned_comment,
                    now_iso,
                    1 if will_return else 0,
                    eff_mode,
                ),
            )
            exit_id = int(cur.lastrowid)

            if is_deductible and resolved_duration is not None:
                await self._recompute_day_deductions_unlocked(user_id, work_date, now_iso)

            await self.conn.commit()
            row_cur = await self.conn.execute(
                "SELECT * FROM office_exits WHERE id = ?",
                (exit_id,),
            )
            row = await row_cur.fetchone()
            assert row is not None
            return self._row_to_office_exit(row)

    async def record_exit_no_return(
        self,
        user_id: int,
        *,
        work_date: str,
        after_exit_mode: str = "remote_rest",
        reason_type: str = "personal",
        comment: str = "",
        actor_telegram_id: int | None = None,
        now: datetime | None = None,
    ) -> tuple[OfficeExit, LeaveEvent | None]:
        """
        Фиксирует выход из офиса без возврата сегодня:
        - remote_rest: остаток дня удалённо (рабочие часы сохраняются, создаётся leave_event rest_of_day/remote)
        - absent_rest: уход/отсутствие до конца дня (оставшееся время до конца рабочего дня вычитается)
        """
        eff_mode = str(after_exit_mode or "remote_rest").strip().lower()
        if eff_mode not in ("remote_rest", "absent_rest"):
            raise ValueError(f"Invalid after_exit_mode: {after_exit_mode}")
        eff_reason = reason_type if reason_type in VALID_EXIT_REASONS else "personal"
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        now_hm = now_dt.strftime("%H:%M")
        cleaned_comment = " ".join(comment.split())[:200]
        remaining_min = self._compute_remaining_work_minutes(now_hm)
        work_end_dt = self.settings.work_end_dt(work_date)

        if eff_mode == "remote_rest":
            async with self._lock:
                await self._close_open_exits_and_workdays_unlocked(user_id, work_date, now_dt)
                cur = await self.conn.execute(
                    """
                    INSERT INTO office_exits (
                        user_id, work_date, reason_type, is_deductible,
                        start_time, end_time, duration_minutes, expected_minutes,
                        comment, reminded, created_at, returned_at, will_return, after_exit_mode
                    )
                    VALUES (?, ?, ?, 0, ?, ?, 0, NULL, ?, 1, ?, ?, 0, 'remote_rest')
                    """,
                    (
                        user_id,
                        work_date,
                        "business" if eff_reason == "business" else "personal",
                        now_iso,
                        now_iso,
                        cleaned_comment,
                        now_iso,
                        now_iso,
                    ),
                )
                exit_id = int(cur.lastrowid)
                lv_cur = await self.conn.execute(
                    """
                    INSERT INTO leave_events (
                        user_id, event_type, start_date, end_date,
                        comment, created_by_telegram_id, created_at,
                        day_scope, start_time, end_time, duration_minutes
                    )
                    VALUES (?, 'remote', ?, ?, ?, ?, ?, 'rest_of_day', ?, ?, ?)
                    """,
                    (
                        user_id,
                        work_date,
                        work_date,
                        cleaned_comment,
                        actor_telegram_id,
                        now_iso,
                        now_hm,
                        self.settings.work_end_str,
                        remaining_min,
                    ),
                )
                lv_id = int(lv_cur.lastrowid)
                await self.conn.commit()
                ex_row = await (await self.conn.execute("SELECT * FROM office_exits WHERE id = ?", (exit_id,))).fetchone()
                lv_row = await (await self.conn.execute("SELECT * FROM leave_events WHERE id = ?", (lv_id,))).fetchone()
                assert ex_row is not None and lv_row is not None
                return self._row_to_office_exit(ex_row), self._row_to_leave_event(lv_row)

        # absent_rest: сотрудник уходит из офиса и сегодня не вернётся и не работает удалённо
        async with self._lock:
            await self._close_open_exits_and_workdays_unlocked(user_id, work_date, now_dt)
            end_iso = max(now_dt, work_end_dt).isoformat()
            cur = await self.conn.execute(
                """
                INSERT INTO office_exits (
                    user_id, work_date, reason_type, is_deductible,
                    start_time, end_time, duration_minutes, expected_minutes,
                    comment, reminded, created_at, returned_at, will_return, after_exit_mode
                )
                VALUES (?, ?, 'personal', 1, ?, ?, ?, NULL, ?, 1, ?, ?, 0, 'absent_rest')
                """,
                (
                    user_id,
                    work_date,
                    now_iso,
                    end_iso,
                    remaining_min,
                    cleaned_comment,
                    now_iso,
                    end_iso,
                ),
            )
            exit_id = int(cur.lastrowid)
            await self._upsert_departure_unlocked(
                user_id,
                work_date,
                norm_dep=now_hm,
                marked_by="self",
                actor_telegram_id=actor_telegram_id,
                cleaned_note=cleaned_comment,
                now_dt=now_dt,
            )
            await self._recompute_day_deductions_unlocked(user_id, work_date, now_iso)
            await self.conn.commit()
            ex_row = await (await self.conn.execute("SELECT * FROM office_exits WHERE id = ?", (exit_id,))).fetchone()
            assert ex_row is not None
            return self._row_to_office_exit(ex_row), None

    async def close_open_office_exit(
        self,
        user_id: int,
        *,
        exit_id: int | None = None,
        now: datetime | None = None,
    ) -> OfficeExit:
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        async with self._lock:
            if exit_id is not None:
                cur = await self.conn.execute(
                    """
                    SELECT * FROM office_exits
                    WHERE id = ? AND user_id = ?
                    """,
                    (exit_id, user_id),
                )
            else:
                cur = await self.conn.execute(
                    """
                    SELECT * FROM office_exits
                    WHERE user_id = ? AND end_time IS NULL
                    ORDER BY id DESC LIMIT 1
                    """,
                    (user_id,),
                )
            row = await cur.fetchone()
            if row is None and exit_id is None:
                # Фолбэк: если открытого нет, ищем последний невозвращённый выход за сегодня
                today_str = now_dt.date().isoformat()
                cur = await self.conn.execute(
                    """
                    SELECT * FROM office_exits
                    WHERE user_id = ? AND work_date = ? AND returned_at IS NULL
                    ORDER BY id DESC LIMIT 1
                    """,
                    (user_id, today_str),
                )
                row = await cur.fetchone()
            if row is None:
                raise DomainError("err_no_open_exit")
            ex = self._row_to_office_exit(row)
            if ex.returned_at is not None and ex.end_time is not None:
                return ex

            start_dt = parse_iso_dt(ex.start_time, self.settings.tz)
            effective_end = max(now_dt, start_dt)
            elapsed_min = calc_minutes(start_dt, effective_end)

            if ex.end_time is None:
                # Живой открытый выход — фиксируем фактическое время возврата и длительность
                next_end_iso = effective_end.isoformat()
                duration = max(1, elapsed_min)
            elif ex.reason_type == "business":
                # Выход по рабочим делам — сохраняем фактическое время отсутствия (0ч вычет)
                next_end_iso = effective_end.isoformat()
                duration = max(1, elapsed_min) if elapsed_min >= 1 else (ex.duration_minutes or 0)
            else:
                # Запланированный личный выход (Часы / Интервал):
                # если человек задержался дольше запланированного — сохраняем реальное большее время;
                # иначе не уменьшаем заранее указанное N время (защита от случайного сброса ретро-записи).
                planned_min = max(1, int(ex.duration_minutes or 1))
                if elapsed_min > planned_min:
                    next_end_iso = effective_end.isoformat()
                    duration = elapsed_min
                else:
                    next_end_iso = ex.end_time
                    duration = planned_min

            await self.conn.execute(
                """
                UPDATE office_exits
                SET end_time = ?, duration_minutes = ?, returned_at = ?
                WHERE id = ?
                """,
                (next_end_iso, duration, effective_end.isoformat(), ex.id),
            )
            if ex.is_deductible:
                await self._recompute_day_deductions_unlocked(
                    ex.user_id, ex.work_date, now_iso
                )
            await self.conn.commit()

            updated_cur = await self.conn.execute(
                "SELECT * FROM office_exits WHERE id = ?",
                (ex.id,),
            )
            updated_row = await updated_cur.fetchone()
            assert updated_row is not None
            return self._row_to_office_exit(updated_row)

    async def delete_office_exit(
        self,
        exit_id: int,
        *,
        user_id: int | None = None,
        now: datetime | None = None,
    ) -> OfficeExit | None:
        now_iso = (now or self.settings.now()).isoformat()
        async with self._lock:
            cur = await self.conn.execute(
                "SELECT * FROM office_exits WHERE id = ?",
                (exit_id,),
            )
            row = await cur.fetchone()
            if row is None:
                return None
            ex = self._row_to_office_exit(row)
            if user_id is not None and ex.user_id != user_id:
                return None
            await self.conn.execute("DELETE FROM office_exits WHERE id = ?", (exit_id,))
            if ex.is_deductible:
                await self._recompute_day_deductions_unlocked(
                    ex.user_id, ex.work_date, now_iso
                )
            await self.conn.commit()
            return ex

    async def get_open_office_exit(
        self,
        user_id: int,
        *,
        work_date: str | None = None,
    ) -> OfficeExit | None:
        if work_date is not None:
            row = await self._fetchone(
                """
                SELECT * FROM office_exits
                WHERE user_id = ? AND work_date = ? AND end_time IS NULL
                ORDER BY id DESC LIMIT 1
                """,
                (user_id, work_date),
            )
        else:
            row = await self._fetchone(
                """
                SELECT * FROM office_exits
                WHERE user_id = ? AND end_time IS NULL
                ORDER BY id DESC LIMIT 1
                """,
                (user_id,),
            )
        return self._row_to_office_exit(row) if row else None

    async def get_office_exits_range(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> list[OfficeExit]:
        if user_id is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM office_exits
                WHERE user_id = ? AND work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, start_time ASC, id ASC
                """,
                (user_id, start_date, end_date),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM office_exits
                WHERE work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, start_time ASC, id ASC
                """,
                (start_date, end_date),
            )
        return [self._row_to_office_exit(r) for r in rows]

    async def get_timesheet(self, user_id: int, work_date: str) -> DailyTimesheet | None:
        row = await self._fetchone(
            "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
            (user_id, work_date),
        )
        return self._row_to_timesheet(row) if row else None

    async def get_timesheets_range(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> list[DailyTimesheet]:
        if user_id is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM daily_timesheets
                WHERE user_id = ? AND work_date BETWEEN ? AND ?
                ORDER BY work_date ASC
                """,
                (user_id, start_date, end_date),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM daily_timesheets
                WHERE work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, user_id ASC
                """,
                (start_date, end_date),
            )
        return [self._row_to_timesheet(r) for r in rows]

    @staticmethod
    def _row_to_presence_session(row: aiosqlite.Row) -> PresenceSession:
        return PresenceSession(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            work_date=str(row["work_date"]),
            start_time=str(row["start_time"]),
            end_time=str(row["end_time"]) if row["end_time"] else None,
            start_marked_by=str(row["start_marked_by"] or "self"),
            end_marked_by=str(row["end_marked_by"]) if row["end_marked_by"] else None,
            note=str(row["note"] or ""),
            created_at=str(row["created_at"]),
        )

    async def _get_presence_sessions_unlocked(
        self,
        user_id: int,
        work_date: str,
    ) -> list[PresenceSession]:
        async with self.conn.execute(
            """
            SELECT * FROM presence_sessions
            WHERE user_id = ? AND work_date = ?
            ORDER BY id ASC
            """,
            (user_id, work_date),
        ) as cur:
            return [self._row_to_presence_session(r) for r in await cur.fetchall()]

    async def get_presence_sessions(
        self,
        user_id: int,
        work_date: str,
    ) -> list[PresenceSession]:
        rows = await self._fetchall(
            """
            SELECT * FROM presence_sessions
            WHERE user_id = ? AND work_date = ?
            ORDER BY id ASC
            """,
            (user_id, work_date),
        )
        return [self._row_to_presence_session(r) for r in rows]

    async def get_presence_sessions_range(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> list[PresenceSession]:
        if user_id is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM presence_sessions
                WHERE user_id = ? AND work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, id ASC
                """,
                (user_id, start_date, end_date),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM presence_sessions
                WHERE work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, user_id ASC, id ASC
                """,
                (start_date, end_date),
            )
        return [self._row_to_presence_session(r) for r in rows]

    async def _close_open_sessions_on_leave_unlocked(
        self,
        user_id: int,
        work_date: str,
        *,
        close_hm: str,
        now_iso: str,
    ) -> None:
        """Закрывает открытую сессию присутствия при переходе на больничный/отпуск посреди дня."""
        sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
        open_sessions = [s for s in sessions if s.end_time is None]
        if open_sessions:
            for s in open_sessions:
                eff_end = close_hm if close_hm >= s.start_time else s.start_time
                await self.conn.execute(
                    """
                    UPDATE presence_sessions
                    SET end_time = ?, end_marked_by = 'self'
                    WHERE id = ?
                    """,
                    (eff_end, s.id),
                )
            return

        # Если сессий ещё не было, но сотрудник ранее уже отметился о приходе сегодня (и не уходил)
        if not sessions:
            ts_cur = await self.conn.execute(
                "SELECT arrival_time, departure_time, arrival_marked_by FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            ts_row = await ts_cur.fetchone()
            if (
                ts_row
                and ts_row["arrival_time"]
                and not ts_row["departure_time"]
                and ts_row["arrival_marked_by"] != "auto"
            ):
                arr_hm = str(ts_row["arrival_time"])
                if close_hm > arr_hm:
                    await self.conn.execute(
                        """
                        INSERT INTO presence_sessions (
                            user_id, work_date, start_time, end_time,
                            start_marked_by, end_marked_by, note, created_at
                        )
                        VALUES (?, ?, ?, ?, ?, 'self', '', ?)
                        """,
                        (
                            user_id,
                            work_date,
                            arr_hm,
                            close_hm,
                            str(ts_row["arrival_marked_by"] or "self"),
                            now_iso,
                        ),
                    )

    async def record_arrival(
        self,
        user_id: int,
        work_date: str,
        *,
        arrival_mode: str = "exact",
        arrival_time: str,
        arrival_time_end: str | None = None,
        marked_by: str = "self",
        actor_telegram_id: int | None = None,
        note: str = "",
        force_present: bool = True,
        checkin_status: str | None = None,
        expected_arrival_time: str | None = None,
        update_checkin_status: bool = False,
        replace_existing_start: bool = False,
        now: datetime | None = None,
    ) -> DailyTimesheet:
        """
        Фиксирует приход сотрудника на рабочее место (точное время или период прихода).
        Если сотрудник уже приходил сегодня и уходил (например, 09:00–12:00), повторный приход
        в 15:00 НЕ перезаписывает 09:00, а открывает новый интервал 15:00–...
        """
        if arrival_mode not in VALID_ARRIVAL_MODES:
            raise ValueError(f"Invalid arrival mode: {arrival_mode}")
        if marked_by not in VALID_ARRIVAL_MARKERS:
            raise ValueError(f"Invalid arrival marked_by: {marked_by}")
        if update_checkin_status and checkin_status is not None and checkin_status not in VALID_CHECKIN_STATUSES:
            raise ValueError(f"Invalid checkin_status: {checkin_status}")
        date.fromisoformat(work_date)

        norm_start = normalize_arrival_hhmm(arrival_time)
        norm_end: str | None = None
        if arrival_mode == "range":
            if not arrival_time_end:
                raise ValueError("arrival_time_end is required for range mode")
            norm_end = normalize_arrival_hhmm(arrival_time_end)
            if norm_end <= norm_start:
                raise ValueError("Arrival period end must be after start")
        norm_eta: str | None = None
        if expected_arrival_time:
            norm_eta = normalize_arrival_hhmm(expected_arrival_time)

        cleaned_note = " ".join(note.split())[:250]
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        manual_flag = 1 if marked_by == "admin" else 0

        async with self._lock:
            existing_cur = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing_row = await existing_cur.fetchone()
            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)

            # Если раньше в БД был уход без presence_sessions (старые записи) — аккуратно восстановим 1-й интервал
            if not sessions and existing_row is not None and existing_row["departure_time"]:
                prev_dep = str(existing_row["departure_time"])
                prev_arr = (
                    str(existing_row["arrival_time"])
                    if existing_row["arrival_time"]
                    else min(self.settings.work_start_str, prev_dep)
                )
                if prev_arr > prev_dep:
                    prev_arr = prev_dep
                await self.conn.execute(
                    """
                    INSERT INTO presence_sessions (
                        user_id, work_date, start_time, end_time,
                        start_marked_by, end_marked_by, note, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, '', ?)
                    """,
                    (
                        user_id,
                        work_date,
                        prev_arr,
                        prev_dep,
                        str(existing_row["arrival_marked_by"] or "self"),
                        str(existing_row["departure_marked_by"] or "self"),
                        now_iso,
                    ),
                )
                sessions = await self._get_presence_sessions_unlocked(user_id, work_date)

            open_sessions = [s for s in sessions if s.end_time is None]
            closed_sessions = [s for s in sessions if s.end_time is not None]

            # Сохраняем первый (самый ранний) приход дня в daily_timesheets.arrival_time,
            # чтобы повторный приход в 15:00 не стирал 09:00!
            eff_arr_mode = arrival_mode
            eff_arr_start = norm_start
            eff_arr_end = norm_end
            eff_arr_marked_by = marked_by
            clear_dep = False

            if replace_existing_start and sessions:
                await self.conn.execute(
                    """
                    UPDATE presence_sessions
                    SET start_time = ?, start_marked_by = ?
                    WHERE id = ?
                    """,
                    (norm_start, marked_by, sessions[0].id),
                )
                eff_arr_mode = arrival_mode
                eff_arr_start = norm_start
                eff_arr_end = norm_end
                eff_arr_marked_by = marked_by
            elif marked_by in ("self", "auto"):
                if open_sessions:
                    # Уже открыта активная сессия — не стираем более ранний приход
                    first_s = sessions[0]
                    eff_arr_start = first_s.start_time
                    if existing_row and existing_row["arrival_time"]:
                        eff_arr_mode = str(existing_row["arrival_mode"] or "exact")
                        eff_arr_start = str(existing_row["arrival_time"])
                        eff_arr_end = (
                            str(existing_row["arrival_time_end"])
                            if existing_row["arrival_time_end"]
                            else None
                        )
                        eff_arr_marked_by = str(existing_row["arrival_marked_by"] or marked_by)
                    clear_dep = marked_by == "self"
                elif closed_sessions:
                    # Сотрудник уже был в офисе (например, 09:00–12:00), ушёл, а теперь вернулся в 15:00!
                    await self.conn.execute(
                        """
                        INSERT INTO presence_sessions (
                            user_id, work_date, start_time, end_time,
                            start_marked_by, end_marked_by, note, created_at
                        )
                        VALUES (?, ?, ?, NULL, ?, NULL, ?, ?)
                        """,
                        (user_id, work_date, norm_start, marked_by, cleaned_note, now_iso),
                    )
                    # Сохраняем самый ранний приход дня (09:00)
                    earliest = min(s.start_time for s in closed_sessions)
                    if earliest < norm_start:
                        eff_arr_start = earliest
                        eff_arr_mode = (
                            str(existing_row["arrival_mode"] or "exact")
                            if existing_row and existing_row["arrival_time"]
                            else "exact"
                        )
                        eff_arr_end = (
                            str(existing_row["arrival_time_end"])
                            if existing_row and existing_row["arrival_time_end"]
                            else None
                        )
                        eff_arr_marked_by = (
                            str(existing_row["arrival_marked_by"] or marked_by)
                            if existing_row and existing_row["arrival_marked_by"]
                            else marked_by
                        )
                    clear_dep = True
                else:
                    # Первый приход за день
                    await self.conn.execute(
                        """
                        INSERT INTO presence_sessions (
                            user_id, work_date, start_time, end_time,
                            start_marked_by, end_marked_by, note, created_at
                        )
                        VALUES (?, ?, ?, NULL, ?, NULL, ?, ?)
                        """,
                        (user_id, work_date, norm_start, marked_by, cleaned_note, now_iso),
                    )
                    clear_dep = True
            else:
                # Админ отмечает или корректирует время прихода
                if not sessions:
                    await self.conn.execute(
                        """
                        INSERT INTO presence_sessions (
                            user_id, work_date, start_time, end_time,
                            start_marked_by, end_marked_by, note, created_at
                        )
                        VALUES (?, ?, ?, NULL, 'admin', NULL, ?, ?)
                        """,
                        (user_id, work_date, norm_start, cleaned_note, now_iso),
                    )
                elif len(sessions) == 1:
                    s0 = sessions[0]
                    if s0.end_time and norm_start > s0.end_time:
                        # Админ открывает новый интервал после предыдущего ухода
                        await self.conn.execute(
                            """
                            INSERT INTO presence_sessions (
                                user_id, work_date, start_time, end_time,
                                start_marked_by, end_marked_by, note, created_at
                            )
                            VALUES (?, ?, ?, NULL, 'admin', NULL, ?, ?)
                            """,
                            (user_id, work_date, norm_start, cleaned_note, now_iso),
                        )
                        eff_arr_start = s0.start_time
                        clear_dep = True
                    else:
                        await self.conn.execute(
                            """
                            UPDATE presence_sessions
                            SET start_time = ?, start_marked_by = 'admin'
                            WHERE id = ?
                            """,
                            (norm_start, s0.id),
                        )
                else:
                    last_s = sessions[-1]
                    if last_s.end_time and norm_start >= last_s.end_time:
                        await self.conn.execute(
                            """
                            INSERT INTO presence_sessions (
                                user_id, work_date, start_time, end_time,
                                start_marked_by, end_marked_by, note, created_at
                            )
                            VALUES (?, ?, ?, NULL, 'admin', NULL, ?, ?)
                            """,
                            (user_id, work_date, norm_start, cleaned_note, now_iso),
                        )
                        eff_arr_start = min(s.start_time for s in sessions)
                        clear_dep = True
                    else:
                        await self.conn.execute(
                            """
                            UPDATE presence_sessions
                            SET start_time = ?, start_marked_by = 'admin'
                            WHERE id = ?
                            """,
                            (norm_start, sessions[0].id),
                        )

            # Учитываем возможные личные выходы за эту дату, если строки ещё нет
            ded_cur = await self.conn.execute(
                """
                SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
                FROM office_exits
                WHERE user_id = ? AND work_date = ?
                  AND is_deductible = 1 AND duration_minutes IS NOT NULL
                """,
                (user_id, work_date),
            )
            ded_row = await ded_cur.fetchone()
            init_deducted = max(0, int(ded_row["total_deducted"] or 0)) if ded_row else 0

            status_expr = "'present'" if force_present else "daily_timesheets.status"
            dep_reset_sql = (
                """,
                    departure_time = NULL,
                    departure_marked_by = NULL,
                    departure_marked_by_id = NULL"""
                if clear_dep
                else ""
            )
            eff_cs = (
                checkin_status
                if update_checkin_status
                else (
                    str(existing_row["checkin_status"])
                    if (existing_row is not None and "checkin_status" in existing_row.keys() and existing_row["checkin_status"] is not None)
                    else None
                )
            )
            eff_eta = (
                norm_eta
                if update_checkin_status
                else (
                    str(existing_row["expected_arrival_time"])
                    if (existing_row is not None and "expected_arrival_time" in existing_row.keys() and existing_row["expected_arrival_time"] is not None)
                    else None
                )
            )
            cs_update_sql = (
                """,
                    checkin_status = excluded.checkin_status,
                    expected_arrival_time = excluded.expected_arrival_time"""
                if update_checkin_status
                else ""
            )
            await self.conn.execute(
                f"""
                INSERT INTO daily_timesheets (
                    user_id, work_date, status, deducted_minutes,
                    worked_minutes_override, note, is_manual_override,
                    updated_by_telegram_id, updated_at,
                    arrival_mode, arrival_time, arrival_time_end,
                    arrival_marked_by, arrival_marked_by_id,
                    checkin_status, expected_arrival_time
                )
                VALUES (?, ?, 'present', ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, work_date) DO UPDATE SET
                    status = {status_expr},
                    note = CASE
                        WHEN excluded.note != '' THEN excluded.note
                        ELSE daily_timesheets.note
                    END,
                    is_manual_override = CASE
                        WHEN excluded.is_manual_override = 1 THEN 1
                        ELSE daily_timesheets.is_manual_override
                    END,
                    updated_by_telegram_id = excluded.updated_by_telegram_id,
                    updated_at = excluded.updated_at,
                    arrival_mode = excluded.arrival_mode,
                    arrival_time = excluded.arrival_time,
                    arrival_time_end = excluded.arrival_time_end,
                    arrival_marked_by = excluded.arrival_marked_by,
                    arrival_marked_by_id = excluded.arrival_marked_by_id{dep_reset_sql}{cs_update_sql}
                """,
                (
                    user_id,
                    work_date,
                    init_deducted,
                    cleaned_note,
                    manual_flag,
                    actor_telegram_id,
                    now_iso,
                    eff_arr_mode,
                    eff_arr_start,
                    eff_arr_end,
                    eff_arr_marked_by,
                    actor_telegram_id,
                    eff_cs,
                    eff_eta,
                ),
            )
            # Если приход принудительно переводит день в 'present', убираем конфликтующий отпуск/больничный/удалёнку за эту дату
            if force_present:
                await self._exclude_date_from_leave_events_unlocked(user_id, work_date)

            await self.conn.commit()
            async with self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            ) as cur:
                row = await cur.fetchone()
            assert row is not None
            return self._row_to_timesheet(row)

    async def _exclude_date_from_leave_events_unlocked(
        self,
        user_id: int,
        work_date: str,
    ) -> None:
        """Удаляет или аккуратно разрезает заявки leave_events, накрывающие work_date (под self._lock)."""
        async with self.conn.execute(
            """
            SELECT * FROM leave_events
            WHERE user_id = ? AND start_date <= ? AND end_date >= ?
              AND COALESCE(day_scope, 'full') = 'full'
            """,
            (user_id, work_date, work_date),
        ) as cur:
            rows = list(await cur.fetchall())
        if not rows:
            return
        d_target = date.fromisoformat(work_date)
        d_prev = (d_target - timedelta(days=1)).isoformat()
        d_next = (d_target + timedelta(days=1)).isoformat()
        for row in rows:
            lv = self._row_to_leave_event(row)
            if lv.start_date == work_date and lv.end_date == work_date:
                await self.conn.execute("DELETE FROM leave_events WHERE id = ?", (lv.id,))
            elif lv.start_date == work_date:
                await self.conn.execute(
                    "UPDATE leave_events SET start_date = ? WHERE id = ?",
                    (d_next, lv.id),
                )
            elif lv.end_date == work_date:
                await self.conn.execute(
                    "UPDATE leave_events SET end_date = ? WHERE id = ?",
                    (d_prev, lv.id),
                )
            else:
                await self.conn.execute(
                    "UPDATE leave_events SET end_date = ? WHERE id = ?",
                    (d_prev, lv.id),
                )
                await self.conn.execute(
                    """
                    INSERT INTO leave_events (
                        user_id, event_type, start_date, end_date,
                        comment, created_by_telegram_id, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lv.user_id,
                        lv.event_type,
                        d_next,
                        lv.end_date,
                        lv.comment,
                        lv.created_by_telegram_id,
                        lv.created_at,
                    ),
                )

    async def auto_start_user_workday(
        self,
        user_id: int,
        work_date: str,
        *,
        start_time: str,
        now: datetime | None = None,
    ) -> bool:
        """
        Автоматически запускает отсчёт рабочего дня (например, с 09:00),
        если за эту дату ещё нет ручной отметки, ухода, отпуска/больничного/удалёнки.
        """
        date.fromisoformat(work_date)
        norm_start = normalize_arrival_hhmm(start_time)
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()

        async with self._lock:
            cur = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing = await cur.fetchone()
            await cur.close()
            if existing is not None:
                keys = existing.keys()
                ex_status = str(existing["status"] or "present")
                ex_dep = existing["departure_time"] if "departure_time" in keys else None
                ex_arr = existing["arrival_time"] if "arrival_time" in keys else None
                ex_cs = existing["checkin_status"] if "checkin_status" in keys else None
                if ex_status != "present" or ex_dep or ex_arr or ex_cs is not None:
                    return False

            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
            if sessions:
                return False

            ded_cur = await self.conn.execute(
                """
                SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
                FROM office_exits
                WHERE user_id = ? AND work_date = ?
                  AND is_deductible = 1 AND duration_minutes IS NOT NULL
                """,
                (user_id, work_date),
            )
            ded_row = await ded_cur.fetchone()
            init_deducted = max(0, int(ded_row["total_deducted"] or 0)) if ded_row else 0

            await self.conn.execute(
                """
                INSERT INTO presence_sessions (
                    user_id, work_date, start_time, end_time,
                    start_marked_by, end_marked_by, note, created_at
                )
                VALUES (?, ?, ?, NULL, 'auto', NULL, '', ?)
                """,
                (user_id, work_date, norm_start, now_iso),
            )
            await self.conn.execute(
                """
                INSERT INTO daily_timesheets (
                    user_id, work_date, status, deducted_minutes,
                    worked_minutes_override, note, is_manual_override,
                    updated_by_telegram_id, updated_at,
                    arrival_mode, arrival_time, arrival_time_end,
                    arrival_marked_by, arrival_marked_by_id,
                    checkin_status, expected_arrival_time
                )
                VALUES (?, ?, 'present', ?, NULL, '', 0, NULL, ?, 'exact', ?, NULL, 'auto', NULL, 'auto', NULL)
                ON CONFLICT(user_id, work_date) DO UPDATE SET
                    status = 'present',
                    updated_at = excluded.updated_at,
                    arrival_mode = 'exact',
                    arrival_time = excluded.arrival_time,
                    arrival_time_end = NULL,
                    arrival_marked_by = 'auto',
                    arrival_marked_by_id = NULL,
                    checkin_status = 'auto',
                    expected_arrival_time = NULL
                """,
                (user_id, work_date, init_deducted, now_iso, norm_start),
            )
            await self.conn.commit()
            return True

    async def confirm_morning_on_time(
        self,
        user_id: int,
        work_date: str,
        *,
        default_start_time: str,
        actor_telegram_id: int | None = None,
        now: datetime | None = None,
    ) -> DailyTimesheet:
        """Подтверждает статус «На месте», сохраняя старт с 09:00 (или текущего времени, если ещё не запущено)."""
        date.fromisoformat(work_date)
        norm_default = normalize_arrival_hhmm(default_start_time)
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()

        async with self._lock:
            cur = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing = await cur.fetchone()
            await cur.close()

            eff_start = norm_default
            clear_dep = False
            if existing is not None:
                keys = existing.keys()
                ex_arr = str(existing["arrival_time"]) if existing["arrival_time"] else None
                ex_cs = str(existing["checkin_status"]) if ("checkin_status" in keys and existing["checkin_status"]) else None
                ex_dep_by = str(existing["departure_marked_by"]) if ("departure_marked_by" in keys and existing["departure_marked_by"]) else None
                if ex_arr and ex_cs in (None, "auto", "on_time"):
                    eff_start = ex_arr
                if ex_dep_by == "auto":
                    clear_dep = True

            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
            if not sessions:
                await self.conn.execute(
                    """
                    INSERT INTO presence_sessions (
                        user_id, work_date, start_time, end_time,
                        start_marked_by, end_marked_by, note, created_at
                    )
                    VALUES (?, ?, ?, NULL, 'self', NULL, '', ?)
                    """,
                    (user_id, work_date, eff_start, now_iso),
                )
            else:
                s0 = sessions[0]
                new_s0_start = eff_start if s0.start_marked_by == "auto" else s0.start_time
                await self.conn.execute(
                    """
                    UPDATE presence_sessions
                    SET start_time = ?, start_marked_by = 'self'
                    WHERE id = ?
                    """,
                    (new_s0_start, s0.id),
                )

            ded_cur = await self.conn.execute(
                """
                SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
                FROM office_exits
                WHERE user_id = ? AND work_date = ?
                  AND is_deductible = 1 AND duration_minutes IS NOT NULL
                """,
                (user_id, work_date),
            )
            ded_row = await ded_cur.fetchone()
            init_deducted = max(0, int(ded_row["total_deducted"] or 0)) if ded_row else 0

            dep_reset_sql = (
                """,
                    departure_time = NULL,
                    departure_marked_by = NULL,
                    departure_marked_by_id = NULL"""
                if clear_dep
                else ""
            )
            await self.conn.execute(
                f"""
                INSERT INTO daily_timesheets (
                    user_id, work_date, status, deducted_minutes,
                    worked_minutes_override, note, is_manual_override,
                    updated_by_telegram_id, updated_at,
                    arrival_mode, arrival_time, arrival_time_end,
                    arrival_marked_by, arrival_marked_by_id,
                    checkin_status, expected_arrival_time
                )
                VALUES (?, ?, 'present', ?, NULL, '', 0, ?, ?, 'exact', ?, NULL, 'self', ?, 'on_time', NULL)
                ON CONFLICT(user_id, work_date) DO UPDATE SET
                    status = 'present',
                    updated_by_telegram_id = excluded.updated_by_telegram_id,
                    updated_at = excluded.updated_at,
                    arrival_mode = 'exact',
                    arrival_time = excluded.arrival_time,
                    arrival_time_end = NULL,
                    arrival_marked_by = 'self',
                    arrival_marked_by_id = excluded.arrival_marked_by_id,
                    checkin_status = 'on_time',
                    expected_arrival_time = NULL{dep_reset_sql}
                """,
                (user_id, work_date, init_deducted, actor_telegram_id, now_iso, eff_start, actor_telegram_id),
            )
            await self._exclude_date_from_leave_events_unlocked(user_id, work_date)
            await self.conn.commit()
            sel = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            row = await sel.fetchone()
            await sel.close()
            assert row is not None
            return self._row_to_timesheet(row)

    async def mark_morning_late(
        self,
        user_id: int,
        work_date: str,
        *,
        expected_arrival_time: str | None = None,
        actual_arrival_time: str | None = None,
        default_start_time: str | None = None,
        actor_telegram_id: int | None = None,
        now: datetime | None = None,
    ) -> DailyTimesheet:
        """Фиксирует статус «Немного опаздывает», ожидаемое время (ETA) и/или фактическое время старта."""
        date.fromisoformat(work_date)
        norm_eta = normalize_arrival_hhmm(expected_arrival_time) if expected_arrival_time else None
        norm_actual = normalize_arrival_hhmm(actual_arrival_time) if actual_arrival_time else None
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()

        async with self._lock:
            cur = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            existing = await cur.fetchone()
            await cur.close()

            ex_eta = (
                str(existing["expected_arrival_time"])
                if (existing is not None and "expected_arrival_time" in existing.keys() and existing["expected_arrival_time"])
                else None
            )
            ex_arr = (
                str(existing["arrival_time"])
                if (existing is not None and existing["arrival_time"])
                else None
            )
            ex_arr_by = (
                str(existing["arrival_marked_by"])
                if (existing is not None and existing["arrival_marked_by"])
                else None
            )

            eff_eta = norm_eta if norm_eta is not None else ex_eta
            eff_arr = (
                norm_actual
                or norm_eta
                or ex_arr
                or normalize_arrival_hhmm(default_start_time or self.settings.work_start_str)
            )
            eff_marker = "self" if (norm_actual or norm_eta) else (ex_arr_by or "auto")

            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
            if not sessions:
                await self.conn.execute(
                    """
                    INSERT INTO presence_sessions (
                        user_id, work_date, start_time, end_time,
                        start_marked_by, end_marked_by, note, created_at
                    )
                    VALUES (?, ?, ?, NULL, ?, NULL, '', ?)
                    """,
                    (user_id, work_date, eff_arr, eff_marker, now_iso),
                )
            else:
                await self.conn.execute(
                    """
                    UPDATE presence_sessions
                    SET start_time = ?, start_marked_by = ?
                    WHERE id = ?
                    """,
                    (eff_arr, eff_marker, sessions[0].id),
                )

            ded_cur = await self.conn.execute(
                """
                SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
                FROM office_exits
                WHERE user_id = ? AND work_date = ?
                  AND is_deductible = 1 AND duration_minutes IS NOT NULL
                """,
                (user_id, work_date),
            )
            ded_row = await ded_cur.fetchone()
            init_deducted = max(0, int(ded_row["total_deducted"] or 0)) if ded_row else 0

            await self.conn.execute(
                """
                INSERT INTO daily_timesheets (
                    user_id, work_date, status, deducted_minutes,
                    worked_minutes_override, note, is_manual_override,
                    updated_by_telegram_id, updated_at,
                    arrival_mode, arrival_time, arrival_time_end,
                    arrival_marked_by, arrival_marked_by_id,
                    checkin_status, expected_arrival_time
                )
                VALUES (?, ?, 'present', ?, NULL, '', 0, ?, ?, 'exact', ?, NULL, ?, ?, 'late', ?)
                ON CONFLICT(user_id, work_date) DO UPDATE SET
                    status = 'present',
                    updated_by_telegram_id = excluded.updated_by_telegram_id,
                    updated_at = excluded.updated_at,
                    arrival_mode = 'exact',
                    arrival_time = excluded.arrival_time,
                    arrival_time_end = NULL,
                    arrival_marked_by = excluded.arrival_marked_by,
                    arrival_marked_by_id = excluded.arrival_marked_by_id,
                    checkin_status = 'late',
                    expected_arrival_time = excluded.expected_arrival_time
                """,
                (
                    user_id,
                    work_date,
                    init_deducted,
                    actor_telegram_id,
                    now_iso,
                    eff_arr,
                    eff_marker,
                    actor_telegram_id,
                    eff_eta,
                ),
            )
            await self._exclude_date_from_leave_events_unlocked(user_id, work_date)
            await self.conn.commit()
            sel = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            row = await sel.fetchone()
            await sel.close()
            assert row is not None
            return self._row_to_timesheet(row)

    async def clear_arrival(
        self,
        user_id: int,
        work_date: str,
        *,
        now: datetime | None = None,
    ) -> None:
        """Снимает отметку времени прихода за указанный день."""
        date.fromisoformat(work_date)
        now_iso = (now or self.settings.now()).isoformat()
        async with self._lock:
            await self.conn.execute(
                """
                UPDATE daily_timesheets
                SET arrival_mode = NULL,
                    arrival_time = NULL,
                    arrival_time_end = NULL,
                    arrival_marked_by = NULL,
                    arrival_marked_by_id = NULL,
                    checkin_status = NULL,
                    expected_arrival_time = NULL,
                    updated_at = ?
                WHERE user_id = ? AND work_date = ?
                """,
                (now_iso, user_id, work_date),
            )
            await self.conn.execute(
                "DELETE FROM presence_sessions WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            await self._recompute_day_deductions_unlocked(user_id, work_date, now_iso)
            await self.conn.commit()

    async def admin_upsert_timesheet(
        self,
        user_id: int,
        work_date: str,
        *,
        status: str,
        deducted_minutes: int = 0,
        worked_minutes_override: int | None = None,
        note: str = "",
        admin_telegram_id: int | None = None,
        arrival_mode: str | None = None,
        arrival_time: str | None = None,
        arrival_time_end: str | None = None,
        update_arrival: bool = False,
        departure_time: str | None = None,
        update_departure: bool = False,
        checkin_status: str | None = None,
        expected_arrival_time: str | None = None,
        update_checkin_status: bool = False,
        now: datetime | None = None,
    ) -> DailyTimesheet:
        if status not in VALID_TIMESHEET_STATUSES:
            raise ValueError(f"Invalid timesheet status: {status}")
        # Проверяем формат даты
        date.fromisoformat(work_date)
        deducted = max(0, min(24 * 60, int(deducted_minutes)))
        override = (
            max(0, min(24 * 60, int(worked_minutes_override)))
            if worked_minutes_override is not None
            else None
        )
        cleaned_note = " ".join(note.split())[:250]
        now_iso = (now or self.settings.now()).isoformat()

        norm_arr_mode: str | None = None
        norm_arr_start: str | None = None
        norm_arr_end: str | None = None
        arr_marked_by: str | None = None
        arr_marked_by_id: int | None = None
        if update_arrival and arrival_mode:
            if arrival_mode not in VALID_ARRIVAL_MODES:
                raise ValueError(f"Invalid arrival mode: {arrival_mode}")
            if not arrival_time:
                raise ValueError("arrival_time is required")
            norm_arr_mode = arrival_mode
            norm_arr_start = normalize_arrival_hhmm(arrival_time)
            if arrival_mode == "range":
                if not arrival_time_end:
                    raise ValueError("arrival_time_end is required for range mode")
                norm_arr_end = normalize_arrival_hhmm(arrival_time_end)
                if norm_arr_end <= norm_arr_start:
                    raise ValueError("Arrival period end must be after start")
            arr_marked_by = "admin"
            arr_marked_by_id = admin_telegram_id

        norm_dep: str | None = None
        if update_departure and departure_time:
            norm_dep = normalize_arrival_hhmm(departure_time)

        norm_cs: str | None = None
        norm_eta: str | None = None
        should_write_cs = False
        if status != "present":
            should_write_cs = True
            norm_cs = None
            norm_eta = None
        elif update_checkin_status:
            if checkin_status is not None and checkin_status != "" and checkin_status not in VALID_CHECKIN_STATUSES:
                raise ValueError(f"Invalid checkin_status: {checkin_status}")
            should_write_cs = True
            norm_cs = checkin_status or None
            norm_eta = normalize_arrival_hhmm(expected_arrival_time) if expected_arrival_time else None

        async with self._lock:
            if update_arrival:
                await self.conn.execute(
                    """
                    INSERT INTO daily_timesheets (
                        user_id, work_date, status, deducted_minutes,
                        worked_minutes_override, note, is_manual_override,
                        updated_by_telegram_id, updated_at,
                        arrival_mode, arrival_time, arrival_time_end,
                        arrival_marked_by, arrival_marked_by_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, work_date) DO UPDATE SET
                        status = excluded.status,
                        deducted_minutes = excluded.deducted_minutes,
                        worked_minutes_override = excluded.worked_minutes_override,
                        note = excluded.note,
                        is_manual_override = 1,
                        updated_by_telegram_id = excluded.updated_by_telegram_id,
                        updated_at = excluded.updated_at,
                        arrival_mode = excluded.arrival_mode,
                        arrival_time = excluded.arrival_time,
                        arrival_time_end = excluded.arrival_time_end,
                        arrival_marked_by = excluded.arrival_marked_by,
                        arrival_marked_by_id = excluded.arrival_marked_by_id
                    """,
                    (
                        user_id,
                        work_date,
                        status,
                        deducted,
                        override,
                        cleaned_note,
                        admin_telegram_id,
                        now_iso,
                        norm_arr_mode,
                        norm_arr_start,
                        norm_arr_end,
                        arr_marked_by,
                        arr_marked_by_id,
                    ),
                )
            else:
                await self.conn.execute(
                    """
                    INSERT INTO daily_timesheets (
                        user_id, work_date, status, deducted_minutes,
                        worked_minutes_override, note, is_manual_override,
                        updated_by_telegram_id, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
                    ON CONFLICT(user_id, work_date) DO UPDATE SET
                        status = excluded.status,
                        deducted_minutes = excluded.deducted_minutes,
                        worked_minutes_override = excluded.worked_minutes_override,
                        note = excluded.note,
                        is_manual_override = 1,
                        updated_by_telegram_id = excluded.updated_by_telegram_id,
                        updated_at = excluded.updated_at
                    """,
                    (
                        user_id,
                        work_date,
                        status,
                        deducted,
                        override,
                        cleaned_note,
                        admin_telegram_id,
                        now_iso,
                    ),
                )
            if should_write_cs:
                if status != "present" or norm_cs in (None, "on_time"):
                    await self.conn.execute(
                        """
                        UPDATE daily_timesheets
                        SET checkin_status = ?, expected_arrival_time = ?
                        WHERE user_id = ? AND work_date = ?
                        """,
                        (norm_cs, norm_eta, user_id, work_date),
                    )
                else:
                    await self.conn.execute(
                        """
                        UPDATE daily_timesheets
                        SET checkin_status = ?,
                            expected_arrival_time = CASE
                                WHEN ? IS NOT NULL THEN ?
                                ELSE expected_arrival_time
                            END
                        WHERE user_id = ? AND work_date = ?
                        """,
                        (norm_cs, norm_eta, norm_eta, user_id, work_date),
                    )
            if update_departure:
                dep_marker = "admin" if norm_dep else None
                dep_marker_id = admin_telegram_id if norm_dep else None
                await self.conn.execute(
                    """
                    UPDATE daily_timesheets
                    SET departure_time = ?,
                        departure_marked_by = ?,
                        departure_marked_by_id = ?
                    WHERE user_id = ? AND work_date = ?
                    """,
                    (norm_dep, dep_marker, dep_marker_id, user_id, work_date),
                )

            # Синхронизируем presence_sessions с ручными правками админа (приход / уход / статус)
            async with self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            ) as cur_after:
                ts_after = await cur_after.fetchone()
            assert ts_after is not None

            if update_arrival or update_departure:
                eff_arr = str(ts_after["arrival_time"]) if ts_after["arrival_time"] else None
                eff_dep = str(ts_after["departure_time"]) if ts_after["departure_time"] else None
                sessions = await self._get_presence_sessions_unlocked(user_id, work_date)

                if update_arrival and eff_arr is None and (not update_departure or eff_dep is None):
                    if eff_dep is None:
                        await self.conn.execute(
                            "DELETE FROM presence_sessions WHERE user_id = ? AND work_date = ?",
                            (user_id, work_date),
                        )
                        sessions = []

                if eff_arr is not None:
                    if not sessions:
                        s_end = eff_dep if (eff_dep and eff_dep >= eff_arr) else (eff_arr if eff_dep else None)
                        await self.conn.execute(
                            """
                            INSERT INTO presence_sessions (
                                user_id, work_date, start_time, end_time,
                                start_marked_by, end_marked_by, note, created_at
                            )
                            VALUES (?, ?, ?, ?, 'admin', ?, ?, ?)
                            """,
                            (
                                user_id,
                                work_date,
                                eff_arr,
                                s_end,
                                "admin" if s_end else None,
                                cleaned_note,
                                now_iso,
                            ),
                        )
                    else:
                        if update_arrival:
                            first_s = sessions[0]
                            upd_end = first_s.end_time
                            if upd_end and upd_end < eff_arr:
                                upd_end = eff_arr
                            await self.conn.execute(
                                """
                                UPDATE presence_sessions
                                SET start_time = ?, end_time = ?, start_marked_by = 'admin'
                                WHERE id = ?
                                """,
                                (eff_arr, upd_end, first_s.id),
                            )
                        if update_departure:
                            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
                            if eff_dep is not None:
                                open_s = [s for s in sessions if s.end_time is None]
                                if open_s:
                                    for s in open_s:
                                        s_end = eff_dep if eff_dep >= s.start_time else s.start_time
                                        await self.conn.execute(
                                            """
                                            UPDATE presence_sessions
                                            SET end_time = ?, end_marked_by = 'admin'
                                            WHERE id = ?
                                            """,
                                            (s_end, s.id),
                                        )
                                elif sessions:
                                    last_s = sessions[-1]
                                    s_end = eff_dep if eff_dep >= last_s.start_time else last_s.start_time
                                    await self.conn.execute(
                                        """
                                        UPDATE presence_sessions
                                        SET end_time = ?, end_marked_by = 'admin'
                                        WHERE id = ?
                                        """,
                                        (s_end, last_s.id),
                                    )
                            else:
                                # Уход очищен админом — переоткрываем последнюю сессию
                                if sessions and sessions[-1].end_time is not None:
                                    await self.conn.execute(
                                        """
                                        UPDATE presence_sessions
                                        SET end_time = NULL, end_marked_by = NULL
                                        WHERE id = ?
                                        """,
                                        (sessions[-1].id,),
                                    )
                elif update_departure:
                    if eff_dep is not None:
                        if not sessions:
                            s_start = min(self.settings.work_start_str, eff_dep)
                            await self.conn.execute(
                                """
                                INSERT INTO presence_sessions (
                                    user_id, work_date, start_time, end_time,
                                    start_marked_by, end_marked_by, note, created_at
                                )
                                VALUES (?, ?, ?, ?, 'auto', 'admin', ?, ?)
                                """,
                                (user_id, work_date, s_start, eff_dep, cleaned_note, now_iso),
                            )
                        else:
                            last_s = sessions[-1]
                            s_end = eff_dep if eff_dep >= last_s.start_time else last_s.start_time
                            await self.conn.execute(
                                """
                                UPDATE presence_sessions
                                SET end_time = ?, end_marked_by = 'admin'
                                WHERE id = ?
                                """,
                                (s_end, last_s.id),
                            )
                    else:
                        if sessions and sessions[-1].end_time is not None:
                            await self.conn.execute(
                                """
                                UPDATE presence_sessions
                                SET end_time = NULL, end_marked_by = NULL
                                WHERE id = ?
                                """,
                                (sessions[-1].id,),
                            )

            await self.conn.commit()
            return self._row_to_timesheet(ts_after)

    async def _close_open_exits_and_workdays_unlocked(
        self,
        user_id: int,
        work_date: str,
        close_dt: datetime,
    ) -> None:
        """Закрывает все открытые выходы из офиса и legacy-смены за указанную дату (под self._lock)."""
        ex_cur = await self.conn.execute(
            """
            SELECT * FROM office_exits
            WHERE user_id = ? AND work_date = ? AND end_time IS NULL
            ORDER BY id ASC
            """,
            (user_id, work_date),
        )
        ex_rows = await ex_cur.fetchall()
        for row in ex_rows:
            ex = self._row_to_office_exit(row)
            start_dt = parse_iso_dt(ex.start_time, self.settings.tz)
            effective_end = max(close_dt, start_dt)
            duration = max(1, calc_minutes(start_dt, effective_end))
            await self.conn.execute(
                """
                UPDATE office_exits
                SET end_time = ?, duration_minutes = ?, returned_at = ?
                WHERE id = ?
                """,
                (effective_end.isoformat(), duration, effective_end.isoformat(), ex.id),
            )

        wd_cur = await self.conn.execute(
            """
            SELECT * FROM work_days
            WHERE user_id = ? AND work_date = ? AND current_status != 'finished'
            """,
            (user_id, work_date),
        )
        wd_rows = await wd_cur.fetchall()
        for wrow in wd_rows:
            wd_id = int(wrow["id"])
            await self._close_open_segments_unlocked(wd_id, close_dt)
            await self._close_open_absences_unlocked(wd_id, close_dt)
            await self.conn.execute(
                """
                UPDATE work_days
                SET current_status = 'finished',
                    current_mode = NULL,
                    end_time = ?
                WHERE id = ?
                """,
                (close_dt.isoformat(), wd_id),
            )

    async def _upsert_departure_unlocked(
        self,
        user_id: int,
        work_date: str,
        *,
        norm_dep: str,
        marked_by: str,
        actor_telegram_id: int | None,
        cleaned_note: str,
        now_dt: datetime,
    ) -> DailyTimesheet:
        now_iso = now_dt.isoformat()
        await self._close_open_exits_and_workdays_unlocked(user_id, work_date, now_dt)

        ded_cur = await self.conn.execute(
            """
            SELECT COALESCE(SUM(duration_minutes), 0) AS total_deducted
            FROM office_exits
            WHERE user_id = ? AND work_date = ?
              AND is_deductible = 1 AND duration_minutes IS NOT NULL
            """,
            (user_id, work_date),
        )
        ded_row = await ded_cur.fetchone()
        init_deducted = max(0, int(ded_row["total_deducted"] or 0)) if ded_row else 0

        existing_cur = await self.conn.execute(
            "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
            (user_id, work_date),
        )
        existing_row = await existing_cur.fetchone()

        if existing_row is None:
            await self.conn.execute(
                """
                INSERT INTO daily_timesheets (
                    user_id, work_date, status, deducted_minutes,
                    worked_minutes_override, note, is_manual_override,
                    updated_by_telegram_id, updated_at,
                    departure_time, departure_marked_by, departure_marked_by_id
                )
                VALUES (?, ?, 'present', ?, NULL, ?, 0, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    work_date,
                    init_deducted,
                    cleaned_note,
                    actor_telegram_id,
                    now_iso,
                    norm_dep,
                    marked_by,
                    actor_telegram_id,
                ),
            )
        else:
            is_manual = bool(existing_row["is_manual_override"])
            next_ded = (
                int(existing_row["deducted_minutes"] or 0)
                if is_manual
                else init_deducted
            )
            next_note = cleaned_note if cleaned_note else str(existing_row["note"] or "")
            await self.conn.execute(
                """
                UPDATE daily_timesheets
                SET deducted_minutes = ?,
                    note = ?,
                    updated_by_telegram_id = COALESCE(?, updated_by_telegram_id),
                    updated_at = ?,
                    departure_time = ?,
                    departure_marked_by = ?,
                    departure_marked_by_id = ?
                WHERE user_id = ? AND work_date = ?
                """,
                (
                    next_ded,
                    next_note,
                    actor_telegram_id,
                    now_iso,
                    norm_dep,
                    marked_by,
                    actor_telegram_id,
                    user_id,
                    work_date,
                ),
            )

        # Синхронизируем presence_sessions: закрываем открытую сессию или создаём закрытую (start..norm_dep)
        sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
        open_sessions = [s for s in sessions if s.end_time is None]
        if open_sessions:
            for s in open_sessions:
                eff_end = norm_dep if norm_dep >= s.start_time else s.start_time
                await self.conn.execute(
                    """
                    UPDATE presence_sessions
                    SET end_time = ?, end_marked_by = ?
                    WHERE id = ?
                    """,
                    (eff_end, marked_by, s.id),
                )
        elif not sessions:
            prev_arr = (
                str(existing_row["arrival_time"])
                if existing_row is not None and existing_row["arrival_time"]
                else self.settings.work_start_str
            )
            if prev_arr > norm_dep:
                prev_arr = norm_dep
            start_by = (
                str(existing_row["arrival_marked_by"] or "self")
                if existing_row is not None and existing_row["arrival_time"]
                else "auto"
            )
            await self.conn.execute(
                """
                INSERT INTO presence_sessions (
                    user_id, work_date, start_time, end_time,
                    start_marked_by, end_marked_by, note, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    work_date,
                    prev_arr,
                    norm_dep,
                    start_by,
                    marked_by,
                    cleaned_note,
                    now_iso,
                ),
            )
        elif marked_by == "admin":
            last_s = sessions[-1]
            eff_end = norm_dep if norm_dep >= last_s.start_time else last_s.start_time
            await self.conn.execute(
                """
                UPDATE presence_sessions
                SET end_time = ?, end_marked_by = ?
                WHERE id = ?
                """,
                (eff_end, marked_by, last_s.id),
            )

        cur = await self.conn.execute(
            "SELECT * FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
            (user_id, work_date),
        )
        row = await cur.fetchone()
        assert row is not None
        return self._row_to_timesheet(row)

    async def record_departure(
        self,
        user_id: int,
        work_date: str,
        *,
        departure_time: str | None = None,
        marked_by: str = "self",
        actor_telegram_id: int | None = None,
        note: str = "",
        now: datetime | None = None,
    ) -> DailyTimesheet:
        """Фиксирует уход сотрудника (убирает активное присутствие, сохраняя отработанный день)."""
        if marked_by not in VALID_DEPARTURE_MARKERS:
            raise ValueError(f"Invalid departure marked_by: {marked_by}")
        date.fromisoformat(work_date)
        now_dt = now or self.settings.now()
        norm_dep = normalize_arrival_hhmm(departure_time or now_dt.strftime("%H:%M"))
        cleaned_note = " ".join(note.split())[:250]

        async with self._lock:
            ts = await self._upsert_departure_unlocked(
                user_id,
                work_date,
                norm_dep=norm_dep,
                marked_by=marked_by,
                actor_telegram_id=actor_telegram_id,
                cleaned_note=cleaned_note,
                now_dt=now_dt,
            )
            await self.conn.commit()
            return ts

    async def clear_departure(
        self,
        user_id: int,
        work_date: str,
        *,
        reopen_last: bool = False,
        now: datetime | None = None,
    ) -> None:
        """
        Возвращает сотрудника в статус активного присутствия.
        Если после ухода прошло > 2 мин (например, ушёл в 12:00 и вернулся в 15:00),
        сохраняет прошлый интервал 09:00–12:00 и открывает новый 15:00–...
        Если отмена случайная (<= 2 мин) или после авто-сброса / от админа — переоткрывает последний интервал.
        """
        date.fromisoformat(work_date)
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        now_hm = now_dt.strftime("%H:%M")
        today_str = now_dt.date().isoformat()
        async with self._lock:
            sessions = await self._get_presence_sessions_unlocked(user_id, work_date)
            if sessions:
                last_s = sessions[-1]
                if last_s.end_time is not None:
                    last_end_min = hm_to_minutes(last_s.end_time)
                    now_min = hm_to_minutes(now_hm)
                    gap_min = (
                        (now_min - last_end_min)
                        if (
                            work_date == today_str
                            and last_end_min is not None
                            and now_min is not None
                        )
                        else 0
                    )
                    if reopen_last or last_s.end_marked_by == "auto" or gap_min <= 2:
                        await self.conn.execute(
                            """
                            UPDATE presence_sessions
                            SET end_time = NULL, end_marked_by = NULL
                            WHERE id = ?
                            """,
                            (last_s.id,),
                        )
                    else:
                        await self.conn.execute(
                            """
                            INSERT INTO presence_sessions (
                                user_id, work_date, start_time, end_time,
                                start_marked_by, end_marked_by, note, created_at
                            )
                            VALUES (?, ?, ?, NULL, 'self', NULL, '', ?)
                            """,
                            (user_id, work_date, now_hm, now_iso),
                        )

            await self.conn.execute(
                """
                UPDATE daily_timesheets
                SET departure_time = NULL,
                    departure_marked_by = NULL,
                    departure_marked_by_id = NULL,
                    updated_at = ?
                WHERE user_id = ? AND work_date = ?
                """,
                (now_iso, user_id, work_date),
            )
            await self._recompute_day_deductions_unlocked(user_id, work_date, now_iso)
            await self.conn.commit()

    async def clear_all_active_presence(
        self,
        *,
        work_date: str | None = None,
        departure_time: str | None = None,
        marked_by: str = "admin",
        actor_telegram_id: int | None = None,
        target_user_ids: list[int] | set[int] | None = None,
        now: datetime | None = None,
    ) -> list[User]:
        """
        Убирает активное присутствие у всех (или выбранных) сотрудников, которые ещё числятся на месте
        (в офисе / на удалёнке / в открытом выходе) и ещё не отметили уход.
        Уже отмеченный уход (например, у тех, кто работал после 18:00 и ушёл сам) НЕ перезаписывается.
        """
        if marked_by not in VALID_DEPARTURE_MARKERS:
            raise ValueError(f"Invalid departure marked_by: {marked_by}")
        now_dt = now or self.settings.now()
        today_str = now_dt.date().isoformat()
        target_date = (
            date.fromisoformat(work_date).isoformat() if work_date else today_str
        )
        is_weekend = date.fromisoformat(target_date).weekday() >= 5
        base_dep = normalize_arrival_hhmm(departure_time or now_dt.strftime("%H:%M"))
        target_set = (
            {int(uid) for uid in target_user_ids}
            if target_user_ids is not None
            else None
        )

        users = await self.list_users()
        cleared: list[User] = []

        async with self._lock:
            ts_cur = await self.conn.execute(
                "SELECT * FROM daily_timesheets WHERE work_date = ?",
                (target_date,),
            )
            ts_map = {
                int(r["user_id"]): self._row_to_timesheet(r)
                for r in await ts_cur.fetchall()
            }

            ex_cur = await self.conn.execute(
                """
                SELECT DISTINCT user_id FROM office_exits
                WHERE work_date = ? AND end_time IS NULL
                """,
                (target_date,),
            )
            open_exit_uids = {int(r["user_id"]) for r in await ex_cur.fetchall()}

            for u in users:
                if target_set is not None and u.id not in target_set:
                    continue
                ts = ts_map.get(u.id)
                has_open_exit = u.id in open_exit_uids

                if ts is not None:
                    if ts.departure_time and not has_open_exit:
                        continue
                    is_active = ts.status in ("present", "remote") or has_open_exit
                else:
                    if has_open_exit:
                        is_active = True
                    elif is_weekend or target_date > today_str:
                        is_active = False
                    elif u.start_date and target_date < u.start_date:
                        is_active = False
                    else:
                        is_active = True

                if not is_active:
                    continue

                eff_dep = base_dep
                if ts is not None and ts.arrival_time and ts.arrival_time > eff_dep:
                    eff_dep = ts.arrival_time

                await self._upsert_departure_unlocked(
                    u.id,
                    target_date,
                    norm_dep=eff_dep,
                    marked_by=marked_by,
                    actor_telegram_id=actor_telegram_id,
                    cleaned_note="",
                    now_dt=now_dt,
                )
                cleared.append(u)

            await self.conn.commit()
        return cleared

    async def get_auto_clear_settings(self) -> dict[str, Any]:
        """Возвращает настройки ежедневного автоматического снятия присутствия."""
        raw_enabled = await self.get_app_setting("auto_clear_enabled")
        raw_time = await self.get_app_setting("auto_clear_time")
        raw_scope = await self.get_app_setting("auto_clear_scope")
        raw_user_ids = await self.get_app_setting("auto_clear_user_ids")
        last_run = await self.get_app_setting("auto_clear_last_run_date")

        if raw_enabled is None:
            enabled = DEFAULT_AUTO_CLEAR_ENABLED
        else:
            enabled = raw_enabled.strip().lower() in ("1", "true", "yes", "on")

        time_val = DEFAULT_AUTO_CLEAR_TIME
        if raw_time:
            try:
                time_val = normalize_arrival_hhmm(raw_time)
            except ValueError:
                time_val = DEFAULT_AUTO_CLEAR_TIME

        scope_val = DEFAULT_AUTO_CLEAR_SCOPE
        if raw_scope and raw_scope.strip().lower() in VALID_AUTO_CLEAR_SCOPES:
            scope_val = raw_scope.strip().lower()

        user_ids: list[int] = []
        if raw_user_ids:
            try:
                parsed = json.loads(raw_user_ids)
                if isinstance(parsed, list):
                    seen: set[int] = set()
                    for item in parsed:
                        try:
                            uid = int(item)
                        except (TypeError, ValueError):
                            continue
                        if uid > 0 and uid not in seen:
                            seen.add(uid)
                            user_ids.append(uid)
            except Exception:
                user_ids = []

        return {
            "enabled": enabled,
            "time": time_val,
            "scope": scope_val,
            "user_ids": user_ids,
            "last_run_date": last_run.strip() if last_run else None,
        }

    async def set_auto_clear_settings(
        self,
        *,
        enabled: bool | None = None,
        time_hhmm: str | None = None,
        scope: str | None = None,
        user_ids: list[int] | None = None,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Обновляет настройки ежедневного авто-снятия присутствия (все или выбранные сотрудники)."""
        now_dt = now or self.settings.now()
        today_str = now_dt.date().isoformat()
        now_hm = now_dt.strftime("%H:%M")

        prev_cfg = await self.get_auto_clear_settings()
        prev_scope = str(prev_cfg.get("scope") or DEFAULT_AUTO_CLEAR_SCOPE)
        prev_user_ids = set(prev_cfg.get("user_ids") or [])
        last_run = prev_cfg.get("last_run_date")
        should_reset_last_run = False

        if enabled is not None:
            await self.set_app_setting("auto_clear_enabled", "1" if enabled else "0")

        if time_hhmm is not None:
            norm_time = normalize_arrival_hhmm(time_hhmm)
            await self.set_app_setting("auto_clear_time", norm_time)
            # Если новое время позже текущего сегодня, позволяем сработать сегодня повторно по новому графику
            if last_run == today_str and norm_time > now_hm:
                should_reset_last_run = True

        norm_scope = prev_scope
        if scope is not None:
            norm_scope = str(scope).strip().lower()
            if norm_scope not in VALID_AUTO_CLEAR_SCOPES:
                raise ValueError(f"Invalid auto_clear scope: {scope}")
            await self.set_app_setting("auto_clear_scope", norm_scope)
            if last_run == today_str and prev_scope == "selected" and norm_scope == "all":
                should_reset_last_run = True

        if user_ids is not None:
            cleaned_ids: list[int] = []
            seen: set[int] = set()
            for item in user_ids:
                try:
                    uid = int(item)
                except (TypeError, ValueError):
                    continue
                if uid > 0 and uid not in seen:
                    seen.add(uid)
                    cleaned_ids.append(uid)
            await self.set_app_setting("auto_clear_user_ids", json.dumps(cleaned_ids))
            if last_run == today_str and norm_scope == "selected" and (seen - prev_user_ids):
                should_reset_last_run = True

        if should_reset_last_run:
            await self.set_app_setting("auto_clear_last_run_date", "")

        return await self.get_auto_clear_settings()

    async def admin_reset_timesheet(
        self,
        user_id: int,
        work_date: str,
        *,
        now: datetime | None = None,
    ) -> None:
        now_iso = (now or self.settings.now()).isoformat()
        async with self._lock:
            await self.conn.execute(
                "DELETE FROM daily_timesheets WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            await self.conn.execute(
                "DELETE FROM presence_sessions WHERE user_id = ? AND work_date = ?",
                (user_id, work_date),
            )
            # Если на дату есть личные выходы — пересоберём deducted_minutes без override
            await self._recompute_day_deductions_unlocked(user_id, work_date, now_iso)
            await self.conn.commit()

    async def get_overdue_office_exits(
        self,
        now: datetime | None = None,
    ) -> list[OverdueOfficeExit]:
        now_dt = now or self.settings.now()
        grace = self.settings.reminder_grace_minutes
        today_str = now_dt.date().isoformat()
        rows = await self._fetchall(
            """
            SELECT e.*, u.telegram_id AS u_telegram_id,
                   u.full_name AS u_full_name, u.language AS u_language
            FROM office_exits e
            JOIN users u ON u.id = e.user_id
            WHERE e.end_time IS NULL
              AND e.reminded = 0
              AND e.expected_minutes IS NOT NULL
              AND e.work_date = ?
              AND u.telegram_id IS NOT NULL
            """,
            (today_str,),
        )
        overdue: list[OverdueOfficeExit] = []
        for row in rows:
            ex = self._row_to_office_exit(row)
            start_dt = parse_iso_dt(ex.start_time, self.settings.tz)
            elapsed = int((now_dt - start_dt).total_seconds() // 60)
            assert ex.expected_minutes is not None
            if elapsed >= ex.expected_minutes + grace:
                overdue.append(
                    OverdueOfficeExit(
                        exit_event=ex,
                        telegram_id=int(row["u_telegram_id"]),
                        full_name=str(row["u_full_name"]),
                        elapsed_minutes=elapsed,
                        language=normalize_lang(row["u_language"]),
                    )
                )
        return overdue

    async def mark_office_exit_reminded(self, exit_id: int) -> None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE office_exits SET reminded = 1 WHERE id = ?",
                (exit_id,),
            )
            await self.conn.commit()

    async def get_app_setting(self, key: str) -> str | None:
        row = await self._fetchone(
            "SELECT value FROM app_settings WHERE key = ?",
            (key,),
        )
        return str(row["value"]) if row else None

    async def set_app_setting(self, key: str, value: str) -> None:
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO app_settings (key, value)
                VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, value),
            )
            await self.conn.commit()

    async def get_fsm_state(self, key: str) -> str | None:
        row = await self._fetchone("SELECT state FROM fsm_states WHERE key = ?", (key,))
        if row is None or row["state"] is None:
            return None
        return str(row["state"])

    async def set_fsm_state(self, key: str, state: str | None) -> None:
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO fsm_states (key, state, data)
                VALUES (?, ?, '{}')
                ON CONFLICT(key) DO UPDATE SET state = excluded.state
                """,
                (key, state),
            )
            await self.conn.commit()

    async def get_fsm_data(self, key: str) -> str | None:
        row = await self._fetchone("SELECT data FROM fsm_states WHERE key = ?", (key,))
        if row is None or row["data"] is None:
            return None
        return str(row["data"])

    async def set_fsm_data(self, key: str, data_json: str) -> None:
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO fsm_states (key, state, data)
                VALUES (?, NULL, ?)
                ON CONFLICT(key) DO UPDATE SET data = excluded.data
                """,
                (key, data_json),
            )
            await self.conn.commit()

    async def add_assistant_message(
        self,
        user_id: int,
        role: str,
        text: str,
        *,
        summary: str = "",
        action_taken: str = "",
        max_keep: int = 60,
    ) -> int:
        clean_role = "bot" if role in ("bot", "model", "assistant") else "user"
        clean_text = str(text or "").strip()[:1200]
        clean_summary = str(summary or "").strip()[:300]
        clean_action = str(action_taken or "").strip()[:64]
        now_iso = self.settings.now().isoformat()

        async with self._lock:
            cursor = await self.conn.execute(
                """
                INSERT INTO assistant_messages (user_id, role, text, summary, action_taken, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, clean_role, clean_text, clean_summary, clean_action, now_iso),
            )
            msg_id = int(cursor.lastrowid or 0)
            await cursor.close()

            if max_keep > 0:
                await self.conn.execute(
                    """
                    DELETE FROM assistant_messages
                    WHERE user_id = ?
                      AND id NOT IN (
                        SELECT id FROM assistant_messages
                        WHERE user_id = ?
                        ORDER BY id DESC
                        LIMIT ?
                      )
                    """,
                    (user_id, user_id, max_keep),
                )
            await self.conn.commit()
            return msg_id

    async def get_assistant_messages(
        self,
        user_id: int,
        *,
        limit: int = 30,
    ) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 100))
        rows = await self._fetchall(
            """
            SELECT id, role, text, summary, action_taken, created_at
            FROM (
                SELECT id, role, text, summary, action_taken, created_at
                FROM assistant_messages
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
            )
            ORDER BY id ASC
            """,
            (user_id, safe_limit),
        )
        return [
            {
                "id": int(r["id"]),
                "role": str(r["role"]),
                "text": str(r["text"]),
                "summary": str(r["summary"] or ""),
                "action_taken": str(r["action_taken"] or ""),
                "created_at": str(r["created_at"] or ""),
            }
            for r in rows
        ]

    async def clear_assistant_messages(self, user_id: int) -> int:
        async with self._lock:
            cursor = await self.conn.execute(
                "DELETE FROM assistant_messages WHERE user_id = ?",
                (user_id,),
            )
            deleted = int(cursor.rowcount or 0)
            await cursor.close()
            await self.conn.commit()
            return deleted

    # ------------------------------------------------------------------
    # Extra / Дополнительные часы (Overtime)
    # ------------------------------------------------------------------

    async def add_extra_hours(
        self,
        user_id: int,
        work_date: str,
        *,
        minutes: int | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        comment: str = "",
        actor_telegram_id: int | None = None,
        now: datetime | None = None,
    ) -> ExtraHourEntry:
        date.fromisoformat(work_date)
        norm_start: str | None = None
        norm_end: str | None = None
        if start_time and end_time:
            norm_start = normalize_arrival_hhmm(start_time)
            norm_end = normalize_arrival_hhmm(end_time)
            s_m = self._hm_to_minutes(norm_start)
            e_m = self._hm_to_minutes(norm_end)
            if e_m <= s_m:
                raise ValueError("Extra hours end_time must be after start_time")
            eff_minutes = min(16 * 60, max(1, e_m - s_m))
        elif minutes is not None:
            eff_minutes = min(16 * 60, max(1, int(minutes)))
            if start_time:
                norm_start = normalize_arrival_hhmm(start_time)
        else:
            raise ValueError("Extra hours require minutes or start_time/end_time")

        cleaned_comment = " ".join(str(comment or "").split())[:240]
        now_iso = (now or self.settings.now()).isoformat()
        async with self._lock:
            cur = await self.conn.execute(
                """
                INSERT INTO extra_hours (
                    user_id, work_date, start_time, end_time,
                    minutes, comment, created_by_telegram_id, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    work_date,
                    norm_start,
                    norm_end,
                    eff_minutes,
                    cleaned_comment,
                    actor_telegram_id,
                    now_iso,
                ),
            )
            entry_id = int(cur.lastrowid)
            await self.conn.commit()
            row = await (
                await self.conn.execute("SELECT * FROM extra_hours WHERE id = ?", (entry_id,))
            ).fetchone()
            assert row is not None
            return self._row_to_extra_hour(row)

    async def list_user_extra_hours(
        self,
        user_id: int,
        *,
        from_date: str | None = None,
        limit: int = 30,
    ) -> list[ExtraHourEntry]:
        safe_limit = max(1, min(int(limit), 200))
        if from_date is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM extra_hours
                WHERE user_id = ? AND work_date >= ?
                ORDER BY work_date DESC, id DESC
                LIMIT ?
                """,
                (user_id, from_date, safe_limit),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM extra_hours
                WHERE user_id = ?
                ORDER BY work_date DESC, id DESC
                LIMIT ?
                """,
                (user_id, safe_limit),
            )
        return [self._row_to_extra_hour(r) for r in rows]

    async def get_extra_hours_range(
        self,
        start_date: str,
        end_date: str,
        *,
        user_id: int | None = None,
    ) -> list[ExtraHourEntry]:
        if user_id is not None:
            rows = await self._fetchall(
                """
                SELECT * FROM extra_hours
                WHERE user_id = ? AND work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, id ASC
                """,
                (user_id, start_date, end_date),
            )
        else:
            rows = await self._fetchall(
                """
                SELECT * FROM extra_hours
                WHERE work_date BETWEEN ? AND ?
                ORDER BY work_date ASC, user_id ASC, id ASC
                """,
                (start_date, end_date),
            )
        return [self._row_to_extra_hour(r) for r in rows]

    async def delete_extra_hours(
        self,
        entry_id: int,
        *,
        user_id: int | None = None,
    ) -> ExtraHourEntry | None:
        async with self._lock:
            row = await (
                await self.conn.execute("SELECT * FROM extra_hours WHERE id = ?", (entry_id,))
            ).fetchone()
            if row is None:
                return None
            entry = self._row_to_extra_hour(row)
            if user_id is not None and entry.user_id != user_id:
                return None
            await self.conn.execute("DELETE FROM extra_hours WHERE id = ?", (entry_id,))
            await self.conn.commit()
            return entry

    # ------------------------------------------------------------------
    # Заметки в календаре сотрудника (Calendar Notes)
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_calendar_note(row: aiosqlite.Row) -> CalendarNote:
        return CalendarNote(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            note_date=str(row["note_date"]),
            text=str(row["text"] or ""),
            created_at=str(row["created_at"] or ""),
        )

    async def add_calendar_note(
        self,
        user_id: int,
        note_date: str,
        text: str,
        *,
        now: datetime | None = None,
    ) -> CalendarNote:
        date.fromisoformat(note_date)
        cleaned = " ".join(str(text or "").split())[:300]
        if not cleaned:
            raise ValueError("Note text is required")
        now_dt = now or self.settings.now()
        now_iso = now_dt.isoformat()
        async with self._lock:
            cur = await self.conn.execute(
                """
                INSERT INTO calendar_notes (user_id, note_date, text, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, note_date, cleaned, now_iso),
            )
            note_id = int(cur.lastrowid)
            await self.conn.commit()
            row = await (
                await self.conn.execute("SELECT * FROM calendar_notes WHERE id = ?", (note_id,))
            ).fetchone()
            assert row is not None
            return self._row_to_calendar_note(row)

    async def get_calendar_notes_range(
        self,
        user_id: int,
        start_date: str,
        end_date: str,
    ) -> list[CalendarNote]:
        rows = await self._fetchall(
            """
            SELECT * FROM calendar_notes
            WHERE user_id = ? AND note_date BETWEEN ? AND ?
            ORDER BY note_date ASC, id ASC
            """,
            (user_id, start_date, end_date),
        )
        return [self._row_to_calendar_note(r) for r in rows]

    async def delete_calendar_note(
        self,
        note_id: int,
        *,
        user_id: int,
    ) -> CalendarNote | None:
        async with self._lock:
            row = await (
                await self.conn.execute("SELECT * FROM calendar_notes WHERE id = ?", (note_id,))
            ).fetchone()
            if row is None:
                return None
            note = self._row_to_calendar_note(row)
            if note.user_id != user_id:
                return None
            await self.conn.execute("DELETE FROM calendar_notes WHERE id = ?", (note_id,))
            await self.conn.commit()
            return note





