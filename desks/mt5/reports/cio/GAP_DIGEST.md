# GAP DIGEST 2026-12-06T10:46:23+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [execution] book_fresh.fusion = 1755.1 (target <= 120 min) -- age in minutes (repair tried: Claude fix runs: 3; E[dlogW] 29.91 bp/day)
2. [risk] box.disk_queue = {"now": 22.4068, "mean_5m": 14.775, "p95_5m": 80.6654, "max_1h": 471.871, "sec_per_xfer_5m": 0.01, "xfers_per_s_5m": 165 (target <= 4.0 (5-min  -- ALARM: queue 14.775 > 4.0 (repair tried: Claude fix runs: 2; E[dlogW] 16.78 bp/day)
3. [execution] component.deploy-live = {"state": "idle", "last_output": "2026-12-05T19:14:09+00:00"} (target producing) -- 930 min old; resealed on every landing; the QuantDeploy-Live task row covers the 5-min cadence (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-06T10:40:34+00:00"} (target producing) -- status MARKET_CLOSED; 4 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 50, "by_kind": {"no_named_mechanism": 1, "history_short_everywhere": 27, "no_tradeable_analogue": 10, "new_fam (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 1; E[dlogW] 14.96 bp/day)
6. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.96 bp/day)
7. [risk] disk free 9.24% < 15% -- safe cleanup ran 3+ times and the disk is still below the guard: find what is growing (never evidence) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.93 bp/day)
8. [risk] MT5-MoatRecorder-Watchdog last result 1 -- restarted 3 times and still failing: needs a root-cause fix (read its log) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.87 bp/day)
9. [judge] judge.testable_share = {"share": 0.1149, "built": 29660, "gated": 3409, "set_aside": 16990} (target 0.8) -- share of a sweep's built cells that reach the gates (>= 60 days) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.81 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 4.6 h old against a learned 77-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.45 bp/day)

Scoreboard: 1192/1664 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, swarm.topics_covered_today, swarm.ideas_survived, swarm.ideas_built, coverage.cells_filled
