# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T16:27:31.236562+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 0 |
| Biggest winners fetched | 0 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 21 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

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
| 2 | 0xe103707480b4f1625b | 23.0 | 209 | CUSTOM | 153.41 | 108.23 | 10.8% | 1.4045 |
| 3 | 0xb6ce76828a51b382f7 | 24.0 | 111 | CUSTOM | 149.69 | 115.60 | 11.6% | 1.2838 |
| 4 | 0x43440ab002eaac9fed | 78.0 | 70 | CUSTOM | 37.20 | 49.65 | 5.0% | 0.7345 |
| 5 | 0xce71bed9dd1418abc3 | 49.0 | 373 | CUSTOM | 39.89 | 53.64 | 5.4% | 0.7300 |
| 6 | 0x1e524ff2123d380a69 | 81.0 | 15 | CUSTOM | 76.20 | 119.34 | 11.9% | 0.6332 |
| 7 | 0x39d3079f0f0725dcf3 | 6.0 | 752 | CUSTOM | 12.26 | 21.54 | 2.2% | 0.5440 |
| 8 | 0x94fb389d0f9d3686b3 | 46.0 | 24 | CUSTOM | 33.39 | 67.10 | 6.7% | 0.4903 |
| 9 | 0x766e6a0a9c36e603dd | 6.0 | 536 | CUSTOM | 0.91 | 1.93 | 0.2% | 0.3110 |
| 10 | 0xd46dc94ef201eaf72c | 11.0 | 31 | CUSTOM | 0.00 | 0.00 | 0.0% | 0.0000 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 88.99 USDC
- **Average Max DD**: 5.7%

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
