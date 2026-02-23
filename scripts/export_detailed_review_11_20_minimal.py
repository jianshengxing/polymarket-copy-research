#!/usr/bin/env python3
"""
深入审查 Top 11-20 候选交易者的详细交易流水
简化版：不使用 pandas，纯 requests + 字典处理
"""

import requests
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

# ============ 配置 ============
TOP_LIST_PATH = Path('/home/jason/polymarket-copy-research/final_3001_5000/top20_by_realized_with_header.csv')
OUTPUT_DIR = Path('/home/jason/polymarket-copy-research/detailed_review_11_20')
REPORT_JSON = OUTPUT_DIR / 'detailed_review_11_20.json'
API_BASE = 'https://data-api.polymarket.com'
MAX_DAYS = 90

# 仅处理 Rank 11-20 的地址
TARGET_RANKS = list(range(11, 21))

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print(f"🚀 开始审查 Top 11-20 ({len(TARGET_RANKS)} 个候选)")

# ============ 1. 读取 Top 20 列表 (手动解析) ============
address_info = []
with open(TOP_LIST_PATH, 'r') as f:
    lines = f.readlines()
    header = lines[0].strip().split(',')
    for i in range(10, 20):  # rank 11-20 (0-indexed lines 10-19)
        if i >= len(lines) - 1:
            break
        parts = lines[i+1].strip().split(',')
        if len(parts) < len(header):
            continue
        row = dict(zip(header, parts))
        realized = float(row['realized_pnl'])
        dd = float(row['max_dd_pct'])
        address_info.append({
            'rank': i + 1,
            'address': row['user'],
            'realized_pnl': realized,
            'max_dd_pct': dd
        })
        print(f"  Rank {i+1}: {row['user'][:12]}... (realized={realized:.2f}, DD={dd:.2f}%)")

print(f"\n共选中 {len(address_info)} 个地址")

# ============ 2. 异常检测 ============
def detect_anomalies(trades):
    """检测异常：买卖交替、净头寸极低、小额交易、txid缺失"""
    anomalies = []
    summary = {
        'total_trades': len(trades),
        'total_markets': 0,
        'flip_count': 0,
        'tiny_order_count': 0,
        'low_net_position_count': 0,
        'missing_txid_count': 0,
    }

    if not trades:
        return anomalies, summary

    # 确定市场字段名 (Top 1-10 用 'market', Top 11-20 用 'title')
    market_keys = ['market', 'title', 'eventSlug']
    market_field = None
    for key in market_keys:
        if key in trades[0]:
            market_field = key
            break

    if not market_field:
        print("  ⚠️  无法确定市场字段，跳过异常检测")
        return anomalies, summary

    # 确定 txid 字段
    txid_field = 'tx_id' if 'tx_id' in trades[0] else 'transactionHash'

    # 按市场分组
    markets = defaultdict(list)
    for t in trades:
        if market_field in t:
            markets[t[market_field]].append(t)

    summary['total_markets'] = len(markets)

    for market, group in markets.items():
        # 按时间排序
        group_sorted = sorted(group, key=lambda x: x.get('timestamp', ''))
        n = len(group_sorted)

        if n < 5:  # 样本过少不检测
            continue

        # 1. 买卖交替
        flip_count = 0
        for i in range(1, n):
            if group_sorted[i-1].get('side') != group_sorted[i].get('side'):
                flip_count += 1
        flip_rate = flip_count / n if n > 1 else 0
        if flip_rate > 0.6 and n >= 10:
            anomalies.append({
                'market': market,
                'type': 'frequent_flip',
                'msg': f'买卖交替率 {flip_rate:.1%} ({flip_count}/{n})',
                'severity': 'high'
            })
            summary['flip_count'] += 1

        # 2. 净头寸极低
        total_volume = 0
        buy_volume = 0
        sell_volume = 0
        for t in group_sorted:
            size = float(t.get('size', 0))
            total_volume += size
            if t.get('side') == 'BUY':
                buy_volume += size
            elif t.get('side') == 'SELL':
                sell_volume += size
        net_position = abs(buy_volume - sell_volume)
        turnover_ratio = total_volume / net_position if net_position > 1e-6 else float('inf')
        if net_position < total_volume * 0.1 and n > 5 and turnover_ratio > 5:
            anomalies.append({
                'market': market,
                'type': 'low_net_position',
                'msg': f'净头寸极低: {net_position:.2f} / {total_volume:.2f}, turnover={turnover_ratio:.1f}x',
                'severity': 'high'
            })
            summary['low_net_position_count'] += 1

        # 3. 小额交易占比
        tiny_count = sum(1 for t in group_sorted if float(t.get('size', 0)) < 10)
        tiny_ratio = tiny_count / n
        if tiny_ratio > 0.8 and n >= 20:
            anomalies.append({
                'market': market,
                'type': 'excessive_tiny_orders',
                'msg': f'小额交易占比 {tiny_ratio:.1%} (<10 USDC)',
                'severity': 'medium'
            })
            summary['tiny_order_count'] += 1

        # 4. txid 缺失
        txid_missing = sum(1 for t in group_sorted if not t.get(txid_field, ''))
        if txid_missing > n * 0.3:
            anomalies.append({
                'market': market,
                'type': 'missing_txid',
                'msg': f'txId 缺失率 {txid_missing/n:.1%}',
                'severity': 'medium'
            })
            summary['missing_txid_count'] += 1

    summary['anomaly_count'] = len(anomalies)
    return anomalies, summary

