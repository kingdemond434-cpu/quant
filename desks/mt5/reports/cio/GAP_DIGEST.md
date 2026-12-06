# GAP DIGEST 2026-12-06T08:44:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1635.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 808 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T08:40:33+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
5. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [risk] disk free 9.28% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [judge] convert.untestable_in = {"cells": 24524, "by_reason": {"short_history_after_cut": 7486, "lockbox_consumed_history": 5997, "no_signals": 10702, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.23 bp/day)
8. [execution] MT5-E8WindowGuard idle: last ran 0.1 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)
9. [execution] MT5-FTMO-Follower idle: last ran 0.1 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)
10. [execution] MT5-Gateway idle: last ran 0.1 h ago against a 1 min cadence -- started 3 times and still idle: find why it produces nothing (read its log and code) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.42 bp/day)

Scoreboard: 1169/1664 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, coverage.cells_filled
