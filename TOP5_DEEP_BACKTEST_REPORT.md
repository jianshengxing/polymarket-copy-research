# Top 5 Polymarket Candidate Deep Backtest Report

**Generated At**: 2026-02-26 22:43 UTC
**Method**: realized_pnl primary ranking + drawdown and anomaly penalty

## Top 5 Candidates

| Composite Rank | Realized Rank | User | Realized PnL | Final PnL | Max DD% | Anomalies | Trades | Markets |
|----------------|---------------|------|--------------|-----------|---------|-----------|--------|---------|
| 1 | 1 | `0xb077e7482c6bea18f75e33bf823cbbe59cda8fe8` | 2440.13 | 2642.40 | 1.62% | 10 | 1420 | 605 |
| 2 | 2 | `0xef2684030d14a67c2a30a3e4fc00eed7a99505ba` | 864.25 | 979.21 | 14.70% | 4 | 2608 | 470 |
| 3 | 4 | `0xb8c4482802bbc9256926cde54b3daa03ee8e7385` | 616.78 | 720.58 | 2.56% | 0 | 635 | 319 |
| 4 | 7 | `0x683ab46bc8f3d5548d63bf9210d5ab4e2fb2274e` | 467.86 | 572.13 | 7.95% | 4 | 952 | 317 |
| 5 | 8 | `0x80cfde69b422804c9776e9526891aa48d174427d` | 460.02 | 726.33 | 6.04% | 5 | 1231 | 745 |

## Candidate Notes

### Rank 1: `0xb077e7482c6bea18f75e33bf823cbbe59cda8fe8`
- Realized PnL: 2440.13 USDC
- Final PnL: 2642.40 USDC
- Max DD: 1.62%
- Trades/Markets: 1420 / 605
- Active days: 70
- Anomaly count: 10 (tags: 10 from detailed review)
- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500

### Rank 2: `0xef2684030d14a67c2a30a3e4fc00eed7a99505ba`
- Realized PnL: 864.25 USDC
- Final PnL: 979.21 USDC
- Max DD: 14.70%
- Trades/Markets: 2608 / 470
- Active days: 64
- Anomaly count: 4 (tags: 4 from detailed review)
- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500

### Rank 4: `0xb8c4482802bbc9256926cde54b3daa03ee8e7385`
- Realized PnL: 616.78 USDC
- Final PnL: 720.58 USDC
- Max DD: 2.56%
- Trades/Markets: 635 / 319
- Active days: 37
- Anomaly count: 0 (tags: 0 from detailed review)
- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500

### Rank 7: `0x683ab46bc8f3d5548d63bf9210d5ab4e2fb2274e`
- Realized PnL: 467.86 USDC
- Final PnL: 572.13 USDC
- Max DD: 7.95%
- Trades/Markets: 952 / 317
- Active days: 53
- Anomaly count: 4 (tags: 4 from detailed review)
- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500

### Rank 8: `0x80cfde69b422804c9776e9526891aa48d174427d`
- Realized PnL: 460.02 USDC
- Final PnL: 726.33 USDC
- Max DD: 6.04%
- Trades/Markets: 1231 / 745
- Active days: 84
- Anomaly count: 5 (tags: 5 from detailed review)
- Suggested copy settings: copy_pct=1%, max_order=1000, max_market=100, max_total=500

## Risk Notes

1. txId fields are missing from API responses, so on-chain validation remains partial.
2. Final PnL includes unrealized components and can move with market prices.
3. Some candidates show alternating buy/sell patterns and need trade-level review.
4. High market count may indicate behavior less suitable for direct copy-trading.

## Data Sources

- `signals_ranked_realized_primary.csv`
- `FINAL_RECOMMENDATIONS.csv`
- `detailed_review_top30.json`
