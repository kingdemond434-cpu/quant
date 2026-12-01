"""THE PROBE TIER: every promising strategy trades live small, and the losers drop out fast.

zuck 2026-11-26 22:50Z: "make 13 of them live like planned n demote unprofitable ones asap
simple automated by box allocator", then 22:53Z: demotion is general, not gold-only, and "what
if its too strict n false demotes". This module is the decision; the promoter (main roster),
`prop/e8_book` (E8) and the prop allocator read its artifact. It never sends an order.

ADMISSION (`eligible`). A forward clock in `reports/shadow/shadow_state.json` that is ACTIVE or a
PROMOTION CANDIDATE, with n >= PROBE_MIN_N forward trades, a positive cumulative R, a forward t
at or above the self-tuned T_IN, a non-exotic and classified symbol, a fill-hour spread basis
(the record is priced at the hour it fills) and a family not banned. XAUUSD session brackets are
the armed gold book and `prop/e8_gold.session_probe`'s; they are left to those owners.

SIZE (`shrink`). n/(n+PROBE_SHRINK_N0) of the consuming lane's own ceiling, the rule Audit
accepted for #1370. The lane supplies the ceiling; this module only supplies the shrink, so no
lane's limit is restated here. A measured allocator answer, where there is one, still wins.

ONE BET PER CO-MOVE GROUP (`comove_groups`). Same symbol is not same bet (zuck 11-25): rows are
grouped only on MEASURED co-movement -- an identical forward record, or a Pearson correlation of
their daily forward R of at least COMOVE_RHO over at least COMOVE_MIN_OVERLAP common days. The
group trades once, through its representative (a member already live, else the best forward t).

DEMOTION (`sprt_llr`, `losing_z`). A Gaussian sequential probability ratio test on the R the row
produced SINCE IT WENT LIVE, against its own expectation: H0 mean R = MU0_FRAC x exp_r at
admission (the row is still earning) vs H1 mean R = 0 (the edge is gone), sigma from the row's
own sum of squares. The sum is sufficient, so no per-trade replay is needed. LLR >=
log((1-beta)/alpha) demotes; so does the LOSING leg, a live mean below zero at the same alpha over
at least LOSING_MIN_N trades, because the SPRT alone is slow on a row that is plainly losing.

A demoted row goes back to FORWARD ONLY -- its clock keeps running, nothing is retired -- and is
re-admitted once the R it produced since the demotion accepts H0 (LLR <= log(beta/(1-alpha)) over
at least READMIT_MIN_N trades, or a since-demotion mean above zero at the same alpha) AND it is
eligible again: that is the hysteresis.

FALSE AND LATE DEMOTES ARE BILLED (`step` scores them, `tune` acts). Every demote is logged with
what the row did next. A false demote's cost is the R it made after it was demoted (growth
forgone); a late demote's cost is the R it lost while live before the test tripped. The tuner
moves alpha toward whichever side cost less, and T_IN by what admitted rows actually did, inside
declared ranges, scored in missed growth. That is the Rule-1 proof the demotion owes
(GROWTH_GOVERNANCE): a risk reduction that keeps costing more than it saves loosens itself.

Revert: data/PROBE_TIER_OFF (the artifact then lists nothing live).
Artifacts: reports/PROBE_TIER.json, reports/probe_ledger.jsonl, data/PROBE_TIER_STATE.json.
"""
from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import NormalDist
from typing import Any

