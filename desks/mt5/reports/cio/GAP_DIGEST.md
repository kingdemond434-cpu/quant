# GAP DIGEST 2026-12-06T03:41:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1327.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [execution] decay.columns_covered = {"prop": 0, "prop_live": 0, "fusion_decay_monitor": 283} (target every live prop column) -- uncovered: [] (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 29.91 bp/day)
3. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 503 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T03:35:33+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
6. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 115829 verdicts in 24h; newest verdict 2026-12-06T00:38:47+00:00 (2.9 h ago) (repair tried: Claude fix runs: 3; E[dlogW] 14.96 bp/day)
7. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
8. [risk] disk free 9.68% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
9. [judge] convert.untestable_in = {"cells": 26770, "by_reason": {"short_history_after_cut": 8723, "lockbox_consumed_history": 6319, "no_signals": 11438, " (target 0) -- cells of the latest sweep the judge could not test, by reason (target 0) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.34 bp/day)
10. [judge] judge.testable_share = {"share": 0.1704, "built": 29561, "gated": 5037, "set_aside": 16858} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.77 bp/day)

Scoreboard: 1124/1656 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
