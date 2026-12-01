"""ONE ADMISSIBILITY RULE FOR THE ROLLOVER HOURS, CALLED BY EVERY DOOR (brain Q42/Q54, 2026-12-01).

The promoter's rollover gate (61e8138804) bound only the promotion door. The probe door
(probe_tier.eligible and its live re-check) skipped it -- 63 of the 93 non-exotic clocks that
pass the probe test enter at broker hour 00 or 01 -- and e8_book.rollover_block exempted any row
without a fill record. Each door had its own copy of the hours and its own idea of an unlock.
This module is the single copy; promoter, probe_tier and e8_book call it.

The rule. A clock filling at a broker rollover hour (00, 01; fill_proven.ROLLOVER_HOURS) is
priced at the hour's MEDIAN spread but its orders land in the hour's first seconds, at rollover
width. It is admissible only once a tick-tape re-price of its OWN entries reads finite and
>= 0R (`tick_priced_mean_r` on the row). Until then it is UNMEASURED: held or demoted to the
forward test, never KILLED, and every door bills the risk it withheld as missed growth.

Pure: no I/O, no imports beyond the standard library, so every door can call it.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

#: broker hours; mirrored from fill_proven.ROLLOVER_HOURS (parity pinned by a test)
ROLLOVER_HOURS_BROKER: frozenset[int] = frozenset({0, 1})


def fill_hour_of(basis: object) -> int | None:
    """The broker hour in a "fill_hour_HH" basis; None for "fill_hour" (qquant) or anything
    else."""
    b = str(basis or "")
    tail = b[len("fill_hour_"):] if b.startswith("fill_hour_") else ""
    if len(tail) == 2 and tail.isdigit() and 0 <= int(tail) <= 23:
        return int(tail)
    return None


def tick_priced_r(row: Mapping[str, Any]) -> float | None:
    """The row's own tick-priced mean R when it is a finite number, else None."""
    v = row.get("tick_priced_mean_r")
    if v is None or isinstance(v, bool):
        return None
    try:
        r = float(v)
    except (TypeError, ValueError):
        return None
    return r if math.isfinite(r) else None


def tick_unlocked(row: Mapping[str, Any]) -> bool:
    """True only when the row's own tick-priced mean R is finite and >= 0."""
    r = tick_priced_r(row)
    return r is not None and r >= 0.0


def rollover_refusal(row: Mapping[str, Any]) -> str | None:
    """Why this clock may not be admitted for its rollover fill hour, or None."""
    hour = fill_hour_of(row.get("spread_basis"))
    if hour is None or hour not in ROLLOVER_HOURS_BROKER or tick_unlocked(row):
        return None
    raw = row.get("tick_priced_mean_r")
    if raw is None:
        return (f"fills at broker rollover hour {hour:02d}, priced at the hour's median spread; "
                "UNMEASURED until a tick-tape re-price of its own forward entries (never KILL)")
    r = tick_priced_r(row)
    if r is None:
        return f"tick_priced_mean_r {raw!r} is unreadable: UNMEASURED"
    return (f"fills at broker rollover hour {hour:02d}; tick-tape re-price of its own entries "
            f"is {r:+.3f}R")
