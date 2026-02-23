# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:20:00.882828+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2600 |
| Biggest winners fetched | 100 |
| Traders built | 100 |
| Traders analyzed | 100 |
| Candidates filtered | 21 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 11 |

---

## Configuration

- Time window: 90 days
- Rank range: 2501 - 2600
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
| 1 | 0x95b8852c39a5924e29 | 72.0 | 320 | CUSTOM | 1184.45 | 143.39 | 14.3% | 8.2032 |
| 2 | 0xb04a3c14f306a14848 | 21.0 | 118 | CUSTOM | 10.05 | 1.19 | 0.1% | 4.5876 |
| 3 | 0xbe89905ca9a689f512 | 68.0 | 265 | CUSTOM | 31.67 | 7.25 | 0.7% | 3.8377 |
| 4 | 0x38cc1d1f95d1203932 | 90.0 | 399 | CUSTOM | 11.56 | 2.19 | 0.2% | 3.6282 |
| 5 | 0xcf006e28309313be21 | 81.0 | 16 | CUSTOM | 27.46 | 139.85 | 14.0% | 0.1949 |
| 6 | 0x28b255ed9747765be4 | 16.0 | 150 | CUSTOM | 0.34 | 1.64 | 0.2% | 0.1304 |
| 7 | 0x1ae161110f1c318f93 | 18.0 | 11 | CUSTOM | 6.82 | 77.49 | 7.7% | 0.0869 |
| 8 | 0xd64e1a97d46f2ba860 | 8.0 | 112 | CUSTOM | 2.35 | 30.88 | 3.1% | 0.0738 |
| 9 | 0xe1b1710550fb8734c6 | 17.0 | 88 | CUSTOM | 0.05 | 0.00 | 0.0% | 0.0494 |
| 10 | 0x56362414456a4e5e5f | 7.0 | 46 | CUSTOM | 0.00 | 0.00 | 0.0% | 0.0000 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 11
- **Profitable**: 11 (100%)
- **Average PnL**: 115.89 USDC
- **Average Max DD**: 3.7%

### Top Candidate
- **Label**: 0x95b8852c39a5924e2986e1f49ecb9335cb1d47c9
- **Score**: 8.2032
- **Final PnL**: 1184.45 USDC
- **Max Drawdown**: 143.39 USDC (14.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0x95b8852c39a5924e2986e1f49ecb9335cb1d47c9**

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