DESK = Path(__file__).resolve().parent.parent
for _p in (str(DESK), str(DESK / "research")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

SHADOW = DESK / "reports" / "shadow" / "shadow_state.json"
OUT = DESK / "reports" / "PROBE_TIER.json"
LEDGER = DESK / "reports" / "probe_ledger.jsonl"
STATE = DESK / "data" / "PROBE_TIER_STATE.json"
OFF = DESK / "data" / "PROBE_TIER_OFF"

PROBE_MIN_N = 10
PROBE_SHRINK_N0 = 50
T_IN_DEFAULT = 0.5
T_IN_RANGE = (0.3, 1.5)
ALPHA_DEFAULT = 0.05
ALPHA_RANGE = (0.01, 0.20)
BETA = 0.20
MU0_FRAC = 0.5
MU0_FLOOR = 0.02
SIGMA_FLOOR = 0.25
READMIT_MIN_N = 5
LOSING_MIN_N = 8
OUTCOME_N = 10
COMOVE_RHO = 0.7
COMOVE_MIN_OVERLAP = 8
TUNE_MIN_OUTCOMES = 3
TUNE_HISTORY = 60
#: An artifact older than this is not a probe decision any consumer may act on.
MAX_AGE_S = 3 * 3600
#: A forward record older than this admits nothing (the shadow engine runs every 15 minutes).
SHADOW_MAX_AGE_S = 6 * 3600
#: THE FILL LEG (brain Q53; Audit ruling 2026-12-01 item 3 as amended 16:03Z/16:04Z). A probe
#: that trades is judged on its OWN attributed fills since admission, on two legs:
#:  (a) PAIRED SHORTFALL. Each fill is joined to the same trade on the shadow clock (its r_tail
#:      entry nearest the fill's entry, within FILL_MATCH_TOL_MIN, the broker stamp converted with
#:      the row's broker_offset_h; one paper trade per fill). d = fill R - paper R. Demoted when
#:      >= FILL_MIN_N pairs and mean(d) < FILL_D_MARGIN by more than FILL_DIVERGE_SE standard
#:      errors (one-sided). The SD of d is ASSUMED (floor FILL_D_SD_FLOOR) until Q56 measures it;
#:      the assumed SD and every observed d are logged on the row so the rule can be re-tuned.
#:  (b) THE TIER'S OWN LOSING LEG ON FILL R: n >= LOSING_MIN_N, z at the tuned alpha.
#: UNMATCHED FILLS FAIL CLOSED, BY MATCHER HEALTH. Healthy = the desk-wide match rate over the
#: last FILL_MATCH_WINDOW_H, LEAVE-ONE-OUT (without the row judged), over >= FILL_MATCH_MIN_DESK
#: fills, is >= FILL_MATCH_HEALTHY: then a row with > FILL_UNMATCHED_MAX of its fills unmatched
#: is demoted as UNMEASURED. Unhealthy: the paired leg reads UNMEASURED for every row, the losing
#: leg still runs, and the artifact names the fault for the fill tape's owner. Fill evidence
#: never admits or sizes a row up. A row with no attributed fills keeps the shadow SPRT
#: (`fill_status` UNMEASURED). Two-sided like every demote: the row returns through eligible()
#: and its own shadow evidence since demotion, and is then judged only on fills after its new
#: admission.
FILL_MIN_N = 5
FILL_DIVERGE_SE = 2.0
FILL_D_MARGIN = -0.10
FILL_D_SD_FLOOR = 0.25
FILL_MATCH_TOL_MIN = 90
FILL_MATCH_WINDOW_H = 24
FILL_MATCH_MIN_DESK = 20
FILL_MATCH_HEALTHY = 0.80
FILL_UNMATCHED_MAX = 0.20
FILL_D_LOG_MAX = 60
#: Where attributed live fills are read: the Fusion gateway's ledger (sleeve = probe key) and the
#: prop fills ledger (a row whose `key` or `sleeve` names the probe).
FILL_LEDGERS = (DESK / "data" / "live_ledger.jsonl", DESK / "data" / "live_ledger_prop.jsonl")

LIVE_CLOCK_STATUSES = ("ACTIVE", "PROMOTION CANDIDATE", "PROMOTION_CANDIDATE")


# ----------------------------------------------------------------------------- pure pieces
def shrink(n: float) -> float:
    """n/(n+N0): the probe share of a lane's ceiling. 0 for no trades."""
    return float(n) / (float(n) + PROBE_SHRINK_N0) if n and n > 0 else 0.0


def parse_key(key: str, ident: Mapping[str, Any] | None = None) -> dict[str, str]:
    """symbol / family / selector / timeframe of a clock key, from its identity when known."""
    head = str(key).split("#", 1)[0]
    parts = head.split(".")
    tf = "H1"
    if ident:
        sym = str(ident.get("symbol") or parts[0])
        fam = str(ident.get("family") or "")
        sel = str(ident.get("selector") or "")
        params = ident.get("params") or {}
        if isinstance(params, Mapping) and params.get("timeframe"):
            tf = str(params["timeframe"])
    else:
        sym = parts[0]
        if len(parts) >= 3:
            fam, sel = parts[1], parts[2]
        else:
            fam, sel = "session_range_breakout", parts[1] if len(parts) > 1 else ""
    if "@" in sel:
        sel, tf = sel.split("@", 1)
    elif "@" in head:
        tf = head.rsplit("@", 1)[1]
    return {"symbol": sym.upper(), "family": fam, "selector": sel or "asia", "timeframe": tf}


def column_of(meta: Mapping[str, str]) -> str:
    """The prop books' column for this row: SYMBOL_family_selector (prop/e8_book)."""
    return f"{meta['symbol']}_{meta['family']}_{meta['selector'] or 'asia'}"


def sigma_of(row: Mapping[str, Any]) -> float:
    """The row's own per-trade R standard deviation: from its sum of squares when the engine
    publishes one, else backed out of its forward t (t = mean/sd x sqrt n), floored."""
    n = float(row.get("n") or 0)
    s = float(row.get("cum_r") or 0.0)
    s2 = row.get("sum_r2")
    if n >= 2 and isinstance(s2, (int, float)) and not isinstance(s2, bool):
        var = (float(s2) - s * s / n) / (n - 1)
        if var > 0 and math.isfinite(var):
            return max(math.sqrt(var), SIGMA_FLOOR)
    t = row.get("forward_t")
    if n >= 2 and isinstance(t, (int, float)) and t and math.isfinite(float(t)):
        sd = abs((s / n) * math.sqrt(n) / float(t))
        if sd > 0 and math.isfinite(sd):
            return max(sd, SIGMA_FLOOR)
    return 1.0


def sprt_llr(post_n: float, post_sum: float, mu0: float, sigma: float) -> float:
    """log L(H1: mean 0) / L(H0: mean mu0) for post_n Gaussian draws summing to post_sum."""
    if post_n <= 0:
        return 0.0
    return (post_n * mu0 * mu0 - 2.0 * mu0 * post_sum) / (2.0 * sigma * sigma)


def losing_z(post_n: float, post_sum: float, sigma: float) -> float | None:
    """The z of the live mean against ZERO, once LOSING_MIN_N live trades exist. The SPRT above
    separates 'still earning' from 'flat' and is slow on a row that is plainly losing; this leg
    demotes a row whose live mean is below zero at the same alpha, so a loser leaves fast."""
    if post_n < LOSING_MIN_N:
        return None
    return post_sum / (sigma * math.sqrt(post_n))


def bounds(alpha: float, beta: float = BETA) -> tuple[float, float]:
    """(demote bound A, re-admit bound B) of Wald's SPRT."""
    return math.log((1.0 - beta) / alpha), math.log(beta / (1.0 - alpha))


def _daily(tail: object) -> dict[str, float]:
    out: dict[str, float] = {}
    if not isinstance(tail, list):
        return out
    for item in tail:
        try:
            ts, r = item[0], float(item[1])
        except (TypeError, ValueError, IndexError):
            continue
        day = str(ts)[:10]
        out[day] = out.get(day, 0.0) + r
    return out


def _rho(a: Mapping[str, float], b: Mapping[str, float]) -> float | None:
    days = sorted(set(a) & set(b))
    if len(days) < COMOVE_MIN_OVERLAP:
        return None
    xa = [a[d] for d in days]
    xb = [b[d] for d in days]
    ma, mb = sum(xa) / len(xa), sum(xb) / len(xb)
    va = sum((x - ma) ** 2 for x in xa)
    vb = sum((x - mb) ** 2 for x in xb)
    if va <= 0 or vb <= 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(xa, xb, strict=True)) / math.sqrt(va * vb)


