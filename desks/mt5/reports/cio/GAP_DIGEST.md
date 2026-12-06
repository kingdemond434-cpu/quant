# GAP DIGEST 2026-12-06T07:44:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1571.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 747 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
3. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T07:40:33+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
5. [risk] disk free 8.99% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
6. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
7. [judge] convert.untestable_in = {"cells": 24524, "by_reason": {"short_history_after_cut": 7486, "lockbox_consumed_history": 5997, "no_signals": 10702, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.23 bp/day)
8. [judge] judge.testable_share = {"share": 0.1704, "built": 29561, "gated": 5037, "set_aside": 16858} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.77 bp/day)
9. [allocator] component.fusion-allocator = {"state": "idle", "last_output": "2026-12-05T05:26:45+00:00"} (target producing) -- 1575 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 9.97 bp/day)
10. [allocator] regime.conditional_live = {"model_live": false, "on_now": 10, "idle_now": 1} (target the ex-ante regime-conditional model live (beats the allocator OOS)) -- cause: prop breach on 3 column(s) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 9.97 bp/day)

Scoreboard: 1132/1661 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, coverage.cells_filled
