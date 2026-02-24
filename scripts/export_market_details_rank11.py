#!/usr/bin/env python3
"""
生成 Rank 11 市场明细 CSV（供人工审查）
"""

import csv
import json

# 读取统计和原始交易数据
with open('/home/jason/polymarket-copy-research/detailed_review_11_20/rank11_detailed_stats.json') as f:
    stats = json.load(f)

trades_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/review_trades_rank11_0x33a78dd701.csv'

# 收集市场数据
market_data = {}

with open(trades_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        market = row.get('title', 'Unknown')
        if market not in market_data:
            market_data[market] = {
                'total_volume': 0,
                'buy_volume': 0,
                'sell_volume': 0,
                'buy_trades': 0,
                'sell_trades': 0,
                'avg_price': [],
                'timestamps': []
            }
        
        size = float(row.get('size', 0))
        side = row.get('side', '')
        market_data[market]['total_volume'] += size
        
        if side == 'BUY':
            market_data[market]['buy_volume'] += size
            market_data[market]['buy_trades'] += 1
        elif side == 'SELL':
            market_data[market]['sell_volume'] += size
            market_data[market]['sell_trades'] += 1
        
        if 'price' in row and row['price']:
            market_data[market]['avg_price'].append(float(row['price']))
        if 'timestamp' in row and row['timestamp']:
            market_data[market]['timestamps'].append(int(row['timestamp']))

# 计算衍生指标
market_rows = []
for market, data in market_data.items():
    total = data['total_volume']
    net = abs(data['buy_volume'] - data['sell_volume'])
    turnover = total / net if net > 0 else float('inf')
    total_trades = data['buy_trades'] + data['sell_trades']
    
    avg_price = sum(data['avg_price']) / len(data['avg_price']) if data['avg_price'] else 0
    
    # 持仓时间（最后-最早）
    if len(data['timestamps']) >= 2:
        duration_minutes = (max(data['timestamps']) - min(data['timestamps'])) / 60
    else:
        duration_minutes = 0
    
    market_rows.append({
        'market': market,
        'total_trades': total_trades,
        'total_volume': round(total, 2),
        'buy_volume': round(data['buy_volume'], 2),
        'sell_volume': round(data['sell_volume'], 2),
        'buy_trades': data['buy_trades'],
        'sell_trades': data['sell_trades'],
        'net_position': round(net, 2),
        'turnover_ratio': round(turnover, 2) if turnover < 100 else '>100',
        'avg_price': round(avg_price, 4),
        'duration_hours': round(duration_minutes / 60, 2)
    })

# 按交易量排序
market_rows.sort(key=lambda x: x['total_volume'], reverse=True)

# 保存 CSV
output_file = '/home/jason/polymarket-copy-research/detailed_review_11_20/rank11_market_details.csv'
with open(output_file, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'market', 'total_trades', 'total_volume', 'buy_volume', 'sell_volume',
        'buy_trades', 'sell_trades', 'net_position', 'turnover_ratio', 'avg_price', 'duration_hours'
    ])
    writer.writeheader()
    writer.writerows(market_rows)

print(f"✅ 生成市场明细表: {len(market_rows)} 个市场")
print(f"📁 保存至: {output_file}")

# 统计摘要
high_turnover = [m for m in market_rows if isinstance(m['turnover_ratio'], (int, float)) and m['turnover_ratio'] > 5]
print(f"⚠️  高周转市场 (turnover>5x): {len(high_turnover)} 个")
if high_turnover:
    print("  最显著:")
    for m in high_turnover[:5]:
        print(f"    {m['market'][:50]:50s} 周转 {m['turnover_ratio']}x 交易{m['total_trades']}笔")

# 输出 Top 20
print("\n🏆 Top 20 市场（按交易量）:")
for i, m in enumerate(market_rows[:20], 1):
    print(f"{i:2d}. {m['market'][:50]:50s} 交易{m['total_trades']:3d}笔 总量${m['total_volume']:>10,.0f}")
