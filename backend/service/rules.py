"""Attendance time rules (spec section 12). Pure functions."""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo


def window_status(now: datetime, session_date: date, start: time, end: time,
                  early_min: int, grace_min: int, tz: ZoneInfo) -> str:
    """Return 'too_early' | 'present' | 'late' | 'closed' for a check-in at `now`."""
    start_dt = datetime.combine(session_date, start, tzinfo=tz)
    end_dt = datetime.combine(session_date, end, tzinfo=tz)
    if now < start_dt - timedelta(minutes=early_min):
        return "too_early"
    if now <= start_dt + timedelta(minutes=grace_min):
        return "present"
    if now <= end_dt:
        return "late"
    return "closed"
