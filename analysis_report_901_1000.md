# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:24:25.430777+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1000 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 9 |

---

## Configuration

- Time window: 90 days
- Rank range: 901 - 1000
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
| 1 | 0xb082f3c9148a62fe84 | 10.0 | 49 | CUSTOM | 60.18 | 0.87 | 0.1% | 32.2373 |
| 2 | 0x9abd2a42cadb471056 | 26.0 | 30 | CUSTOM | 58.69 | 25.51 | 2.6% | 2.2138 |
| 3 | 0xc1b399b26020a4f689 | 73.0 | 106 | CUSTOM | 196.13 | 131.26 | 13.1% | 1.4829 |
| 4 | 0x2ea3aca6b432f8b42a | 28.0 | 149 | CUSTOM | 77.52 | 57.03 | 5.7% | 1.3359 |
| 5 | 0x0b644e443a404159a7 | 31.0 | 595 | CUSTOM | 3.04 | 2.34 | 0.2% | 0.9098 |
| 6 | 0x71edffd0d70a1da823 | 50.0 | 280 | CUSTOM | 48.60 | 77.72 | 7.8% | 0.6173 |
| 7 | 0xceae15533f441b2968 | 5.0 | 35 | CUSTOM | 7.36 | 56.39 | 5.6% | 0.1282 |
| 8 | 0x843a6da3886cf88943 | 18.0 | 486 | CUSTOM | 0.26 | 7.45 | 0.7% | 0.0310 |
| 9 | 0xdb32d3d83ec2638be5 | 9.0 | 38 | CUSTOM | 6.96 | 275.69 | 27.6% | 0.0251 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 9
- **Profitable**: 9 (100%)
- **Average PnL**: 50.97 USDC
- **Average Max DD**: 7.0%

### Top Candidate
- **Label**: 0xb082f3c9148a62fe848f800687de23dce978f55e
- **Score**: 32.2373
- **Final PnL**: 60.18 USDC
- **Max Drawdown**: 0.87 USDC (0.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xb082f3c9148a62fe848f800687de23dce978f55e**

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