def fingerprint(row: Mapping[str, Any]) -> tuple[Any, ...]:
    return (int(row.get("n") or 0), round(float(row.get("cum_r") or 0.0), 4),
            str(row.get("first_entry")), str(row.get("last_entry")))


def comove_groups(rows: Mapping[str, Mapping[str, Any]]) -> list[list[str]]:
    """Groups of keys that measured as one bet. Pure."""
    keys = sorted(rows)
    parent = {k: k for k in keys}

    def find(k: str) -> str:
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    by_fp: dict[tuple[Any, ...], str] = {}
    for k in keys:
        fp = fingerprint(rows[k])
        if fp in by_fp:
            union(by_fp[fp], k)
        else:
            by_fp[fp] = k
    daily = {k: _daily(rows[k].get("r_tail")) for k in keys}
    with_tail = [k for k in keys if len(daily[k]) >= COMOVE_MIN_OVERLAP]
    for i, a in enumerate(with_tail):
        for b in with_tail[i + 1:]:
            if find(a) == find(b):
                continue
            rho = _rho(daily[a], daily[b])
            if rho is not None and rho >= COMOVE_RHO:
                union(a, b)
    groups: dict[str, list[str]] = {}
    for k in keys:
        groups.setdefault(find(k), []).append(k)
    return sorted(groups.values())


def _num(v: object, default: float = 0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)):
        return float(v)
    return default


def _class_refusal(symbol: str) -> str | None:
    try:
        from universe_policy import live_class_refusal
    except Exception:
        try:
            from research.universe_policy import live_class_refusal
        except Exception as exc:                     # fail closed: no registry, no live probe
            return f"class registry unavailable ({type(exc).__name__})"
    return live_class_refusal(symbol)


def _banned(family: str) -> str | None:
    try:
        from family_policy import ban_reason, family_banned
    except Exception:
        try:
            from research.family_policy import ban_reason, family_banned
        except Exception:
            return None
    return ban_reason(family) if family_banned(family) else None


def _fill_hour(basis: object) -> bool:
    b = str(basis or "")
    if b == "fill_hour":
        return True
    tail = b[len("fill_hour_"):] if b.startswith("fill_hour_") else ""
    return len(tail) == 2 and tail.isdigit() and 0 <= int(tail) <= 23


def eligible(key: str, row: Mapping[str, Any], meta: Mapping[str, str], t_in: float
             ) -> str | None:
    """None when the clock may enter the probe tier now, else why not."""
    st = str(row.get("status") or "").upper()
    if st not in LIVE_CLOCK_STATUSES:
        return f"clock status {row.get('status')!r}"
    n = _num(row.get("n"))
    if n < PROBE_MIN_N:
        return f"n={int(n)} < {PROBE_MIN_N}"
    if _num(row.get("cum_r")) <= 0:
        return "cumulative forward R is not positive"
    t = _num(row.get("forward_t"), float("nan"))
    if not math.isfinite(t) or t < t_in:
        return f"forward t {row.get('forward_t')} < T_IN {t_in:.2f}"
    if meta["symbol"] == "XAUUSD" and meta["family"] == "session_range_breakout":
        return "XAUUSD session bracket: the armed gold book and e8_gold.session_probe own it"
    cls = _class_refusal(meta["symbol"])
    if cls:
        return cls
    if not _fill_hour(row.get("spread_basis")):
        return (f"spread_basis {row.get('spread_basis')!r} is not the fill-hour spread: the "
                f"record is not priced at the hour it fills")
    ban = _banned(meta["family"])
    if ban:
        return f"banned family: {ban}"
    roll = _rollover_refusal(row)
    if roll:
        return roll
    return None


def _rollover_refusal(row: Mapping[str, Any]) -> str | None:
    """research/admissibility.py's rollover rule (brain Q42): the probe door used to skip it."""
    try:
        from admissibility import rollover_refusal
    except ImportError:
        from research.admissibility import rollover_refusal
    return rollover_refusal(row)


# ----------------------------------------------------------------------------- the fill leg
def _fill_r(v: Any) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def fills_since(rows: Iterable[Mapping[str, Any]], admitted_at: Any) -> list[dict[str, Any]]:
    """The rows with a finite R whose entry (else exit) is at/after `admitted_at` (all rows when
    it is unset), as {entry, exit, r}; a row with no readable time is dropped once a cut is set."""
    since = _ts(admitted_at)
    out: list[dict[str, Any]] = []
    for r in rows:
        x = _fill_r(r.get("r"))
        if x is None:
            continue
        entry, exit_ = _ts(r.get("entry_time")), _ts(r.get("time"))
        t = entry or exit_
        if since is not None and (t is None or t < since):
            continue
        out.append({"entry": entry, "exit": exit_, "r": x})
    return out


def paper_trades(row: Mapping[str, Any]) -> list[tuple[datetime, float]]:
    """The shadow clock's recent trades as (entry UTC, R): r_tail's broker stamps minus the row's
    broker_offset_h."""
    off = timedelta(hours=_num(row.get("broker_offset_h"), 0.0))
    out: list[tuple[datetime, float]] = []
    for it in row.get("r_tail") or ():
        if not (isinstance(it, (list, tuple)) and len(it) == 2):
            continue
        t, r = _ts(it[0]), _fill_r(it[1])
        if t is not None and r is not None:
            out.append((t - off, r))
    return out


