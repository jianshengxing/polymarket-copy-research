# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:32:38.332721+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 3000 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 18 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 7 |

---

## Configuration

- Time window: 90 days
- Rank range: 2901 - 3000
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
| 1 | 0xbc424b430ce59a8512 | 36.0 | 999 | CUSTOM | 4.07 | 2.64 | 0.3% | 1.1195 |
| 2 | 0x5028d34cd2691f6425 | 82.0 | 11 | CUSTOM | 56.05 | 67.21 | 6.7% | 0.8216 |
| 3 | 0xa486f1e84d08b35696 | 67.0 | 70 | CUSTOM | 0.77 | 0.03 | 0.0% | 0.7517 |
| 4 | 0xc4d5a24a240ec9f526 | 14.0 | 42 | CUSTOM | 152.04 | 248.07 | 24.8% | 0.6104 |
| 5 | 0x39d0f1dca6fb7e5514 | 84.0 | 87 | CUSTOM | 78.20 | 163.89 | 16.4% | 0.4743 |
| 6 | 0x6a18cd9bd3d865706d | 60.0 | 413 | CUSTOM | 0.02 | 0.00 | 0.0% | 0.0244 |
| 7 | 0x64ea98c92b2914ce57 | 6.0 | 36 | CUSTOM | 0.00 | 0.00 | 0.0% | 0.0000 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 7
- **Profitable**: 7 (100%)
- **Average PnL**: 41.59 USDC
- **Average Max DD**: 6.9%

### Top Candidate
- **Label**: 0xbc424b430ce59a85122620f99b1603ea1d51856a
- **Score**: 1.1195
- **Final PnL**: 4.07 USDC
- **Max Drawdown**: 2.64 USDC (0.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xbc424b430ce59a85122620f99b1603ea1d51856a**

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
