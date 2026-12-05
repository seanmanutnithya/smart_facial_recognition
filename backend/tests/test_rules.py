from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from ai.core.matching import decide
from service.rules import window_status

TZ = ZoneInfo("Asia/Phnom_Penh")
D = date(2026, 12, 7)  # Monday


def at(h, m=0, s=0):
    return datetime(2026, 12, 7, h, m, s, tzinfo=TZ)


def ws(now):
    return window_status(now, D, time(8, 0), time(10, 0), early_min=15, grace_min=10, tz=TZ)


def test_window_boundaries():
    assert ws(at(7, 44, 59)) == "too_early"
    assert ws(at(7, 45)) == "present"        # 15 min before start
    assert ws(at(8, 10)) == "present"        # start + grace (inclusive)
    assert ws(at(8, 10, 1)) == "late"
    assert ws(at(10, 0)) == "late"           # session end (inclusive)
    assert ws(at(10, 0, 1)) == "closed"


def test_decide_threshold_and_margin():
    assert decide([], 0.45, 0.05) == (None, 0.0, "no_candidates")
    assert decide([(1, 0.30)], 0.45, 0.05)[2] == "below_threshold"
    assert decide([(1, 0.80), (2, 0.20)], 0.45, 0.05)[:2] == (1, 0.80)
    assert decide([(1, 0.60), (2, 0.58)], 0.45, 0.05)[2] == "ambiguous"
    # several samples of the SAME person must not count as "second best"
    assert decide([(1, 0.80), (1, 0.79), (2, 0.20)], 0.45, 0.05)[0] == 1
