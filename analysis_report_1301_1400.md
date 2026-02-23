# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:38:56.991273+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1400 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 23 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 9 |

---

## Configuration

- Time window: 90 days
- Rank range: 1301 - 1400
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
| 1 | 0xb8c4482802bbc92569 | 38.0 | 238 | CUSTOM | 723.85 | 25.57 | 2.6% | 27.2389 |
| 2 | 0x8c90bff94b638a64c0 | 9.0 | 24 | CUSTOM | 2.59 | 0.40 | 0.0% | 1.8435 |
| 3 | 0x834191a479261b32e5 | 13.0 | 31 | CUSTOM | 6.41 | 2.90 | 0.3% | 1.6430 |
| 4 | 0x6e2c3937e6dd094a3a | 91.0 | 180 | CUSTOM | 2.34 | 1.48 | 0.1% | 0.9421 |
| 5 | 0x91784d82fbe4543459 | 73.0 | 134 | CUSTOM | 45.09 | 65.63 | 6.6% | 0.6767 |
| 6 | 0xdd9c961288a0320980 | 33.0 | 153 | CUSTOM | 156.91 | 269.81 | 27.0% | 0.5794 |
| 7 | 0x730a0ececde4c8fe58 | 28.0 | 13 | CUSTOM | 4.63 | 10.71 | 1.1% | 0.3952 |
| 8 | 0xfe175c90c415239297 | 23.0 | 25 | CUSTOM | 7.52 | 21.96 | 2.2% | 0.3275 |
| 9 | 0x64e93f87d8a0c1b2cd | 80.0 | 101 | CUSTOM | 50.20 | 246.47 | 24.6% | 0.2028 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 9
- **Profitable**: 9 (100%)
- **Average PnL**: 111.06 USDC
- **Average Max DD**: 7.2%

### Top Candidate
- **Label**: 0xb8c4482802bbc9256926cde54b3daa03ee8e7385
- **Score**: 27.2389
- **Final PnL**: 723.85 USDC
- **Max Drawdown**: 25.57 USDC (2.6%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xb8c4482802bbc9256926cde54b3daa03ee8e7385**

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