# ============ 3. 拉取交易流水 ============
def fetch_trades(address):
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=MAX_DAYS)).strftime('%Y-%m-%d')
    url = f"{API_BASE}/trades"
    all_trades = []
    try:
        # 分页拉取
        limit = 1000  # API max per page
        offset = 0
        while True:
            params = {
                'user': address,
                'startTime': start_date,
                'endTime': end_date,
                'limit': limit,
                'offset': offset
            }
            resp = requests.get(url, params=params, timeout=30)
            if resp.status_code != 200:
                print(f"  ✗ API error {resp.status_code}")
                break
            data = resp.json()
            if not data:
                break
            all_trades.extend(data)
            if len(data) < limit:
                break
            offset += limit
        print(f"  ✓ 拉取到 {len(all_trades)} 条交易")
        return all_trades
    except Exception as e:
        print(f"  ✗ 请求异常: {e}")
        return []

# ============ 4. 主循环 ============
full_report = []

for info in address_info:
    rank = info['rank']
    addr = info['address']
    print(f"\n{'='*60}")
    print(f"Rank {rank}: {addr[:12]}...")
    print(f"  预期: realized={info['realized_pnl']:.2f}, DD={info['max_dd_pct']:.2f}%")

    trades = fetch_trades(addr)

    if not trades:
        print("  ⚠️  无交易数据")
        continue

    out_csv = OUTPUT_DIR / f"review_trades_rank{rank}_{addr[:12]}.csv"
    with open(out_csv, 'w') as f:
        # 写入 CSV header
        if trades:
            keys = trades[0].keys()
            f.write(','.join(keys) + '\n')
            for t in trades:
                values = [str(t.get(k, '')) for k in keys]
                f.write(','.join(values) + '\n')
    print(f"  ✓ 保存流水: {out_csv.name} ({len(trades)} 条)")

    anomalies, summary = detect_anomalies(trades)
    summary.update({
        'rank': rank,
        'address': addr,
        'realized_pnl': info['realized_pnl'],
        'max_dd_pct': info['max_dd_pct']
    })
    full_report.append(summary)

    print(f"  异常总数: {summary['anomaly_count']}")
    if anomalies:
        print("  主要异常:")
        for a in anomalies[:5]:
            print(f"    • {a['market'][:30]:30s} {a['type']:20s} {a['msg']}")

# ============ 5. 汇总输出 ============
if full_report:
    out_csv = OUTPUT_DIR / 'SUMMARY_11_20.csv'
    with open(out_csv, 'w') as f:
        keys = full_report[0].keys()
        f.write(','.join(keys) + '\n')
        for r in full_report:
            values = [str(r.get(k, '')) for k in keys]
            f.write(','.join(values) + '\n')
    print(f"\n✓ 汇总文件: {out_csv.name}")

    with open(REPORT_JSON, 'w') as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False)
    print(f"✓ JSON报告: {REPORT_JSON.name}")

    print("\n" + "="*60)
    print("📊 风险评估摘要:")
    print("="*60)
    for r in full_report:
        severity = "🔴 高风险" if r['anomaly_count'] > 50 else \
                   "🟠 中高风险" if r['anomaly_count'] > 20 else \
                   "🟡 中风险" if r['anomaly_count'] > 5 else "🟢 低风险"
        print(f"Rank {r['rank']:2d} | {r['address'][:12]}... | 异常{r['anomaly_count']:3d} | "
              f"DD={r['max_dd_pct']:.1f}% | PnL={r['realized_pnl']:.1f} | {severity}")

else:
    print("❌ 未获取到任何交易数据")

print("\n✅ 审查完成！")
