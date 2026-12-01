"""Forward-clock exact QQUANT certificates on venue-native bars, with zero order authority."""
from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
for value in (BASE, BASE / "research"):
    if str(value) not in sys.path:
        sys.path.insert(0, str(value))

from gate_policy import all_ten_pass, is_exact_policy  # noqa: E402
from mt5desk.engine import Costs, run_backtest  # noqa: E402
from run_hunt12 import day_states  # noqa: E402
from run_hunt16 import FAMILIES, WINDOWS  # noqa: E402

from research.h1_source import fetch_h1  # noqa: E402

try:
    from admission_integrity import PROMOTION_HOLD_FIELD, stamp_hold
except Exception:                                   # the clock never dies on a missing library
    PROMOTION_HOLD_FIELD = "integrity_hold"

    def stamp_hold(row: dict, reason: str | None) -> None:
        if reason:
            row[PROMOTION_HOLD_FIELD] = reason
            row["promotion_authority"] = False
        else:
            row.pop(PROMOTION_HOLD_FIELD, None)

REPORTS = BASE / "reports"
SHADOW = REPORTS / "shadow"
STATE = SHADOW / "qquant_shadow_state.json"
MIN_TRADES = 20
FULL_TRADES = 50
MIN_DAYS = 14



def signal_fill_hours(signals, minutes: int = 60) -> list[int]:  # type: ignore[no-untyped-def]
    """Every broker hour these signals can FILL in (Audit MF1 on 941f3e1e74): a resting trigger
    fills in the bars AFTER its signal (engine wait_bars), so for each signal the hours
    (hour + (minute + k * minutes) // 60) % 24 for k = 1..max(wait_bars, 1), unioned. The same
    rule as shadow_forward.modal_fill_hour, kept as the whole set rather than the mode, so a
    clock that can fill at rollover is never labelled by its signal hour."""
    hours: set[int] = set()
    for sig in signals or ():
        ts = pd.Timestamp(sig.time)
        wait = max(int(getattr(sig, "wait_bars", 1) or 1), 1)
        for k in range(1, wait + 1):
            hours.add(int((ts.hour + (ts.minute + k * minutes) // 60) % 24))
    return sorted(hours)

def _read(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _max_drawdown(values: list[float]) -> float:
    running = peak = 0.0
    worst = 0.0
    for value in values:
        running += value
        peak = max(peak, running)
        worst = min(worst, running - peak)
    return worst


def main() -> int:
    certs = _read(REPORTS / "UNIVERSAL_SURVIVORS.json")
    state = _read(STATE)
    # THIS PASS'S MERGE BASE (2026-11-25, invariant I1): writes apply only this pass's changes
    # under the ledger lock, so a clock another writer opened meanwhile is never dropped.
    import ledger_lock
    merge_base = ledger_lock.snapshot(state) if STATE.exists() else {}
    now = datetime.now(UTC)
    policy_valid = is_exact_policy(certs.get("gate_policy"))
    if not policy_valid:
        state["updated_at"] = now.isoformat()
        state["source_gate_policy_valid"] = False
        state["source_error"] = (
            "UNIVERSAL_SURVIVORS.json lacks the exact immutable gate-policy attestation"
        )
        SHADOW.mkdir(parents=True, exist_ok=True)
        ledger_lock.merge_write(STATE, merge_base, state)
        print("qquant shadow refused: survivor source has no exact gate-policy attestation")
        return 1
    state.pop("source_error", None)
    state["source_gate_policy_valid"] = True
    rows = certs.get("survivors", {})
    certified = 0
    processed = 0
    # THE RESEARCH-INTEGRITY DOOR (research/admission_integrity.py, 2026-09-30): a certificate
    # with no clock here yet starts one only when the placebo audit caught every planted trap
    # and an independent rebuild under the same spec is REPLICATED. Existing rows are untouched.
    held: list[dict] = []
    try:
        from admission_integrity import IntegrityGate
        gate = IntegrityGate.load()
        gate_why = ""
    except Exception as exc:              # fail closed for NEW clocks only
        gate, gate_why = None, f"integrity door unreadable: {type(exc).__name__}: {exc}"
    for key, cert in rows.items():
        if not str(key).startswith("qquant.") or not isinstance(cert, dict):
            continue
        if not all_ten_pass(cert.get("gates")):
            continue
        spec = cert.get("shadow_spec")
        if not isinstance(spec, dict) or spec.get("hunt") != "hunt16.json":
            continue
        certified += 1
        family = str(spec.get("family"))
        selector = str(spec.get("selector"))
        if family not in FAMILIES or selector not in WINDOWS:
            state[key] = {"status": "WIRING_ERROR", "promotion_authority": False,
                          "why": "certified family/selector has no exact executable"}
            continue
        # EVERY CERTIFICATE GETS ITS CLOCK (principal 2026-11-13). The door's verdict no longer
        # withholds the clock; it rides on the row as a PROMOTION hold, re-asked every pass for a
        # clock that carries one, so it lifts the pass after replication lands.
        prior = state.get(key) if isinstance(state.get(key), dict) else None
        reason = None
        if prior is None or prior.get(PROMOTION_HOLD_FIELD):
            reason = (gate.hold(str(key), symbol=spec.get("symbol"), family=family,
                                selector=selector, side=spec.get("side"),
                                params=spec.get("params"))
                      if gate is not None else f"HELD_INTEGRITY_UNREADABLE: {gate_why}")
            if reason:
                held.append({"certificate": key, "reason": reason, "clocked": True})
        frozen_at = pd.Timestamp(cert.get("gated_at"))
        if frozen_at.tzinfo is None:
            frozen_at = frozen_at.tz_localize("UTC")
        else:
            frozen_at = frozen_at.tz_convert("UTC")
        start = frozen_at.to_pydatetime() - timedelta(days=45)
        bars = fetch_h1(
            str(spec["symbol"]), start, prefer="MT5", prefer_promotion_authority=True,
        )
        row = state.get(key, {}) if isinstance(state.get(key), dict) else {}
        row.update({
            "certificate": key,
            "cell": cert.get("cell"),
            "forward_start": frozen_at.isoformat(),
            "last_attempt_at": now.isoformat(),
            "promotion_authority": False,
            "order_authority": False,
        })
        row.setdefault("n", 0)
        stamp_hold(row, reason)
        if bars is None:
            row.update(status="NO_DATA", why="no H1 source returned bars")
            state[key] = row
            continue
        covered, why = bars.covers(frozen_at.to_pydatetime())
        row.update(bar_source=bars.source, bars_freshest=(None if bars.freshest is None
                                                         else bars.freshest.isoformat()), why=why)
        if not covered:
            row["status"] = "NO_DATA"
            state[key] = row
            continue
        h1 = bars.df
        side = 1 if str(spec.get("side")).upper() == "LONG" else -1
        signal_hour = WINDOWS[selector].get("signal_at") or WINDOWS[selector]["range_start"]
        signals = [s for s in FAMILIES[family](h1, side) if s.time.hour == signal_hour]
        condition = spec.get("condition")
        decision_bars = h1[
            (h1.index > frozen_at) & (h1.index.hour == signal_hour)
        ]
        if condition:
            states = day_states(h1)
            signals = [s for s in signals
                       if states.get(pd.Timestamp(s.time).date()) == condition]
            decision_bars = decision_bars[
                [states.get(ts.date()) == condition for ts in decision_bars.index]
            ]
        forward_signals = [s for s in signals if pd.Timestamp(s.time) > frozen_at]
        meta = _read(BASE / "data" / "universe" / "universe.json")
        # THE FILL HOUR'S MEASURED SPREAD (2026-11-13), still at this lane's 2x stress: the
        # pooled median averages away the hour these clocks trade (shadow_forward.fill_hour_costs).
        _pts = None
        try:
            from research.cost_surface import spread_pts as _spread_pts
            _surf = _read(BASE / "data" / "cost_surface.json")
            _hours = signal_fill_hours(signals)
            _vals = [_spread_pts(_surf, str(spec["symbol"]), h) for h in _hours]
            if _vals and None not in _vals:
                _pts = max(float(v) for v in _vals if v is not None)
        except Exception:
            _pts = None
        costs = Costs.from_symbol(meta.get(str(spec["symbol"]), {}), mult=2.0, spread_pts=_pts)
        row["spread_basis"] = "fill_hour" if _pts is not None else "pooled_median"
        # THE HOURS IT FILLS IN (Audit 2a, 2026-12-01): a bare "fill_hour" basis named none, so
        # every door read the clock as "not rollover"; admissibility.rollover_refusal reads this.
        try:
            row["fill_hours"] = signal_fill_hours(signals)
        except Exception:
            row.pop("fill_hours", None)
        result = run_backtest(h1, signals, costs)
        trades = [trade for trade in result.trades
                  if pd.Timestamp(trade.entry_time).tz_convert("UTC") > frozen_at]
        values = [float(trade.r_multiple) for trade in trades]
        ledger = SHADOW / f"ledger_{key.replace(' ', '_').replace('/', '_')}.json"
        ledger.parent.mkdir(parents=True, exist_ok=True)
        stamp = bars.stamp()
        ledger.write_text(json.dumps([
            {"entry_time": str(t.entry_time), "exit_time": str(t.exit_time),
             "side": t.side, "entry": t.entry, "exit": t.exit,
             "r_multiple": t.r_multiple, "reason": t.reason, **stamp}
            for t in trades
        ], indent=2), encoding="utf-8")
        days = max(0, (now - frozen_at.to_pydatetime()).days)
        expectancy = sum(values) / len(values) if values else 0.0
        row.update({
            "n": len(values), "cum_r": sum(values), "exp_r": expectancy,
            "max_dd_r": _max_drawdown(values), "days_active": days,
            "forward_bars_evaluated": int((h1.index > frozen_at).sum()),
            "forward_decision_bars": len(decision_bars),
            "forward_eligible_signals": len(forward_signals),
            "last_evaluated_bar": (
                None if h1.empty else pd.Timestamp(h1.index.max()).isoformat()
            ),
            "ledger": str(ledger.relative_to(BASE)),
            "promotion_authority": bars.promotion_authority,
        })
        ready = len(values) >= FULL_TRADES or (days >= MIN_DAYS and len(values) >= MIN_TRADES)
        if not bars.promotion_authority:
            row["status"] = "PROXY_SHADOW"
            row["why"] = "forward rows are not Fusion-native and cannot promote"
        elif not ready:
            row["status"] = "ACTIVE"
            row["why"] = (
                f"accruing: {len(values)}/{FULL_TRADES} closed trades; "
                f"{days}/{MIN_DAYS} days; {len(decision_bars)} forward decision bars "
                f"evaluated; {len(forward_signals)} eligible signals"
            )
        elif expectancy > 0 and row["max_dd_r"] > -25.0 and row.get(PROMOTION_HOLD_FIELD):
            # matured, but the integrity door still holds PROMOTION: keep accruing (2026-11-13)
            row["status"] = "ACTIVE"
            row["matured_promotion_held"] = row[PROMOTION_HOLD_FIELD]
            row["why"] = f"matured; promotion held -- {row[PROMOTION_HOLD_FIELD]}"
        elif expectancy > 0 and row["max_dd_r"] > -25.0:
            row.pop("matured_promotion_held", None)
            row["status"] = "PROMOTION_CANDIDATE"
            row["why"] = (
                "Fusion-native forward evidence met the fixed clock and remained net positive"
            )
        else:
            row["status"] = "KILL"
            row["why"] = "Fusion-native forward evidence completed without positive net expectancy"
        state[key] = row
        processed += 1
    state["updated_at"] = now.isoformat()
    state["certified_qquant_sleeves"] = certified
    state["processed_qquant_sleeves"] = processed
    state["integrity_held"] = held            # a LIST: never mistaken for a clock row
    SHADOW.mkdir(parents=True, exist_ok=True)
    ledger_lock.merge_write(STATE, merge_base, state)
    print(f"qquant shadow: {processed}/{certified} exact certificate(s) processed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
