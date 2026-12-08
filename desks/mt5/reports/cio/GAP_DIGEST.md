# GAP DIGEST 2026-12-08T10:13:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 4601.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 5; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 30.8278, "mean_5m": 234.28, "p95_5m": 1601.3299, "max_1h": 4305.939, "sec_per_xfer_5m": 0.172, "xfers_per_s_5m": (target <= 4.0 (5-min  -- ALARM: queue 234.28 > 4.0 (repair tried: Claude fix runs: 4; E[dlogW] 24.95 bp/day)
3. [execution] alloc.full_solve_last = {"at": {"ftmo": "2026-12-08T06:19:43+00:00", "e8": "2026-12-06T21:26:44+00:00"}, "age_s": {"ftmo": 13692, "e8": 132071}} (target one nig -- full solves only in the 20-24 UTC window (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
4. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-07T15:13:50+00:00"} (target producing) -- 1134 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 60, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 37, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
6. [risk] disk free 6.97% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [judge] convert.untestable_in = {"cells": 26875, "by_reason": {"untradeable_symbol": 258, "short_history_after_cut": 7976, "lockbox_consumed_history": 3 (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.41 bp/day)
8. [judge] judge.testable_share = {"share": 0.0973, "built": 29487, "gated": 2870, "set_aside": 27056} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.15 bp/day)
9. [judge] judge.build_core_utilisation = 0.1523 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.57 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 43.3 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.47 bp/day)

Scoreboard: 1161/1689 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built
