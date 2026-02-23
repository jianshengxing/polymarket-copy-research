# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:13:24.508453+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2400 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 23 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 10 |

---

## Configuration

- Time window: 90 days
- Rank range: 2301 - 2400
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
| 1 | 0xe9cf1a43a1c2091b99 | 15.0 | 106 | CUSTOM | 27.33 | 3.22 | 0.3% | 6.4704 |
| 2 | 0xf0f6b5ac824ea202d3 | 90.0 | 87 | CUSTOM | 281.08 | 54.58 | 5.5% | 5.0571 |
| 3 | 0xd2b2cd8044cc7a19e1 | 36.0 | 413 | CUSTOM | 27.76 | 16.17 | 1.6% | 1.6167 |
| 4 | 0xe47c17e97547de654a | 17.0 | 409 | CUSTOM | 25.41 | 14.78 | 1.5% | 1.6100 |
| 5 | 0xf55eee2264546a234e | 41.0 | 40 | CUSTOM | 249.34 | 159.87 | 16.0% | 1.5499 |
| 6 | 0x1692b300253f7add51 | 10.0 | 240 | CUSTOM | 273.53 | 190.49 | 19.0% | 1.4285 |
| 7 | 0x801dbe416065cfa8ec | 14.0 | 346 | CUSTOM | 18.72 | 19.78 | 2.0% | 0.9008 |
| 8 | 0xba8dd483ab52bf7fd1 | 81.0 | 15 | CUSTOM | 60.52 | 73.51 | 7.4% | 0.8122 |
| 9 | 0xf0729143cbf9ade467 | 88.0 | 97 | CUSTOM | 62.37 | 217.34 | 21.7% | 0.2857 |
| 10 | 0x0260366a9add43c25d | 77.0 | 1000 | CUSTOM | 17.39 | 260.18 | 26.0% | 0.0666 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 10
- **Profitable**: 10 (100%)
- **Average PnL**: 104.34 USDC
- **Average Max DD**: 10.1%

### Top Candidate
- **Label**: 0xe9cf1a43a1c2091b99d6ec1209e29a05d545dbad
- **Score**: 6.4704
- **Final PnL**: 27.33 USDC
- **Max Drawdown**: 3.22 USDC (0.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xe9cf1a43a1c2091b99d6ec1209e29a05d545dbad**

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
