"""THE MISSING MIDDLE: signal -> size -> send, for the E8 Pro account.

The adapter could place an order and the guard could refuse one, and nothing joined them. This
joins them, and it is the only file in the prop lane that decides to trade.

SHADOW BY DEFAULT. `--armed` is required to send, exactly as the MT5 gateway works, because the
failure this desk keeps paying for is a lane that traded before anyone had read what it would do.
Unarmed it does everything except `create_order` and writes the same ledger, so a night of
shadow output is a night of evidence rather than a night of nothing.

THE ORDER OF OPERATIONS IS THE RISK CONTROL, and it is deliberate:

    1. THE GUARD FIRST, before a single quote is fetched. Equity is read from the venue and
       `e8_guard.assess` decides whether this pass may open anything at all. A breach, a
       stand-down, a reached profit cap or a passed evaluation all stop the pass here -- and
       CAPPED is the one nobody writes: above +2% for the day the gain is stripped at rollover
       while a loss is not, so every further trade is pure downside.
    2. WHAT IS ALREADY OPEN, so a sleeve cannot be entered twice. Positions are matched by the
       comment tag this file writes; an untagged position is somebody else's and is never
       touched.
    3. ONE PASS PER SLEEVE, on the LAST CLOSED BAR only. A signal stamped on the forming bar has
       not happened yet, and acting on it is the caller cheating before the harness ever saw it.
    4. SIZE FROM THE BOOK'S RISK FRACTION AND THE SIGNAL'S OWN STOP, never from a fixed lot.
    5. SEND WITH THE STOP ATTACHED. On a 2.5% daily floor the window between an open position
       and its stop is the whole risk, and "place then modify" leaves it open across a network
       call.

WHAT IT WILL NOT DO. It does not size the live Fusion book, it does not invent a signal, and it
never raises risk -- every branch it can take ends in a smaller position or none. The sleeves it
runs are certified survivors chosen by `e8_book`; nothing here promotes anything.

Artifacts: desks/mt5/reports/E8_EXEC.json      (the pass, every sleeve, why)
           desks/mt5/data/e8_intents.jsonl     (append-only, one row per considered signal)
"""
from __future__ import annotations

import argparse
import contextlib
import json
import sys
import time
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

# NUMPY LOADS BEFORE ANY BROKER SESSION (2026-11-04). pandas was imported lazily inside _frame(),
# i.e. after main() had already connected to TradeLocker. Under a commit-charge spike the import
# fails ("The paging file is too small for this operation to complete", measured on the box with
# a 205.7 GB commit peak against a 201.9 GB limit), _frame() swallowed the ImportError and the
# sleeve was silently skipped with a live session open. Importing here makes that failure kill the
# process before connect(), where a missed pass is visible and no session is left half-used.
import pandas as pd

DESK = Path(__file__).resolve().parents[1]
ROOT = DESK.parent.parent
for _p in (str(DESK), str(DESK / "research"), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

OUT = DESK / "reports" / "E8_EXEC.json"
INTENTS = DESK / "data" / "e8_intents.jsonl"
BOOK = DESK / "reports" / "E8_BOOK.json"

#: ARMING IS A FILE, and the scheduled task never carries `--armed`. The kill switch has to be
#: something a person can operate in one action, from a file browser, at three in the morning,
#: without editing a scheduled task -- the MT5 gateway's GENERIC_EXEC_ENABLED works the same way
#: for the same reason. `--armed` on the command line still forces it for a manual run.
ARMED_MARKER = DESK / "data" / "E8_ARMED"

#: The comment written on every order this lane sends. Positions are matched back to a sleeve by
#: it, so an order without it is not this lane's and is never closed or counted here.
TAG = "E8"
#: CERTIFIED XAUUSD SLEEVES TRADE HERE (2026-11-25, the approved order: every standby sleeve
#: trades on FTMO and E8). Until now every XAUUSD sleeve was refused as OWNED_BY_GOLD_LANE, so
#: 18 certified gold sleeves (session_range_breakout, cross_asset_residual, macro_conditional,
#: range_reversion) had no E8 route at all; FTMO already trades them (#1323). The gold WINDOWS
#: stay E8-Gold's: a sleeve leg is placed only under the cross-account gold direction lock
#: (mt5desk.gold_oco), never while this account rests any gold entry (a window bracket keeps its
#: slot) or holds any XAU position in the locked reading (ONE POSITION PER INSTRUMENT), and a
#: banned XAU sleeve never closes by instrument (E8-Gold's positions share it). False reverts.
GOLD_SLEEVES = True

#: Per-position basis for the break-even floor: initial stop distance, and the high-water mark.
#: Keyed by venue position id. See `manage_breakeven` for why this lane needs a file where the
#: MT5 gateway needs none.
STOP_BASIS = DESK / "data" / "e8_stop_basis.json"

#: E8 IS COMMISSION-FREE AND THAT IS NOT AN ASSUMPTION -- it is the account's own pricing, noted
#: at line 101 below and in `tradelocker_venue.quote`: "the cost sits in a WIDER QUOTE rather
#: than a per-lot fee". So the round-trip fee in price units is genuinely zero here, and the
#: costed break-even level collapses to the entry price itself, which is NOT the same statement
#: as "break even means entry" on the Fusion account, where 2.00/lot/side is real and a stop at
#: the entry would book a small loss on every scratch. The number is passed rather than assumed
#: precisely so the two accounts can differ without either one being wrong.
E8_ROUND_TRIP_PER_PRICE_UNIT = 0.0


def _family_banned(family: str) -> bool:
    """research/family_policy.family_banned from this lane; unreadable reads as not banned."""
    try:
        from research.family_policy import family_banned
    except ImportError:                                    # pragma: no cover
        try:
            from family_policy import family_banned
        except ImportError:
            return False
    try:
        return bool(family_banned(family))
    except Exception:
        return False


def _ban_reason(family: str) -> str:
    try:
        from research.family_policy import ban_reason
    except ImportError:                                    # pragma: no cover
        try:
            from family_policy import ban_reason
        except ImportError:
            return "banned family"
    try:
        return str(ban_reason(family)) or "banned family"
    except Exception:
        return "banned family"

#: Hourly bars fetched per sleeve. The families need enough history for their ATR and session
#: aggregates; 900 hours is about five weeks, comfortably past the longest lookback in the
#: registered grid, and small enough that twenty sleeves do not exhaust the venue's rate limit.
LOOKBACK_BARS = 900

#: THE COST FENCE, and it is what makes arming this lane safe while the spread is still unknown.
#:
#: The account is "no commissions", which on E8 means the cost sits in a WIDER QUOTE rather than
#: nowhere. That cost has never been measured on this venue during the hours this book trades:
#: the only reading taken so far was at 23:56 on a Saturday with the market shut and the quotes
#: frozen, and it showed AUDNZD at 29.9bp and AUDCAD at 30.1bp. Those are closed-book artefacts,
#: but the desk has independently measured on Fusion that AUDNZD's spread widens 88x at hour 00
#: against a mechanism that dies at 2.34x cost -- and every certificate in this book fires in the
#: asia window, which opens directly after the daily rollover.
#:
#: So the executor refuses any sleeve whose round-trip spread exceeds this fraction of its own
#: stop distance. A certificate's edge is denominated in R; paying a quarter of an R to enter is
#: not a smaller edge, it is a different trade from the one that was certified. The fence is
#: per-sleeve and per-pass, so a symbol that is fine at 02:00 and impossible at 00:00 trades at
#: 02:00 and not at 00:00 -- which is the "different hours, not a different size" answer applied
#: automatically rather than argued about.
#:
#: It is a REFUSAL, never a resize: sizing down to absorb a bad spread would keep the trade and
#: hide the cost. Every refusal is named in the artifact with the number that caused it, so a
#: night of them is a spread measurement rather than a silence.
MAX_SPREAD_FRAC_OF_STOP = 0.25


# ------------------------------------------------------------------ bars
#: Desk chart -> the resolution string TradeLocker expects, and the unit its lookback is counted
#: in. THE MAP IS EXPLICIT AND UNKNOWN CHARTS ARE REFUSED: guessing a resolution string would
#: fetch SOMETHING for every sleeve, and a family that branches on `index.hour` computes a
#: real-looking signal off the wrong bars rather than raising. On an all-asia book that is the
#: one error that would look like a strategy.
_RESOLUTION = {
    "M1": ("1m", "m"), "M5": ("5m", "m"), "M15": ("15m", "m"), "M30": ("30m", "m"),
    "H1": ("1H", "H"), "H4": ("4H", "H"), "D1": ("1D", "D"),
}


#: Why the last reconstruction refused, per sleeve tag -- so NO_INPUTS carries its reason instead
#: of joining NO_SIGNAL as another silent outcome.
_LAST_INPUT_REFUSAL: dict = {}

#: Resolved venue inputs for one PASS only. Cleared at the top of every run -- see `_call_params`.
_INPUT_CACHE: dict = {}


def _call_params(s: dict, symbol: str = "", bars: object = None) -> dict | None:
    """The parameters a certified E8 cell is actually called with.

    TWENTY SLEEVES REPORTED NO_SIGNAL EVERY PASS AND THIS IS WHY (measured 2026-09-14). The E8
    guard was green -- `may_open: true`, equity 100,000, day_pnl 0, 2,500 to the daily floor --
    the lane was armed, twenty sleeves were considered, and `n_sent` was 0 with every row reading
    NO_SIGNAL. The signals were never computed with the cell's parameters.

    TWO FAULTS, EITHER ONE FATAL ALONE.

    1. THE PARAMS ARE NESTED. `e8_book` writes the docket row's own shape through:

           "params": {"condition": null,
                      "params": {"feature": "dd_24", "band": [0.75, 0.9],
                                 "horizon": 6, "side": -1}}

       The executor spread the OUTER dict, so `family_discovered` would have been offered
       `condition=` and `params=` -- neither of which it takes -- instead of feature/band/
       horizon/side.

    2. THE FILTER KEPT ONLY SCALARS. `isinstance(v, (int, float, str, bool))` drops `condition`
       (None) and the inner dict, leaving `{}` -- so the call fell through to the unparameterised
       `func(closed)` branch and produced nothing, silently. And the filter would have been fatal
       even with the nesting fixed: `band` is a LIST, and a `discovered` cell without its band
       selects no rows at all.

    `strip_identity_keys` is the desk's own rule for which params name an INPUT rather than
    parameterise a family, and `_family_call_params` in the gateway uses it for the same purpose.
    Using it here keeps one reconstruction rather than a fourth copy to drift -- the drift this
    desk keeps paying for.
    """
    raw = s.get("params") or {}
    if not isinstance(raw, dict):
        return {}
    # UNWRAP ONE LEVEL when the row carries the docket's {condition, params} envelope. Checked by
    # SHAPE, not by family name: a future producer writing flat params must keep working.
    inner = raw.get("params")
    if isinstance(inner, dict):
        raw = inner
    # AND `condition` IS AN ENVELOPE KEY EVEN WHEN THE ENVELOPE HAS NO `params` HALF.
    # Measured 2026-09-15 against the live E8 account: four sleeves returned
    # `TypeError: family_session_range_breakout() got an unexpected keyword argument 'condition'`
    # because `e8_book` writes `"params": {"condition": null}` -- the envelope with its second
    # half absent. The unwrap above only fires when `params` is a dict, so on that shape `raw`
    # keeps `condition` and it is spread into the family call as a keyword no family takes.
    #
    # `condition` names the REGIME a cell was certified in; it is docket metadata and never a
    # family parameter, so it is dropped on every shape rather than only on the nested one. This
    # is the same {condition, params} envelope fault the desk has now found in five producers,
    # and the reason it keeps recurring is that each fix handled the shape in front of it.
    raw = {k: v for k, v in raw.items() if k != "condition"}
    # AND `side` ARRIVES AS A WORD WHERE THE FAMILIES TAKE A SIGN. The qquant certificates carry
    # `"side": "SHORT"` because that is how the hunt named it; every family in `families.py`
    # compares `side` numerically, so the string reaches a `>` and raises
    # `'>' not supported between instances of 'str' and 'int'` -- which the caller records as
    # SIGNAL_ERROR and a reader mistakes for a broken strategy rather than a broken word.
    #
    # Coerced here rather than in the families: the families' contract is already numeric and
    # correct, and the desk's own convention is +1 long / -1 short (see `engine.Signal.side`).
    # An unrecognised word is left ALONE so it surfaces as an error instead of silently becoming
    # a long position -- guessing a direction is the one wrong answer available here.
    _side = raw.get("side")
    if isinstance(_side, str):
        _sign = {"SHORT": -1, "SELL": -1, "S": -1, "LONG": 1, "BUY": 1, "L": 1}.get(_side.upper())
        if _sign is not None:
            raw = dict(raw, side=_sign)
    try:
        from mt5desk.family_inputs import resolve, strip_identity_keys
    except Exception:
        return {k: v for k, v in raw.items()
                if k not in ("timeframe", "peer_symbol", "factor_symbols",
                             "input_symbol", "input_source")}
    call = dict(strip_identity_keys("", raw))
    if bars is None:
        return call
    # AND THE NAMED INPUTS MUST BE LOADED, NOT PASSED AS NAMES. Five of the twenty book sleeves
    # produced ZERO signals even with their parameters restored, because a `discovered` cell whose
    # feature is `ext_resid_EURGBP_z` needs that residual SERIES, and stripping identity keys only
    # removes the name -- it does not fetch the thing. `family_inputs.resolve` is the same
    # reconstruction `build_cell` and the gateway both use; a fourth copy here is the drift this
    # desk keeps paying for.
    #
    # FAIL CLOSED: a cell whose inputs cannot be rebuilt returns None and the caller refuses it by
    # NAME. Returning `call` regardless would run the family with a feature it cannot resolve and
    # report the resulting silence as "no signal" -- exactly the defect being repaired.
    # ONE FETCH PER DISTINCT INPUT SET, PER PASS. `resolve` loads peer, factor and macro series
    # from the venue and sleeves share drivers, so called blind it refetches identical series.
    #
    # THIS IS NOT WHY THE PASS IS SLOW, AND THE FIRST VERSION OF THIS COMMENT SAID IT WAS.
    # Measured afterwards: `_call_params` costs 0.0s per sleeve, frame fetch 1.7s and signal
    # computation 1.6s -- about 1.1 minutes of work for twenty sleeves against a pass that takes
    # fifteen. Roughly fourteen minutes are somewhere none of that touches, and caching this
    # changed the wall clock not at all. The cache is kept because avoiding a duplicate venue
    # fetch is correct on its own terms, not because it bought any time.
    #
    # The key is the symbol, the family and the exact params: `bars` is derived from the symbol
    # and is one frame per symbol within a pass, so two sleeves agreeing on all three necessarily
    # resolve to the same inputs.
    #
    # CLEARED AT THE START OF EVERY PASS (`_INPUT_CACHE.clear()` in the run loop), never across
    # them: these are live series, and a cache that outlived its bar would feed one hour's
    # decision from the previous hour's data -- a silent staleness far worse than the refetch.
    _key = (str(symbol), str(s.get("family") or ""),
            json.dumps(raw, sort_keys=True, default=str))
    if _key in _INPUT_CACHE:
        extra, why = _INPUT_CACHE[_key]
        if extra is None:
            _LAST_INPUT_REFUSAL[str(s.get("tag") or symbol)] = str(why)[:160]
            return None
        call.update(extra)
        return call
    try:
        extra, why = resolve(str(symbol), str(s.get("family") or ""), raw, bars)
    except Exception as exc:
        _LAST_INPUT_REFUSAL[str(s.get("tag") or symbol)] = (
            f"input reconstruction raised ({type(exc).__name__}: {str(exc)[:80]})")
        return None
    _INPUT_CACHE[_key] = (extra, why)
    if extra is None:
        _LAST_INPUT_REFUSAL[str(s.get("tag") or symbol)] = str(why)[:160]
        return None
    call.update(extra)
    return call


def _frame(api: Any, instrument_id: int, timeframe: str = "H1") -> Any:
    """TradeLocker history -> the OHLC frame the desk's families expect, or None.

    THE COLUMN NAMES AND THE CLOCK ARE THE WHOLE JOB. The venue returns `t,o,h,l,c,v` with `t` in
    epoch MILLISECONDS; every family reads `open/high/low/close` off a tz-aware UTC DatetimeIndex
    and several of them branch on `index.hour`. The certificates use broker wall time (Fusion's
    H1 epochs carry that clock), not UTC calendar days. E8 history is physical UTC, so translate
    each bar to the E8 server clock used by the guard before invoking a certified family.
    The offset is evaluated per bar, including historical DST; prices and bar order are unchanged.
    """
    # THE SLEEVE'S OWN CHART, NOT A CONSTANT (fixed 2026-09-14). This asked for "1H" for every
    # sleeve. While H1 was the only chart the desk collected that was merely redundant; the
    # moment an M15 certificate exists it becomes a silent defect -- the executor would evaluate
    # an M15 mechanism on hourly bars, produce a plausible signal, and place a real order on it.
    tf = str(timeframe or "H1").upper()
    res = _RESOLUTION.get(tf)
    if res is None:
        return None
    resolution, unit = res
    try:
        df = api.get_price_history(instrument_id, resolution=resolution,
                                   lookback_period=f"{LOOKBACK_BARS}{unit}")
    except Exception:
        return None
    if df is None or len(df) == 0:
        return None
    df = df.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close",
                            "v": "tick_volume"})
    if "t" not in df.columns:
        return None
    idx = pd.to_datetime(df["t"], unit="ms", utc=True)
    from prop.e8_guard import server_offset_hours

    offsets = pd.to_timedelta(
        [server_offset_hours(t.to_pydatetime()) for t in idx], unit="h")
    idx = idx + offsets
    out = df.drop(columns=[c for c in ("t",) if c in df.columns]).set_index(idx)
    out.index.name = "time"
    out.attrs["source_clock"] = "UTC"
    out.attrs["strategy_clock"] = "broker_wall_time/E8_server_day"
    for col in ("open", "high", "low", "close"):
        if col not in out.columns:
            return None
        out[col] = pd.to_numeric(out[col], errors="coerce")
    return out.dropna(subset=["open", "high", "low", "close"]).sort_index()


