#!/usr/bin/env python3
"""
Rank 11 持仓时间分析

计算每个市场的持仓周期（首次买入到最后卖出，或至今若未平仓）
"""

import csv
from datetime import datetime, timedelta

trades_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/review_trades_rank11_0x33a78dd701.csv'

# 按市场收集买卖
market_positions = {}

with open(trades_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        market = row.get('title', 'Unknown')
        side = row.get('side', '')
        ts = int(row.get('timestamp', 0))
        dt = datetime.fromtimestamp(ts)
        size = float(row.get('size', 0))
        tx_hash = row.get('transactionHash', '')
        
        if market not in market_positions:
            market_positions[market] = {
                'first_trade': dt,
                'last_trade': dt,
                'buy_times': [],
                'sell_times': [],
                'total_buy': 0,
                'total_sell': 0
            }
        
        market_positions[market]['last_trade'] = max(market_positions[market]['last_trade'], dt)
        
        if side == 'BUY':
            market_positions[market]['buy_times'].append(dt)
            market_positions[market]['total_buy'] += size
        elif side == 'SELL':
            market_positions[market]['sell_times'].append(dt)
            market_positions[market]['total_sell'] += size

# 分析持仓周期
position_metrics = []
now = datetime.now()

for market, data in market_positions.items():
    first = data['first_trade']
    last = data['last_trade']
    total_duration = (last - first).total_seconds() / 3600  # 小时
    
    # 估算平均持仓时间（买卖对）
    avg_holding = None
    if len(data['buy_times']) > 0 and len(data['sell_times']) > 0:
        # 简单估算：卖出时间 - 最近买入时间
        last_buy = max(data['buy_times'])
        first_sell = min(data['sell_times'])
        if first_sell > last_buy:
            avg_holding = (first_sell - last_buy).total_seconds() / 3600
    
    position_metrics.append({
        'market': market,
        'first_trade': first,
        'last_trade': last,
        'duration_hours': round(total_duration, 2),
        'avg_holding_hours': round(avg_holding, 2) if avg_holding else None,
        'buy_count': len(data['buy_times']),
        'sell_count': len(data['sell_times']),
        'total_volume': data['total_buy'] + data['total_sell']
    })

# 按持仓时间排序（长期）
position_metrics.sort(key=lambda x: x['duration_hours'], reverse=True)

print("🔍 Rank 11 持仓时间分析")
print("="*80)
print(f"总市场数: {len(position_metrics)}")
print()

# 持仓时间分布
print("📊 持仓周期分布:")
bins = [0, 24, 72, 168, 336, 720, float('inf')]
labels = ['<1天', '1-3天', '3-7天', '1-2周', '2-4周', '>4周']
hist = {label: 0 for label in labels}

for m in position_metrics:
    hours = m['duration_hours']
    for i, upper in enumerate([24, 72, 168, 336, 720]):
        if hours < upper:
            hist[labels[i]] += 1
            break
    else:
        hist[labels[-1]] += 1

total = len(position_metrics)
for label in labels:
    pct = hist[label] / total * 100
    bar = "█" * int(pct / 3)
    print(f"  {label:10s} {bar} {hist[label]:4d} ({pct:.1f}%)")

print()
print("⏱️  平均持仓时间统计:")
durations = [m['duration_hours'] for m in position_metrics]
durations.sort()
print(f"  最小值: {durations[0]:.1f} 小时")
print(f"  25%分位: {durations[int(len(durations)*0.25)]:.1f} 小时")
print(f"  中位数: {durations[len(durations)//2]:.1f} 小时")
print(f"  75%分位: {durations[int(len(durations)*0.75)]:.1f} 小时")
print(f"  最大值: {durations[-1]:.1f} 小时")
print(f"  换算: {durations[-1]/24:.1f} 天")

# 查看单笔交易（买卖各一次）的持仓时间
print()
print("📈 持仓时间 Top 10（按市场）:")
for i, m in enumerate(position_metrics[:10], 1):
    print(f"{i:2d}. {m['market'][:50]:50s} 周期 {m['duration_hours']:>6.1f}h ({m['duration_hours']/24:>5.1f}天) 交易{m['buy_count']}买{m['sell_count']}卖")

# 输出 CSV
output_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/rank11_position_duration.csv'
import csv
with open(output_file, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'market', 'duration_hours', 'avg_holding_hours', 'buy_count', 'sell_count', 'total_volume', 'first_trade', 'last_trade'
    ])
    writer.writeheader()
    for m in position_metrics:
        row = m.copy()
        row['first_trade'] = m['first_trade'].isoformat()
        row['last_trade'] = m['last_trade'].isoformat()
        writer.writerow(row)

print(f"\n📁 持仓时间数据已保存: {output_file}")
