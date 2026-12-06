# GAP DIGEST 2026-12-06T14:50:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 2001.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.94 bp/day)
2. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 1174 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T14:45:33+00:00"} (target producing) -- status MARKET_CLOSED; 2 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 50, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.97 bp/day)
5. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.97 bp/day)
6. [risk] disk free 9.6% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.94 bp/day)
7. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
8. [judge] convert.untestable_in = {"cells": 29005, "by_reason": {"no_economic_prior": 70, "untradeable_symbol": 3950, "short_history_after_cut": 9187, "lo (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.47 bp/day)
9. [judge] judge.testable_share = {"share": 0.0528, "built": 29803, "gated": 1575, "set_aside": 22178} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.98 bp/day)
10. [risk] box.disk_queue = {"now": 4.656, "mean_5m": 10.921, "p95_5m": 62.7858, "max_1h": 3859.896, "sec_per_xfer_5m": 0.004, "xfers_per_s_5m": 269 (target <= 4.0 (5-min  -- ALARM: queue 10.921 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 10.79 bp/day)

Scoreboard: 1204/1665 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_built, coverage.cells_filled, coverage.copy_trade