def _last_closed(frame: Any) -> Any:
    """Drop the forming bar. The most recent row of a live feed is still being written."""
    return frame.iloc[:-1] if len(frame) > 1 else frame


# ------------------------------------------------------------------ sizing
#: The MT5 desk's own live record for the same mechanism on the same symbol -- the roster with
#: its FADE flags and the live ledger with real R. The E8 book is built from certificates alone,
#: so a mechanism the MT5 lane has measured 0-for-9 live kept full risk here (measured 2026-09-16:
#: the `discovered` EURCHF/AUDCAD/AUDNZD sleeves, 22% wins on MT5, were E8's entire order flow).
MT5_SLEEVES = DESK / "data" / "sleeves.json"

from libs.ops.live_ledger_view import ledger_path as _audited_ledger_path

MT5_LEDGER = _audited_ledger_path(DESK / "data" / "live_ledger.jsonl")
TWIN_TRAIL_DAYS = 45
TWIN_FADE_N = 5
TWIN_FADE_R = 0.25
TWIN_FADE_FACTOR = 0.5


def twin_fade(symbol: str, family: str, *, now: datetime | None = None) -> tuple[float, str]:
    """0.5 when the MT5 twins of this (symbol, family) are faded or measured doing bad, else 1.0.

    Two readings, either one fades: (1) any MT5 roster row for the same symbol and family carries
    `decay_faded` (the decay monitor's own verdict on real R); (2) the pooled trailing live record
    of those twins has no win in its first TWIN_FADE_N trades or loses >= TWIN_FADE_R per trade.
    Two-sided: the multiplier returns to 1.0 the moment the twins are unfaded and the record
    turns. Unreadable files read as 1.0 with the reason -- absence is not a verdict.
    """
    stem = f"{str(symbol).lower()}_{str(family).lower()}"
    if not stem.strip("_"):
        return 1.0, "twin fade 1.00: no symbol/family"
    faded: list[str] = []
    try:
        doc = json.loads(MT5_SLEEVES.read_text("utf-8"))
        rows = doc.get("sleeves") if isinstance(doc, dict) else doc
        rows = list(rows.values()) if isinstance(rows, dict) else (rows or [])
        for r in rows:
            if (isinstance(r, dict) and str(r.get("name", "")).lower().startswith(stem)
                    and r.get("decay_faded")):
                faded.append(str(r.get("name"))[:30])
    except (OSError, ValueError):
        pass
    rs: list[float] = []
    try:
        cutoff = (now or datetime.now(tz=UTC)) - timedelta(days=TWIN_TRAIL_DAYS)
        for ln in MT5_LEDGER.read_text("utf-8").splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if not str(r.get("sleeve", "")).lower().startswith(stem):
                continue
            if not isinstance(r.get("r_multiple"), (int, float)):
                continue
            try:
                ts = datetime.fromisoformat(str(r.get("time", "")).replace("Z", "+00:00"))
                ts = ts if ts.tzinfo else ts.replace(tzinfo=UTC)
            except ValueError:
                ts = None
            if ts is None or ts >= cutoff:
                rs.append(float(r["r_multiple"]))
    except OSError:
        pass
    n, wins = len(rs), sum(1 for x in rs if x > 0)
    exp = (sum(rs) / n) if n else 0.0
    if faded:
        return TWIN_FADE_FACTOR, (
            f"twin fade {TWIN_FADE_FACTOR:.2f}: MT5 twin(s) faded by the decay "
            f"monitor ({', '.join(faded[:3])}); pooled live n={n} exp={exp:+.2f}R")
    if n >= TWIN_FADE_N and (wins == 0 or exp <= -TWIN_FADE_R):
        return TWIN_FADE_FACTOR, (
            f"twin fade {TWIN_FADE_FACTOR:.2f}: MT5 twins {wins}-for-{n} live, "
            f"exp={exp:+.2f}R (bar n>={TWIN_FADE_N}, no wins or exp<=-{TWIN_FADE_R}R)")
    return 1.0, f"twin fade 1.00: MT5 twins n={n} wins={wins} exp={exp:+.2f}R"


def _quote_ccy_from_symbol(symbol: str) -> str:
    """The quote currency of a plain six-letter FX pair (EURCHF -> CHF); '' for anything else."""
    core = "".join(ch for ch in str(symbol).upper() if ch.isalpha())
    return core[3:6] if len(core) == 6 else ""


def _usd_per_unit(venue: Any, ccy: str) -> float | None:
    """USD value of one unit of `ccy` from the venue's own mid, or None when it cannot be read.

    Tries CCYUSD (multiply) then USDCCY (invert). A rate the venue will not quote is never
    guessed: None sends the caller to its under-sized fallback.
    """
    for pair, invert in ((f"{ccy}USD", False), (f"USD{ccy}", True)):
        try:
            bid, ask = venue.quote(pair)
        except Exception:
            continue
        mid = (float(bid) + float(ask)) / 2.0
        if mid > 0:
            return 1.0 / mid if invert else mid
    return None


