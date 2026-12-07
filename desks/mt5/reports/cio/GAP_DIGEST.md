# GAP DIGEST 2026-12-07T02:59:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2731.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 4; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 9.3857, "mean_5m": 19.11, "p95_5m": 33.6457, "max_1h": 3558.309, "sec_per_xfer_5m": 0.014, "xfers_per_s_5m": 176 (target <= 4.0 (5-min  -- ALARM: queue 19.11 > 4.0 (repair tried: Claude fix runs: 3; E[dlogW] 23.56 bp/day)
3. [execution] MT5-TerminalBoot last result 2 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.84 bp/day)
4. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 1904 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 55, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 32, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 2; E[dlogW] 14.97 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [risk] disk free 8.8% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
9. [judge] convert.untestable_in = {"cells": 27914, "by_reason": {"lockbox_consumed_history": 5197, "short_history_after_cut": 9467, "no_signals": 13032, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.93 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 12.1 h old against a learned 80-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.46 bp/day)

Scoreboard: 1192/1671 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, compiler.forest_unprocessed, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled
