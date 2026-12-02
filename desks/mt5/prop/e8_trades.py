"""E8 trade ledger for publishing: what the E8 account traded, with nothing that identifies it.

READ-ONLY. It never places, modifies or cancels anything on the venue. It reads TradeLocker's
order history and position book, pairs each position's opening and closing fills, and writes
`reports/E8_TRADES.json` (LOCAL: box and scoreboard only, never synced) and
`reports/E8_TRADES_PUBLIC.json` (the ONLY one for the PUBLIC repository: prices, times, R and
win/loss, no USD, no lots, no equity -- Audit 12-02). The local file carries:

  per trade : opened_utc, closed_utc, symbol, side, volume, entry, exit, profit (USD), status
  per day   : trades, closed, realised, day_pnl (equity minus the guard's own day anchor)

and NEVER a login, server, account key, order id, position id or instrument id. The ids are used
in memory to pair fills and then dropped; `sanitise` is the single choke point and the test pins
that no id-shaped key or value reaches the file.

An absent or unreadable input is reported as UNMEASURED, never as zero (L1.28a): a day with no
readable history has `day_pnl: null` and a reason, not `0.0`.

The account must JOIN its declaration (`cross_account.expected_key("e8")` equal to the venue's own
key) before anything is written, so the file can never describe some other account. The check is
the same join `e8_gold.e8_account_check` uses, without its pages: a reporter is not an alarm.
"""
from __future__ import annotations

