from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import unittest

_MOD_PATH = Path(__file__).resolve().parent.parent / "services" / "presence_calc.py"
_SPEC = importlib.util.spec_from_file_location("presence_calc", _MOD_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
sys.modules["presence_calc"] = _MOD
_SPEC.loader.exec_module(_MOD)

SessionSlice = _MOD.SessionSlice
ExitSlice = _MOD.ExitSlice
format_sessions_display = _MOD.format_sessions_display
earliest_session_start = _MOD.earliest_session_start
latest_closed_departure = _MOD.latest_closed_departure
compute_sessions_worked_minutes = _MOD.compute_sessions_worked_minutes
filter_auto_clear_user_ids = _MOD.filter_auto_clear_user_ids


class PresenceCalcTests(unittest.TestCase):
    def test_split_shift_09_12_and_15_18_closed(self) -> None:
        sessions = [
            SessionSlice("09:00", "12:00", "self", "self"),
            SessionSlice("15:00", "18:00", "self", "self"),
        ]
        self.assertEqual(earliest_session_start(sessions), "09:00")
        self.assertEqual(latest_closed_departure(sessions), ("18:00", "self"))
        self.assertEqual(format_sessions_display(sessions), "09:00–12:00, 15:00–18:00")

        worked = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=0,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-10",
            now_hm="18:05",
        )
        self.assertEqual(worked, 360)  # 3h + 3h = 6h

    def test_split_shift_09_12_and_15_open_counts_until_work_end(self) -> None:
        # User's exact scenario: arrived 09:00, left 12:00, returned 15:00 and keeps working
        sessions = [
            SessionSlice("09:00", "12:00", "self", "self"),
            SessionSlice("15:00", None, "self", None),
        ]
        self.assertEqual(earliest_session_start(sessions), "09:00")
        self.assertEqual(latest_closed_departure(sessions), (None, None))
        self.assertEqual(format_sessions_display(sessions), "09:00–12:00, 15:00–...")

        worked_before_end = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=0,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-10",
            now_hm="16:00",
        )
        self.assertEqual(worked_before_end, 360)  # 09:00-12:00 (3h) + 15:00-18:00 (3h)

        worked_overtime = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=0,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-10",
            now_hm="19:30",
        )
        self.assertEqual(worked_overtime, 450)  # 3h + 4.5h = 7.5h

    def test_split_shift_second_session_auto_cleared_caps_at_work_end(self) -> None:
        sessions = [
            SessionSlice("09:00", "12:00", "self", "self"),
            SessionSlice("15:00", "22:00", "self", "auto"),
        ]
        worked = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=0,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-11",
        )
        self.assertEqual(worked, 360)

    def test_single_open_or_auto_cleared_session_preserves_presumption(self) -> None:
        self.assertIsNone(
            compute_sessions_worked_minutes(
                [SessionSlice("09:00", None, "self", None)],
                status="present",
                std_minutes=540,
                deducted_minutes=0,
                work_end_hm="18:00",
                work_date="2026-12-10",
                today_date="2026-12-10",
                now_hm="11:00",
            )
        )
        self.assertIsNone(
            compute_sessions_worked_minutes(
                [SessionSlice("09:00", "22:00", "self", "auto")],
                status="present",
                std_minutes=540,
                deducted_minutes=0,
                work_end_hm="18:00",
                work_date="2026-12-10",
                today_date="2026-12-11",
            )
        )

    def test_personal_exit_overlap_deducted_once_and_gap_not_double_deducted(self) -> None:
        sessions = [
            SessionSlice("09:00", "12:00", "self", "self"),
            SessionSlice("15:00", "18:00", "self", "self"),
        ]
        # Exit inside session 10:00–11:00 -> deducted (360 - 60 = 300)
        worked_inside = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=60,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-10",
            exits=[ExitSlice(is_deductible=True, start_hm="10:00", end_hm="11:00", duration_minutes=60)],
        )
        self.assertEqual(worked_inside, 300)

        # Exit during gap 12:00–15:00 -> NOT double-deducted (still 360)
        worked_gap = compute_sessions_worked_minutes(
            sessions,
            status="present",
            std_minutes=540,
            deducted_minutes=180,
            work_end_hm="18:00",
            work_date="2026-12-10",
            today_date="2026-12-10",
            exits=[ExitSlice(is_deductible=True, start_hm="12:00", end_hm="15:00", duration_minutes=180)],
        )
        self.assertEqual(worked_gap, 360)

    def test_midday_sick_leave_or_vacation_preserves_closed_office_hours(self) -> None:
        sessions = [SessionSlice("09:00", "12:00", "self", "self")]
        for leave_status in ("medical", "concediu"):
            worked = compute_sessions_worked_minutes(
                sessions,
                status=leave_status,
                std_minutes=540,
                deducted_minutes=0,
                work_end_hm="18:00",
                work_date="2026-12-10",
                today_date="2026-12-10",
            )
            self.assertEqual(worked, 180)

    def test_filter_auto_clear_user_ids(self) -> None:
        all_ids = [1, 2, 3, 4]
        self.assertEqual(
            filter_auto_clear_user_ids(all_ids, scope="all", selected_user_ids=[2]),
            {1, 2, 3, 4},
        )
        self.assertEqual(
            filter_auto_clear_user_ids(all_ids, scope="selected", selected_user_ids=[2, 4, 99]),
            {2, 4},
        )
        self.assertEqual(
            filter_auto_clear_user_ids(all_ids, scope="selected", selected_user_ids=[]),
            set(),
        )


if __name__ == "__main__":
    unittest.main()
