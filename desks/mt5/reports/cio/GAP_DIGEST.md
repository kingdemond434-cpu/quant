# GAP DIGEST 2026-12-07T00:57:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2605.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 17.0022, "mean_5m": 38.425, "p95_5m": 64.3774, "max_1h": 1340.48, "sec_per_xfer_5m": 0.018, "xfers_per_s_5m": 23 (target <= 4.0 (5-min  -- ALARM: queue 38.425 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 24.95 bp/day)
3. [execution] decay.columns_covered = {"prop": 6, "prop_live": 19, "fusion_decay_monitor": 611} (target every live prop column) -- uncovered: ['NZDCAD_clock_transition_asia', 'NZDCHF_clock_transition_asia', 'RV2_NZDCAD_overnight_g', 'RV2_NZDCHF_overnight_g', 'RV3_NZDCHF_overnight_ (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 20.48 bp/day)
4. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 1778 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 55, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 32, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [risk] disk free 9.06% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
9. [judge] judge.testable_share = {"share": 0.0638, "built": 29815, "gated": 1901, "set_aside": 17593} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.78 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 10.1 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.46 bp/day)

Scoreboard: 1201/1671 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
