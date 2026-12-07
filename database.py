from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import aiosqlite

from config import Settings, calc_minutes, format_hm, parse_iso_dt
from i18n import DEFAULT_LANGUAGE, normalize_lang, t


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
    telegram_id: int
    full_name: str
    role: str
    created_at: str
    language: str = DEFAULT_LANGUAGE

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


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
        async with self._lock:
            cursor = await self.conn.execute("SELECT 1;")
            row = await cursor.fetchone()
            await cursor.close()
            return row is not None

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
                    telegram_id INTEGER UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'employee',
                    created_at TEXT NOT NULL,
                    language TEXT NOT NULL DEFAULT 'ru'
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
                """
            )
            cursor = await self.conn.execute("PRAGMA table_info(users);")
            user_cols = {str(r["name"]) for r in await cursor.fetchall()}
            await cursor.close()
            if "language" not in user_cols:
                await self.conn.execute(
                    "ALTER TABLE users ADD COLUMN language TEXT NOT NULL DEFAULT 'ru';"
                )
            await self.conn.commit()

    # ------------------------------------------------------------------
    # Row mappers
    # ------------------------------------------------------------------

    @staticmethod
    def _row_to_user(row: aiosqlite.Row) -> User:
        keys = row.keys()
        raw_lang = row["language"] if "language" in keys else DEFAULT_LANGUAGE
        return User(
            id=int(row["id"]),
            telegram_id=int(row["telegram_id"]),
            full_name=str(row["full_name"]),
            role=str(row["role"]),
            created_at=str(row["created_at"]),
            language=normalize_lang(raw_lang),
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
        cursor = await self.conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?",
            (telegram_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_user(row) if row else None

    async def get_user_by_id(self, user_id: int) -> User | None:
        cursor = await self.conn.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,),
        )
        row = await cursor.fetchone()
        return self._row_to_user(row) if row else None

    async def list_users(self) -> list[User]:
        cursor = await self.conn.execute(
            "SELECT * FROM users ORDER BY full_name COLLATE NOCASE ASC"
        )
        rows = await cursor.fetchall()
        return [self._row_to_user(r) for r in rows]

    async def register_user(
        self,
        telegram_id: int,
        full_name: str,
        *,
        language: str = DEFAULT_LANGUAGE,
    ) -> User:
        role = "admin" if self.settings.is_admin_id(telegram_id) else "employee"
        created_at = self.settings.now().isoformat()
        lang_code = normalize_lang(language)
        async with self._lock:
            await self.conn.execute(
                """
                INSERT INTO users (telegram_id, full_name, role, created_at, language)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    full_name = excluded.full_name,
                    role = excluded.role,
                    language = excluded.language
                """,
                (telegram_id, full_name.strip(), role, created_at, lang_code),
            )
            await self.conn.commit()
        user = await self.get_user_by_telegram_id(telegram_id)
        assert user is not None
        return user

    async def sync_user_role(self, user: User) -> User:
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

    async def update_user_full_name(self, user_id: int, new_full_name: str) -> User | None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE users SET full_name = ? WHERE id = ?",
                (new_full_name.strip(), user_id),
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

    async def delete_user(self, user_id: int) -> bool:
        async with self._lock:
            cursor = await self.conn.execute(
                "DELETE FROM users WHERE id = ?",
                (user_id,),
            )
            await self.conn.commit()
            return cursor.rowcount > 0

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
                u.created_at AS u_created_at, u.language AS u_language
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
            user = User(
                id=int(row["u_id"]),
                telegram_id=int(row["u_telegram_id"]),
                full_name=str(row["u_full_name"]),
                role=str(row["u_role"]),
                created_at=str(row["u_created_at"]),
                language=normalize_lang(row["u_language"]),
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
