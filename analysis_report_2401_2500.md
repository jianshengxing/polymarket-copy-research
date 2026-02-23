# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:17:21.448798+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2500 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 22 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

## Configuration

- Time window: 90 days
- Rank range: 2401 - 2500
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
| 1 | 0xbdde4a18c01db2488b | 31.0 | 947 | CUSTOM | 145.79 | 24.34 | 2.4% | 5.7526 |
| 2 | 0xb03b826a4fc9893b35 | 80.0 | 197 | CUSTOM | 18.36 | 5.38 | 0.5% | 2.8768 |
| 3 | 0x3f1080f86e86242067 | 13.0 | 250 | CUSTOM | 223.98 | 77.08 | 7.7% | 2.8687 |
| 4 | 0x77bcf759a5bbbf604a | 15.0 | 18 | CUSTOM | 63.97 | 38.11 | 3.8% | 1.6356 |
| 5 | 0x0d42cc5ff0526fbb8f | 78.0 | 12 | CUSTOM | 71.01 | 45.76 | 4.6% | 1.5186 |
| 6 | 0xe25c28438f4f51bf12 | 37.0 | 17 | CUSTOM | 7.00 | 3.93 | 0.4% | 1.4189 |
| 7 | 0x9dfe2f73d3c988a9d6 | 58.0 | 200 | CUSTOM | 38.67 | 35.48 | 3.5% | 1.0598 |
| 8 | 0x2c3928af89565c352a | 74.0 | 134 | CUSTOM | 60.36 | 63.67 | 6.4% | 0.9335 |
| 9 | 0x80ab6ab7646efb3836 | 20.0 | 148 | CUSTOM | 2.22 | 1.63 | 0.2% | 0.8445 |
| 10 | 0xe3282069bf386acedf | 76.0 | 14 | CUSTOM | 7.69 | 10.53 | 1.1% | 0.6668 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 53.59 USDC
- **Average Max DD**: 2.7%

### Top Candidate
- **Label**: 0xbdde4a18c01db2488b36adaf2abcd870b449c019
- **Score**: 5.7526
- **Final PnL**: 145.79 USDC
- **Max Drawdown**: 24.34 USDC (2.4%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xbdde4a18c01db2488b36adaf2abcd870b449c019**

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
