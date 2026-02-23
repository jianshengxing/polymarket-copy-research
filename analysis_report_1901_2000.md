# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:00:04.346982+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2000 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 25 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 15 |

---

## Configuration

- Time window: 90 days
- Rank range: 1901 - 2000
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
| 1 | 0xed61f86bb5298d2f27 | 66.0 | 48 | CUSTOM | 1114.39 | 34.02 | 3.4% | 31.8206 |
| 2 | 0x1ae508085f4db4c941 | 13.0 | 933 | CUSTOM | 164.23 | 22.48 | 2.2% | 6.9936 |
| 3 | 0xd0cd69f841fa8c3518 | 55.0 | 14 | CUSTOM | 59.55 | 9.44 | 0.9% | 5.7058 |
| 4 | 0x94eb0ee9ff35f5b14f | 61.0 | 430 | CUSTOM | 18.63 | 4.40 | 0.4% | 3.4495 |
| 5 | 0x58f8f1138be2192696 | 82.0 | 257 | CUSTOM | 32.74 | 8.64 | 0.9% | 3.3965 |
| 6 | 0x7a496671c81b436111 | 8.0 | 31 | CUSTOM | 112.33 | 104.89 | 10.5% | 1.0608 |
| 7 | 0x5388bc8cb72eb19a3b | 27.0 | 153 | CUSTOM | 94.92 | 92.50 | 9.3% | 1.0152 |
| 8 | 0x6e8f80ca0cddb8d3f2 | 47.0 | 248 | CUSTOM | 2.53 | 1.55 | 0.2% | 0.9908 |
| 9 | 0xfe9658e910d956a3fe | 17.0 | 262 | CUSTOM | 7.57 | 7.27 | 0.7% | 0.9154 |
| 10 | 0xfd5294de1d526489fe | 7.0 | 30 | CUSTOM | 1.23 | 1.00 | 0.1% | 0.6162 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 15
- **Profitable**: 15 (100%)
- **Average PnL**: 113.73 USDC
- **Average Max DD**: 3.7%

### Top Candidate
- **Label**: 0xed61f86bb5298d2f27c21c433ce58d80b88a9aa3
- **Score**: 31.8206
- **Final PnL**: 1114.39 USDC
- **Max Drawdown**: 34.02 USDC (3.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xed61f86bb5298d2f27c21c433ce58d80b88a9aa3**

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
