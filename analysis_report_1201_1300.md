# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:34:34.668668+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1300 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 25 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 13 |

---

## Configuration

- Time window: 90 days
- Rank range: 1201 - 1300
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
| 1 | 0x5ba61105b276b4e793 | 85.0 | 285 | CUSTOM | 379.28 | 2.80 | 0.3% | 99.8118 |
| 2 | 0xcc8f0e3bd33b98eb19 | 31.0 | 662 | CUSTOM | 23.22 | 0.00 | 0.0% | 23.1971 |
| 3 | 0x9a7f417c09c2d14f7b | 14.0 | 661 | CUSTOM | 126.77 | 7.60 | 0.8% | 14.7338 |
| 4 | 0x62764005c3f58450d2 | 32.0 | 473 | CUSTOM | 97.72 | 6.12 | 0.6% | 13.7250 |
| 5 | 0x2dc19b37c4e3aa62a7 | 51.0 | 361 | CUSTOM | 10.22 | 0.48 | 0.0% | 6.9224 |
| 6 | 0x3eebc6525e6f9e3d87 | 62.0 | 719 | CUSTOM | 291.98 | 56.37 | 5.6% | 5.0893 |
| 7 | 0x41b7ebfa4948c4201d | 53.0 | 731 | CUSTOM | 30.84 | 10.15 | 1.0% | 2.7664 |
| 8 | 0x9a6e69c9b012030c66 | 58.0 | 150 | CUSTOM | 10.63 | 6.55 | 0.7% | 1.4085 |
| 9 | 0x3e73934b881659aa25 | 86.0 | 77 | CUSTOM | 18.02 | 20.31 | 2.0% | 0.8454 |
| 10 | 0x4c2da46b289847e3e8 | 78.0 | 77 | CUSTOM | 99.73 | 226.65 | 22.7% | 0.4381 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 13
- **Profitable**: 13 (100%)
- **Average PnL**: 86.31 USDC
- **Average Max DD**: 5.0%

### Top Candidate
- **Label**: 0x5ba61105b276b4e793d0b5a5d773b78186720f07
- **Score**: 99.8118
- **Final PnL**: 379.28 USDC
- **Max Drawdown**: 2.80 USDC (0.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x5ba61105b276b4e793d0b5a5d773b78186720f07**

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
