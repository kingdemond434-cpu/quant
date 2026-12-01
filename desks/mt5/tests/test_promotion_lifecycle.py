"""The promote/retire lifecycle, exercised end to end rather than grepped.

test_state_chain.py pins the SHAPE of the chain by reading source. This file runs it: real
shadow state in, real sleeves.json out, so a rule that reads correctly but behaves wrongly is
still caught.

The bug that motivated it is the retire half of the same defect the promote half already had.
Promotion was fixed to parse three-part keys; retirement still REBUILT the key from two fields
and threw the third away.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

# The Tier S door fails closed on absent verifier inputs; these promoter tests are not about
# the door, so they run against fresh, clean verifier artifacts (desks/mt5/tests/conftest.py).
pytestmark = pytest.mark.usefixtures("fresh_tier_s_door")


_DESK = Path(__file__).resolve().parents[1]
for p in (str(_DESK), str(_DESK / "research")):
    if p not in sys.path:
        sys.path.insert(0, p)

import promoter  # noqa: E402
from mt5desk import provenance  # noqa: E402

#: The account these fixtures pretend to be trading. Ledger rows are stamped with it, because the
#: promoter now counts only trades from the account in hand -- an unstamped row is evidence about
#: nothing, which is the entire point of `test_account_provenance.py`.
_ACC = {"login": 5551234, "server": "FusionMarkets-Live", "kind": provenance.LIVE}


def _open_live_policy(tmp_path: Path, monkeypatch, *symbols: str, unban_m15: bool = False
                      ) -> None:
    """Admit this file's fixture symbols through `mt5desk/live_policy.py` (bcbec41f, principal
    2026-09-17: the live account is XAUUSD-only). Without it the promoter's write door
    RETIRES every fixture row before the promotion mechanics under test are ever read. The
    policy itself is pinned by test_live_policy.py and test_plumbing_watchdog.py."""
    from mt5desk import live_policy
    doc: dict = {"live_symbols": list(symbols), "by": "test fixture"}
    if unban_m15:
        doc["banned_timeframes"] = {"*": [], **{sym: [] for sym in symbols}}
    pol = tmp_path / "live_sleeve_policy.json"
    pol.write_text(json.dumps(doc), encoding="utf-8")
    monkeypatch.setattr(live_policy, "POLICY_FILE", pol)


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """A promoter pointed entirely at tmp_path, trading a known account."""
    shadow_dir = tmp_path / "reports" / "shadow"
    shadow_dir.mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "logs").mkdir()
    monkeypatch.setattr(promoter, "SHADOW_DIR", shadow_dir)
    monkeypatch.setattr(promoter, "SLEEVES_FILE", tmp_path / "data" / "sleeves.json")
    _open_live_policy(tmp_path, monkeypatch, "CADJPY", "USDJPY", "EURJPY", "GBPJPY", "XAUUSD",
                      "AUDNZD", "EURZAR")
    # THE TIER S DOOR IS GRANTED HERE, as the certificate authority and the allocator are below.
    # Since 7de6ccca7 it withholds with DOOR_ERROR whenever REPLICATION.json is absent or stale,
    # which it always is in a checkout; that fail-closed rule is pinned in test_tier_s_door.py.
    monkeypatch.setattr(promoter, "tier_s_block", lambda _name: None)
    monkeypatch.setattr(promoter, "LEDGER", tmp_path / "data" / "live_ledger.jsonl")
    monkeypatch.setattr(promoter, "LOG", tmp_path / "logs" / "promoter.log")
    # THE GOLD BOOK'S FILES TOO. The promoter now RE-DERIVES a standing gold retirement against
    # the account in hand (2026-09-08); a fixture that left these at the desk's real paths
    # voided the tree's own data/GOLD_RETIRED.json from a test run. Every path the promoter
    # writes points at tmp_path.
    monkeypatch.setattr(promoter, "GOLD_RETIRED_FILE", tmp_path / "data" / "GOLD_RETIRED.json")
    monkeypatch.setattr(promoter, "GOLD_RETIRED_VOIDED_FILE",
                        tmp_path / "data" / "GOLD_RETIRED_VOIDED.json")
    monkeypatch.setattr(promoter.provenance, "current_account", lambda _acc: _ACC)
    monkeypatch.setattr(promoter, "authorized_specs", lambda _base: {
        (sym, "asia", state, "session_range_breakout", False)
        for sym in ("CADJPY", "USDJPY", "EURJPY", "XAUUSD")
        for state in (None, "FAILED_BREAK", "NORMAL_DAY")
    })

    # LIVE PROMOTION REQUIRES THE CANONICAL CERTIFICATE (2026-08-26: authority revoked from
    # uncertified lanes). These tests exercise the promotion MECHANICS, so the fixture grants
    # authority for exactly the keys each test writes -- read from the tmp shadow file at call
    # time, mirroring authorized_specs' spec shape. The refusal law has its own test below.
    def _authority_from_shadow(base=None):
        try:
            blob = json.loads((shadow_dir / "shadow_state.json").read_text(encoding="utf-8"))
        except OSError:
            return set()
        out = set()
        for key, row in blob.items():
            if not isinstance(row, dict):
                continue
            parts = key.split(".")
            if len(parts) < 2:
                continue
            cond = parts[2] if len(parts) > 2 else None
            out.add((parts[0], parts[1], cond, "session_range_breakout", False))
        return out
    monkeypatch.setattr(promoter, "authorized_specs", _authority_from_shadow)

    # CAPITAL NOW REQUIRES A MEASURED dE[log W] (principal 2026-09-05), and these tests exercise
    # the promotion MECHANICS -- the same reason the fixture already grants the certificate
    # authority above. So the allocator is made to admit exactly the keys each test writes, and
    # the criterion itself has its own file (test_marginal_admission.py). A test that wants a
    # refusal, a stale scan or a demotion calls `desk.allocation(...)` explicitly.
    alloc = tmp_path / "reports" / "pf_allocation.json"
    alloc.parent.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(promoter, "ALLOCATION", alloc)
    pinned: dict = {}

    def _write_allocation(keys, *, admit=True, heat=0.03, at=None) -> None:
        stamp = (at or datetime.now(tz=UTC)).isoformat()
        alloc.write_text(json.dumps({
            "generated_utc": stamp, "heat": {"total": 0.20}, "book": {}, "book_zeroed": {},
            "admission": {
                "status": "MEASURED", "measured_utc": stamp, "universe": {},
                "candidates": {k: {"symbol": "", "family": "", "selector": "",
                                   "delta_elogw_per_day": 0.0004 if admit else -0.0002,
                                   "heat_earned": heat if admit else 0.0, "admit": bool(admit),
                                   "why": "fixture: admitted" if admit else "fixture: refused"}
                               for k in keys}},
        }), encoding="utf-8")

    class Desk:
        root = tmp_path

        def allocation(self, keys, *, admit=True, heat=0.03, at=None) -> None:
            """Pin what the allocator says; stops the shadow writer from overwriting it."""
            pinned["on"] = True
            _write_allocation(keys, admit=admit, heat=heat, at=at)

        def shadow(self, blob: dict) -> None:
            (shadow_dir / "shadow_state.json").write_text(json.dumps(blob), encoding="utf-8")
            if not pinned:
                _write_allocation(list(blob))

        def read_shadow(self) -> dict:
            return json.loads((shadow_dir / "shadow_state.json").read_text(encoding="utf-8"))

        def ledger(self, rows: list[dict]) -> None:
            (tmp_path / "data" / "live_ledger.jsonl").write_text(
                "\n".join(json.dumps({**provenance.stamp(_ACC), **r}) for r in rows),
                encoding="utf-8")

        def ledger_raw(self, rows: list[dict]) -> None:
            """Unstamped rows, as written before provenance existed."""
            (tmp_path / "data" / "live_ledger.jsonl").write_text(
                "\n".join(json.dumps(r) for r in rows), encoding="utf-8")

        def sleeves(self) -> list[dict]:
            p = tmp_path / "data" / "sleeves.json"
            if not p.exists():
                return []
            return json.loads(p.read_text(encoding="utf-8"))["sleeves"]

    return Desk()


_GOOD = {"status": "PROMOTION CANDIDATE", "exp_r": 0.276, "n": 40, "max_dd_r": -8.0,
         "spread_basis": "fill_hour", "fill_hours": [3]}


def test_the_authority_set_is_recorded_as_drift_never_a_block(desk, monkeypatch):
    """UNIVERSAL PROMOTION (principal 2026-09-05). The ten gates gate ENROLMENT: a forward clock
    exists only because a certificate started it (grandfathering ended 2026-08-26), so a spec
    missing from TODAY's authority set is registry drift -- a renamed, re-keyed or trampled
    certificate -- and re-checking it at promotion time held matured clocks out of the book.
    Drift is written on the row and the sleeve promotes on its own enrolment. An EMPTY authority
    set (an unreadable canon) is no opinion at all and records nothing."""
    monkeypatch.setattr(promoter, "authorized_specs",
                        lambda base=None: {("XAUUSD", "asia", None, "session_range_breakout",
                                            False)})
    desk.shadow({"CADJPY.asia": dict(_GOOD)})
    promoter.main()
    (s,) = desk.sleeves()
    assert s["name"] == "CADJPY.asia" and s["status"] == "LIVE"
    assert s["certificate_drift"] is True
    assert desk.read_shadow()["CADJPY.asia"]["certificate_drift"] is True
    monkeypatch.setattr(promoter, "authorized_specs", lambda base=None: set())
    desk.shadow({"CADJPY.london_am": dict(_GOOD)})
    promoter.main()
    assert {x["name"] for x in desk.sleeves()} == {"CADJPY.asia", "CADJPY.london_am"}
    assert desk.read_shadow()["CADJPY.london_am"]["certificate_drift"] is False


def test_a_family_clock_promotes_as_family_market_or_names_its_executor_gap(desk, monkeypatch):
    """Every lane, every family. A matured clock of a family the gateway's executor runs is
    written LIVE with exec=family_market and its exact identity; one the executor CANNOT run is
    not written as a row the book would fund and hold as air -- the gap is named on the clock
    (`executor_gap`) and the candidate promotes on the run the executor widens.

    THE RUN THAT WIDENS IT HAPPENED, 2026-09-05. This test asserted that `overnight_gap_decay`
    promotes to nothing because it lives in the `orthogonal` population -- true of the executor
    that existed, and 65 of the desk's 66 certificates were held out the same way. The universal
    executor resolves all three populations through `executables`, so an orthogonal clock now
    promotes exactly like a hunt16 one, which is the outcome this test's own docstring predicted.

    THE PROPERTY IS UNCHANGED and is what still gets asserted: an executable family becomes a
    `family_market` row carrying its exact identity, and a family the executor genuinely cannot
    run is refused by name and left as a candidate. The second case is now a family no code on
    this tree answers to, which is the honest remaining gap.
    """
    ids = {
        "AUDNZD.dav_range_filter_adx.afternoon": {
            "symbol": "AUDNZD", "selector": "afternoon", "family": "dav_range_filter_adx",
            "params": {"adx": 20}, "side": "SHORT"},
        "EURCHF.overnight_gap_decay.asia": {
            "symbol": "EURCHF", "selector": "asia", "family": "overnight_gap_decay",
            "params": {}, "side": "LONG"},
        "EURCHF.a_family_no_code_answers_to.asia": {
            "symbol": "EURCHF", "selector": "asia", "family": "a_family_no_code_answers_to",
            "params": {}, "side": "LONG"},
    }
    monkeypatch.setattr(promoter, "clock_identities", lambda: ids)
    desk.shadow({k: dict(_GOOD) for k in ids})
    promoter.main()
    rows = {s["name"]: s for s in desk.sleeves()}

    # The hunt16-population clock, exactly as before.
    s = rows["AUDNZD.dav_range_filter_adx.afternoon"]
    assert s["exec"] == "family_market" and s["family"] == "dav_range_filter_adx"
    assert s["side"] == "SHORT" and s["selector"] == "afternoon" and s["params"] == {"adx": 20}

    # THE ORTHOGONAL CLOCK NOW REACHES CAPITAL, by the same path and carrying the same identity.
    o = rows["EURCHF.overnight_gap_decay.asia"]
    assert o["exec"] == "family_market" and o["family"] == "overnight_gap_decay"
    assert o["selector"] == "asia" and o["side"] == "LONG"

    # AND THE BOUNDARY STILL EXISTS. A certificate for a family with no constructor is an orphan.
    assert "EURCHF.a_family_no_code_answers_to.asia" not in rows
    gap = desk.read_shadow()["EURCHF.a_family_no_code_answers_to.asia"]
    assert gap["status"] == "PROMOTION CANDIDATE"          # still a candidate, never blocked
    assert "no constructor" in gap["executor_gap"]


# --------------------------------------------------------------------- promote

def test_a_conditioned_candidate_promotes_carrying_its_state(desk):
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    (s,) = desk.sleeves()
    assert s["name"] == "CADJPY.asia.FAILED_BREAK"
    assert s["symbol"] == "CADJPY" and s["window"] == "asia"
    assert s["state"] == "FAILED_BREAK", "the gateway would trade this unconditioned"


def test_an_unconditioned_candidate_promotes_with_a_null_state(desk):
    desk.shadow({"CADJPY.asia": dict(_GOOD)})
    promoter.main()
    (s,) = desk.sleeves()
    assert s["state"] is None


def test_promotion_is_idempotent(desk):
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    promoter.main()
    assert len(desk.sleeves()) == 1, "the same sleeve promoted twice"


# ---------------------------------------------------------------------- retire

def _losing(name: str, n: int = 12) -> list[dict]:
    """A sleeve that genuinely lost -- LOSSES THAT DIFFER, on purpose.

    This returned n identical -1.0 R multiples, which `promoter.degenerate_evidence` now refuses
    to retire on: a constant series is what a broken computation looks like, and the desk
    retired a live, profitable gold sleeve on exactly that shape (n=30, exp=-1.000, while the
    account was +EUR 103.84). A fixture that trips the safety guard tests the guard, not the
    retire path these tests are about. Real losses vary; these do, and still average -0.85R.
    """
    losses = (-1.0, -0.62, -1.0, -0.95, -0.41, -1.0, -0.88, -1.0, -0.73, -1.0, -0.55, -1.0)
    return [{"sleeve": name, "r_multiple": losses[i % len(losses)]} for i in range(n)]


def test_retiring_a_conditioned_sleeve_kills_THAT_sleeve_in_shadow(desk):
    """THE BUG. The retire path rebuilt the shadow key as f"{symbol}.{window}", dropping the
    state. Retiring CADJPY.asia.FAILED_BREAK therefore wrote KILL onto "CADJPY.asia" -- a
    DIFFERENT sleeve, which is itself in the shadow set and had done nothing wrong -- while the
    conditioned sleeve kept its PROMOTION CANDIDATE status untouched."""
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD),
                 "CADJPY.asia": {"status": "ACTIVE", "exp_r": 0.163, "n": 30}})
    promoter.main()
    desk.ledger(_losing("CADJPY.asia.FAILED_BREAK"))
    promoter.main()

    (s,) = desk.sleeves()
    assert s["status"] == "RETIRED"
    after = desk.read_shadow()
    assert after["CADJPY.asia.FAILED_BREAK"]["status"] == "KILL"
    assert after["CADJPY.asia"]["status"] == "ACTIVE", (
        "retiring the conditioned sleeve killed the unconditioned one")


def test_a_retired_sleeve_is_never_re_promoted(desk):
    """The consequence, and the docstring's own promise. With the status left on PROMOTION
    CANDIDATE the next run saw a candidate absent from `existing` -- because the retired entry
    still occupies the name -- and the desk oscillated: promote, retire, promote, forever."""
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    desk.ledger(_losing("CADJPY.asia.FAILED_BREAK"))
    promoter.main()
    for _ in range(3):
        promoter.main()
    names = [s["name"] for s in desk.sleeves()]
    assert names == ["CADJPY.asia.FAILED_BREAK"], f"re-promoted: {names}"
    assert all(s["status"] == "RETIRED" for s in desk.sleeves())


def test_retirement_reasons_are_recorded(desk):
    desk.shadow({"USDJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    desk.ledger(_losing("USDJPY.asia.FAILED_BREAK"))
    promoter.main()
    (s,) = desk.sleeves()
    assert s["retire_reason"] and s["retired_at"]


def test_a_winning_sleeve_is_not_retired(desk):
    desk.shadow({"EURJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    desk.ledger([{"sleeve": "EURJPY.asia.FAILED_BREAK", "r_multiple": r}
                 for r in [2.0, -1.0, 2.0, -1.0, 2.0, -1.0, 2.0, -1.0, 2.0, -1.0, 2.0, 2.0]])
    promoter.main()
    (s,) = desk.sleeves()
    assert s["status"] == "LIVE"


# ------------------------------------------------------------- gold challengers

def test_a_gold_challenger_no_longer_waits_for_the_armed_book(desk):
    """PRINCIPAL 2026-09-04: every promotion candidate goes live immediately, no waiting. A
    challenger used to sit in shadow until the armed window had forward rows to compare
    against; a certified, matured sleeve held out of the book by a comparison that had never
    proved it raised E[log W]."""
    desk.shadow({"XAUUSD.asia.NORMAL_DAY": dict(_GOOD)})
    promoter.main()
    (s,) = desk.sleeves()
    assert s["status"] == "LIVE" and s["vs_armed"] is None


def test_a_gold_challenger_that_trails_the_armed_book_is_promoted_with_the_number_recorded(desk):
    """The comparison is MEASURED and written on the row; it no longer kills. Capital is the
    allocator's decision by dElogW, not a promoter heuristic."""
    desk.shadow({"XAUUSD.asia.NORMAL_DAY": {**_GOOD, "exp_r": 0.10}})
    desk.ledger([{"sleeve": "gold_asia", "r_multiple": 0.40} for _ in range(6)])
    promoter.main()
    (s,) = desk.sleeves()
    assert s["status"] == "LIVE"
    assert s["vs_armed"]["trails_by_more_than"] is True
    assert s["vs_armed"]["armed_exp_r"] == pytest.approx(0.40)
    assert desk.read_shadow()["XAUUSD.asia.NORMAL_DAY"]["status"] == "PROMOTION CANDIDATE"


