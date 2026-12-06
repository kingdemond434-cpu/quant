# GAP DIGEST 2026-12-06T22:55:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2487.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.94 bp/day)
2. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 1660 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
3. [judge] convert.cell_types_unsupported = {"types": 53, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 30, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.97 bp/day)
4. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [risk] disk free 8.81% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
6. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
7. [judge] convert.untestable_in = {"cells": 26628, "by_reason": {"lockbox_consumed_history": 5083, "short_history_after_cut": 9177, "no_signals": 12235, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.29 bp/day)
8. [risk] DEEPENING_MEMORY_GUARD.json 8.0 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.46 bp/day)
9. [allocator] MT5-AllocatorFast last result 3 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.89 bp/day)
10. [execution] MT5-E8WindowGuard idle: last ran 0.2 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)

Scoreboard: 1196/1673 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
