#!/usr/bin/env python3
"""
Rank 11 实际持仓时间分析（基于买卖配对）

假设：当出现反向交易时，视为平仓并开新仓
算法：使用 FIFO 队列模拟持仓
"""

import csv
from datetime import datetime

trades_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/review_trades_rank11_0x33a78dd701.csv'

# 收集每个市场的交易（按时间排序）
market_trades = {}

with open(trades_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        market = row.get('title', 'Unknown')
        ts = int(row.get('timestamp', 0))
        side = row.get('side', '')
        size = float(row.get('size', 0))
        tx = row.get('transactionHash', '')[:16]
        
        if market not in market_trades:
            market_trades[market] = []
        market_trades[market].append({
            'ts': ts,
            'dt': datetime.fromtimestamp(ts),
            'side': side,
            'size': size,
            'tx': tx
        })

# 按时间排序
for market in market_trades:
    market_trades[market].sort(key=lambda x: x['ts'])

# 模拟持仓
def analyze_holdings(trades_list):
    """返回承载的持仓时间列表和未平仓量"""
    buy_queue = []  # (timestamp, size, tx)
    holding_periods = []  # [(buy_dt, sell_dt, size)]
    total_buy = 0
    total_sell = 0
    
    for t in trades_list:
        if t['side'] == 'BUY':
            buy_queue.append((t['ts'], t['size'], t['tx']))
            total_buy += t['size']
        elif t['side'] == 'SELL':
            remaining = t['size']
            while remaining > 0 and buy_queue:
                buy_ts, buy_size, buy_tx = buy_queue[0]
                if buy_size <= remaining:
                    # 完全平掉这一笔
                    holding_periods.append({
                        'buy_dt': datetime.fromtimestamp(buy_ts),
                        'sell_dt': t['dt'],
                        'buy_size': buy_size,
                        'sell_size': buy_size,
                        'duration_hours': (t['ts'] - buy_ts) / 3600
                    })
                    remaining -= buy_size
                    total_sell += buy_size
                    buy_queue.pop(0)
                else:
                    # 部分平仓
                    partial = remaining
                    holding_periods.append({
                        'buy_dt': datetime.fromtimestamp(buy_ts),
                        'sell_dt': t['dt'],
                        'buy_size': partial,
                        'sell_size': partial,
                        'duration_hours': (t['ts'] - buy_ts) / 3600
                    })
                    buy_queue[0] = (buy_ts, buy_size - partial, buy_tx)
                    remaining = 0
                    total_sell += partial
            if remaining > 0:
                # 卖出量大于买入？异常
                pass
    
    # 未平仓
    open_position = sum(item[1] for item in buy_queue)
    
    return holding_periods, open_position, total_buy, total_sell

# 分析所有市场
all_results = []
total_periods = 0
all_durations = []

for market, trades in market_trades.items():
    periods, open_pos, total_buy, total_sell = analyze_holdings(trades)
    total_periods += len(periods)
    all_durations.extend([p['duration_hours'] for p in periods])
    
    if len(periods) > 0:
        avg_holding = sum(p['duration_hours'] for p in periods) / len(periods)
    else:
        avg_holding = 0
    
    all_results.append({
        'market': market,
        'total_trades': len(trades),
        'buy_trades': sum(1 for t in trades if t['side']=='BUY'),
        'sell_trades': sum(1 for t in trades if t['side']=='SELL'),
        'completed_positions': len(periods),
        'avg_holding_hours': round(avg_holding, 2),
        'total_buy_volume': total_buy,
        'total_sell_volume': total_sell,
        'open_position': open_pos,
        'first_trade': trades[0]['dt'] if trades else None,
        'last_trade': trades[-1]['dt'] if trades else None
    })

# 统计
print("⏱️  Rank 11 持仓周期分析（基于买卖配对）")
print("="*80)
print(f"总市场数: {len(market_trades)}")
print(f"完成的持仓对: {total_periods}")

if all_durations:
    all_durations.sort()
    print(f"\n📊 持仓时间分布:")
    print(f"  最小: {all_durations[0]:.2f} 小时")
    print(f"  25%: {all_durations[int(len(all_durations)*0.25)]:.2f}h")
    print(f"  中位数: {all_durations[len(all_durations)//2]:.2f}h")
    print(f"  平均: {sum(all_durations)/len(all_durations):.2f}h")
    print(f"  75%: {all_durations[int(len(all_durations)*0.75)]:.2f}h")
    print(f"  最大: {all_durations[-1]:.2f}h ({all_durations[-1]/24:.1f}天)")
    
    # 分段
    bins = [0, 1, 6, 24, 72, 168, float('inf')]
    labels = ['<1h', '1-6h', '6-24h', '1-3天', '3-7天', '>7天']
    counts = [0] * len(labels)
    
    for d in all_durations:
        for i, upper in enumerate(bins[:-1]):
            if d < upper:
                counts[i] += 1
                break
        else:
            counts[-1] += 1
    
    print("\n📈 持仓时间分段:")
    for label, count in zip(labels, counts):
        pct = count / len(all_durations) * 100
        bar = "█" * int(pct / 2)
        print(f"  {label:10s} {bar} {count:4d} ({pct:.1f}%)")

# 查看未平仓
open_markets = [r for r in all_results if r['open_position'] > 0]
print(f"\n⚠️  仍有未平仓的市场: {len(open_markets)} 个")
if open_markets:
    print("  前10:")
    for m in sorted(open_markets, key=lambda x: x['open_position'], reverse=True)[:10]:
        print(f"    {m['market'][:40]:40s} 未平仓 ${m['open_position']:.0f}")

# 输出持仓分析 CSV
output_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/rank11_holding_analysis.csv'
with open(output_file, 'w', newline='') as f:
    import csv
    writer = csv.DictWriter(f, fieldnames=[
        'market', 'total_trades', 'buy_trades', 'sell_trades',
        'completed_positions', 'avg_holding_hours', 'total_buy_volume',
        'total_sell_volume', 'open_position'
    ])
    writer.writeheader()
    for r in all_results:
        # 移除不在字段列表中的键
        row = {k: r[k] for k in writer.fieldnames}
        writer.writerow(row)

print(f"\n📁 持仓分析已保存: {output_file}")

# 标记异常（如果有）
if all_durations and max(all_durations) > 720:  # >30天
    print("\n⚠️  发现异常长的持仓周期（>30天），需要人工审查")
else:
    print("\n✅ 持仓周期分布正常，无极端异常")