def usd_loss_per_lot(venue: Any, symbol: str, stop_dist: float) -> tuple[float | None, str]:
    """(USD lost per lot at a stop-out `stop_dist` away, its basis), or (None, why) when the
    venue states too little to convert honestly. The one conversion `lot_for_risk` sizes with
    and the post-multiplier ceiling (r7.3) measures the FINAL lot with, so the two can never
    disagree about what a lot risks.
    """
    d = venue.details(symbol)
    contract = None
    for k in ("contractSize", "contract_size", "lotSize", "units"):
        v = d.get(k)
        if isinstance(v, (int, float)) and v > 0:
            contract = float(v)
            break
    if contract is None:
        return None, "venue states no contract size"
    quote_ccy = str(d.get("currency") or d.get("quoteCurrency") or d.get("quotingCurrency")
                    or _quote_ccy_from_symbol(symbol)).upper()
    loss_per_lot = contract * stop_dist
    basis = (f"contract {contract:g} x stop {stop_dist:.6g} = "
             f"{loss_per_lot:.2f} {quote_ccy or '?'}/lot")
    if quote_ccy and quote_ccy != "USD":
        # CONVERTED AT THE VENUE'S OWN QUOTE, or not at all. The account is USD; a JPY-, CHF-,
        # CAD- or NZD-quoted loss per lot is not dollars. MEASURED 2026-09-30 on E8: the venue's
        # details carried no currency for FX, so every cross was sized as if USD-quoted -- CHF
        # pairs ~25% OVER-sized (6.91 lots of EURCHF short on 2026-09-15), NZD pairs ~40% under,
        # and JPY crosses 150x under at the 0.01 floor. Where no rate can be read, the venue
        # minimum and a named gap, which is smaller than the intended risk and never larger.
        usd_per_quote = _usd_per_unit(venue, quote_ccy)
        if usd_per_quote is None:
            return None, (basis + f"; quote is {quote_ccy}, not USD, and no measured rate")
        loss_per_lot *= usd_per_quote
        basis += f" x {usd_per_quote:.6g} USD/{quote_ccy} = {loss_per_lot:.2f} USD/lot"
    return loss_per_lot, basis


def _floor_to_step(lot: float, venue: Any, symbol: str) -> float:
    """Floor `lot` to the venue's lot step, exactly, WITHOUT the venue-minimum lift."""
    from decimal import Decimal
    d = venue.details(symbol)
    step = None
    for k in ("lotStep", "volumeStep", "step"):
        v = d.get(k)
        if isinstance(v, (int, float)) and v > 0:
            step = float(v)
            break
    if not step:
        return float(lot)
    # FLOOR, never round: rounding up oversizes. Then QUANTISE TO THE STEP'S OWN PRECISION.
    #
    # `int(lot / step) * step` is exact in decimal and not in binary: 114 * 0.01 is
    # 1.1400000000000001, which the venue rejects outright with "Order cannot be created
    # since order amount is not multiple of lot step". Measured 2026-09-15: two EURCHF
    # orders refused for exactly this, at 1.1400000000000001 and 0.9500000000000001, while
    # their USDCAD siblings on the same pass went through because their arithmetic happened
    # to land clean. A sizing bug that only bites some lots is worse than one that bites all
    # of them, because the lane looks healthy.
    d_step = Decimal(str(step))
    return float((Decimal(str(lot)) / d_step).to_integral_value(rounding="ROUND_FLOOR") * d_step)


#: Prefix of the basis `lot_for_risk` returns when it REFUSES to lift a lot to the venue
#: minimum because the minimum would risk more than the ceiling it was handed (r7.3).
CEILING_REFUSED = "ceiling refused"


def lot_for_risk(venue: Any, symbol: str, stop_dist: float, risk_usd: float, *,
                 ceiling_usd: float | None = None) -> tuple[float, str]:
    """Lot such that a stop-out costs about `risk_usd`, floored at the venue minimum.

    THE CONVERSION IS THE VENUE'S, NOT OURS, wherever the venue will state it. `contractSize`
    times the stop distance is the loss per lot in the QUOTE currency; for a USD-quoted pair that
    is already dollars, and for the rest it is not. Where the instrument details do not carry
    enough to convert honestly, this says so in the returned basis rather than guessing -- a
    position sized from an assumed FX rate is a position whose risk nobody knows.

    The floor is the principal's standing order (2026-09-12) applied at THIS venue with THIS
    venue's number: an order below the minimum is REJECTED, not small.

    THE LIFT NEVER CROSSES A CEILING (r7.3): with `ceiling_usd` given, a lot below the venue
    minimum whose minimum would risk more than `ceiling_usd` is REFUSED -- (0.0, a basis
    starting `CEILING_REFUSED`) -- for the caller to bill, never lifted over the pin. Without
    it (gold's call) nothing changes.
    """
    vmin = venue.min_lot(symbol)
    if not (stop_dist > 0 and risk_usd > 0):
        return 0.0, f"unpriceable: stop_dist={stop_dist} risk_usd={risk_usd}"
    loss_per_lot, basis = usd_loss_per_lot(venue, symbol, stop_dist)
    if loss_per_lot is None:
        if basis == "venue states no contract size":
            return float(vmin), (f"venue states no contract size; sent at the venue minimum "
                                 f"{vmin} rather than at a size derived from a guessed one")
        return float(vmin), (basis + f" -- sent at the venue minimum {vmin} (UNDER-sized, "
                                     f"never over)")
    lot = _floor_to_step(risk_usd / loss_per_lot, venue, symbol)
    if (ceiling_usd is not None and lot < float(vmin)
            and float(vmin) * loss_per_lot > ceiling_usd + 1e-9):
        return 0.0, (f"{CEILING_REFUSED}: the venue minimum {vmin} lot risks "
                     f"${float(vmin) * loss_per_lot:.2f}, over the ${ceiling_usd:.2f} ceiling "
                     f"({basis}) -- refused, never lifted")
    return float(max(lot, vmin)), basis + f"; risk ${risk_usd:.2f} -> {max(lot, vmin):g} lot"


# ------------------------------------------------------------------ the pass
def _quantise(lot: float, venue: Any, symbol: str) -> float:
    """Floor `lot` to the venue's lot step, exactly, and never below its minimum.

    Shares `lot_for_risk`'s rule because a lot that is legal when sized and illegal after a
    multiplier is the same rejection in a different place: the venue refuses anything that is not
    an exact multiple of its step, and binary float arithmetic produces 1.1400000000000001 from
    114 * 0.01.
    """
    from decimal import Decimal
    try:
        d = venue.details(symbol)
        vmin = float(venue.min_lot(symbol))
    except Exception:
        return float(lot)
    step = None
    for k in ("lotStep", "volumeStep", "step"):
        v = d.get(k)
        if isinstance(v, (int, float)) and v > 0:
            step = float(v)
            break
    if not step:
        return float(max(lot, vmin))
    ds = Decimal(str(step))
    q = float((Decimal(str(lot)) / ds).to_integral_value(rounding="ROUND_FLOOR") * ds)
    return float(max(q, vmin))


def _pos_field(p: dict[str, Any], *names: str) -> float | None:
    """First of `names` present on a venue position row as a finite number, else None.

    TradeLocker's row shape is not stable across SDK versions and is not documented in a way this
    desk can pin, so every read of it is a search over spellings rather than a subscript. A
    missing field returns None and the caller skips the position -- never a zero, which on a stop
    price would read as "no stop" and on an entry would read as free money.
    """
    for n in names:
        v = p.get(n)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and float(v) == float(v):
            return float(v)
    return None


def outstanding_stop_risk(venue: Any, positions: list[dict[str, Any]],
                          orders: list[dict[str, Any]]) -> tuple[float | None, str]:
    """Reserve the broker's current downside, including unfilled bracket entries.

    Equity already includes open P&L, so an open position is measured from the current
    executable quote to its protective stop.  A missing stop, contract, conversion, or
    instrument mapping makes new exposure unsafe; it does not make existing risk zero.
    Both sides of a resting gold bracket count until the venue cancels one.
    """
    iid_to_sym = {int(v): k for k, v in getattr(venue, "_by_key", {}).items()}
    by_id = {int(o["id"]): o for o in orders if o.get("id") is not None}

    def dollars(symbol: str, distance: float, qty: float) -> float | None:
        if not (distance >= 0 and qty > 0):
            return None
        detail = venue.details(symbol)
        contract = next((float(detail[k]) for k in
                         ("contractSize", "contract_size", "lotSize", "units")
                         if isinstance(detail.get(k), (int, float)) and detail[k] > 0), None)
        if contract is None:
            return None
        quote_ccy = str(detail.get("currency") or detail.get("quoteCurrency")
                        or detail.get("quotingCurrency") or _quote_ccy_from_symbol(symbol)).upper()
        conversion = 1.0 if quote_ccy == "USD" else _usd_per_unit(venue, quote_ccy)
        return (distance * qty * contract * conversion
                if conversion is not None and conversion > 0 else None)

    total = 0.0
    for p in positions:
        iid = p.get("tradableInstrumentId") or p.get("instrumentId")
        symbol = iid_to_sym.get(int(iid)) if iid is not None else None
        qty = _pos_field(p, "qty", "quantity")
        stop = _pos_field(p, "stopLoss", "stopLossPrice", "sl")
        if stop is None or stop <= 0:
            stop_id = p.get("stopLossId") or p.get("stopOrderId")
            order = by_id.get(int(stop_id)) if stop_id is not None else None
            stop = _pos_field(order or {}, "stopPrice", "stopLoss")
        side = str(p.get("side") or "").lower()
        if (symbol is None or qty is None or stop is None or stop <= 0
                or side not in ("buy", "sell")):
            return None, "an open position has no measurable protective stop or instrument"
        bid, ask = venue.quote(symbol)
        distance = ((bid - stop) if side == "buy" else (stop - ask))
        risk = dollars(symbol, distance, abs(qty))
        if risk is None:
            return None, f"{symbol} open stop downside cannot be priced"
        total += risk

    for o in orders:
        # Protective stops and take-profits carry no attached stopLoss.  A pending
        # entry does, and can fill while the FX lane is evaluating its next order.
        trigger = _pos_field(o, "stopPrice", "limitPrice", "price")
        stop = _pos_field(o, "stopLoss", "stopLossPrice", "sl")
        if stop is None or stop <= 0:
            continue
        iid = o.get("tradableInstrumentId") or o.get("instrumentId")
        symbol = iid_to_sym.get(int(iid)) if iid is not None else None
        qty = _pos_field(o, "qty", "quantity")
        if symbol is None or trigger is None or trigger <= 0 or qty is None:
            return None, "a resting entry has no measurable instrument, trigger, or size"
        risk = dollars(symbol, abs(trigger - stop), abs(qty))
        if risk is None:
            return None, f"{symbol} resting-entry stop downside cannot be priced"
        total += risk
    return total, "broker stops and pending entries priced"


