"""The prop allocator never waits on the Fusion solve (FTMO NO_BOOK 2026-11-21 -> 12-01): fresh
world cache when there is one, else the empirical daily matrix, else UNMEASURED."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

DESK = Path(__file__).resolve().parents[1]
for _p in (str(DESK), str(DESK / "research"), str(DESK.parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import prop_challenge_allocator as pca  # noqa: E402

NOW = 2_000_000_000.0


def _age(p: Path, hours: float) -> None:
    t = NOW - hours * 3600
    os.utime(p, (t, t))


def _worlds(tmp: Path, hours: float) -> Path:
    p = tmp / "worlds.npz"
    np.savez_compressed(p, r=np.full((2, 3, 2), 0.1), names=np.array(["a", "b"]))
    _age(p, hours)
    return p


def _daily(tmp: Path, hours: float, days: int = 100) -> Path:
    p = tmp / "daily_r.parquet"
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"gold_asia": rng.normal(0.1, 1.0, days),
                       "x": [np.nan, *rng.normal(-0.1, 0.5, days - 1)]})
    df.to_parquet(p)
    _age(p, hours)
    return p


def test_a_fresh_cache_is_used(tmp_path: Path) -> None:
    got = pca.load_worlds(now=NOW, worlds=_worlds(tmp_path, 2), daily=_daily(tmp_path, 1))
    names, r, src = got
    assert names == ["a", "b"] and r.shape == (2, 3, 2) and src["source"] == "pf_allocator worlds"


@pytest.mark.parametrize("cache", ["absent", "stale", "garbage"])
def test_no_usable_cache_prices_on_the_empirical_world(tmp_path: Path, cache: str) -> None:
    w = tmp_path / "worlds.npz"
    if cache == "stale":
        w = _worlds(tmp_path, pca.WORLDS_MAX_AGE_S / 3600 + 1)
    elif cache == "garbage":
        w.write_bytes(b"not an npz")
        _age(w, 1)
    names, r, src = pca.load_worlds(now=NOW, worlds=w, daily=_daily(tmp_path, 3))
    assert names == ["gold_asia", "x"] and r.shape == (1, 100, 2)
    assert src["source"].startswith("EMPIRICAL_FALLBACK") and src["why"]
    assert np.isfinite(r).all() and r[0, 0, 1] != 0.0         # pre-existence is never 0R


def test_a_young_sleeve_keeps_its_own_dispersion_and_a_short_one_is_dropped(
        tmp_path: Path) -> None:
    """Audit MF1: NaN marks days before a sleeve existed, never a flat day."""
    rng = np.random.default_rng(7)
    young = [np.nan] * 400 + list(rng.normal(0.05, 0.8, 104))
    short = [np.nan] * 450 + list(rng.normal(0.5, 0.1, 54))
    p = tmp_path / "daily_r.parquet"
    pd.DataFrame({"old": rng.normal(0, 1, 504), "young": young, "short": short}).to_parquet(p)
    _age(p, 1)
    names, r, src = pca.load_worlds(now=NOW, worlds=tmp_path / "absent.npz", daily=p)
    assert names == ["old", "young"] and "short" in src["dropped"]
    obs = np.array(young[400:])
    got = r[0, :, 1]
    assert abs(got.std() - obs.std()) / obs.std() < 0.15        # 0-fill would read ~0.36x
    assert set(np.round(got, 12)) <= set(np.round(obs, 12))      # only its own days


def test_the_fallback_adds_a_tail_world_that_binds_the_margin() -> None:
    r = np.array([[[0.5], [-1.0], [0.3], [-0.4]]])
    w, v = pca.make_worlds(r, 50, 20, 0, stress=True)
    assert w.stressed is not None and v.stressed is not None
    assert w.stressed.min() == pytest.approx(-1.5) and w.stressed.max() == pytest.approx(0.5)
    plain, _ = pca.make_worlds(r, 50, 20, 0)
    assert plain.stressed is None
    sub = w.cols([0])
    assert sub.stressed is not None and sub.stressed.shape == w.stressed.shape


def test_only_the_last_empirical_days_are_kept(tmp_path: Path) -> None:
    d = _daily(tmp_path, 1, days=pca.EMPIRICAL_DAYS + 50)
    _, r, src = pca.load_worlds(now=NOW, worlds=tmp_path / "absent.npz", daily=d)
    assert r.shape[1] == pca.EMPIRICAL_DAYS == src["days"]


def test_both_stale_or_absent_is_unmeasured(tmp_path: Path) -> None:
    got = pca.load_worlds(now=NOW, worlds=tmp_path / "absent.npz",
                          daily=_daily(tmp_path, pca.DAILY_MAX_AGE_S / 3600 + 1))
    assert isinstance(got, str) and got.startswith("UNMEASURED") and "daily_r" in got
    got = pca.load_worlds(now=NOW, worlds=tmp_path / "absent.npz",
                          daily=tmp_path / "none.parquet")
    assert isinstance(got, str) and got.startswith("UNMEASURED")


def test_a_short_matrix_is_unmeasured(tmp_path: Path) -> None:
    got = pca.load_worlds(now=NOW, worlds=tmp_path / "absent.npz",
                          daily=_daily(tmp_path, 1, days=30))
    assert isinstance(got, str) and "30 day" in got


def test_build_universe_reports_the_status_when_nothing_is_usable(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pca, "load_worlds", lambda **_: "UNMEASURED: test")
    assert pca.build_universe(0) == {"status": "UNMEASURED: test"}


def test_the_real_clock_default_runs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import kelly_survival as ks
    monkeypatch.setattr(ks, "WORLDS", tmp_path / "worlds.npz")
    d = tmp_path / "daily_r.parquet"
    pd.DataFrame({"a": [0.1, 0.2] * 40}).to_parquet(d)
    assert time.time() - d.stat().st_mtime < 60
    names, _, src = pca.load_worlds()
    assert names == ["a"] and src["source"].startswith("EMPIRICAL_FALLBACK")
