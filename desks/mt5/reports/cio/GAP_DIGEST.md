# GAP DIGEST 2026-12-07T20:07:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 3759.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 33.1858, "mean_5m": 421.494, "p95_5m": 1390.3629, "max_1h": 13502.923, "sec_per_xfer_5m": 0.328, "xfers_per_s_5m (target <= 4.0 (5-min  -- ALARM: queue 421.494 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 24.95 bp/day)
3. [judge] convert.cell_types_unsupported = {"types": 58, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 35, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
4. [risk] disk free 9.16% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [judge] judge.testable_share = {"share": 0.0447, "built": 29752, "gated": 1330, "set_aside": 21179} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.13 bp/day)
6. [risk] DEEPENING_MEMORY_GUARD.json 29.2 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)
7. [judge] convert.untestable_in = {"cells": 23607, "by_reason": {"short_history_after_cut": 6920, "lockbox_consumed_history": 2987, "no_signals": 13242, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.78 bp/day)
8. [judge] judge.build_core_utilisation = 0.2552 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.95 bp/day)
9. [execution] MT5-E8WindowGuard idle: last ran 0.1 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)
10. [execution] MT5-FTMO-Follower idle: last ran 0.1 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)

Scoreboard: 1181/1686 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
