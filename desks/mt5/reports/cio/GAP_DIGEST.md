# GAP DIGEST 2026-12-06T06:43:22+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1507.2 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 343.6215, "mean_5m": 16.487, "p95_5m": 43.0396, "max_1h": 343.622, "sec_per_xfer_5m": 0.009, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 16.487 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 19.45 bp/day)
3. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 683 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T06:35:33+00:00"} (target producing) -- status MARKET_CLOSED; 2 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 115829 verdicts in 24h; newest verdict 2026-12-06T00:38:47+00:00 (5.9 h ago) (repair tried: Claude fix runs: 3; E[dlogW] 14.96 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
8. [risk] disk free 9.38% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
9. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
10. [judge] convert.untestable_in = {"cells": 24524, "by_reason": {"short_history_after_cut": 7486, "lockbox_consumed_history": 5997, "no_signals": 10702, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.23 bp/day)

Scoreboard: 1132/1655 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
