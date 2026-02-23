# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:53:30.452287+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1800 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 21 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 11 |

---

## Configuration

- Time window: 90 days
- Rank range: 1701 - 1800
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
| 1 | 0x89f36b420349ea3e89 | 8.0 | 24 | CUSTOM | 386.92 | 30.77 | 3.1% | 12.1770 |
| 2 | 0xe103707480b4f1625b | 23.0 | 205 | CUSTOM | 149.49 | 108.23 | 10.8% | 1.3687 |
| 3 | 0xb6ce76828a51b382f7 | 24.0 | 111 | CUSTOM | 149.69 | 115.60 | 11.6% | 1.2838 |
| 4 | 0xce71bed9dd1418abc3 | 49.0 | 369 | CUSTOM | 43.02 | 53.53 | 5.4% | 0.7889 |
| 5 | 0x43440ab002eaac9fed | 78.0 | 70 | CUSTOM | 37.20 | 49.65 | 5.0% | 0.7345 |
| 6 | 0x1e524ff2123d380a69 | 81.0 | 16 | CUSTOM | 75.05 | 119.34 | 11.9% | 0.6237 |
| 7 | 0x94fb389d0f9d3686b3 | 46.0 | 24 | CUSTOM | 33.39 | 67.10 | 6.7% | 0.4903 |
| 8 | 0x39d3079f0f0725dcf3 | 6.0 | 781 | CUSTOM | 9.71 | 21.54 | 2.2% | 0.4309 |
| 9 | 0x766e6a0a9c36e603dd | 6.0 | 536 | CUSTOM | 0.91 | 1.93 | 0.2% | 0.3110 |
| 10 | 0x2d4c729299e6e261bd | 91.0 | 1000 | CUSTOM | 6.49 | 90.78 | 9.1% | 0.0707 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 11
- **Profitable**: 11 (100%)
- **Average PnL**: 81.08 USDC
- **Average Max DD**: 6.0%

### Top Candidate
- **Label**: 0x89f36b420349ea3e898108d09f1e39d1a78ddfff
- **Score**: 12.1770
- **Final PnL**: 386.92 USDC
- **Max Drawdown**: 30.77 USDC (3.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x89f36b420349ea3e898108d09f1e39d1a78ddfff**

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
