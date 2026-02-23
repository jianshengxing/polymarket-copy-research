# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:03:53.546487+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2100 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 20 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

---

## Configuration

- Time window: 90 days
- Rank range: 2001 - 2100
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
| 1 | 0x01b4f80f5f77d5b9c9 | 38.0 | 45 | CUSTOM | 130.62 | 3.76 | 0.4% | 27.4427 |
| 2 | 0x81525952f172646a41 | 72.0 | 179 | CUSTOM | 81.24 | 48.08 | 4.8% | 1.6553 |
| 3 | 0x62cf46cd4c3af254dc | 56.0 | 85 | CUSTOM | 355.23 | 234.74 | 23.5% | 1.5069 |
| 4 | 0x391dd6c65880963a94 | 78.0 | 16 | CUSTOM | 36.37 | 27.63 | 2.8% | 1.2705 |
| 5 | 0x00a9b09dbf30771405 | 33.0 | 53 | CUSTOM | 4.31 | 15.19 | 1.5% | 0.2659 |
| 6 | 0x2001e7d9686dfd8064 | 18.0 | 37 | CUSTOM | 23.24 | 97.36 | 9.7% | 0.2363 |
| 7 | 0xee292e8cbca9cf11b3 | 63.0 | 13 | CUSTOM | 0.39 | 0.73 | 0.1% | 0.2229 |
| 8 | 0xc10972c04ce8ad1ac5 | 8.0 | 267 | CUSTOM | 1.30 | 5.47 | 0.5% | 0.2000 |
| 9 | 0x8049e26d7b63fee905 | 16.0 | 133 | CUSTOM | 0.66 | 8.57 | 0.9% | 0.0685 |
| 10 | 0x6cdf7d0067868b6361 | 31.0 | 11 | CUSTOM | 0.02 | 0.01 | 0.0% | 0.0186 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 63.34 USDC
- **Average Max DD**: 4.4%

### Top Candidate
- **Label**: 0x01b4f80f5f77d5b9c9f6bb163ad0f64b1001372e
- **Score**: 27.4427
- **Final PnL**: 130.62 USDC
- **Max Drawdown**: 3.76 USDC (0.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x01b4f80f5f77d5b9c9f6bb163ad0f64b1001372e**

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
