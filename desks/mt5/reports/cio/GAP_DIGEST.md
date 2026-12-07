# GAP DIGEST 2026-12-07T06:00:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2911.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 2084 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
3. [judge] convert.cell_types_unsupported = {"types": 55, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 32, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
4. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [risk] disk free 9.05% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
7. [judge] convert.untestable_in = {"cells": 28467, "by_reason": {"lockbox_consumed_history": 5393, "short_history_after_cut": 9637, "no_signals": 13335, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.21 bp/day)
8. [risk] DEEPENING_MEMORY_GUARD.json 15.1 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.46 bp/day)
9. [execution] MT5-Gateway idle: runs, but its log MT5-Gateway.log last moved 0.3 h ago -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.4 bp/day)
10. [judge] judge.testable_share = {"share": 0.2547, "built": 29633, "gated": 7549, "set_aside": 25886} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.2 bp/day)

Scoreboard: 1198/1674 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
