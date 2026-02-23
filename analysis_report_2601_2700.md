# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:23:05.850940+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2700 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 24 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 12 |

---

## Configuration

- Time window: 90 days
- Rank range: 2601 - 2700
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
| 1 | 0xd19ff177153ca8972f | 23.0 | 34 | CUSTOM | 74.95 | 0.26 | 0.0% | 59.2844 |
| 2 | 0xd5ece8e58bce60807c | 27.0 | 925 | CUSTOM | 45.80 | 17.31 | 1.7% | 2.5017 |
| 3 | 0xede5029f33e5343f7c | 68.0 | 29 | CUSTOM | 114.84 | 52.43 | 5.2% | 2.1492 |
| 4 | 0x433a9fdc6421e64e53 | 22.0 | 20 | CUSTOM | 3.18 | 0.60 | 0.1% | 1.9845 |
| 5 | 0x3db7b6f6cf93d32c3c | 45.0 | 40 | CUSTOM | 117.04 | 140.48 | 14.0% | 0.8272 |
| 6 | 0x6b17d237e6b7f74ce8 | 77.0 | 16 | CUSTOM | 50.11 | 70.88 | 7.1% | 0.6971 |
| 7 | 0xeae71b3df17b5c45e6 | 43.0 | 156 | CUSTOM | 3.76 | 5.21 | 0.5% | 0.6054 |
| 8 | 0x27f2499f59b59a22bc | 30.0 | 415 | CUSTOM | 14.36 | 23.91 | 2.4% | 0.5764 |
| 9 | 0xf16dd3586eb9ca2b00 | 82.0 | 12 | CUSTOM | 13.88 | 46.85 | 4.7% | 0.2902 |
| 10 | 0x6bae0280fdc1b1e99a | 7.0 | 46 | CUSTOM | 0.00 | 0.00 | 0.0% | 0.0000 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 12
- **Profitable**: 12 (100%)
- **Average PnL**: 36.49 USDC
- **Average Max DD**: 3.0%

### Top Candidate
- **Label**: 0xd19ff177153ca8972fb1ceb02b0a553c3d12c21f
- **Score**: 59.2844
- **Final PnL**: 74.95 USDC
- **Max Drawdown**: 0.26 USDC (0.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xd19ff177153ca8972fb1ceb02b0a553c3d12c21f**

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
