# GAP DIGEST 2026-12-05T22:36:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] alloc.overlaps = {"overlap_passes_1h": 240, "cores_mean_1h": 1.2, "cores_max_1h": 1.8} (target 0 FTMO+E8 overlapping passes/h) -- one cross-venue lock (prop_allocator_sched) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 29.91 bp/day)
2. [execution] book_fresh.fusion = 1025.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.91 bp/day)
3. [risk] box.disk_queue = {"now": 16.0474, "mean_5m": 71.11, "p95_5m": 204.9831, "max_1h": 1160.989, "sec_per_xfer_5m": 0.064, "xfers_per_s_5m": 1 (target <= 4.0 (5-min  -- ALARM: queue 71.11 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 24.93 bp/day)
4. [execution] MT5-FusionDeadman last result 1 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.8 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T22:30:32+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 76099 verdicts in 24h; newest verdict 2026-12-05T21:26:41+00:00 (1.1 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.96 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
9. [risk] disk free 10.08% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
10. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.83 bp/day)

Scoreboard: 1109/1650 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
