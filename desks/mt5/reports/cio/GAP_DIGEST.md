# GAP DIGEST 2026-12-06T00:38:26+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1145.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 31.3647, "mean_5m": 34.833, "p95_5m": 63.7611, "max_1h": 589.138, "sec_per_xfer_5m": 0.022, "xfers_per_s_5m": 17 (target <= 4.0 (5-min  -- ALARM: queue 34.833 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 24.93 bp/day)
3. [execution] E8-Executor last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.82 bp/day)
4. [judge] allocator.loss_learning = {"columns_updated": {"ftmo": 80, "e8": 80}, "last_update": "2026-12-05T21:06:11+00:00"} (target >= 1 column moved by live/forward R, < -- loss_posterior.blend: live fills + forward clocks into each column's world (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T00:30:33+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 114296 verdicts in 24h; newest verdict 2026-12-06T00:34:16+00:00 (-0.0 h ago) (repair tried: Claude fix runs: 3; E[dlogW] 14.96 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
9. [risk] disk free 9.82% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
10. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.85 bp/day)

Scoreboard: 1106/1650 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, brain.components_covered
