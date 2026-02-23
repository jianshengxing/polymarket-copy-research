# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:31:39.171555+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1200 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 19 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

## Configuration

- Time window: 90 days
- Rank range: 1101 - 1200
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
| 1 | 0x14f66f7e5ca69e756c | 8.0 | 35 | CUSTOM | 17038.12 | 0.00 | 0.0% | 17038.1213 |
| 2 | 0x095dcfb123a4bc035e | 54.0 | 194 | CUSTOM | 3.50 | 0.48 | 0.0% | 2.3692 |
| 3 | 0x490e807c5a431752be | 88.0 | 102 | CUSTOM | 314.04 | 153.56 | 15.4% | 2.0318 |
| 4 | 0x6ce22b6a995836c098 | 16.0 | 713 | CUSTOM | 154.18 | 99.24 | 9.9% | 1.5381 |
| 5 | 0x4fa84c759429e1e976 | 57.0 | 613 | CUSTOM | 51.73 | 61.47 | 6.1% | 0.8280 |
| 6 | 0x0914c946a8e2843113 | 32.0 | 115 | CUSTOM | 150.83 | 191.61 | 19.2% | 0.7831 |
| 7 | 0xd362566464efa05a15 | 81.0 | 19 | CUSTOM | 5.39 | 6.96 | 0.7% | 0.6770 |
| 8 | 0x6828e04b468e17d92f | 87.0 | 129 | CUSTOM | 30.41 | 47.24 | 4.7% | 0.6304 |
| 9 | 0x1da35a47ce2aae3572 | 29.0 | 12 | CUSTOM | 23.97 | 40.98 | 4.1% | 0.5711 |
| 10 | 0x54b7db855206df0c7c | 21.0 | 30 | CUSTOM | 6.27 | 46.38 | 4.6% | 0.1324 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 1482.83 USDC
- **Average Max DD**: 7.1%

### Top Candidate
- **Label**: 0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4
- **Score**: 17038.1213
- **Final PnL**: 17038.12 USDC
- **Max Drawdown**: 0.00 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x14f66f7e5ca69e756cac1bfd4c7c8ac3a7fd15c4**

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
