# GAP DIGEST 2026-12-08T05:11:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 4303.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 5; E[dlogW] 29.94 bp/day)
2. [execution] decay.columns_covered = {"prop": 0, "prop_live": 0, "fusion_decay_monitor": 1369} (target every live prop column) -- uncovered: [] (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 29.94 bp/day)
3. [risk] box.disk_queue = {"now": 208.6744, "mean_5m": 340.192, "p95_5m": 659.8295, "max_1h": 1363.945, "sec_per_xfer_5m": 0.268, "xfers_per_s_5m" (target <= 4.0 (5-min  -- ALARM: queue 340.192 > 4.0 (repair tried: Claude fix runs: 4; E[dlogW] 24.95 bp/day)
4. [execution] alloc.full_solve_last = {"at": {"ftmo": "2026-12-06T21:18:53+00:00", "e8": "2026-12-06T21:26:44+00:00"}, "age_s": {"ftmo": 114664, "e8": 114193} (target one nig -- full solves only in the 20-24 UTC window (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] allocator.loss_learning = {"columns_updated": {"ftmo": 77, "e8": 78}, "last_update": "2026-12-07T21:02:23+00:00"} (target >= 1 column moved by live/forward R, < -- loss_posterior.blend: live fills + forward clocks into each column's world (repair tried: Claude fix runs: 1; E[dlogW] 14.97 bp/day)
6. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-07T15:13:50+00:00"} (target producing) -- 836 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [judge] convert.cell_types_unsupported = {"types": 59, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 36, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
8. [risk] disk free 7.54% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
9. [judge] judge.testable_share = {"share": 0.0276, "built": 29723, "gated": 820, "set_aside": 18753} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.45 bp/day)
10. [judge] judge.build_core_utilisation = 0.1575 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.49 bp/day)

Scoreboard: 1188/1689 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
