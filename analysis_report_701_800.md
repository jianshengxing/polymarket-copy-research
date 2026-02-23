# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:16:38.180832+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 800 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 18 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 4 |

---

## Configuration

- Time window: 90 days
- Rank range: 701 - 800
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
| 1 | 0xa5f226665f16c421d6 | 36.0 | 164 | CUSTOM | 63.90 | 40.26 | 4.0% | 1.5486 |
| 2 | 0x7821317090705c46e5 | 20.0 | 34 | CUSTOM | 31.83 | 37.41 | 3.7% | 0.8288 |
| 3 | 0x16f027dbaec0e4884e | 17.0 | 48 | CUSTOM | 16.61 | 34.41 | 3.4% | 0.4691 |
| 4 | 0xa24493dd9bebf113a0 | 32.0 | 101 | CUSTOM | 0.91 | 68.18 | 6.8% | 0.0132 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 4
- **Profitable**: 4 (100%)
- **Average PnL**: 28.32 USDC
- **Average Max DD**: 4.5%

### Top Candidate
- **Label**: 0xa5f226665f16c421d612c476516b74904396678e
- **Score**: 1.5486
- **Final PnL**: 63.90 USDC
- **Max Drawdown**: 40.26 USDC (4.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xa5f226665f16c421d612c476516b74904396678e**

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
