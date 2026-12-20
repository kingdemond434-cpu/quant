# GAP DIGEST 2026-12-20T12:26:16+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 77.1298, "mean_5m": 108.009, "p95_5m": 260.0404, "max_1h": 3856.944, "sec_per_xfer_5m": 0.051, "xfers_per_s_5m": (target <= 4.0 (5-min  -- ALARM: queue 108.009 > 4.0 (repair tried: Claude fix runs: 14; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 64.95, "cpu_max_stall_ms_p95": 146.72, "disk_write_fsync_ms_p95": 32.892, "pdh_sec_per_write_ms_p9 (target every bou -- cpu_ready_pct p95 64.95 > 20.0; cpu_max_stall_ms p95 146.72 > 100.0; timer_overshoot_ms_p95 p95 65.607 > 50.0; pdh_sec_per_read_ms p95 853.744 > 50.0 (repair tried: Claude fix runs: 5; E[dlogW] 19.98 bp/day)
3. [execution] cert_net_cache_ftmo.json 38.7 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [execution] component.ftmo-executor = {"state": "failing", "last_output": "2026-12-20T10:45:32+00:00"} (target producing) -- status MARKET_CLOSED; 1 min old (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 14.98 bp/day)
5. [judge] convert.cell_types_unsupported = {"types": 65, "by_kind": {"new_family": 16, "sparse_before_cut": 49}, "not_judge_gaps": {"refused_by_policy": 7, "awaiti (targe -- cell types the judge cannot express; each is filed to the builder queue (repair tried: Claude fix runs: 6; E[dlogW] 14.98 bp/day)
6. [judge] candidates_created.24h = 6063 (target 195312) -- JUDGING_THROUGHPUT.json 27 min old; floor 100k/day +25%/wk from 11-26 (repair tried: Claude fix runs: 1; E[dlogW] 14.52 bp/day)
7. [judge] judge.first_verdicts_24h = 15668 (target 100000) -- 100k floor (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.64 bp/day)
8. [judge] judge.first_verdicts_per_day_vs_100k = {"24h": 15668, "1h_x24": 42840, "before_24h": 473, "before_at": "2026-12-04T22:40Z", "pct_of_target": 15.67, "ladder": [  -- JUDGING_THROUGHPUT.json 27 min old; flat 100k target (zuck 2026-12-04) (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.64 bp/day)
9. [judge] judge.build_core_utilisation = 0.1495 (target 0.95) -- share of the last 24 h a build wave was running (repair tried: watchdog restarts exhausted or not applicable; E[dlogW] 12.63 bp/day)
10. [risk] DEEPENING_MEMORY_GUARD.json 81.2 h old against a learned 171-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 12.49 bp/day)

Scoreboard: 988/1738 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, core.legs_overdue, core.max_lag_vs_cadence, coverage_map.cells_ok
