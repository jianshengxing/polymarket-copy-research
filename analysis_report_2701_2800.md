# Polymarket Copy-Trading Analysis Report

**Generated**: 2026-02-21T12:25:49.454594+00:00

---

## Summary

| Stage | Count |
|-------|-------|
| Leaderboard fetched | 2800 |
| Biggest winners fetched | 100 |
| Traders built | 99 |
| Traders analyzed | 99 |
| Candidates filtered | 27 |
| Skipped (bad metrics) | 0 |
| Backtested signals | 17 |

---

## Configuration

- Time window: 90 days
- Rank range: 2701 - 2800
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
| 1 | 0xaabb9635b907c0ab34 | 49.0 | 74 | CUSTOM | 21.94 | 2.75 | 0.3% | 5.8470 |
| 2 | 0xb17edd2dd1a681526b | 83.0 | 64 | CUSTOM | 18.32 | 2.68 | 0.3% | 4.9731 |
| 3 | 0x5d9b07590128b7d908 | 10.0 | 104 | CUSTOM | 10.20 | 1.81 | 0.2% | 3.6281 |
| 4 | 0xc474391055a051ec38 | 40.0 | 100 | CUSTOM | 32.36 | 8.30 | 0.8% | 3.4804 |
| 5 | 0xcae693bcf9696a2ebf | 61.0 | 241 | CUSTOM | 291.97 | 90.72 | 9.1% | 3.1833 |
| 6 | 0x05b21f43e056cdf3f2 | 18.0 | 580 | CUSTOM | 400.41 | 158.78 | 15.9% | 2.5060 |
| 7 | 0xe351902b4f34a31637 | 48.0 | 82 | CUSTOM | 6.81 | 1.88 | 0.2% | 2.3602 |
| 8 | 0xac9b386454ed02ef20 | 79.0 | 186 | CUSTOM | 188.70 | 217.59 | 21.8% | 0.8632 |
| 9 | 0x9def9524630e31ff90 | 85.0 | 380 | CUSTOM | 60.41 | 76.96 | 7.7% | 0.7748 |
| 10 | 0xeab61f1c7168138db3 | 75.0 | 14 | CUSTOM | 19.96 | 26.14 | 2.6% | 0.7355 |

---

## Interpretation

### Summary Statistics
- **Total signals**: 17
- **Profitable**: 17 (100%)
- **Average PnL**: 65.59 USDC
- **Average Max DD**: 5.7%

### Top Candidate
- **Label**: 0xaabb9635b907c0ab34e6c6e4000481dac1245554
- **Score**: 5.8470
- **Final PnL**: 21.94 USDC
- **Max Drawdown**: 2.75 USDC (0.3%)
- **Copy Settings**: 1.0% copy, max_order=1000.0

### Recommendations
- ✓ Top candidate shows positive expected returns
- ✓ Recommended for copy-trading: **0xaabb9635b907c0ab34e6c6e4000481dac1245554**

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