def pair_fills(fills: Sequence[Mapping[str, Any]], paper: Sequence[tuple[datetime, float]]
               ) -> list[float | None]:
    """d = fill R - paper R per fill, None when unmatched. Each fill takes the nearest unused
    paper trade within FILL_MATCH_TOL_MIN of its entry; a fill with no entry time is unmatched."""
    tol = FILL_MATCH_TOL_MIN * 60.0
    used: set[int] = set()
    out: list[float | None] = []
    for f in fills:
        e = f.get("entry")
        best: tuple[float, int] | None = None
        if isinstance(e, datetime):
            for i, (t, _) in enumerate(paper):
                gap = abs((t - e).total_seconds())
                if i not in used and gap <= tol and (best is None or gap < best[0]):
                    best = (gap, i)
        if best is None:
            out.append(None)
        else:
            used.add(best[1])
            out.append(float(f["r"]) - paper[best[1]][1])
    return out


def paired_demote(ds: Sequence[float]) -> tuple[str | None, dict[str, Any]]:
    """(why the paired shortfall demotes, its measurement). Pure. One-sided: only fills worse
    than paper by more than the margin take risk away (Rule 1)."""
    n = len(ds)
    if n < FILL_MIN_N:
        return None, {"paired_n": n, "paired": f"UNMEASURED: {n} pair(s) < {FILL_MIN_N}"}
    mean = sum(ds) / n
    sd_obs = math.sqrt(sum((x - mean) ** 2 for x in ds) / (n - 1)) if n > 1 else 0.0
    sd = max(sd_obs, FILL_D_SD_FLOOR)
    se = sd / math.sqrt(n)
    z = (mean - FILL_D_MARGIN) / se
    m = {"paired_n": n, "d_mean": round(mean, 4), "d_sd_observed": round(sd_obs, 4),
         "d_sd_assumed": round(sd, 4), "d_z": round(z, 4), "paired": "MEASURED"}
    if z < -FILL_DIVERGE_SE:
        return (f"paired shortfall: fills trail paper by {mean:+.3f}R on {n} matched trades, "
                f"{-z:.1f} SE below the {FILL_D_MARGIN:+.2f}R margin (SD {sd:.3f}, assumed "
                f"floor {FILL_D_SD_FLOOR})"), m
    return None, m


def judge_fills(prev_rows: Mapping[str, Mapping[str, Any]], clocks: Mapping[str, Mapping[str, Any]],
                fills: Mapping[str, Sequence[Mapping[str, Any]]], *, now: datetime, alpha: float
                ) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """({live key: {"rec": fields for the row, "hard": demote reason or None}}, the matcher's
    desk-wide health). Pure. The fill leg of the module docstring's FILL_* block."""
    cut = now - timedelta(hours=FILL_MATCH_WINDOW_H)
    per: dict[str, tuple[list[dict[str, Any]], list[float | None]]] = {}
    recent: dict[str, tuple[int, int]] = {}
    for key, prev in prev_rows.items():
        row = clocks.get(key)
        if prev.get("status") != "LIVE" or row is None:
            continue
        frs = fills_since(fills.get(key) or (), prev.get("admitted_at"))
        ds = pair_fills(frs, paper_trades(row))
        per[key] = (frs, ds)
        win = [d for f, d in zip(frs, ds, strict=True)
               if (f["entry"] or f["exit"] or now) >= cut]
        recent[key] = (len(win), sum(1 for d in win if d is not None))
    desk_n = sum(n for n, _ in recent.values())
    desk_m = sum(m for _, m in recent.values())
    z_bar = -NormalDist().inv_cdf(1.0 - alpha)
    out: dict[str, dict[str, Any]] = {}
    for key, (frs, ds) in per.items():
        own_n, own_m = recent[key]
        o_n, o_m = desk_n - own_n, desk_m - own_m
        rate = o_m / o_n if o_n else None
        healthy = o_n >= FILL_MATCH_MIN_DESK and rate is not None and rate >= FILL_MATCH_HEALTHY
        rs = [f["r"] for f in frs]
        n = len(rs)
        sigma = _num(prev_rows[key].get("sigma"), 1.0)
        matched = [d for d in ds if d is not None]
        rec: dict[str, Any] = {
            "fill_n": n, "fill_matched": len(matched),
            "fill_mean_r": round(sum(rs) / n, 4) if n else None,
            "fill_d": [round(d, 4) for d in matched][-FILL_D_LOG_MAX:],
            "fill_sigma_assumed": round(sigma, 4),
            "matcher_rate_loo": None if rate is None else round(rate, 4),
            "matcher_desk_n_loo": o_n, "matcher_healthy": healthy}
        hard: str | None = None
        z = losing_z(n, sum(rs), sigma)
        rec["fill_z"] = None if z is None else round(z, 4)
        if z is not None and z <= z_bar:
            hard = (f"losing leg on fill R: z {z:.2f} <= {z_bar:.2f} on {n} fills summing "
                    f"{sum(rs):+.2f}R (assumed SD {sigma:.3f})")
        if not healthy:
            rec["paired"] = (f"UNMEASURED: matcher unhealthy (leave-one-out rate "
                             f"{'n/a' if rate is None else f'{rate:.0%}'} over {o_n} desk fills "
                             f"in {FILL_MATCH_WINDOW_H}h; needs >= {FILL_MATCH_HEALTHY:.0%} over "
                             f">= {FILL_MATCH_MIN_DESK}); losing leg only")
        else:
            unmatched = n - len(matched)
            if not hard and n >= FILL_MIN_N and unmatched / n > FILL_UNMATCHED_MAX:
                hard = (f"UNMEASURED: {unmatched} of {n} fills match no paper trade "
                        f"(> {FILL_UNMATCHED_MAX:.0%}) while the desk matcher is healthy "
                        f"({rate:.0%}); the live trades are not the paper bet")
            why, m = paired_demote(matched)
            rec.update(m)
            hard = hard or why
        rec["fill_status"] = ("MEASURED" if n >= FILL_MIN_N else
                              f"UNMEASURED: {n} attributed fill(s) since admission "
                              f"(< {FILL_MIN_N}); shadow SPRT only")
        out[key] = {"rec": rec, "hard": hard}
    matcher: dict[str, Any] = {
        "window_h": FILL_MATCH_WINDOW_H, "desk_fills": desk_n, "desk_matched": desk_m,
        "rate": round(desk_m / desk_n, 4) if desk_n else None,
        "healthy": desk_n >= FILL_MATCH_MIN_DESK
        and desk_m / max(desk_n, 1) >= FILL_MATCH_HEALTHY}
    if desk_n and not matcher["healthy"]:
        matcher["fault"] = ("fill-to-paper matcher below health: the paired leg is UNMEASURED "
                            "desk-wide; owner = fill tape (auto-repair)")
    return out, matcher


