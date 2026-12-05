# GAP DIGEST 2026-12-05T21:36:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 967.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 2; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 11.562, "mean_5m": 15.444, "p95_5m": 27.3583, "max_1h": 1364.962, "sec_per_xfer_5m": 0.011, "xfers_per_s_5m": 16 (target <= 4.0 (5-min  -- ALARM: queue 15.444 > 4.0 (repair tried: Claude fix runs: 1; E[dlogW] 17.83 bp/day)
3. [execution] E8-Executor last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.8 bp/day)
4. [execution] MT5-TerminalBoot last result 2 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.8 bp/day)
5. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T21:30:32+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
6. [judge] convert.cell_types_unsupported = {"types": 41, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 2, "new_fami (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
7. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 76099 verdicts in 24h; newest verdict 2026-12-05T21:26:41+00:00 (0.1 h ago) (repair tried: Claude fix runs: 2; E[dlogW] 14.96 bp/day)
8. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
9. [risk] disk free 9.96% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.91 bp/day)
10. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.83 bp/day)

Scoreboard: 1087/1651 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
