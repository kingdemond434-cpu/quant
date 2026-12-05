# GAP DIGEST 2026-12-05T05:24:38+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 1.0554, "mean_5m": 20.946, "p95_5m": 24.6323, "max_1h": 1018.667, "sec_per_xfer_5m": 0.016, "xfers_per_s_5m": 10 (target <= 4.0 (5-min  -- ALARM: queue 20.946 > 4.0 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 24.8 bp/day)
2. [execution] MT5-TerminalBoot last result 267014 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 17.55 bp/day)
3. [execution] book_fresh.fusion = 132.5 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 15.65 bp/day)
4. [judge] no verdict written for 31.4 h -- gate_verdict_ledger.jsonl last verdict 2026-12-03T22:00:46+00:00 (repair tried: watchdog repair_judge / MT5-Gauntlet restart; still stalled; E[dlogW] 14.89 bp/day)
5. [judge] candidate compiler output absent -- miner_candidate_compiler exceeds its time budget every cycle: no donated row (evolution, transfer, combiner, swarm) reaches the docket (repair tried: none automatic: compiler throughput root fix (judge stream); E[dlogW] 14.88 bp/day)
6. [judge] allocator.evolution = {"variants_tested_24h": 132, "adopted_columns": 10, "last_adoption": "2026-12-05T01:28:13+00:00", "live_columns": 117} (target >= 1 varian -- status RUNNING; last {"action": "ADOPT", "at": "2026-12-05T01:28:13+00:00", "column": "AUDCHF_overnight_gap_decay_asia", "size_mult": 2.0, "v (report  (repair tried: Claude fix runs: 1; E[dlogW] 14.88 bp/day)
7. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-05T05:15:33+00:00"} (target producing) -- status MARKET_CLOSED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
8. [judge] factory.cells_judged_24h = 0 (target >= 100000) -- EDGE_FACTORY.json (Quant-EdgeFactory) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.88 bp/day)
9. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 0 verdicts in 24h; verdict ledger SILENT since 2026-12-03T22:00:46+00:00 (judge stalled) (repair tried: Claude fix runs: 1; E[dlogW] 14.88 bp/day)
10. [risk] disk free 7.5% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.78 bp/day)

Scoreboard: 614/1535 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built
