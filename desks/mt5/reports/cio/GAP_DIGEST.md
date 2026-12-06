# GAP DIGEST 2026-12-06T01:39:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1207.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 80.8205, "mean_5m": 30.883, "p95_5m": 80.8205, "max_1h": 1165.575, "sec_per_xfer_5m": 0.033, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 30.883 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 24.93 bp/day)
3. [judge] allocator.loss_learning = {"columns_updated": {"ftmo": 80, "e8": 80}, "last_update": "2026-12-05T21:06:11+00:00"} (target >= 1 column moved by live/forward R, < -- loss_posterior.blend: live fills + forward clocks into each column's world (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 383 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T01:35:33+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 115829 verdicts in 24h; newest verdict 2026-12-06T00:38:47+00:00 (0.9 h ago) (repair tried: Claude fix runs: 3; E[dlogW] 14.96 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
9. [risk] disk free 9.68% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
10. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.85 bp/day)

Scoreboard: 1110/1654 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, brain.components_covered
