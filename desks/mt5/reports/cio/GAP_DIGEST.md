# GAP DIGEST 2026-12-07T18:06:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 3637.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 99.8843, "mean_5m": 73.913, "p95_5m": 212.2036, "max_1h": 723.082, "sec_per_xfer_5m": 0.06, "xfers_per_s_5m": 26 (target <= 4.0 (5-min  -- ALARM: queue 73.913 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 24.95 bp/day)
3. [judge] convert.cell_types_unsupported = {"types": 57, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 34, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
4. [risk] disk free 9.08% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
5. [judge] convert.untestable_in = {"cells": 25834, "by_reason": {"lockbox_consumed_history": 5187, "short_history_after_cut": 7228, "no_signals": 13110, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.89 bp/day)
6. [risk] DEEPENING_MEMORY_GUARD.json 27.2 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)
7. [judge] judge.testable_share = {"share": 0.2023, "built": 29594, "gated": 5987, "set_aside": 24954} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.18 bp/day)
8. [judge] judge.build_core_utilisation = 0.2701 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.71 bp/day)
9. [allocator] ALLOCATOR_STANDDOWN.json 4.2 h old against a learned 59-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 9.98 bp/day)
10. [allocator] pf_allocation.json 60.7 h old against a learned 126-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 9.98 bp/day)

Scoreboard: 1156/1684 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
