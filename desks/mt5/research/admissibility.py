"""ONE ADMISSIBILITY RULE FOR THE ROLLOVER HOURS, CALLED BY EVERY DOOR (brain Q42/Q54, 2026-12-01).

The promoter's rollover gate (61e8138804) bound only the promotion door. The probe door
(probe_tier.eligible and its live re-check) skipped it -- 63 of the 93 non-exotic clocks that
pass the probe test enter at broker hour 00 or 01 -- and e8_book.rollover_block exempted any row
without a fill record. Each door had its own copy of the hours and its own idea of an unlock.
This module is the single copy; promoter, probe_tier and e8_book call it.

The rule. A clock filling at a broker rollover hour (00, 01; fill_proven.ROLLOVER_HOURS) is
priced at the hour's MEDIAN spread but its orders land in the hour's first seconds, at rollover
width. It is admissible only once a tick-tape re-price of its OWN entries passes the standing
candidate rule on that series: n >= 20 and t >= 2.5 (`tick_priced_n`, `tick_priced_mean_r`,
`tick_priced_t` or `tick_priced_sd` on the row; Audit ruling 4 as amended 2026-12-01).
Until then it is UNMEASURED: held or demoted to the forward test, never KILLED, and every
door bills the risk it withheld as missed growth.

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


#: THE UNLOCK (Audit ruling 4 as amended 2026-12-01 16:03Z; brain Q55): the desk's standing
#: candidate rule on the row's own TICK-PRICED series: n >= TICK_MIN_N and t >= TICK_MIN_T.
#: A sign test (mean >= 0) passed ~50% of zero-edge clocks and mean - 1 SE ~16%; this is < 1%.
TICK_MIN_N = 20
TICK_MIN_T = 2.5


def _finite(v: Any) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def tick_priced_r(row: Mapping[str, Any]) -> float | None:
    """The row's own tick-priced mean R when it is a finite number, else None."""
    return _finite(row.get("tick_priced_mean_r"))


#: a written t must agree with mean / (sd / sqrt n) within this when n and sd are on the row
TICK_T_AGREE = 0.1


def tick_priced_t(row: Mapping[str, Any]) -> float | None:
    """The t of the tick-priced series, or None when unreadable or inconsistent (never a
    default). Computed as mean / (sd / sqrt n) from `tick_priced_sd` and `tick_priced_n` when
    they are present, and then a written `tick_priced_t` must agree within TICK_T_AGREE (a stale
    t beside a refreshed mean never unlocks); else the written `tick_priced_t`."""
    written = _finite(row.get("tick_priced_t"))
    m, sd = tick_priced_r(row), _finite(row.get("tick_priced_sd"))
    n = _finite(row.get("tick_priced_n"))
    if m is not None and sd is not None and n is not None and n >= 2 and sd > 0:
        t = m / (sd / math.sqrt(n))
        if written is not None and abs(written - t) > TICK_T_AGREE:
            return None
        return t
    return written


def tick_unlocked(row: Mapping[str, Any]) -> bool:
    """True only when the row's own tick-priced series has a mean > 0, n >= TICK_MIN_N and a
    consistent t >= TICK_MIN_T."""
    m, n, t = tick_priced_r(row), _finite(row.get("tick_priced_n")), tick_priced_t(row)
    return (m is not None and m > 0 and n is not None and n >= TICK_MIN_N
            and t is not None and t >= TICK_MIN_T)


def fill_hours_of(row: Mapping[str, Any]) -> list[int] | None:
    """The broker hours a clock fills in: [HH] for a "fill_hour_HH" basis; the row's own
    `fill_hours` list for a bare "fill_hour" basis (qquant, priced at the worst of its signal
    hours); None when a fill-hour basis names no readable hour (Audit 2a: UNMEASURED, never
    "not rollover"). [] for any other basis (not a fill-hour record; other gates judge it)."""
    basis = str(row.get("spread_basis") or "")
    hour = fill_hour_of(basis)
    if hour is not None:
        return [hour]
    if basis != "fill_hour":
        return []
    raw = row.get("fill_hours")
    if not isinstance(raw, (list, tuple)) or not raw:
        return None
    out: list[int] = []
    for h in raw:
        if isinstance(h, bool) or not isinstance(h, int) or not 0 <= h <= 23:
            return None
        out.append(h)
    return sorted(set(out))


def rollover_refusal(row: Mapping[str, Any]) -> str | None:
    """Why this clock may not be admitted for its rollover fill hour, or None."""
    hours = fill_hours_of(row)
    if hours is None:
        if tick_unlocked(row):
            return None
        return ("spread_basis 'fill_hour' names no fill hour (no `fill_hours` on the row): "
                "UNMEASURED -- it may fill at rollover (never KILL)")
    roll = [h for h in hours if h in ROLLOVER_HOURS_BROKER]
    if not roll or tick_unlocked(row):
        return None
    hour = roll[0]
    raw = row.get("tick_priced_mean_r")
    if raw is None:
        return (f"fills at broker rollover hour {hour:02d}, priced at the hour's median spread; "
                "UNMEASURED until a tick-tape re-price of its own forward entries (never KILL)")
    r = tick_priced_r(row)
    if r is None:
        return f"tick_priced_mean_r {raw!r} is unreadable: UNMEASURED"
    n, t = _finite(row.get("tick_priced_n")), tick_priced_t(row)
    return (f"fills at broker rollover hour {hour:02d}; tick-tape re-price of its own entries "
            f"is {r:+.3f}R on n={'?' if n is None else int(n)}, "
            f"t={'?' if t is None else f'{t:.2f}'} (unlock needs n >= {TICK_MIN_N} and "
            f"t >= {TICK_MIN_T})")