def _ts(v: Any) -> datetime | None:
    if not v or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit()):
        x = float(v)                                   # epoch seconds, or ms (TradeLocker)
        try:
            return datetime.fromtimestamp(x / 1000.0 if x > 1e11 else x, tz=UTC)
        except (OverflowError, OSError, ValueError):
            return None
    try:
        t = datetime.fromisoformat(str(v).replace("Z", "+00:00").replace(" ", "T", 1))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def load_fills(keys: Iterable[str], paths: Iterable[Path] = FILL_LEDGERS
               ) -> dict[str, list[dict[str, Any]]]:
    """{probe key: [{time, r}]} from the live ledgers. A row counts only when it names the key
    (`sleeve` or `key`) and carries a reconstructible r_multiple; nothing is defaulted. Never
    raises: an unreadable ledger contributes nothing (the row keeps the shadow SPRT)."""
    want = {str(k) for k in keys}
    out: dict[str, list[dict[str, Any]]] = {}
    if not want:
        return out
    for path in paths:
        try:
            from libs.ops.live_ledger_view import ledger_path
            path = ledger_path(path)
        except ImportError:                                    # pragma: no cover - path
            pass
        try:
            lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if not isinstance(r, Mapping) or r.get("r_unreconstructible") is True:
                continue
            k = str(r.get("key") or r.get("sleeve") or "")
            if k not in want or r.get("r_multiple") is None:
                continue
            out.setdefault(k, []).append({
                "time": r.get("exit_time") or r.get("time") or r.get("exit_time_bound")
                or r.get("recorded_at"),
                "entry_time": r.get("entry_time"), "r": r.get("r_multiple")})
    return out


def attribution_health(path: Path = FILL_LEDGERS[1], *, now: datetime,
                       window_h: int = 7 * 24) -> dict[str, Any]:
    """Auto-detector for E8 fill attribution (Audit note 3 on ce5e15c65a): non-gold E8 closes in
    the prop ledger over the window that carry no book key. Gold closes are the gold lane's own
    and are not counted. A count above zero is an ATTRIBUTION FAULT (not a risk event): those
    fills cannot judge their probe, so its fill leg reads UNMEASURED."""
    cut = now - timedelta(hours=window_h)
    total = missing = 0
    try:
        from libs.ops.live_ledger_view import ledger_path  # the audited view load_fills reads
        path = ledger_path(path)
    except ImportError:                                        # pragma: no cover - path
        pass
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return {"status": "UNMEASURED", "why": f"{path.name} unreadable"}
    for ln in lines:
        try:
            r = json.loads(ln)
        except ValueError:
            continue
        if not isinstance(r, Mapping) or r.get("book") != "e8" \
                or str(r.get("symbol") or "").upper() == "XAUUSD":
            continue
        t = _ts(r.get("exit_time_bound") or r.get("recorded_at"))
        if t is None or t < cut:
            continue
        total += 1
        missing += not r.get("key")
    doc: dict[str, Any] = {"status": "MEASURED", "window_h": window_h, "e8_non_gold": total,
                           "unattributed": missing}
    if missing:
        doc["fault"] = (f"{missing} of {total} non-gold E8 closes carry no book key: the fill "
                        "leg cannot judge their probes (owner: e8_fills attribution)")
    return doc


