# GAP DIGEST 2026-12-07T13:03:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 3335.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 46.2933, "mean_5m": 38.423, "p95_5m": 65.2488, "max_1h": 235.377, "sec_per_xfer_5m": 0.027, "xfers_per_s_5m": 14 (target <= 4.0 (5-min  -- ALARM: queue 38.423 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 24.95 bp/day)
3. [judge] convert.cell_types_unsupported = {"types": 56, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 33, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
4. [judge] convert.untestable_in = {"cells": 35794, "by_reason": {"untradeable_symbol": 6714, "short_history_after_cut": 9000, "lockbox_consumed_history":  (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [risk] disk free 8.7% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
7. [judge] judge.testable_share = {"share": 0.0262, "built": 29862, "gated": 782, "set_aside": 24445} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.48 bp/day)
8. [risk] DEEPENING_MEMORY_GUARD.json 22.2 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)
9. [allocator] MT5-AllocatorFast last result 3 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.89 bp/day)
10. [judge] judge.build_core_utilisation = 0.312 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.05 bp/day)

Scoreboard: 1164/1686 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
