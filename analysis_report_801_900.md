# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:20:45.688011+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 900 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 20 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 4 |

---

## Configuration

- Time window: 90 days
- Rank range: 801 - 900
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
| 1 | 0xb3f15cc1478d529862 | 48.0 | 152 | CUSTOM | 4.93 | 1.10 | 0.1% | 2.3484 |
| 2 | 0x7131cb618fb195c70e | 46.0 | 570 | CUSTOM | 50.67 | 29.26 | 2.9% | 1.6744 |
| 3 | 0xf7f262d5eda465453c | 27.0 | 25 | CUSTOM | 1.90 | 1.60 | 0.2% | 0.7289 |
| 4 | 0x7c592216c70d0384c9 | 55.0 | 601 | CUSTOM | 0.03 | 2.19 | 0.2% | 0.0100 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 4
- **Profitable**: 4 (100%)
- **Average PnL**: 14.38 USDC
- **Average Max DD**: 0.9%

### Top Candidate
- **Label**: 0xb3f15cc1478d529862282c40c1e91399724dbdc6
- **Score**: 2.3484
- **Final PnL**: 4.93 USDC
- **Max Drawdown**: 1.10 USDC (0.1%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xb3f15cc1478d529862282c40c1e91399724dbdc6**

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
