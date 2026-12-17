# GAP DIGEST 2026-12-17T00:46:24+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 20.3671, "mean_5m": 46.68, "p95_5m": 132.5364, "max_1h": 8728.666, "sec_per_xfer_5m": 0.024, "xfers_per_s_5m": 2 (target <= 4.0 (5-min  -- ALARM: queue 46.68 > 4.0 (repair tried: Claude fix runs: 11; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 58.7, "cpu_max_stall_ms_p95": 89.51, "disk_write_fsync_ms_p95": 17970.12, "pdh_sec_per_write_ms_p9 (target every bou -- cpu_ready_pct p95 58.7 > 20.0; disk_write_fsync_ms p95 17970.12 > 50.0; pdh_sec_per_write_ms p95 89.944 > 50.0; pdh_sec_per_read_ms p95 638.062 > 50.0 (repair tried: Claude fix runs: 4; E[dlogW] 24.98 bp/day)
3. [execution] edges_macro_fusion_sweep.json 107.9 h old against a learned 457-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [judge] paperclip.judge_survivors_7d = 0 (target >= 1 per week) -- Paperclip rows whose (symbol, family) the judge PASSED at or after the row (lens attribution) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
5. [judge] candidates_created.24h = 4751 (target 195312) -- JUDGING_THROUGHPUT.json 22 min old; floor 100k/day +25%/wk from 11-26 (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.62 bp/day)
6. [judge] judge.first_verdicts_24h = 14323 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.84 bp/day)
7. [judge] judge.first_verdicts_per_day_vs_100k = {"24h": 14323, "1h_x24": 0, "before_24h": 473, "before_at": "2026-12-04T22:40Z", "pct_of_target": 14.32, "ladder": [1000  -- JUDGING_THROUGHPUT.json 22 min old; flat 100k target (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.84 bp/day)
8. [risk] DEEPENING_MEMORY_GUARD.json 99.8 h old against a learned 118-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)
9. [risk] retired-pass job J01 board, invariants I1-I16, fault diff FAILING -- system_board.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)
10. [risk] retired-pass job J11 coverage REDs, idea-queue hygiene, ask re-score FAILING -- ask_ledger.py: timed out after 900s (repair tried: Quant-PassJobs retries each cadence; 3 fails escalate; E[dlogW] 11.23 bp/day)

Scoreboard: 1013/1795 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, compiler.forest_unprocessed, coverage_map.cells_ok, coverage_map.stat.books
