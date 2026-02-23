# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:06:59.103903+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2200 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 15 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 7 |

---

## Configuration

- Time window: 90 days
- Rank range: 2101 - 2200
- Min trades required: 20
- Min days active: 5.0
- Median size range: 10.0 - 1000.0 USDC
- Max open PnL threshold: -5000.0
- Max drawdown threshold: 30%
- Min copied trades: 10

### Backtest Parameters (Custom)
- Copy percentage: 1.0%
- Max order size: 1000.0 USDC
- Max market exposure: 100.0 USDC
- Max total exposure: 500.0 USDC

---

## Top Copy-Trading Signals

Ranked by PnL / (1 + max_drawdown) score:

| Rank | Label | Days | Median | Template | PnL | Max DD | DD% | Score |
|------|-------|------|--------|----------|-----|--------|-----|-------|
| 1 | 0xcbeb30abf7ba56e928 | 34.0 | 109 | CUSTOM | 9.01 | 0.03 | 0.0% | 8.7581 |
| 2 | 0x683ab46bc8f3d5548d | 52.0 | 192 | CUSTOM | 572.13 | 79.49 | 7.9% | 7.1082 |
| 3 | 0xdaad6f960d507dba14 | 13.0 | 411 | CUSTOM | 101.94 | 14.27 | 1.4% | 6.6756 |
| 4 | 0x6f9a40590043df51d9 | 16.0 | 656 | CUSTOM | 59.91 | 51.93 | 5.2% | 1.1319 |
| 5 | 0xe40362b6d2c1eb1134 | 30.0 | 318 | CUSTOM | 7.91 | 6.03 | 0.6% | 1.1259 |
| 6 | 0x85d57ae07c1c0cae93 | 87.0 | 15 | CUSTOM | 60.46 | 58.93 | 5.9% | 1.0089 |
| 7 | 0xd6a8f78e03f156228f | 81.0 | 16 | CUSTOM | 25.26 | 109.42 | 10.9% | 0.2288 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 7
- **Profitable**: 7 (100%)
- **Average PnL**: 119.52 USDC
- **Average Max DD**: 4.6%

### Top Candidate
- **Label**: 0xcbeb30abf7ba56e9280aaf74c6f57a174a1ce6e0
- **Score**: 8.7581
- **Final PnL**: 9.01 USDC
- **Max Drawdown**: 0.03 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xcbeb30abf7ba56e9280aaf74c6f57a174a1ce6e0**

---

## Output Files

- `trader_summary.csv` - Per-trader behavior analysis
- `traders_candidates.json` - Filtered candidate traders
- `skipped_traders.csv` - Traders skipped due to bad metrics
- `signals_ranked.csv` - Ranked backtest results with PnL/drawdown
- `analysis_report.md` - This report

---

## Next Steps

1. Review top signals in `signals_ranked.csv`
2. Check skipped traders in `skipped_traders.csv` if filtering seems too strict
3. For specific traders, run custom backtests with different parameters:
   ```bash
   python -m src.copy_backtest --user 0xADDRESS --days 30 --copy-pct 10 --max-order 100
   ```