def manage_breakeven(venue: Any, *, armed: bool = False,
                     exclude_symbols: set[str] | None = None,
                     positions: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Move every E8 stop to costed break-even once it has earned it. SHADOW unless armed.

    THE GAP THIS CLOSES. The principal's order of 2026-09-24 is that the gold sleeves "must carry
    a break-even stop at the least and must never give back floating profit turning into losses",
    on the live MT5 account AND on E8. On MT5 that is `gateway.manage_open_positions`, which has
    ratcheted stops every pass for some time. On E8 there was no such pass and no adapter method
    to build one with: a position's stop was whatever `place` attached at entry, for the whole
    life of the trade. Same sleeves, same instrument, two different exits.

    IT IS A FLOOR ONLY, NOT THE MT5 TRAIL. The chandelier ratchet is not reproduced here. Its
    constants (K_TREND=4, K_STALLED=1, STALL_BARS=3) were selected on other data for the MT5 book
    and the measurement behind this change covers the break-even floor alone; running an
    unmeasured trail on a funded prop account because it exists elsewhere is the kind of
    borrowed-evidence move the desk's own laws exist to stop. The floor is what was measured, so
    the floor is what ships.

    WHY THIS LANE NEEDS A STATE FILE WHERE THE GATEWAY NEEDS NONE, and what it costs. MT5 reports
    bars and an entry time, so the gateway recomputes the high-water mark from the broker every
    pass and holds nothing. TradeLocker's position row carries no entry timestamp this code can
    rely on, so the watermark is accumulated here across passes at the executor's 15-minute
    cadence. Two consequences, both named rather than hidden:

      * The watermark UNDER-samples -- a spike between two passes is not seen. That delays
        arming; it can never arm early. Late protection is a cost, mis-placed protection is a
        defect, and this trades the second for the first.
      * A lost `e8_stop_basis.json` re-seeds the watermark from the current quote, so an
        already-armed position is treated as freshly opened and must earn the floor again.

    Neither can put a stop in the WRONG PLACE, because the level is recomputed every pass from
    `avgPrice` -- the venue's number, not ours -- and is only ever sent when it protects more than
    the stop the venue currently reports. The file can delay the floor. It cannot move it.
    """
    from mt5desk import position_manager as _pm

    try:
        basis = json.loads(STOP_BASIS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        basis = {}
    if not isinstance(basis, dict):
        basis = {}

    _iid_to_sym = {int(v): k for k, v in getattr(venue, "_by_key", {}).items()}
    excluded = {str(s).upper() for s in (exclude_symbols or set())}
    rows: list[dict[str, Any]] = []
    live_ids: set[str] = set()

    if positions is None:
        positions = venue.positions()
    # Live TradeLocker positions commonly carry only stopLossId. Resolve those ids against the
    # protective-order book once per pass, and only when a live row needs it: an unnecessary
    # order-book request consumes the same rate budget that already returned HTTP 429 in live.
    order_by_id: dict[int, dict[str, Any]] = {}
    order_read_error: str | None = None
    needs_order_join = any(
        _iid_to_sym.get(int(p.get("tradableInstrumentId") or p.get("instrumentId") or 0),
                        "").upper() not in excluded
        and
        _pos_field(p, "stopLoss", "stopLossPrice", "sl") is None
        and (p.get("stopLossId") or p.get("stopOrderId")) is not None
        for p in positions)
    if needs_order_join:
        try:
            for order in venue.orders():
                oid = order.get("id") or order.get("orderId")
                if oid is not None:
                    order_by_id[int(oid)] = order
        except Exception as exc:
            order_read_error = f"{type(exc).__name__}: {exc}"

    for p in positions:
        pid = p.get("id") or p.get("positionId")
        iid = p.get("tradableInstrumentId") or p.get("instrumentId")
        if pid is None or iid is None:
            continue
        key = str(pid)
        live_ids.add(key)
        symbol = _iid_to_sym.get(int(iid)) or str(iid)
        # XAUUSD has one authoritative owner: prop/e8_gold.py.  That lane reads the same H1
        # bars and runs the same chandelier + costed break-even ratchet as Fusion's canonical
        # gold gateway.  Letting this generic legacy-position manager touch gold as well created
        # two independent stop writers at different cadences; whichever ran last won.  Excluding
        # it here preserves management for legacy FX while making the gold book single-writer.
        if symbol.upper() in excluded:
            rows.append({"id": key, "symbol": symbol, "action": "DELEGATED",
                         "why": "the canonical E8 gold lane owns this position"})
            continue
        side: int = 1 if str(p.get("side") or "").lower() == "buy" else -1
        entry = _pos_field(p, "avgPrice", "openPrice", "price", "entryPrice")
        stop = _pos_field(p, "stopLoss", "stopLossPrice", "sl")
        if stop is None:
            stop_id = p.get("stopLossId") or p.get("stopOrderId")
            try:
                stop_order = order_by_id.get(int(stop_id)) if stop_id is not None else None
            except (TypeError, ValueError):
                stop_order = None
            if stop_order is not None:
                stop = _pos_field(stop_order, "stopPrice", "price", "stopLoss", "triggerPrice")
        if entry is None or entry <= 0:
            rows.append({"id": key, "symbol": symbol, "action": "SKIP",
                         "why": "the venue reports no usable entry price"})
            continue
        if stop is None or stop <= 0:
            # Identical to the gateway's rule: no stop means no initial risk to measure the
            # trigger against, and inventing one would invent the denominator of the decision.
            why = "no stop on the position; nothing to measure R against and none invented"
            if order_read_error and (p.get("stopLossId") or p.get("stopOrderId")) is not None:
                why += f"; protective-order read failed ({order_read_error})"
            rows.append({"id": key, "symbol": symbol, "action": "SKIP", "why": why})
            continue

        rec = basis.get(key) or {}
        dist = float(rec.get("stop_distance") or 0.0)
        if dist <= 0:
            dist = abs(entry - stop)
            if dist <= 0:
                rows.append({"id": key, "symbol": symbol, "action": "SKIP",
                             "why": "stop sits on the entry; R is zero"})
                continue
            rec["stop_distance"] = dist

        try:
            bid, ask = venue.quote(symbol)
        except Exception as exc:                    # broad: any venue/SDK failure, named below
            rows.append({"id": key, "symbol": symbol, "action": "SKIP",
                         "why": f"no quote ({type(exc).__name__})"})
            continue
        # The watermark is kept in BID space, because `position_manager.net_open_excursion`
        # charges the short leg its spread on exactly that convention.
        seen = float(rec.get("extreme") or bid)
        extreme = max(seen, bid) if side == 1 else min(seen, bid)
        rec["extreme"] = extreme
        basis[key] = rec

        armed_now = _pm.breakeven_armed(
            entry=entry, extreme=extreme, stop_distance=dist, side=side,  # type: ignore[arg-type]
            cost_per_unit=E8_ROUND_TRIP_PER_PRICE_UNIT, spread=max(0.0, ask - bid))
        if not armed_now:
            rows.append({"id": key, "symbol": symbol, "action": "HOLD",
                         "why": f"net open excursion below "
                                f"{_pm.BREAKEVEN_TRIGGER_R:g}R of {dist:.5f}"})
            continue

        level = _pm.breakeven_level(entry=entry, side=side,  # type: ignore[arg-type]
                                    cost_per_unit=E8_ROUND_TRIP_PER_PRICE_UNIT)
        # NEVER LOOSEN, NEVER REMOVE. The same unconditional invariant the MT5 ratchet holds: a
        # long's stop may only rise, a short's only fall, and equality is not an improvement.
        improves = (level > stop) if side == 1 else (level < stop)
        if not improves:
            rows.append({"id": key, "symbol": symbol, "action": "HOLD",
                         "why": f"stop {stop:.5f} already protects at least the break-even "
                                f"{level:.5f}; a stop is never widened"})
            continue

        # AND IT MUST STILL BE A STOP WHEN IT GETS THERE. The floor level is derived from the
        # ENTRY, so a position whose price has already retraced through its own entry produces a
        # break-even level on the wrong side of the market -- and this venue does not refuse such
        # a modification, it fills it. Measured on this account the same day (E8 position
        # 360287970193246861, the gold lane's ratchet): a level 23.8 points behind the market was
        # accepted and executed at market for 386.08 USD of give-back, while MetaTrader would
        # have answered 10016 and changed nothing.
        #
        # THE REFUSAL IS NOT A SMALLER BOOK. The position keeps the stop it already has and the
        # next pass re-proposes; what is declined is an unintended market exit at whatever the
        # book pays, which is not the exit the 0.85R measurement covers. A floor missed because
        # the 15-minute cadence stepped over it is a cadence measurement, and it is published
        # here as one rather than paid for at market.
        rests, why_rest = _pm.stop_rests_at_venue(
            stop=level, side=side, bid=bid, ask=ask)  # type: ignore[arg-type]
        if not rests:
            rows.append({"id": key, "symbol": symbol, "action": "HOLD",
                         "stop_was": stop, "stop_wanted": level, "why": why_rest})
            continue

        row = {"id": key, "symbol": symbol, "side": "buy" if side == 1 else "sell",
               "entry": entry, "stop_was": stop, "stop_now": level,
               "trigger_r": _pm.BREAKEVEN_TRIGGER_R, "stop_distance": dist}
        if not armed:
            row |= {"action": "SHADOW", "why": "would move the stop to costed break-even"}
        else:
            try:
                ok = bool(venue.modify_stop(int(pid), level))
                row |= {"action": "MODIFY" if ok else "REJECTED", "ok": ok}
            except Exception as exc:                # broad: any venue/SDK failure, named below
                row |= {"action": "ERROR", "ok": False,
                        "why": f"{type(exc).__name__}: {str(exc)[:160]}"}
        rows.append(row)

    # A closed position's basis is dead weight and its id can be reissued; the MT5 side's
    # equivalent store is never pruned and grows without bound, which is a defect worth not
    # copying. Only ids the venue still reports survive the pass.
    basis = {k: v for k, v in basis.items() if k in live_ids}
    try:
        STOP_BASIS.parent.mkdir(parents=True, exist_ok=True)
        STOP_BASIS.write_text(json.dumps(basis, indent=1, sort_keys=True), encoding="utf-8")
    except OSError as exc:
        rows.append({"action": "WARN", "why": f"could not persist {STOP_BASIS.name} ({exc})"})
    return rows



def entry_doors(sym: str, book_key: str, cert: Mapping[str, float],
                exclusions: Mapping[str, Any], integrity: Any, authority: Any, cert_id: str,
                fingerprint: str, priced: Any = (), replicated: str = "REPLICATED",
                edge_doubt: str | None = None,
                ) -> tuple[str, str, list[str], float]:
    """(refusal status or "", why, doubts, size multiplier) for one certified sleeve.

    NO BLOCKERS BUT EXOTICS (principal 2026-11-24 18:34Z: "make sure all promoted strategies get
    to EA and FTMO, and the rule never intervenes or anything, no blockers for anything. Only
    exotics are blocked"). The book is no longer a whitelist: a sleeve it does not name is sized
    by its book row (prop/e8_book.sleeve_risk). Only an exotic pair, an explicit zero the
    principal wrote, and his named exclusions he has not lifted stand a sleeve aside. The
    certifier alarm, a replication miss and the Tier S door SIZE it -- x DOUBT_MULT each, unless
    the book already priced that doubt in (its `doubt_codes`) or the principal's own number funds
    it -- and never refuse it."""
    from prop.e8_book import (
        DOUBT_MULT,
        DOUBT_PLACEBO,
        DOUBT_REAL_EDGE,
        DOUBT_REPLICATION,
        DOUBT_TIER_S,
        SUPERSEDED_EXCLUSIONS,
        is_exotic_pair,
    )
    if is_exotic_pair(sym):
        return ("EXOTIC_BANNED", "exotic FX pair: exotics are banned (principal 2026-11-24 "
                "18:04Z)", [], 0.0)
    if book_key in cert and not cert[book_key] > 0:
        return "PRINCIPAL_ZERO", "principal zero in the E8 certified book", [], 0.0
    if book_key in exclusions and book_key not in SUPERSEDED_EXCLUSIONS:
        return "PRINCIPAL_EXCLUDED", str(exclusions[book_key]), [], 0.0
    doubts: list[tuple[str, str]] = []
    if integrity.alarm.get("blocks"):
        doubts.append((DOUBT_PLACEBO,
                       f"placebo alarm ({integrity.alarm.get('why') or 'placebo gate'})"))
    verdict, why = integrity.replication(cert_id, fingerprint)
    if verdict != replicated:
        doubts.append((DOUBT_REPLICATION, f"replication {verdict}: {why}"))
    try:
        tier_reason = authority.block(cert_id)
    except Exception as exc:
        tier_reason = f"Tier S door error ({type(exc).__name__}: {exc})"
    if tier_reason:
        doubts.append((DOUBT_TIER_S, f"Tier S door: {tier_reason}"))
    if edge_doubt:
        # The reopen judge lists it unverified (research/real_edge.py): sized, never refused.
        doubts.append((DOUBT_REAL_EDGE, edge_doubt))
    done = {str(c) for c in priced or ()}
    fresh = [c for c, _ in doubts if c not in done]
    mult = 1.0 if cert.get(book_key, 0) > 0 else DOUBT_MULT ** len(fresh)
    return "", "", [t for _, t in doubts], mult


def _gold_rail() -> str:
    from mt5desk import gold_oco as _oco
    return _oco.RAIL


def _gold_sleeve_refusal(venue: Any, side: str, *, now: datetime, holder: str
                         ) -> tuple[str | None, tuple[str, str] | None]:
    """(why refused, (account key, trading date)) for a certified XAUUSD sleeve leg, called UNDER
    the placement lock. The account's gold state is republished first (as E8-Gold and FTMO's
    `_gold_lock_refusal` do), then refused when this account rests a gold ENTRY on the other side
    (E8-Gold's window bracket, which would fill against the sleeve) and otherwise judged by the
    cross-account gold direction lock. Fails closed on anything it cannot read; never raises."""
    from mt5desk import gold_oco as _oco

    from prop import e8_guard
    try:
        key = _oco.tradelocker_oco_key(venue)
    except _oco.IdentityUnavailable as exc:
        return f"gold OCO identity: {exc}; fail closed", None
    except Exception as exc:
        return f"gold OCO identity unreadable ({type(exc).__name__}); fail closed", None
    date = e8_guard.server_day(now)
    want = _oco.side_of(side)
    seen: dict[str, Any] = {}

    def rows() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        pos, ords = _oco.tradelocker_gold_rows(venue.positions(), venue.orders(),
                                               venue.instrument_id(_oco.SYMBOL))
        seen["positions"], seen["entries"] = pos, ords
        return pos, ords

    sync = _oco.sync_lane("e8", key, rows, date=date, holder=holder)
    if not sync.get("published") or "entries" not in seen:
        return (f"gold OCO: this account's gold state was not republished under the lock "
                f"({sync.get('why')}); fail closed"), (key, date)
    if want is None:
        return f"gold OCO: unreadable leg side {side!r}; fail closed", (key, date)
    # FRESH, UNDER THE LOCK (audit MF2): an E8-Gold fill or another sleeve's send since the pass
    # began is an open XAU position the pass-start snapshot does not show.
    if seen.get("positions"):
        ids = ", ".join(str(p.get("id")) for p in seen["positions"])
        return (f"this E8 account already holds XAU ({ids}) in the locked reading: one position "
                f"per instrument"), (key, date)
    # ANY RESTING GOLD ENTRY KEEPS THE WINDOW'S SLOT (audit SF1): an opposite leg would fill
    # against the sleeve and a same-side leg would stack beside it.
    if seen["entries"]:
        ids = ", ".join(str(o.get("id")) for o in seen["entries"])
        return (f"this E8 account rests a gold entry ({ids}): E8-Gold's window bracket keeps the "
                f"slot until it fills or is cancelled"), (key, date)
    v = _oco.gate("e8", side, key=key, date=date)
    return (None if v.allowed else v.why), (key, date)


def _gold_republish(venue: Any, ctx: tuple[str, str], *, holder: str) -> dict[str, Any]:
    from mt5desk import gold_oco as _oco
    key, date = ctx
    out = _oco.sync_lane(
        "e8", key, lambda: _oco.tradelocker_gold_rows(venue.positions(), venue.orders(),
                                                      venue.instrument_id(_oco.SYMBOL)),
        date=date, holder=holder)
    return {k: out.get(k) for k in ("published", "why", "claims")}


def run(venue: Any, *, armed: bool = False, now: datetime | None = None,
        entry_enabled: bool = False) -> dict[str, Any]:
    from mt5desk import order_door

    from prop import e8_guard

    # ONE DOOR FOR MONEY: every place / modify_stop / close / close_all this pass sends is
    # logged to the order-door ledger, and a raise or an unacknowledged write is never silent.
    venue = order_door.guard_venue(venue, caller="e8_executor")
    now = now or datetime.now(UTC)
    acct = venue.account()
    equity = float(acct["equity"])
    decision = e8_guard.assess(equity, now=now)
    doc: dict[str, Any] = {
        "at": now.isoformat(timespec="seconds"),
        "armed": armed,
        "guard": decision.as_dict(),
        "sleeves": [],
    }
    # BEFORE THE GUARD'S GATE, AND THAT ORDERING IS THE POINT. `may_open` decides whether a NEW
    # position may be taken; a position that is already open still has floating profit to protect
    # and a stop that should be at break-even, and a stood-down account is exactly when that
    # matters most. The MT5 gateway runs `manage_open_positions` first for the same reason. The
    # one case where it is skipped is a flatten, where the positions are about to cease existing.
    open_positions: list[dict[str, Any]] | None = None
    position_read_error = ""
    if not decision.flatten:
        try:
            open_positions = venue.positions()
            doc["breakeven"] = manage_breakeven(
                venue, armed=armed, exclude_symbols={"XAUUSD"},
                positions=open_positions)
        except Exception as exc:                    # broad on purpose: never take the pass down
            # Management must never take the lane down: a pass that cannot ratchet a stop still
            # has to reach the guard and the ledger. Mirrors gateway.py's own management guard.
            doc["breakeven_error"] = f"{type(exc).__name__}: {exc}"
            if open_positions is None:
                position_read_error = doc["breakeven_error"]

    if not decision.may_open:
        doc["status"] = decision.verdict.value
        doc["why"] = decision.why
        if decision.flatten and armed:
            doc["flattened"] = venue.close_all()
        return doc

    # The principal removed the gold-only restriction (2026-10-02). Entry authority
    # remains explicit in the canonical task; an accidental/default invocation
    # continues to manage positions only. Gold retains its single E8-Gold owner.
    if not entry_enabled:
        doc["status"] = "MANAGEMENT_ONLY"
        doc["why"] = "certified non-gold entries are disabled for this invocation"
        doc["n_considered"] = 0
        doc["n_sent" if armed else "n_would_send"] = 0
        return doc

    if open_positions is None:
        doc["status"] = "NO_BROKER_SNAPSHOT"
        doc["why"] = ("position read failed; new entries require a current broker snapshot "
                      f"({position_read_error})")
        doc["n_considered"] = 0
        doc["n_sent" if armed else "n_would_send"] = 0
        return doc

    try:
        book = json.loads(BOOK.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        doc["status"] = "NO_BOOK"
        doc["why"] = f"{BOOK.name} unreadable ({type(exc).__name__}) -- nothing to trade"
        return doc

    book_fresh_error = ""
    try:
        book_at = datetime.fromisoformat(str(book["generated_utc"]).replace("Z", "+00:00"))
        age_s = (now - book_at).total_seconds()
        if book_at.tzinfo is None or not (0 <= age_s <= 7200):
            raise ValueError(f"book age {age_s:.0f}s exceeds 2h or is in the future")
    except (KeyError, TypeError, ValueError) as exc:
        book_fresh_error = f"E8 book has no fresh generation proof ({exc}); no new entries"

    entry_authority_error = ""
    try:
        from admission_integrity import REPLICATED, IntegrityGate
        from mt5desk.kelly_sizing import CERT_BOOK_FILE

        from libs.tiers import promotion_authority
        exclusions = json.loads(CERT_BOOK_FILE.read_text(encoding="utf-8"))["excluded"]
        if not isinstance(exclusions, dict):
            raise ValueError("principal exclusion map is not an object")
        integrity = IntegrityGate.load()
    except (OSError, ValueError, KeyError, ImportError) as exc:
        entry_authority_error = (f"E8 certificate authority unavailable "
                                 f"({type(exc).__name__}: {exc})")
        exclusions, integrity = {}, None

    risk_usd = float(book["risk_frac"]) * e8_guard.START_BALANCE
    # THE PRINCIPAL'S CERTIFIED BOOK SIZES THE KEYS IT NAMES (data/CERT_BOOK_LIVE.json,
    # 2026-10-07), keyed the allocator's way: SYMBOL_family_selector. Every other sleeve keeps the
    # book's RISK_FRAC. Absent, disabled or invalid -> None, and nothing changes.
    from mt5desk.kelly_sizing import CERT_BOOK_FILE, load_cert_book

    from prop.e8_book import principal_e8_book

    cert = principal_e8_book(load_cert_book(CERT_BOOK_FILE, "e8"))
    doc["cert_book"] = cert or None
    # THE REOPEN JUDGE, re-read at the door so a verdict that turned since the book was written is
    # priced here too (research/real_edge.py). It sizes; it never refuses.
    import real_edge as _real_edge
    edges, doc["real_edge"] = _real_edge.load()
    committed_usd = 0.0
    try:
        resting_orders = venue.orders()
        outstanding_usd, outstanding_why = outstanding_stop_risk(
            venue, open_positions, resting_orders)
    except Exception as exc:
        outstanding_usd = None
        outstanding_why = f"broker exposure read failed ({type(exc).__name__}: {exc})"
    doc["outstanding_stop_risk_usd"] = (round(outstanding_usd, 2)
                                         if outstanding_usd is not None else None)
    doc["outstanding_stop_risk_why"] = outstanding_why
    # THIS ACCOUNT'S BOOK FOR THE FUSION LANE'S CROSS-ACCOUNT FENCE (mt5desk.cross_account),
    # published UNDER the placement lock from a broker reading taken under it -- never from the
    # snapshot above, which another lane's send may already have outdated (audit round 2). A
    # book that cannot be read, or a lock not taken, is not published (never raises).
    from mt5desk import cross_account as _xa
    _pub_why = _xa.publish_under_lock(
        lambda: _xa.publish_tradelocker(venue, source="e8_executor"), holder="e8_executor:pass")
    if _pub_why:
        doc["xacct_unpublished"] = _pub_why
    # THE DEDUPE KEY IS THE INSTRUMENT AND SIDE, BECAUSE THIS VENUE HAS NO COMMENTS.
    #
    # MEASURED 2026-09-15, and it cost the account 0.85% in half an hour. This read
    # `p.get("comment")` and kept the tags that start with TAG -- the MT5 idiom, where the order
    # comment IS the sleeve tag. TradeLocker returns positions as
    # {id, tradableInstrumentId, routeId, side, qty, avgPrice}: THERE IS NO COMMENT FIELD. So
    # `open_tags` was unconditionally empty, `ALREADY_OPEN` could never fire, and every sleeve
    # re-entered on every pass. At a 15-minute cadence that is the same trade every quarter hour:
    # EURCHF sell at 13:21, 13:37, 13:52 and USDCAD sell alongside it, 23 orders in total, until
    # the daily guard stood the account down at -846.
    #
    # A dedupe key that the venue does not return is not a weak guard, it is no guard, and it
    # fails OPEN -- the one direction a position guard must never fail. Matching on what the
    # venue DOES return cannot silently become a no-op the same way.
    open_keys: set[tuple[int, str]] = set()
    for p in open_positions:
        iid = p.get("tradableInstrumentId") or p.get("instrumentId") or p.get("id")
        sd = str(p.get("side") or p.get("Side") or "").lower()
        if iid is not None and sd:
            open_keys.add((int(iid), sd))

    # THE LEG BOOK, IN SYMBOLS. `leg_balance` decomposes currency pairs, so the venue's instrument
    # ids have to be mapped back to the names the decomposition understands; `_by_key` is the
    # catalogue the venue itself reported at connect time, inverted here rather than guessed.
    _iid_to_sym = {int(v): k for k, v in getattr(venue, "_by_key", {}).items()}

    class _Pos:
        """The shape `leg_balance.book_exposures` reads: symbol, volume, MT5-style type."""
        __slots__ = ("symbol", "type", "volume")

        def __init__(self, symbol: str, volume: float, typ: int) -> None:
            self.symbol, self.volume, self.type = symbol, volume, typ

    _leg_positions = []
    for p in open_positions:
        iid = p.get("tradableInstrumentId") or p.get("instrumentId") or p.get("id")
        nm = _iid_to_sym.get(int(iid)) if iid is not None else None
        if not nm:
            continue
        qty = float(p.get("qty") or p.get("quantity") or 0.0)
        _leg_positions.append(_Pos(nm, abs(qty),
                                   0 if str(p.get("side") or "").lower() == "buy" else 1))
    _pending_legs: dict[str, float] = {}

    from mt5desk.families import get_family_func

    sent = considered = 0
    # A CACHE THAT OUTLIVES ITS BAR IS WORSE THAN THE REFETCH IT SAVES. Cleared here so every pass
    # resolves its inputs from this hour's data and never from the last one's.
    _INPUT_CACHE.clear()
    _LAST_INPUT_REFUSAL.clear()
    for s in book.get("sleeves", []):
        sym, fam = s["symbol"], s["family"]
        tag = f"{TAG}{fam[:6]}{sym}"[:31]
        row: dict[str, Any] = {"symbol": sym, "family": fam, "tag": tag}
        if str(sym).upper() == "XAUUSD" and not GOLD_SLEEVES:
            row["status"] = "OWNED_BY_GOLD_LANE"
            row["why"] = "E8-Gold is the single authoritative gold entry and management writer"
            doc["sleeves"].append(row)
            continue
        # A BANNED FAMILY TRADES NOTHING HERE EITHER, AND WHAT IT STILL HOLDS LEAVES WITH IT
        # (2026-09-16, `discovered`; data/banned_families.json, the same file the MT5 roster
        # reads). The book builder no longer lists such a sleeve; this branch covers a book built
        # before the ban and closes the sleeve's open position on its symbol.
        if _family_banned(fam):
            row["status"] = "BANNED_FAMILY"
            row["why"] = _ban_reason(fam)
            closed: list[int] = []
            if str(sym).upper() == "XAUUSD":
                # E8-GOLD'S POSITIONS SHARE THIS INSTRUMENT (audit MF1 on 4cf2c82fa): a close by
                # instrument would flatten the gold windows' book, which is not this sleeve's.
                # An alert row only; nothing is closed here.
                row["why"] += ("; XAUUSD is shared with E8-Gold, so no position is closed by "
                               "instrument here (alert only)")
                row["alert"] = "banned XAU sleeve: review any position it may still hold"
                row["closed_positions"] = closed
                doc["sleeves"].append(row)
                _record(row, now, armed)
                continue
            for p in open_positions:
                _iid = p.get("tradableInstrumentId") or p.get("instrumentId")
                if _iid is None or _iid_to_sym.get(int(_iid)) != sym:
                    continue
                _pid = p.get("id") or p.get("positionId")
                if _pid is None:
                    row["why"] += "; an open position could not be identified for closing"
                    continue
                if armed:
                    try:
                        # THE ANSWER IS READ. `close` returns the venue's acknowledgement, and
                        # an unacknowledged close counted as closed was a banned sleeve's
                        # position left open while the row said it was gone.
                        if venue.close(int(_pid)):
                            closed.append(int(_pid))
                        else:
                            row["why"] += f"; close of {_pid} NOT acknowledged by the venue"
                    except Exception as exc:
                        row["why"] += (f"; close of {_pid} failed "
                                       f"({type(exc).__name__}: {str(exc)[:120]})")
                else:
                    row["why"] += f"; SHADOW would close position {_pid}"
            row["closed_positions"] = closed
            doc["sleeves"].append(row)
            _record(row, now, armed)
            continue
        if book_fresh_error:
            row.update(status="STALE_BOOK", why=book_fresh_error)
            doc["sleeves"].append(row)
            continue
        if entry_authority_error:
            row.update(status="NO_ENTRY_AUTHORITY", why=entry_authority_error)
            doc["sleeves"].append(row)
            continue
        if outstanding_usd is None:
            row.update(status="NO_RISK_PROOF", why=outstanding_why)
            doc["sleeves"].append(row)
            continue
        cert_id = str(s.get("key") or "")
        # the book row's key on every intent from here on: e8_fills attributes a close to it
        # (brain Q53: a probe is judged on its own fills)
        row["key"] = cert_id or None
        book_key = f"{str(sym).upper()}_{fam}_{s.get('selector') or 'asia'}"
        status, why, doubts, doubt_mult = entry_doors(
            sym, book_key, cert, exclusions, integrity, promotion_authority, cert_id,
            str(s.get("fingerprint") or ""), s.get("doubt_codes") or (), REPLICATED,
            _real_edge.doubt(cert_id, edges))
        if status:
            row.update(status=status, why=why)
            doc["sleeves"].append(row)
            continue
        if doubts:
            row["doubts"] = doubts
            row["doubt_mult"] = doubt_mult
        func = get_family_func(fam)
        if func is None:
            row["status"] = "NO_FAMILY"
            row["why"] = f"{fam} is not a registered family on this tree"
            doc["sleeves"].append(row)
            continue
        try:
            iid = venue.instrument_id(sym)
        except Exception as exc:
            row["status"] = "NOT_LISTED"
            row["why"] = str(exc)[:160]
            doc["sleeves"].append(row)
            continue

        # ONE POSITION PER INSTRUMENT. Checked here rather than at the top of the loop because
        # this venue's key is the instrument id, which is only known once it resolves. A prop
        # account with a hard daily floor has no use for a second helping of a trade it already
        # holds: the second entry doubles the risk of the first without adding a bet.
        if any(k[0] == int(iid) for k in open_keys):
            row["status"] = "ALREADY_OPEN"
            row["why"] = f"a position is already open on {sym} (instrument {iid})"
            doc["sleeves"].append(row)
            continue
        # The chart travels in the sleeve's params exactly as it does through the gauntlet's
        # `timeframe_of`, and H1 is the default for every certificate minted before the desk
        # collected anything else.
        _tf = str((s.get("params") or {}).get("timeframe") or "H1").upper()
        row["timeframe"] = _tf
        frame = _frame(venue._raw_api, iid, _tf)
        if frame is None or len(frame) < 60:
            row["status"] = "NO_BARS"
            row["why"] = (f"history unavailable or too short on {_tf} "
                          f"({0 if frame is None else len(frame)})")
            doc["sleeves"].append(row)
            continue
        closed = _last_closed(frame)
        row["bar_clock"] = frame.attrs.get("strategy_clock", "UNMEASURED")
        params = _call_params(s, s.get("symbol") or "", closed)
        if params is None:
            row["status"] = "NO_INPUTS"
            row["why"] = _LAST_INPUT_REFUSAL.get(
                str(s.get("tag") or s.get("symbol") or ""), "inputs could not be rebuilt")
            doc["sleeves"].append(row)
            continue
        try:
            # THE FAMILY IS GIVEN THE FRAME *INCLUDING* THE FORMING BAR, AND JUDGED ON THE LAST
            # CLOSED ONE. Every family emits over `for i in range(n, len(d) - 1)`: the `- 1` is a
            # backtest convention, because the engine fills at the open of bar i+1, so the family
            # CANNOT emit on the final bar of whatever frame it is handed. Passing `closed` and
            # then keeping only signals whose time equals `closed.index[-1]` asks for the one bar
            # it is structurally incapable of producing -- the filter matches nothing, on every
            # sleeve, on every pass, forever. That is the same defect the MT5 gateway carried
            # (see `family_signal_step`'s `signal_bars`), and it is why this lane reported
            # NO_SIGNAL for all 18 sleeves while the families were emitting normally.
            #
            # The appended bar extends the RANGE and is never read as a value: these families
            # index i and i-1, never i+1. Live, the fill that the backtest's bar i+1 stands for
            # is the market order this pass is about to send.
            signals = func(frame, **params) if params else func(frame)
            # Keep the certified session selector out of the family's signature, but do not
            # lose it: E8 must apply the same post-constructor window as the gauntlet and
            # Fusion. Both flat and {condition, params} certificate envelopes occur here.
            from mt5desk.family_call import certified_session_filter
            row["n_raw_signals"] = len(signals or [])
            signals = certified_session_filter(list(signals or []), s)
        except Exception as exc:
            row["status"] = "SIGNAL_ERROR"
            row["why"] = f"{type(exc).__name__}: {str(exc)[:140]}"
            doc["sleeves"].append(row)
            continue
        considered += 1
        last_bar = closed.index[-1]
        fresh = [g for g in (signals or []) if getattr(g, "time", None) == last_bar]
        if not fresh:
            # NO_SIGNAL MEANT TWO OPPOSITE THINGS AND NAMED NEITHER: "this family produced forty
            # signals, none on the bar I am judging" and "this family produced nothing at all".
            # That conflation is what hid a book-wide outage for days -- every sleeve was called
            # with empty params, returned an empty list, and reported NO_SIGNAL exactly as a quiet
            # market does. The counts below are what tell the two apart on the NEXT pass rather
            # than after another investigation.
            row["status"] = "NO_SIGNAL"
            row["last_bar"] = str(last_bar)
            row["n_signals_in_window"] = len(signals or [])
            _times = [getattr(g, "time", None) for g in (signals or [])]
            _times = [t for t in _times if t is not None]
            row["last_signal_seen"] = str(max(_times)) if _times else None
            # THE BAR THE SIGNAL CARRIES vs THE BAR BEING JUDGED, as the equality actually sees
            # them. If a feed or a dtype ever makes these differ while looking identical in a log,
            # this is the line that shows it.
            row["bar_repr"] = f"{last_bar!r}"
            row["last_signal_repr"] = f"{max(_times)!r}" if _times else None
            doc["sleeves"].append(row)
            continue
        g = fresh[-1]
        side = "buy" if int(g.side) > 0 else "sell"
        try:
            bid, ask = venue.quote(sym)
        except Exception as exc:
            row["status"] = "NO_QUOTE"
            row["why"] = str(exc)[:140]
            doc["sleeves"].append(row)
            continue
        entry = ask if side == "buy" else bid
        # THE QUOTE AT DECISION, ON THE ROW. It was read here and discarded, so every prop order
        # reached `fill_corpus` with `spread` alone and no market to price the fill against --
        # `matched_fills` could not rise from this book even once it was read. Recording only.
        row["quote_bid"], row["quote_ask"] = float(bid), float(ask)
        row["decision_bid"], row["decision_ask"] = float(bid), float(ask)
        # THE BRACKET IS LAID FROM THIS ENTRY, NOT FROM THE SIGNAL BAR'S CLOSE (2026-09-16): the
        # MT5 lane's `family_bracket`, same rule for the same reason (L0352). The family's levels
        # sit around its bar's close; this pass reaches the sleeve minutes later at a quote that
        # has moved, and an absolute stop can then be a pip from the fill while `lot_for_risk`
        # inflates the size against that pip. Past a quarter of the certified stop the certified
        # DISTANCES are re-laid from the entry; a signal the market has already stopped or paid
        # is stale and not opened. Unmeasurable keeps the levels as they are.
        try:
            from mt5desk.decision_core import family_bracket, signal_with_levels
            from mt5desk.family_call import signal_reference_price, spread_blocks_entry
            _close = signal_reference_price(fam, frame, g)
            _sgn = 1 if side == "buy" else -1
            _e, _stop, _target, _d, _note, _drift, _verdict = family_bracket(
                g, _sgn, float(bid), float(ask), _close)
            row["entry_drift"], row["entry_drift_note"] = _drift, _note
            if _verdict == "stale":
                row["status"] = ("QUOTE_SPREAD" if spread_blocks_entry(g, _sgn, bid, ask)
                                 else "STALE_SIGNAL")
                row["why"] = _note
                doc["sleeves"].append(row)
                _record(row, now, armed)
                continue
            if _verdict == "re_anchored":
                g = signal_with_levels(g, _stop, _target)
        except Exception as exc:
            row["entry_drift_note"] = f"UNMEASURED ({type(exc).__name__}: {exc})"
        stop_dist = abs(float(entry) - float(g.stop))
        spread = float(ask) - float(bid)
        row["spread"] = spread
        row["spread_frac_of_stop"] = None if stop_dist <= 0 else round(spread / stop_dist, 4)
        if stop_dist > 0 and spread / stop_dist > MAX_SPREAD_FRAC_OF_STOP:
            row["status"] = "SPREAD_TOO_WIDE"
            row["why"] = (f"round-trip spread {spread:.6g} is {spread / stop_dist:.1%} of the "
                          f"{stop_dist:.6g} stop, over the {MAX_SPREAD_FRAC_OF_STOP:.0%} fence -- "
                          "paying that to enter is a different trade from the one certified")
            doc["sleeves"].append(row)
            _record(row, now, armed)
            continue
        _ckey = f"{str(sym).upper()}_{fam}_{s.get('selector') or 'asia'}"
        row_risk_usd = (float(cert[_ckey]) * e8_guard.START_BALANCE if _ckey in cert
                        else float(s["risk_frac"]) * e8_guard.START_BALANCE * doubt_mult
                        if isinstance(s.get("risk_frac"), (int, float))
                        else risk_usd * doubt_mult)
        # THE E8 CODE CEILING ON THE FINAL, POST-MULTIPLIER RISK (r7.3, coordinator ruling (a)):
        # the book's risk is sized, the twin-fade, leg-balance and macro multipliers scale it
        # (both ways), and only THEN is the entry held to decision_core.E8_CERT_CEILING (0.006)
        # -- leg_balance (<=1.45) x macro_view (<=1.4) could otherwise send an FX entry at 0.0122.
        # The cut is billed CAPPED `e8_cert_ceiling`; a venue minimum over the ceiling is refused
        # and billed RAIL_BLOCKED on the same rail, never lifted over the pin.
        row["book_risk_usd"] = round(row_risk_usd, 2)
        row["risk_source"] = ("cert_book" if _ckey in cert else "book row risk_frac"
                              if isinstance(s.get("risk_frac"), (int, float)) else "book RISK_FRAC")
        if not row_risk_usd > 0:
            row["risk_usd"] = round(row_risk_usd, 2)
            row["status"] = "STANDS_ASIDE"
            row["why"] = f"the certified book funds {_ckey} at 0 risk"
            doc["sleeves"].append(row)
            continue
        row.update({"side": side, "entry_ref": entry, "stop": float(g.stop),
                    "target": float(g.target), "stop_dist": stop_dist, "bar": str(last_bar)})
        lot, basis, row_risk_usd, _cut = size_certified_entry(
            venue, sym, side, str(fam or ""), g, stop_dist, row["book_risk_usd"], _ckey,
            now=now, leg_positions=_leg_positions, pending_legs=_pending_legs, row=row)
        row["lot"], row["sizing_basis"] = lot, basis
        row["risk_usd"] = round(row_risk_usd, 2)
        if _cut is not None:
            _record({"sleeve": row.get("sleeve"), "symbol": sym, **_cut}, now, armed)
            if _cut["status"] == "RAIL_BLOCKED":
                row.update(_cut)
                doc["sleeves"].append(row)
                continue
            row["ceiling_cut_from_usd"] = _cut["wanted_risk_usd"]
        if not (lot > 0):
            row["status"] = "UNSIZEABLE"
            doc["sleeves"].append(row)
            continue
        # THE DAILY FLOOR IS CHECKED AGAINST THE WHOLE BOOK, not one order at a time. Twenty
        # sleeves firing together is twenty simultaneous risks, and a per-order check would wave
        # each one through on its own merits into a floor none of them breaches alone.
        # `row_risk_usd` is the FINAL lot's measured risk here (r7.3), after every multiplier
        # and the ceiling -- the floor is never checked against a pre-multiplier figure.
        from prop.e8_book import rollover_block
        if (_roll := rollover_block(s, now)) is not None:
            row["status"], row["rail"], row["why"] = "RAIL_BLOCKED", "rollover_entry_gate", _roll
            row["missed_growth_risk_usd"] = round(row_risk_usd, 2)
            doc["sleeves"].append(row)
            continue
        if outstanding_usd + committed_usd + row_risk_usd > decision.room_to_daily_floor:
            row["status"] = "WOULD_BREACH_DAILY"
            row["why"] = (f"broker stops and new risks totalling "
                          f"${outstanding_usd + committed_usd + row_risk_usd:.0f} exceed the "
                          f"${decision.room_to_daily_floor:.0f} left to today's floor")
            doc["sleeves"].append(row)
            continue
        # THE ADOPTER'S HOLD (libs/ops/new_risk_hold): no new order while a release is being
        # adopted or rolled back and not yet proved healthy. Closes and breakeven moves above
        # still ran. A veto, so billed like the cross-account fence (missed_growth).
        from libs.ops import new_risk_hold as _nrh
        if (_hold := _nrh.reason()) is not None:
            row["status"], row["rail"], row["why"] = "RAIL_BLOCKED", "adopt_new_risk_hold", _hold
            row["missed_growth_risk_usd"] = round(row_risk_usd, 2)
            doc["sleeves"].append(row)
            _record(row, now, armed)
            continue
        if armed:
            # THE CROSS-ACCOUNT OPPOSITE-SIDE FENCE (mt5desk.cross_account; audit HOLD
            # 2026-10-20): refused when the FUSION account holds or rests the opposite side of
            # this symbol. This lane has no terminal, so it reads the Fusion book the gateway and
            # E8-Gold publish; absent, stale or unreadable -> refused (fail closed). Read, send
            # and publish run under the one placement lock both lanes take.
            from mt5desk import cross_account as _xa
            with _xa.placement_lock(f"e8_executor:{row.get('sleeve') or sym}") as _xlocked:
                if not _xlocked:
                    _xwhy: str | None = ("cross-account fence: the placement lock is held by "
                                         "the other account's lane; fail closed")
                else:
                    _fbook, _fwhy = _xa.read_book("fusion")
                    _xwhy = _xa.opposite_block(_fbook, sym, side, account="fusion",
                                               why_absent=_fwhy) \
                        or _xa.ftmo_block(sym, side)
                _gold_ctx: tuple[str, str] | None = None
                if _xwhy is None and str(sym).upper() == "XAUUSD":
                    _gwhy, _gold_ctx = _gold_sleeve_refusal(
                        venue, side, now=now, holder=f"e8_executor:{row.get('sleeve') or sym}")
                    if _gwhy is not None:
                        _xwhy, row["rail"] = _gwhy, _gold_rail()
                if _xwhy is None:
                    # SEND-TO-ACK, MEASURED AROUND THE ONE CALL THAT CROSSES THE WIRE. Without it
                    # a prop order carried no latency at all, so the shortfall model had nothing
                    # to price waiting with on this book. `perf_counter` for the duration, wall
                    # clocks for the two ends.
                    _t0 = time.perf_counter()
                    _sent_at = datetime.now(tz=UTC)
                    try:
                        # BOUNDED UNDER THE LOCK (audit round 4): a hung call raises
                        # LockedCallTimeout -> REJECTED below; it may still have landed.
                        row["order_id"] = _xa.bounded(
                            lambda: venue.place(sym, side, lot, stop=float(g.stop),
                                                take_profit=float(g.target)),
                            what=f"e8_executor:{sym} send", account="e8", symbol=sym)
                        row["status"] = "SENT"
                        row["sent_at"] = _sent_at.isoformat()
                        row["acked_at"] = datetime.now(tz=UTC).isoformat()
                        row["latency_send_to_ack_ms"] = round(
                            (time.perf_counter() - _t0) * 1000.0, 3)
                        # ONE POSITION PER INSTRUMENT HOLDS WITHIN THE PASS (audit MF2): the
                        # next sleeve on this instrument reads ALREADY_OPEN.
                        open_keys.add((int(iid), side))
                        _pending_legs[sym] = (_pending_legs.get(sym, 0.0)
                                              + (1.0 if side == "buy" else -1.0) * float(lot))
                    except Exception as exc:
                        row["status"] = "REJECTED"
                        row["why"] = f"{type(exc).__name__}: {str(exc)[:140]}"
                    with contextlib.suppress(Exception):
                        _xa.bounded(
                            lambda: _xa.publish_tradelocker(venue, source="e8_executor"),
                            timeout_s=_xa.LOCKED_PUBLISH_TIMEOUT_S, what="e8_executor publish")
                    if _gold_ctx is not None:
                        # A FILL HERE CLAIMS THE DAY'S GOLD DIRECTION for every lane, so the
                        # account's gold state is republished under the same lock (never raises).
                        row["gold_oco_republish"] = _gold_republish(
                            venue, _gold_ctx, holder=f"e8_executor:{row.get('sleeve') or sym}")
            if _xwhy is not None:
                row["status"] = "RAIL_BLOCKED"
                if "rail" not in row: row["rail"] = "cross_account_opposite"
                row["why"] = _xwhy
                row["missed_growth_risk_usd"] = round(row_risk_usd, 2)
                doc["sleeves"].append(row)
                _record(row, now, armed)
                continue
        else:
            row["status"] = "WOULD_SEND"
        sent += 1
        committed_usd += row_risk_usd
        doc["sleeves"].append(row)
        _record(row, now, armed)

    doc["status"] = ("STALE_BOOK" if book_fresh_error else
                     "NO_ENTRY_AUTHORITY" if entry_authority_error else "OK")
    if book_fresh_error or entry_authority_error:
        doc["why"] = book_fresh_error or entry_authority_error
    doc["n_considered"] = considered
    doc["n_sent" if armed else "n_would_send"] = sent
    doc["risk_usd_per_trade"] = round(risk_usd, 2)
    return doc


def size_certified_entry(venue: Any, sym: str, side: str, fam: str, g: Any, stop_dist: float,
                         book_risk_usd: float, key: str, *, now: datetime,
                         leg_positions: list[Any], pending_legs: dict[str, float],
                         row: dict[str, Any]) -> tuple[float, str, float, dict[str, Any] | None]:
    """THE EXECUTOR'S SIZING STAGE, as `run` calls it: (lot, basis, final risk USD, cut row).

    The book's `book_risk_usd` is sized by `lot_for_risk`, scaled by the twin-fade, leg-balance
    and macro multipliers (two-sided: they shrink and boost), and the FINAL lot is then held to
    `decision_core.E8_CERT_CEILING` x START_BALANCE (r7.3, coordinator ruling (a)). Below the
    ceiling every multiplier applies untouched. The returned risk is the final lot's own measured
    risk -- what the daily floor and the committed total are checked with. The cut row is a
    CAPPED `e8_cert_ceiling` line (missed growth = wanted minus sent) or, when even the venue
    minimum would cross the ceiling, a RAIL_BLOCKED one on the same rail with lot 0.
    """
    from mt5desk.decision_core import E8_CERT_CEILING

    from prop import e8_guard
    cap_usd = E8_CERT_CEILING * e8_guard.START_BALANCE
    vmin = float(venue.min_lot(sym))
    lot, basis = lot_for_risk(venue, sym, stop_dist, book_risk_usd, ceiling_usd=cap_usd)
    if basis.startswith(CEILING_REFUSED):
        return 0.0, basis, 0.0, {
            "status": "RAIL_BLOCKED", "rail": "e8_cert_ceiling", "why": basis,
            "book_risk_frac": book_risk_usd / e8_guard.START_BALANCE, "risk_frac": 0.0,
            "wanted_risk_usd": round(book_risk_usd, 2),
            "missed_growth_risk_usd": round(book_risk_usd, 2)}
    base_lot = lot
    # THE MT5 LANE'S LIVE VERDICT ON THE SAME MECHANISM, applied here too (2026-09-16).
    _fm, _fw = twin_fade(sym, fam, now=now)
    if _fm != 1.0:
        lot = _quantise(lot * _fm, venue, sym)
    row["fade_mult"], row["fade_why"] = float(_fm), _fw
    # CURRENCY-LEG BALANCE, the same two-sided rule the MT5 gateway applies, and it matters
    # MORE here. This account has a hard 8% drawdown and a voluntary 0.75% daily stand-down:
    # a book that is six positions deep on one currency does not lose six small amounts, it
    # loses one large one and ends the trading day. On 2026-09-15 the sent orders were EURCHF
    # short and USDCAD short together -- both short the non-USD leg against a dollar move.
    #
    # It damps an order piling onto a held leg and BOOSTS one opening a leg the book does not
    # hold, so the risk budget is spent on more independent bets rather than reduced.
    # `pending` carries what this pass has already decided to send, because every sleeve here
    # is judged before any of them is placed.
    if lot > 0:
        try:
            from mt5desk import leg_balance
            _lm, _lw = leg_balance.multiplier(sym, 1 if side == "buy" else -1,
                                              leg_positions, pending=pending_legs)
            # The same macro lean the MT5 lane applies -- a prop account with a hard drawdown
            # has the most to gain from not fighting the currency regime.
            try:
                from mt5desk import macro_view
                _mm, _mw = macro_view.multiplier(sym, 1 if side == "buy" else -1,
                                                 family=fam,
                                                 ttl_bars=getattr(g, "ttl_bars", None))
            except Exception as _exc:
                _mm, _mw = 1.0, f"macro UNMEASURED ({type(_exc).__name__})"
            lot = _quantise(lot * _lm * _mm, venue, sym)
            row["leg_mult"], row["leg_why"] = float(_lm), _lw
            row["macro_mult"], row["macro_why"] = float(_mm), _mw
        except Exception as exc:
            # UNMEASURED IS 1.0. A decomposition that cannot be trusted must never become a
            # silent reason to trade smaller.
            row["leg_mult"], row["leg_why"] = 1.0, f"UNMEASURED ({type(exc).__name__}: {exc})"
    if not lot > 0:
        return 0.0, basis, 0.0, None
    loss_per_lot, _lb = usd_loss_per_lot(venue, sym, stop_dist)
    if loss_per_lot is None:
        # The lot's risk cannot be measured, so the ceiling cannot be verified on it: the
        # multipliers may shrink it but never lift it over the lot `lot_for_risk` chose
        # ("UNDER-sized, never over").
        wanted = min(book_risk_usd, cap_usd) * (lot / base_lot)
        if lot <= base_lot:
            return lot, basis, wanted, None
        sent = min(book_risk_usd, cap_usd)
        return base_lot, basis + "; multipliers not lifted over an unmeasurable lot", sent, {
            "status": "CAPPED", "rail": "e8_cert_ceiling",
            "why": (f"{key}: the lot's USD risk is unmeasurable ({_lb}); the multipliers' lift "
                    f"{lot:g} -> {base_lot:g} lot is withheld so the ceiling cannot be crossed"),
            "book_risk_frac": book_risk_usd / e8_guard.START_BALANCE,
            "risk_frac": sent / e8_guard.START_BALANCE,
            "wanted_risk_usd": round(wanted, 2),
            "missed_growth_risk_usd": round(wanted - sent, 2)}
    final_usd = lot * loss_per_lot
    if not final_usd > cap_usd + 1e-9:
        return lot, basis, final_usd, None
    capped = _floor_to_step(cap_usd / loss_per_lot, venue, sym)
    if capped < vmin:
        capped = vmin if vmin * loss_per_lot <= cap_usd + 1e-9 else 0.0
    sent = capped * loss_per_lot
    _, cut = cert_ceiling(final_usd, key)
    assert cut is not None
    cut.update({"book_risk_frac": book_risk_usd / e8_guard.START_BALANCE,
                "wanted_risk_frac": final_usd / e8_guard.START_BALANCE,
                "risk_frac": sent / e8_guard.START_BALANCE,
                "wanted_risk_usd": round(final_usd, 2),
                "missed_growth_risk_usd": round(final_usd - sent, 2),
                "lot_wanted": lot, "lot_sent": capped})
    cut["why"] = (f"{key}: book {book_risk_usd / e8_guard.START_BALANCE:g} x multipliers = "
                  f"{final_usd / e8_guard.START_BALANCE:g} after twin-fade/leg/macro; the code "
                  f"ceiling E8_CERT_CEILING sends {E8_CERT_CEILING:g} (post-multiplier)")
    if capped <= 0:
        cut.update(status="RAIL_BLOCKED", risk_frac=0.0,
                   missed_growth_risk_usd=round(final_usd, 2),
                   why=cut["why"] + f"; the venue minimum {vmin:g} lot alone risks "
                                    f"${vmin * loss_per_lot:.2f} -- refused, never lifted")
        return 0.0, basis, 0.0, cut
    return capped, basis + f"; post-multiplier ceiling {lot:g} -> {capped:g} lot", sent, cut


def cert_ceiling(risk_usd: float, key: str) -> tuple[float, dict[str, Any] | None]:
    """(the risk an E8 certified entry may send, its CAPPED missed-growth row or None). Pure.

    THE E8 CODE CEILING ON EVERY CERTIFIED ENTRY (r7.2, coordinator ruling): an entry the book
    funds above `decision_core.E8_CERT_CEILING` x START_BALANCE is sent at the ceiling, and the
    cut is billed `e8_cert_ceiling` (growth governance: every cap carries its ledger line)."""
    from mt5desk.decision_core import E8_CERT_CEILING

    from prop import e8_guard
    cap_usd = E8_CERT_CEILING * e8_guard.START_BALANCE
    if not risk_usd > cap_usd:
        return risk_usd, None
    book_frac = risk_usd / e8_guard.START_BALANCE
    return cap_usd, {"status": "CAPPED", "rail": "e8_cert_ceiling",
                     "why": (f"the book sizes {key} at {book_frac:g}; the code ceiling "
                             f"E8_CERT_CEILING sends {E8_CERT_CEILING:g}"),
                     "book_risk_frac": book_frac, "risk_frac": E8_CERT_CEILING,
                     "missed_growth_risk_usd": round(risk_usd - cap_usd, 2)}


def _record(row: dict[str, Any], now: datetime, armed: bool) -> None:
    INTENTS.parent.mkdir(parents=True, exist_ok=True)
    with INTENTS.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": now.isoformat(timespec="seconds"),
                             "armed": armed, **row}) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--armed", action="store_true",
                    help="actually send orders (default is shadow: everything but create_order)")
    entry = ap.add_mutually_exclusive_group()
    entry.add_argument("--manage-only", action="store_true",
                       help="manage existing positions only (the default)")
    entry.add_argument("--enable-certified-entries", action="store_true",
                       help="evaluate the canonical certified non-gold book through venue guards")
    args = ap.parse_args(argv)
    from prop.tradelocker_venue import TradeLockerVenue

    armed = bool(args.armed or ARMED_MARKER.exists())
    try:
        venue = TradeLockerVenue().connect()
    except Exception as exc:  # the reason is recorded BEFORE the early exit (root: silent 1s)
        _venue_down(exc, armed=armed)
        return 1
    doc = run(venue, armed=armed, entry_enabled=args.enable_certified_entries)
    # the contract stamp: only a pass that reached the venue writes it (Audit MF1 on 40d104dd60)
    doc["venue_ok_at"] = datetime.now(UTC).isoformat()
    doc["armed_by"] = ("--armed" if args.armed else
                       f"{ARMED_MARKER.name} present" if ARMED_MARKER.exists() else "not armed")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    g = doc["guard"]
    print(f"E8 {'ARMED' if armed else 'SHADOW'}: {doc['status']} | equity {g['equity']:,.2f} "
          f"| {g['room_to_daily_floor']:,.0f} to today's floor")
    if doc["status"] == "OK":
        from collections import Counter
        c = Counter(s.get("status") for s in doc["sleeves"])
        print(f"  {doc['n_considered']} considered, "
              f"{doc.get('n_sent', doc.get('n_would_send', 0))} "
              f"{'sent' if armed else 'would send'} at ${doc['risk_usd_per_trade']:.0f} risk")
        print(f"  {dict(c)}")
    else:
        print(f"  {doc.get('why', g.get('why'))}")
    return 0


def fx_week_closed(now: datetime) -> bool:
    """FX and gold are shut from Friday 21:00 UTC to Sunday 22:00 UTC (approximate, UTC). Used
    only to LABEL a failure, never to excuse one: the exit code stays 1 either way."""
    wd, h = now.weekday(), now.hour
    return wd == 5 or (wd == 4 and h >= 21) or (wd == 6 and h < 22)


def venue_reason(exc: BaseException) -> str:
    """The venue's own refusal text (VenueError messages are written never to carry a value);
    any other exception is named by type only, since its text could hold anything."""
    from prop.tradelocker_venue import VenueError

    return str(exc)[:300] if isinstance(exc, VenueError) else type(exc).__name__


def _venue_down(exc: BaseException, *, armed: bool) -> None:
    """E8-Executor exited 1 with no artifact (2026-11-29 09:45 box time): process_health could
    only say "the script returned 1". Write why, and whether the market was shut anyway."""
    at = datetime.now(UTC)
    closed = fx_week_closed(at)
    doc = {"at": at.isoformat(), "status": "VENUE_UNAVAILABLE", "armed": armed,
           "why": venue_reason(exc), "market_closed": closed,
           "class": "VENUE_DOWN_MARKET_CLOSED" if closed else "VENUE_DOWN_MARKET_OPEN",
           "guard": None, "sleeves": []}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    print(f"E8 {'ARMED' if armed else 'SHADOW'}: VENUE_UNAVAILABLE ({doc['class']}): {doc['why']}")


if __name__ == "__main__":
    raise SystemExit(main())
