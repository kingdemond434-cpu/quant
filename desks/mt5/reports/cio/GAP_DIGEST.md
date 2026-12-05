# GAP DIGEST 2026-12-04T22:15:31+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1143.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 1; E[dlogW] 20.64 bp/day)
2. [execution] executor.ftmo = EMERGENCY_UNMEASURED -- the emergency rules could not read equity or today's start balance this pass; no new risk until they can (fail closed, repair F10) (report 4 min old) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 20.64 bp/day)
3. [execution] MT5-TerminalBoot last result 2 -- excluded from automatic restarts (terminal/deploy/retired); needs a code or config fix (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.43 bp/day)
4. [execution] Quant-ReleaseAuthority last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 16.43 bp/day)
5. [allocator] allocator.world_sanity = {"corrupt_columns": {"ftmo": ["EURCAD_macro_conditional_asia", "NZDJPY_overnight_gap_decay_asia"], "e8": ["EURCAD_macro_ (target 0 corr -- columns whose world exceeds CORRUPT_DAY_R (quarantined from the solve) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.76 bp/day)
6. [risk] QuantGuard-RunAs last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 13.7 bp/day)
7. [judge] no verdict written for 24.2 h -- gate_verdict_ledger.jsonl last verdict 2026-12-03T22:00:46+00:00 (repair tried: watchdog repair_judge / MT5-Gauntlet restart; still stalled; E[dlogW] 13.06 bp/day)
8. [risk] disk free 4.29% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 11.78 bp/day)
9. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-04T22:07:05+00:00"} (target producing) -- status EMERGENCY_UNMEASURED; 3 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.32 bp/day)
10. [judge] moat.judged_24h = 0 (target > 0 of the 24h donations) -- 0 moat verdicts among 0 verdicts in 24h; verdict ledger SILENT since 2026-12-03T22:00:46+00:00 (judge stalled) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 10.32 bp/day)

Scoreboard: 619/1499 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, swarm.ideas_survived, swarm.ideas_built, coverage.cells_filled
