from __future__ import annotations

__all__ = ["ReportService"]


def __getattr__(name: str):
    if name == "ReportService":
        from services.reports import ReportService

        return ReportService
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
