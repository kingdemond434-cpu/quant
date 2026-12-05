# GAP DIGEST 2026-12-05T00:21:47+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] executor.ftmo = EMERGENCY_UNMEASURED -- the emergency rules could not read equity or today's start balance this pass; no new risk until they can (fail closed, repair F10) (report 5 min old) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 26.73 bp/day)
2. [execution] executor.ftmo_gold = "CLOCK_MISMATCH" (target OK (not NO_BOOK)) -- the FTMO server clock is unreadable: a tick -0.35h off the box clock is not the server clock (not within 300s of a whole-hour offset) (report 4 min ol (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 26.73 bp/day)
3. [risk] box.disk_queue = {"now": 22.2917, "mean_5m": 118.112, "p95_5m": 524.9242, "max_1h": 920.116, "sec_per_xfer_5m": 0.083, "xfers_per_s_5m":  (target <= 4.0 (5-min  -- ALARM: queue 118.112 > 4.0 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 22.27 bp/day)
4. [execution] MT5-TerminalBoot last result 267014 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.01 bp/day)
5. [judge] no verdict written for 26.4 h -- gate_verdict_ledger.jsonl last verdict 2026-12-03T22:00:46+00:00 (repair tried: watchdog repair_judge / MT5-Gauntlet restart; still stalled; E[dlogW] 14.1 bp/day)
6. [risk] disk free 2.1% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.54 bp/day)
7. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T00:20:33+00:00"} (target producing) -- status EMERGENCY_UNMEASURED; 0 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.37 bp/day)
8. [judge] factory.cells_judged_24h = 0 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.37 bp/day)
9. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 0 verdicts in 24h; verdict ledger SILENT since 2026-12-03T22:00:46+00:00 (judge stalled) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.37 bp/day)
10. [execution] plan floor missed: - After #959 (FTMO mirror mode) lands: verify new task MT5-E8-OcoWatch (1-min, cancel/flatten only) registered -- GOLD_OCO_MODE.json 39.1 h old (repair tried: plan job probe; E[dlogW] 8.62 bp/day)

Scoreboard: 620/1522 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
