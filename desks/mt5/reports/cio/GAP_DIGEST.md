# GAP DIGEST 2026-12-06T19:54:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2305.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.94 bp/day)
2. [risk] box.disk_queue = {"now": 12.4437, "mean_5m": 20.784, "p95_5m": 39.0571, "max_1h": 2310.831, "sec_per_xfer_5m": 0.015, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 20.784 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 24.95 bp/day)
3. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 1478 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T19:50:33+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 52, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 29, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.97 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
7. [risk] disk free 8.87% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
8. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
9. [judge] convert.untestable_in = {"cells": 26628, "by_reason": {"lockbox_consumed_history": 5083, "short_history_after_cut": 9177, "no_signals": 12235, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.29 bp/day)
10. [judge] judge.testable_share = {"share": 0.1087, "built": 29875, "gated": 3247, "set_aside": 7509} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.94 bp/day)

Scoreboard: 1201/1673 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
