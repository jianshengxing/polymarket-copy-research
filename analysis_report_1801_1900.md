# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:56:55.419517+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1900 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 8 |

---

## Configuration

- Time window: 90 days
- Rank range: 1801 - 1900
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
| 1 | 0xd399ba186f89721f79 | 29.0 | 33 | CUSTOM | 816.55 | 228.64 | 22.9% | 3.5558 |
| 2 | 0xfe8c8c7f7b92011552 | 44.0 | 14 | CUSTOM | 12.66 | 5.95 | 0.6% | 1.8229 |
| 3 | 0x122cdd9db64fd8dc3e | 58.0 | 122 | CUSTOM | 9.94 | 8.40 | 0.8% | 1.0584 |
| 4 | 0x2615e0c5096bd078b2 | 57.0 | 120 | CUSTOM | 38.62 | 67.59 | 6.8% | 0.5630 |
| 5 | 0x11e829d2a19e7ade93 | 67.0 | 327 | CUSTOM | 102.64 | 289.50 | 29.0% | 0.3533 |
| 6 | 0xbdd474c1268840cf22 | 15.0 | 876 | CUSTOM | 39.38 | 151.67 | 15.2% | 0.2580 |
| 7 | 0x926df8dd0519e74086 | 72.0 | 500 | CUSTOM | 10.81 | 55.88 | 5.6% | 0.1901 |
| 8 | 0xd7eee5e918dc59fa32 | 69.0 | 127 | CUSTOM | 14.88 | 260.67 | 26.1% | 0.0569 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 8
- **Profitable**: 8 (100%)
- **Average PnL**: 130.69 USDC
- **Average Max DD**: 13.4%

### Top Candidate
- **Label**: 0xd399ba186f89721f79e0a72bfa6c9babd2e13f46
- **Score**: 3.5558
- **Final PnL**: 816.55 USDC
- **Max Drawdown**: 228.64 USDC (22.9%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xd399ba186f89721f79e0a72bfa6c9babd2e13f46**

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
