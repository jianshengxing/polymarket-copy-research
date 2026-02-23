# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T11:42:40.396619+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 1500 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 24 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 13 |

---

## Configuration

- Time window: 90 days
- Rank range: 1401 - 1500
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
| 1 | 0xaec0bf01dbdb9e874b | 58.0 | 26 | CUSTOM | 208.75 | 30.31 | 3.0% | 6.6677 |
| 2 | 0x9055a9e36aa73274e3 | 89.0 | 424 | CUSTOM | 4.32 | 0.70 | 0.1% | 2.5459 |
| 3 | 0x227e059f849e9e5931 | 91.0 | 70 | CUSTOM | 6.78 | 3.77 | 0.4% | 1.4209 |
| 4 | 0xa196c85c5c152cd9b0 | 64.0 | 202 | CUSTOM | 150.09 | 139.64 | 14.0% | 1.0672 |
| 5 | 0xcdb1f1ef8213c06911 | 50.0 | 62 | CUSTOM | 89.46 | 97.48 | 9.7% | 0.9084 |
| 6 | 0xf397068fa02ee20639 | 88.0 | 115 | CUSTOM | 12.76 | 16.88 | 1.7% | 0.7134 |
| 7 | 0x133ba4d001ae339bfb | 22.0 | 181 | CUSTOM | 21.44 | 38.00 | 3.8% | 0.5498 |
| 8 | 0x778c63fc87f9f38606 | 13.0 | 50 | CUSTOM | 1.87 | 3.09 | 0.3% | 0.4567 |
| 9 | 0xab57cc188d8b0e3938 | 30.0 | 502 | CUSTOM | 3.10 | 15.04 | 1.5% | 0.1934 |
| 10 | 0x01ed5c64d1d8905afd | 19.0 | 102 | CUSTOM | 0.08 | 0.13 | 0.0% | 0.0748 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 13
- **Profitable**: 13 (100%)
- **Average PnL**: 39.03 USDC
- **Average Max DD**: 4.9%

### Top Candidate
- **Label**: 0xaec0bf01dbdb9e874ba26afad77c42386c885a19
- **Score**: 6.6677
- **Final PnL**: 208.75 USDC
- **Max Drawdown**: 30.31 USDC (3.0%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xaec0bf01dbdb9e874ba26afad77c42386c885a19**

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
