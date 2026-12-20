# GAP DIGEST 2026-12-20T04:37:13+00:00

Top 10 gaps the repair layer could NOT fix (watchdog restarts, swarm successors, coverage auto-fill and evolution all ran first), ranked by expected log-growth (bp/day prior per component x the detector's measured precision). Written hourly by Quant-ComponentSweeper (desks/mt5/research/component_sweeper.py).

1. [risk] box.disk_queue = {"now": 99.0549, "mean_5m": 96.696, "p95_5m": 150.274, "max_1h": 13690.727, "sec_per_xfer_5m": 0.063, "xfers_per_s_5m":  (target <= 4.0 (5-min  -- ALARM: queue 96.696 > 4.0 (repair tried: Claude fix runs: 14; E[dlogW] 24.98 bp/day)
2. [risk] box.trading_reserve = {"cpu_ready_pct_p95": 59.29, "cpu_max_stall_ms_p95": 112.08, "disk_write_fsync_ms_p95": 39.227, "pdh_sec_per_write_ms_p9 (target every bou -- cpu_ready_pct p95 59.29 > 20.0; cpu_max_stall_ms p95 112.08 > 100.0; pdh_sec_per_write_ms p95 312.561 > 50.0; pdh_sec_per_read_ms p95 199.856 > 50.0 (repair tried: Claude fix runs: 5; E[dlogW] 19.98 bp/day)
3. [execution] E8_TRADES.json 7.1 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
4. [execution] E8_TRADES_PUBLIC.json 7.1 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
5. [execution] FTMO_INACTIVITY.json 7.0 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
6. [execution] RELEASE_AUTHORITY.json 7.9 h old against a learned 75-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
7. [execution] cert_net_cache_e8.json 7.6 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
8. [execution] cert_net_cache_ftmo.json 31.0 h old against a learned 60-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
9. [execution] edges_macro_fusion_sweep.json 28.7 h old against a learned 481-min rhythm -- its writer stopped (cadence break) (repair tried: listed BELOW on the scoreboard: the watchdog escalates it to a fix run; E[dlogW] 14.98 bp/day)
10. [judge] box.research_throughput_vs_io = {"now": {"candidates_created_24h": 0, "verdicts_first_terminal_24h": 20533, "source_at": "2026-12-19T21:04:15+00:00"}, " (target -- candidates created per 24 h since the I/O priority split vs the frozen baseline (repair tried: Claude fix runs: 1; E[dlogW] 14.98 bp/day)

Scoreboard: 940/1798 sweeper rows OK; below: component.miners, component.swarm, component.judge, component.allocator, component.execution, component.data, component.risk, swarm.providers_live, judge.tests_24h, judge.compiler_docket_fresh_h, core.legs_overdue, core.max_lag_vs_cadence