# ----------------------------------------------------------------------------- tuning
def tune(tuning: Mapping[str, Any], history: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """New {t_in, alpha, why} from the scored outcomes. Pure. Each knob moves one step at a time
    inside its declared range, toward whichever error cost the book more growth."""
    t_in = min(max(_num(tuning.get("t_in"), T_IN_DEFAULT), T_IN_RANGE[0]), T_IN_RANGE[1])
    alpha = min(max(_num(tuning.get("alpha"), ALPHA_DEFAULT), ALPHA_RANGE[0]), ALPHA_RANGE[1])
    rows = list(history)[-TUNE_HISTORY:]
    why: list[str] = []
    dem = [h for h in rows if h.get("kind") == "demote"]
    if len(dem) >= TUNE_MIN_OUTCOMES:
        false_cost = sum(max(0.0, _num(h.get("forgone_r"))) for h in dem)
        late_cost = sum(max(0.0, _num(h.get("late_r"))) for h in dem)
        if false_cost > 1.2 * late_cost:
            alpha = max(ALPHA_RANGE[0], alpha * 0.8)
            why.append(f"false demotes forwent {false_cost:.2f}R > late demotes lost "
                       f"{late_cost:.2f}R: alpha down to {alpha:.4f} (demote less readily)")
        elif late_cost > 1.2 * false_cost:
            alpha = min(ALPHA_RANGE[1], alpha * 1.25)
            why.append(f"late demotes lost {late_cost:.2f}R > false demotes forwent "
                       f"{false_cost:.2f}R: alpha up to {alpha:.4f} (demote sooner)")
    adm = [h for h in rows if h.get("kind") == "admit"]
    if len(adm) >= TUNE_MIN_OUTCOMES:
        marginal = [h for h in adm if _num(h.get("t_at_admit")) < t_in + 0.5]
        if len(marginal) >= TUNE_MIN_OUTCOMES:
            post = sum(_num(h.get("post_r")) for h in marginal)
            if post < 0:
                t_in = min(T_IN_RANGE[1], t_in + 0.1)
                why.append(f"marginal admits lost {post:.2f}R after admission: T_IN up to "
                           f"{t_in:.2f}")
            elif post > 0:
                t_in = max(T_IN_RANGE[0], t_in - 0.05)
                why.append(f"marginal admits earned {post:.2f}R after admission: T_IN down to "
                           f"{t_in:.2f} (admit more)")
    return {"t_in": round(t_in, 4), "alpha": round(alpha, 6),
            "why": "; ".join(why) or "no knob moved (too few scored outcomes or balanced)"}


# ----------------------------------------------------------------------------- the pass
def step(shadow: Mapping[str, Any], state: Mapping[str, Any], *, now: datetime,
         identities: Mapping[str, Mapping[str, Any]] | None = None,
         off: bool = False, freeze_admits: str | None = None,
         fills: Mapping[str, Sequence[Mapping[str, Any]]] | None = None
         ) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    """(artifact, new state, ledger events) for one pass. Pure. `freeze_admits` (a reason) stops
    every admission and re-admission while demotions still run: a stale forward record may take
    risk away, never add it."""
    stamp = now.astimezone(UTC).isoformat(timespec="seconds")
    prev_rows: dict[str, dict[str, Any]] = {
        str(k): dict(v) for k, v in (state.get("rows") or {}).items() if isinstance(v, Mapping)}
    history = [dict(h) for h in (state.get("history") or []) if isinstance(h, Mapping)]
    tuning = tune(state.get("tuning") or {}, history)
    a_bound, b_bound = bounds(tuning["alpha"])
    events: list[dict[str, Any]] = []
    ids = identities or {}
    rows_out: dict[str, dict[str, Any]] = {}

    clocks = {str(k): v for k, v in shadow.items() if isinstance(v, Mapping)}
    metas = {k: parse_key(k, ids.get(k)) for k in clocks}
    verdict = {k: eligible(k, clocks[k], metas[k], tuning["t_in"]) for k in clocks}
    if off:
        verdict = dict.fromkeys(clocks, "PROBE_TIER_OFF present")

    judged, matcher = judge_fills(prev_rows, clocks, fills or {}, now=now, alpha=tuning["alpha"])

    # 1. HELD ROWS FIRST: a live row is judged by its own test; a demoted row by its re-admit test.
    for key, prev in prev_rows.items():
        row = clocks.get(key)
        rec = dict(prev)
        if row is None:
            if rec.get("status") == "LIVE":
                rec.update(status="DEMOTED", demoted_at=stamp, demote_why="clock vanished",
                           nd=0, cumd=0.0)
                events.append({"at": stamp, "event": "demote", "key": key,
                               "why": "clock vanished from shadow_state"})
            rows_out[key] = rec
            continue
        n, s = _num(row.get("n")), _num(row.get("cum_r"))
        if rec.get("status") == "LIVE":
            post_n, post_s = n - _num(rec.get("n0")), s - _num(rec.get("cum0"))
            if post_n < 0:        # the engine replayed a shorter record: re-anchor, never credit
                rec.update(n0=n, cum0=s)
                post_n, post_s = 0.0, 0.0
            llr = sprt_llr(post_n, post_s, _num(rec.get("mu0"), MU0_FLOOR),
                           _num(rec.get("sigma"), 1.0))
            rec.update(post_n=int(post_n), post_r=round(post_s, 4), llr=round(llr, 4))
            hard = None
            st = str(row.get("status") or "").upper()
            if off:
                hard = "PROBE_TIER_OFF present"
            elif st not in LIVE_CLOCK_STATUSES:
                hard = f"clock status {row.get('status')!r}"
            else:
                # a LIVE probe at an unpriced rollover hour goes back to the forward test
                # (two-sided: eligible() re-admits it once its tick record unlocks it)
                hard = _class_refusal(metas[key]["symbol"]) or _rollover_refusal(row)
            fj = judged.get(key)
            if fj is not None:
                rec.update(fj["rec"])
                if not hard:
                    hard = fj["hard"]
            else:
                rec.update(fill_n=0, fill_status="UNMEASURED: 0 attributed fill(s) since "
                           "admission; shadow SPRT only")
            z = losing_z(post_n, post_s, _num(rec.get("sigma"), 1.0))
            z_bar = -NormalDist().inv_cdf(1.0 - tuning["alpha"])
            rec["z_live"] = None if z is None else round(z, 4)
            if hard or llr >= a_bound or (z is not None and z <= z_bar):
                why = hard or (
                    f"SPRT: LLR {llr:.2f} >= {a_bound:.2f} on {int(post_n)} live trades summing "
                    f"{post_s:+.2f}R vs H0 mean {_num(rec.get('mu0')):.3f}R"
                    if llr >= a_bound else
                    f"losing leg: z {z:.2f} <= {z_bar:.2f} on {int(post_n)} live trades "
                    f"summing {post_s:+.2f}R (mean below zero at alpha {tuning['alpha']:.3f})")
                rec.update(status="DEMOTED", demoted_at=stamp, demote_why=why, nd=n, cumd=s,
                           late_r=round(max(0.0, -post_s), 4),
                           demotes=int(_num(rec.get("demotes"))) + 1, outcome_open=True)
                events.append({"at": stamp, "event": "demote", "key": key, "why": why,
                               "post_n": int(post_n), "post_r": round(post_s, 4),
                               "statistical": hard is None, "fill_n": rec.get("fill_n"),
                               "fill_d": rec.get("fill_d"),
                               "d_sd_assumed": rec.get("d_sd_assumed"),
                               "fill_sigma_assumed": rec.get("fill_sigma_assumed")})
        elif rec.get("status") == "DEMOTED":
            dn, ds = n - _num(rec.get("nd")), s - _num(rec.get("cumd"))
            if dn < 0:
                rec.update(nd=n, cumd=s)
                dn, ds = 0.0, 0.0
            rec.update(since_demote_n=int(dn), since_demote_r=round(ds, 4))
            if rec.get("outcome_open") and dn >= OUTCOME_N:
                out = {"kind": "demote", "key": key, "at": stamp,
                       "forgone_r": round(ds, 4), "late_r": _num(rec.get("late_r")),
                       "false_demote": ds > 0}
                history.append(out)
                events.append({"at": stamp, "event": "outcome", **out})
                rec["outcome_open"] = False
            llr_d = sprt_llr(dn, ds, _num(rec.get("mu0"), MU0_FLOOR), _num(rec.get("sigma"), 1.0))
            rec["llr_since_demote"] = round(llr_d, 4)
            zd = losing_z(dn, ds, _num(rec.get("sigma"), 1.0))
            z_up = NormalDist().inv_cdf(1.0 - tuning["alpha"])
            proven = llr_d <= b_bound or (zd is not None and zd >= z_up)
            if dn >= READMIT_MIN_N and proven and verdict.get(key) is None:
                rec.update(status="READMIT_PENDING")
        if rec.get("status") == "LIVE" and rec.get("admit_outcome_open") \
                and _num(rec.get("post_n")) >= OUTCOME_N:
            out = {"kind": "admit", "key": key, "at": stamp,
                   "t_at_admit": _num(rec.get("t_at_admit")),
                   "post_r": _num(rec.get("post_r"))}
            history.append(out)
            events.append({"at": stamp, "event": "outcome", **out})
            rec["admit_outcome_open"] = False
        rows_out[key] = rec

    # 2. ONE BET PER MEASURED CO-MOVE GROUP, over the rows that are live or may become live.
    def _held(k: str) -> str:
        return str((rows_out.get(k) or {}).get("status") or "")

    pool = {k: clocks[k] for k in clocks
            if _held(k) in ("LIVE", "READMIT_PENDING")
            or (verdict.get(k) is None and _held(k) != "DEMOTED")}
    aliases: dict[str, str] = {}
    for grp in comove_groups(pool):
        live_members = [k for k in grp if (rows_out.get(k) or {}).get("status") == "LIVE"]
        if live_members:
            rep = sorted(live_members)[0]
        else:
            rep = max(grp, key=lambda k: (_num(clocks[k].get("forward_t")),
                                          _num(clocks[k].get("n")), k))
        for k in grp:
            if k != rep:
                aliases[k] = rep

    # A LIVE row that now measures as the same bet as another live row stops trading: the
    # group trades once. Not a statistical demote, so it is never scored as a false one.
    for key, rep in aliases.items():
        rec = rows_out.get(key) or {}
        if rec.get("status") == "LIVE":
            row = clocks[key]
            why = f"co-moves with live {rep}: one bet, traded once"
            rec.update(status="DEMOTED", demoted_at=stamp, demote_why=why,
                       nd=_num(row.get("n")), cumd=_num(row.get("cum_r")),
                       outcome_open=False, admit_outcome_open=False)
            events.append({"at": stamp, "event": "demote", "key": key, "why": why,
                           "statistical": False})

    # 3. ADMIT / RE-ADMIT the representatives.
    for key in sorted(pool):
        rec = rows_out.get(key) or {}
        if rec.get("status") == "LIVE" or key in aliases or verdict.get(key) is not None:
            if rec.get("status") == "READMIT_PENDING" and (key in aliases
                                                           or verdict.get(key) is not None):
                rec["status"] = "DEMOTED"
            continue
        if rec.get("status") == "DEMOTED":
            continue
        if freeze_admits:
            if rec.get("status") == "READMIT_PENDING":
                rec["status"] = "DEMOTED"
            continue
        row = clocks[key]
        readmit = rec.get("status") == "READMIT_PENDING"
        n, s = _num(row.get("n")), _num(row.get("cum_r"))
        exp0 = _num(row.get("exp_r"), s / n if n else 0.0)
        rec.update(status="LIVE", admitted_at=stamp, n0=n, cum0=s, exp0=round(exp0, 6),
                   mu0=round(max(MU0_FRAC * exp0, MU0_FLOOR), 6),
                   sigma=round(sigma_of(row), 6),
                   t_at_admit=_num(row.get("forward_t")), post_n=0, post_r=0.0, llr=0.0,
                   admit_outcome_open=True, admits=int(_num(rec.get("admits"))) + 1)
        rows_out[key] = rec
        events.append({"at": stamp, "event": "readmit" if readmit else "admit", "key": key,
                       "n": int(n), "cum_r": round(s, 4),
                       "forward_t": row.get("forward_t"), "mu0": rec["mu0"],
                       "sigma": rec["sigma"]})
    for rec in rows_out.values():
        if rec.get("status") == "READMIT_PENDING":
            rec["status"] = "DEMOTED"

    live: dict[str, dict[str, Any]] = {}
    demoted: dict[str, dict[str, Any]] = {}
    for key, rec in sorted(rows_out.items()):
        row = clocks.get(key) or {}
        meta = metas.get(key) or parse_key(key)
        n = _num(row.get("n"))
        ident = ids.get(key) or {}
        view = {**meta, "column": column_of(meta), "n": int(n),
                "params": dict(ident.get("params") or {}) if ident else None,
                "side": str(ident.get("side") or "") or None,
                "forward_t": row.get("forward_t"), "exp_r": row.get("exp_r"),
                "shrink": round(shrink(n), 6), "admitted_at": rec.get("admitted_at"),
                "post_n": rec.get("post_n"), "post_r": rec.get("post_r"), "llr": rec.get("llr"),
                "aliases": sorted(k for k, r in aliases.items() if r == key)}
        if rec.get("status") == "LIVE":
            live[key] = view
        elif rec.get("status") == "DEMOTED":
            demoted[key] = {**view, "demoted_at": rec.get("demoted_at"),
                            "why": rec.get("demote_why"),
                            "since_demote_n": rec.get("since_demote_n"),
                            "since_demote_r": rec.get("since_demote_r")}
    refused: dict[str, int] = {}
    for k, why in verdict.items():
        if why and k not in rows_out:
            head = why.split(":")[0].split(" ")[0] if why else ""
            refused[head] = refused.get(head, 0) + 1
    artifact = {
        "generated_at": stamp, "off": bool(off), "admits_frozen": freeze_admits,
        "rule": (f"probe = lane ceiling x n/(n+{PROBE_SHRINK_N0}); SPRT H0 mean {MU0_FRAC:.2f} "
                 f"x exp_r at admission vs H1 mean 0, plus the losing leg; demote -> forward "
                 f"only; re-admit on H0 accepted (or a winning leg) since demotion"),
        "tuning": {**tuning, "beta": BETA, "demote_llr": round(a_bound, 4),
                   "readmit_llr": round(b_bound, 4)},
        "n_live": len(live), "n_demoted": len(demoted), "n_aliases": len(aliases),
        "live": live, "demoted": demoted, "aliases": aliases, "refused": refused,
        "fill_matcher": matcher,
        "missed_growth": {k: {"rail": "probe_shrink", "shrink": v["shrink"],
                              "forgone_share_of_ceiling": round(1.0 - v["shrink"], 6)}
                          for k, v in live.items()},
    }
    new_state = {"updated_at": stamp, "tuning": {"t_in": tuning["t_in"],
                                                 "alpha": tuning["alpha"]},
                 "rows": rows_out, "history": history[-TUNE_HISTORY * 4:]}
    if tuning["why"].startswith(("false", "late", "marginal")):
        events.append({"at": stamp, "event": "tune", **tuning})
    return artifact, new_state, events


# ----------------------------------------------------------------------------- I/O
def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def _atomic(path: Path, doc: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(doc, indent=2, default=str), encoding="utf-8")
    os.replace(tmp, path)


def run(shadow: Mapping[str, Any] | None = None, *, now: datetime | None = None,
        identities: Mapping[str, Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """One pass: read, step, write the artifact, the state and the ledger. Returns the artifact.
    An unreadable state starts a fresh one (nothing is live until admitted again); an unreadable
    shadow file admits nothing and demotes nothing (UNMEASURED)."""
    now = now or datetime.now(UTC)
    if shadow is None:
        shadow = _read_json(SHADOW)
    if not isinstance(shadow, Mapping):
        doc = {"generated_at": now.isoformat(timespec="seconds"), "status": "UNMEASURED",
               "why": f"{SHADOW.name} unreadable", "live": {}, "demoted": {}}
        _atomic(OUT, doc)
        return doc
    state = _read_json(STATE)
    freeze = None
    try:
        age_s = now.timestamp() - SHADOW.stat().st_mtime
        if age_s > SHADOW_MAX_AGE_S:
            freeze = (f"{SHADOW.name} is {age_s / 3600:.1f}h old "
                      f"(> {SHADOW_MAX_AGE_S / 3600:.0f}h): no admissions on a stale record; "
                      f"demotions still run")
    except OSError:
        freeze = f"{SHADOW.name} unreadable on disk: no admissions; demotions still run"
    st = state if isinstance(state, Mapping) else {}
    live_keys = [k for k, v in (st.get("rows") or {}).items()
                 if isinstance(v, Mapping) and v.get("status") == "LIVE"]
    artifact, new_state, events = step(shadow, st, now=now, identities=identities,
                                       off=OFF.exists(), freeze_admits=freeze,
                                       fills=load_fills(live_keys))
    artifact["fill_attribution"] = attribution_health(now=now)
    _atomic(STATE, new_state)
    _atomic(OUT, artifact)
    if events:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with LEDGER.open("a", encoding="utf-8") as fh:
            for e in events:
                fh.write(json.dumps(e, default=str) + "\n")
    return artifact


def load_live(path: Path | None = None, now: datetime | None = None
              ) -> tuple[dict[str, dict[str, Any]], str]:
    """({key: live view}, why) from a FRESH artifact, else ({}, why). For the prop books."""
    p = path or OUT
    doc = _read_json(p)
    if not isinstance(doc, Mapping):
        return {}, f"{p.name} absent or unreadable"
    try:
        at = datetime.fromisoformat(str(doc["generated_at"]).replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError):
        return {}, f"{p.name} undated"
    if at.tzinfo is None:
        at = at.replace(tzinfo=UTC)
    age = ((now or datetime.now(UTC)) - at).total_seconds()
    if not -60 <= age <= MAX_AGE_S:
        return {}, f"{p.name} is {age / 3600:.1f}h old"
    live = doc.get("live")
    if not isinstance(live, Mapping):
        return {}, f"{p.name} carries no live block"
    return {str(k): dict(v) for k, v in live.items() if isinstance(v, Mapping)}, \
        f"{p.name} {age:.0f}s old: {len(live)} live probe(s)"


def main() -> int:
    doc = run()
    print(json.dumps({k: doc.get(k) for k in ("generated_at", "n_live", "n_demoted",
                                              "n_aliases", "tuning", "refused")},
                     indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