def test_a_gold_challenger_that_beats_the_armed_book_promotes(desk):
    desk.shadow({"XAUUSD.asia.NORMAL_DAY": {**_GOOD, "exp_r": 0.40}})
    desk.ledger([{"sleeve": "gold_asia", "r_multiple": 0.10} for _ in range(6)])
    promoter.main()
    (s,) = desk.sleeves()
    assert s["name"] == "XAUUSD.asia.NORMAL_DAY" and s["state"] == "NORMAL_DAY"
    assert s["vs_armed"]["trails_by_more_than"] is False


def test_a_demo_fill_cannot_retire_a_live_sleeve(desk):
    """THE TRAP THE FUSION DEMO OPENS. The broker is switched by editing one line of
    data/terminal_path.txt, so demo fills land in the SAME live_ledger.jsonl the promoter reads to
    retire live sleeves -- and demo fills are optimistic, not conservative. A losing demo run must
    not retire a live edge, and a flattering one must not keep a dead one alive."""
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    demo = {"login": 999, "server": "FusionMarkets-Demo", "kind": provenance.DEMO}
    desk.ledger_raw([{**provenance.stamp(demo), "sleeve": "CADJPY.asia.FAILED_BREAK",
                      "r_multiple": -1.0} for _ in range(12)])
    promoter.main()
    (s,) = desk.sleeves()
    assert s["status"] == "LIVE", "a demo losing streak retired a live sleeve"


def test_unstamped_legacy_rows_are_not_counted_as_evidence(desk):
    """Rows written before provenance are real trades on SOME account. The desk cannot say which,
    so they decide nothing -- rather than being credited to whatever account is connected today."""
    desk.shadow({"CADJPY.asia.FAILED_BREAK": dict(_GOOD)})
    promoter.main()
    desk.ledger_raw([{"sleeve": "CADJPY.asia.FAILED_BREAK", "r_multiple": -1.0}
                     for _ in range(12)])
    promoter.main()
    (s,) = desk.sleeves()
    assert s["status"] == "LIVE"


def test_the_armed_gold_book_is_never_touched_by_the_promoter(desk):
    """gold_* sleeves are hunt5 authority, armed by a human. They live in gateway.sleeve_set,
    not sleeves.json -- but if one ever leaks in, the retire loop must not silently pull it."""
    desk.shadow({})
    desk.ledger(_losing("gold_asia", n=30))
    promoter.main()
    assert desk.sleeves() == []