import json
import math
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DESK = Path(__file__).resolve().parents[1]
ROOT = DESK.parent.parent
for _p in (str(DESK), str(DESK / "research"), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

OUT = DESK / "reports" / "E8_TRADES.json"
#: THE ONLY FILE THAT MAY BE PUBLISHED (Audit HOLD on 095b359e0b, 12-02): no USD, no lots, no
#: equity. E8_TRADES.json above stays LOCAL (box + scoreboard) and is never in $reportPaths.
PUBLIC_OUT = DESK / "reports" / "E8_TRADES_PUBLIC.json"
LOOKBACK = "7D"
SCHEMA = 1

#: Keys a published row may carry. Anything else is dropped by `sanitise`.
TRADE_KEYS = ("opened_utc", "closed_utc", "symbol", "side", "volume", "entry", "exit",
              "profit", "status", "profit_basis", "r", "r_why", "outcome")
#: The PUBLIC whitelist: market data (time, symbol, side, prices) and unit-free results only.
PUBLIC_TRADE_KEYS = ("opened_utc", "closed_utc", "symbol", "side", "entry", "exit", "status",
                     "r", "r_why", "outcome")
PUBLIC_DAY_KEYS = ("e8_day", "trades", "closed", "open")


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _closing(row: dict[str, Any]) -> bool:
    v = row.get("isOpen")
    if isinstance(v, bool):
        return not v
    return str(v).strip().lower() in ("false", "0")


def _ms(row: dict[str, Any]) -> int | None:
    for k in ("lastModified", "createdDate", "created", "openDate", "time"):
        v = _num(row.get(k))
        if v is not None and v > 0:
            return int(v)
    return None


def _iso(ms: int | None) -> str | None:
    if ms is None:
        return None
    return datetime.fromtimestamp(ms / 1000.0, UTC).isoformat(timespec="seconds").replace(
        "+00:00", "Z")


def _wavg(fills: list[tuple[float, float]]) -> float | None:
    q = sum(x for x, _ in fills)
    return sum(x * p for x, p in fills) / q if q > 0 else None


def pair_trades(hist_rows: list[dict[str, Any]], names: dict[int, str],
                positions: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Filled orders -> one row per position, ids still attached (`_iid` only) for pricing.

    Opening fills are the position's orders NOT marked closing; closing fills are those with
    `isOpen` false. Entry and exit are quantity-weighted. A position with no closing fill is OPEN
    while the position book still holds it, otherwise UNPAIRED (its close is older than the
    lookback or the history row is missing) and is published without an exit or profit."""
    by_pos: dict[int, dict[str, list[dict[str, Any]]]] = {}
    for h in hist_rows:
        if str(h.get("status") or "").lower() != "filled":
            continue
        try:
            pid = int(h.get("positionId") or 0)
        except (TypeError, ValueError):
            continue
        if not pid:
            continue
        slot = by_pos.setdefault(pid, {"open": [], "close": []})
        slot["close" if _closing(h) else "open"].append(h)
    live: set[int] = set()
    for p in positions or []:
        try:
            live.add(int(p.get("id") or 0))
        except (TypeError, ValueError):
            continue
    out: list[dict[str, Any]] = []
    for pid, legs in by_pos.items():
        if not legs["open"]:
            continue                                  # opened before the lookback: no entry
        first = min(legs["open"], key=lambda r: _ms(r) or 0)
        try:
            iid = int(first.get("tradableInstrumentId") or 0)
        except (TypeError, ValueError):
            continue
        side = str(first.get("side") or "").strip().lower()
        if side not in ("buy", "sell"):
            continue

        def fills(rows: list[dict[str, Any]]) -> list[tuple[float, float]]:
            got = []
            for r in rows:
                q = _num(r.get("filledQty")) or _num(r.get("qty"))
                px = _num(r.get("avgPrice")) or _num(r.get("filledPrice"))
                if q and q > 0 and px and px > 0:
                    got.append((q, px))
            return got

        of, cf = fills(legs["open"]), fills(legs["close"])
        if not of:
            continue
        volume = sum(q for q, _ in of)
        closed_ms = max((_ms(r) or 0 for r in legs["close"]), default=0) or None
        if cf:
            status = "CLOSED" if sum(q for q, _ in cf) >= volume - 1e-9 else "PARTIAL"
        else:
            status = "OPEN" if pid in live else "UNPAIRED"
        entry_px = _wavg(of)
        exit_px = _wavg(cf) if cf else None
        out.append({"_iid": iid, "_pid": pid, **r_multiple(first, side, entry_px, exit_px, status),
                    "opened_utc": _iso(_ms(first)), "closed_utc": _iso(closed_ms) if cf else None,
                    "symbol": names.get(iid), "side": side, "volume": round(volume, 6),
                    "entry": entry_px, "exit": exit_px,
                    "closed_volume": sum(q for q, _ in cf), "status": status})
    out.sort(key=lambda r: r["opened_utc"] or "")
    return out


def r_multiple(opening: dict[str, Any], side: str, entry: float | None, exit_px: float | None,
               status: str) -> dict[str, Any]:
    """The result in units of the PLANNED risk, from prices alone (no USD, no size): the price
    move divided by the distance from the entry fill to the opening order's own absolute stop.
    `outcome` (win/loss/flat) needs no stop. An open or unpaired trade has neither yet."""
    if status not in ("CLOSED", "PARTIAL") or entry is None or exit_px is None:
        return {"r": None, "r_why": "not closed", "outcome": None}
    sign = 1.0 if side == "buy" else -1.0
    move = (exit_px - entry) * sign
    outcome = "win" if move > 0 else "loss" if move < 0 else "flat"
    sl = _num(opening.get("stopLoss"))
    sl_type = str(opening.get("stopLossType") or "absolute").lower()
    if not sl or sl <= 0 or sl_type != "absolute":
        return {"r": None, "r_why": "UNMEASURED: no absolute stop on the entry", "outcome": outcome}
    dist = (entry - sl) * sign            # positive only when the stop is on the loss side
    if not dist > 0:
        return {"r": None, "r_why": "UNMEASURED: entry stop not on the loss side",
                "outcome": outcome}
    return {"r": round(move / dist, 3), "r_why": "move / (entry - planned stop)",
            "outcome": outcome}


def price_trades(rows: list[dict[str, Any]], venue: Any) -> None:
    """Attach USD profit to each row in place: the venue's own contract size and quote-currency
    conversion (`e8_executor.usd_loss_per_lot`), or None with the reason. OPEN rows are marked
    to the current bid (long) or ask (short) and labelled unrealised."""
    from prop.e8_executor import usd_loss_per_lot
    for r in rows:
        sym, entry, side = r.get("symbol"), r.get("entry"), r["side"]
        sign = 1.0 if side == "buy" else -1.0
        exit_px, qty, basis = r.get("exit"), float(r.get("closed_volume") or 0.0), "realised"
        if r["status"] == "OPEN" and sym:
            try:
                bid, ask = venue.quote(sym)
                exit_px, qty, basis = (bid if side == "buy" else ask), float(r["volume"]), \
                    "unrealised at the current quote"
            except Exception as exc:
                r["profit"] = None
                r["profit_basis"] = f"UNMEASURED: no quote ({type(exc).__name__})"
                continue
        if not sym or entry is None or exit_px is None or qty <= 0:
            r["profit"] = None
            r["profit_basis"] = "UNMEASURED: " + ("unknown symbol" if not sym else "no exit fill")
            continue
        move = (float(exit_px) - float(entry)) * sign
        try:
            per_lot, why = usd_loss_per_lot(venue, sym, abs(move))
        except Exception as exc:
            per_lot, why = None, type(exc).__name__
        if per_lot is None:
            r["profit"], r["profit_basis"] = None, f"UNMEASURED: {why}"
            continue
        r["profit"] = round(math.copysign(per_lot, move) * qty if move else 0.0, 2)
        r["profit_basis"] = basis


def sanitise(row: dict[str, Any]) -> dict[str, Any]:
    """The ONE choke point between venue rows and the public file: whitelisted keys only."""
    out: dict[str, Any] = {}
    for k in TRADE_KEYS:
        v = row.get(k)
        if isinstance(v, float):
            v = round(v, 6)
        out[k] = v
    return out


def public_doc(doc: dict[str, Any]) -> dict[str, Any]:
    """The publishable view of a built doc: second whitelist, trades and day both."""
    day = doc.get("day")
    return {"schema": doc.get("schema"), "generated_utc": doc.get("generated_utc"),
            "status": doc.get("status"), "why": doc.get("why"),
            "venue": "E8 (TradeLocker)", "lookback": doc.get("lookback"),
            "trades": [{k: t.get(k) for k in PUBLIC_TRADE_KEYS} for t in doc.get("trades") or []],
            "day": ({k: day.get(k) for k in PUBLIC_DAY_KEYS} if isinstance(day, dict) else None)}


def day_summary(trades: list[dict[str, Any]], account: dict[str, Any] | None,
                guard_state: dict[str, Any], server_day: str,
                day_of: Any) -> dict[str, Any]:
    """Today's (E8 server day) counts and P&L. `day_pnl` is equity minus the guard's own day
    anchor when the guard's state is for TODAY; otherwise UNMEASURED with the reason."""
    opened = [t for t in trades if t.get("opened_utc") and day_of(t["opened_utc"]) == server_day]
    closed = [t for t in trades if t.get("closed_utc") and day_of(t["closed_utc"]) == server_day]
    realised_vals = [t["profit"] for t in closed
                     if t.get("profit") is not None and t["status"] in ("CLOSED", "PARTIAL")]
    out: dict[str, Any] = {"e8_day": server_day, "trades": len(opened), "closed": len(closed),
                           "open": sum(1 for t in trades if t["status"] == "OPEN"),
                           "realised": round(sum(realised_vals), 2) if closed else 0.0,
                           "realised_unpriced": len(closed) - len(realised_vals)}
    equity = _num((account or {}).get("equity"))
    anchor = _num(guard_state.get("day_start")) if guard_state.get("day") == server_day else None
    if equity is None:
        out["day_pnl"], out["day_pnl_why"] = None, "UNMEASURED: account equity unreadable"
    elif anchor is None:
        out["day_pnl"] = None
        out["day_pnl_why"] = "UNMEASURED: the guard has not anchored this server day"
    else:
        out["day_pnl"] = round(equity - anchor, 2)
        out["day_pnl_why"] = "equity minus the guard's day-start anchor"
    open_pnl = _num((account or {}).get("open_pnl"))
    out["open_pnl"] = round(open_pnl, 2) if open_pnl is not None else None
    return out


def account_joins(venue: Any) -> tuple[bool, str]:
    """The E8 declaration equals the venue's own key. No pages: a reporter is not an alarm."""
    from mt5desk import cross_account as xa
    try:
        want = xa.expected_key("e8")
        have = xa.tradelocker_account_key(venue)
    except Exception as exc:
        return False, f"account key unreadable ({type(exc).__name__})"
    if want is None or str(want).startswith("invalid:") or not xa.valid_key(want):
        return False, "E8 declaration absent or invalid"
    if have is None:
        return False, "venue account key unresolvable"
    if have != want:
        return False, "venue is not the declared E8 account"
    return True, "joined"


def build(venue: Any, *, now: datetime | None = None,
          guard_state: dict[str, Any] | None = None) -> dict[str, Any]:
    from prop import e8_guard
    now = now or datetime.now(UTC)
    day = e8_guard.server_day(now)

    def day_of(iso: str) -> str:
        return e8_guard.server_day(datetime.fromisoformat(iso.replace("Z", "+00:00")))

    doc: dict[str, Any] = {"schema": SCHEMA, "generated_utc": _iso(int(now.timestamp() * 1000)),
                           "venue": "E8 (TradeLocker)", "lookback": LOOKBACK}
    names = {int(v): str(k) for k, v in dict(getattr(venue, "_by_key", {})).items()}
    try:
        hist = venue._api.get_all_orders(history=True, lookback_period=LOOKBACK)
        rows = hist.to_dict("records") if hasattr(hist, "to_dict") else list(hist)
    except Exception as exc:
        doc.update(status="UNMEASURED", why=f"order history unreadable ({type(exc).__name__})",
                   trades=[], day=None)
        return doc
    try:
        positions = venue.positions()
    except Exception:
        positions = []
        doc["positions_unreadable"] = True
    try:
        account = venue.account()
    except Exception:
        account = None
    trades = pair_trades(rows, names, positions)
    price_trades(trades, venue)
    gs = guard_state if guard_state is not None else e8_guard.load_state()
    doc["day"] = day_summary(trades, account, gs, day, day_of)
    doc["trades"] = [sanitise(t) for t in trades]
    doc["status"] = "OK"
    return doc


def write(doc: dict[str, Any], path: Path = OUT) -> bool:
    """Whole file or nothing. If the replace is refused (WinError 5: a reader holds it open) the
    previous COMPLETE file stays and the next pass retries -- a torn JSON read by the sync or the
    scoreboard is worse than one a pass stale (Audit, 12-02). Never writes in place."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError as exc:
        print(f"e8_trades: {path.name} not replaced ({type(exc).__name__}); previous file kept")
        return False
    finally:
        tmp.unlink(missing_ok=True)


def write_both(doc: dict[str, Any]) -> None:
    write(doc, OUT)
    write(public_doc(doc), PUBLIC_OUT)


def main() -> int:
    now = datetime.now(UTC)
    try:
        from prop.tradelocker_venue import TradeLockerVenue, load_credentials
        venue = TradeLockerVenue(creds=load_credentials()).connect()
    except Exception as exc:
        write_both({"schema": SCHEMA, "generated_utc": _iso(int(now.timestamp() * 1000)),
                    "status": "UNMEASURED", "why": f"venue unavailable ({type(exc).__name__})",
                    "trades": [], "day": None})
        return 1
    ok, why = account_joins(venue)
    if not ok:
        write_both({"schema": SCHEMA, "generated_utc": _iso(int(now.timestamp() * 1000)),
                    "status": "UNMEASURED", "why": why, "trades": [], "day": None})
        return 1
    doc = build(venue, now=now)
    write_both(doc)
    d = doc.get("day") or {}
    print(f"e8_trades: {doc['status']} trades={len(doc['trades'])} "
          f"day={d.get('e8_day')} day_pnl={d.get('day_pnl')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
