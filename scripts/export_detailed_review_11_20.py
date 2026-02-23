#!/usr/bin/env python3
"""
深入审查 Top 11-20 候选交易者的详细交易流水
基于 export_detailed_review_3001_5000.py 裁剪版本，仅处理 Rank 11-20
"""

import pandas as pd
import requests
import json
import os
from datetime import datetime, timedelta
import sys
sys.path.append('/home/jason/.openclaw/workspace/polymarket')
from pathlib import Path

# ============ 配置 ============
TOP_LIST_PATH = Path('/home/jason/polymarket-copy-research/final_3001_5000/top20_by_realized_with_header.csv')
OUTPUT_DIR = Path('/home/jason/polymarket-copy-research/detailed_review_11_20')
REPORT_JSON = OUTPUT_DIR / 'detailed_review_11_20.json'
API_BASE = 'https://data-api.polymarket.com'
MAX_DAYS = 90

# 仅处理 Rank 11-20 的地址
TARGET_RANKS = list(range(11, 21))  # [11, 12, ..., 20]

# 确保输出目录存在
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print(f"🚀 开始审查 Top 11-20 ({len(TARGET_RANKS)} 个候选)")
print(f"输出目录: {OUTPUT_DIR}")

# ============ 1. 读取 Top 20 列表 ============
df = pd.read_csv(TOP_LIST_PATH)
target_candidates = df.iloc[10:20]  # 第11到20行 (0-indexed)

address_info = []
for idx, row in target_candidates.iterrows():
    rank = idx + 1
    address = row['user']
    realized = float(row['realized_pnl'])
    dd = float(row['max_dd_pct'])
    address_info.append({
        'rank': rank,
        'address': address,
        'realized_pnl': realized,
        'max_dd_pct': dd
    })
    print(f"  Rank {rank}: {address[:12]}... (realized={realized:.2f}, DD={dd:.2f}%)")

print(f"\n共选中 {len(address_info)} 个地址")

# ============ 2. 异常检测辅助函数 ============
def detect_anomalies(trades_df):
    """检测交易异常：买卖交替、微小订单、对敲、净头寸极低、 txId缺失"""
    anomalies = []
    summary = {
        'total_trades': len(trades_df),
        'total_markets': trades_df['market'].nunique() if 'market' in trades_df.columns else 0,
        'flip_count': 0,
        'tiny_order_count': 0,
        'wash_trade_count': 0,
        'low_net_position_count': 0,
        'missing_txid_count': 0,
        'high_unrealized_count': 0,
    }

    if len(trades_df) == 0:
        return anomalies, summary

    trades_df = trades_df.copy()
    trades_df['timestamp'] = pd.to_datetime(trades_df['timestamp'])
    trades_df = trades_df.sort_values('timestamp')

    trades_df['size'] = pd.to_numeric(trades_df['size'], errors='coerce')

    # 按市场分组检测
    for market, group in trades_df.groupby('market'):
        group = group.sort_values('timestamp').reset_index(drop=True)

        # 1. 买卖交替频繁检测
        flip_count = 0
        for i in range(1, len(group)):
            if group.loc[i-1, 'side'] != group.loc[i, 'side']:
                flip_count += 1
        flip_rate = flip_count / len(group) if len(group) > 1 else 0
        if flip_rate > 0.6 and len(group) >= 10:
            anomalies.append({
                'market': market,
                'type': 'frequent_flip',
                'msg': f'买卖交替率 {flip_rate:.1%} ({flip_count}/{len(group)})',
                'severity': 'high'
            })
            summary['flip_count'] += 1

        # 2. 净头寸极低（洗钱/刷单）
        total_volume = group['size'].sum()
        net_position = abs(group[group['side']=='BUY']['size'].sum() - group[group['side']=='SELL']['size'].sum())
        turnover_ratio = total_volume / net_position if net_position > 1e-6 else float('inf')
        if net_position < total_volume * 0.1 and len(group) > 5 and turnover_ratio > 5:
            anomalies.append({
                'market': market,
                'type': 'low_net_position',
                'msg': f'净头寸极低: {net_position:.2f} / {total_volume:.2f}, turnover={turnover_ratio:.1f}x',
                'severity': 'high'
            })
            summary['low_net_position_count'] += 1

        # 3. 对敲检测 (同一价格区间快速买卖)
        # 简化：检测同一 tokenId 在短时间内的买卖对称性
        # 这里留作扩展点

        # 4. 小额交易占比过高
        tiny_ratio = (group['size'] < 10).sum() / len(group)
        if tiny_ratio > 0.8 and len(group) >= 20:
            anomalies.append({
                'market': market,
                'type': 'excessive_tiny_orders',
                'msg': f'小额交易占比 {tiny_ratio:.1%} (<10 USDC)',
                'severity': 'medium'
            })
            summary['tiny_order_count'] += 1

        # 5. txId 缺失检测
        if 'txid' in group.columns:
            missing_txid = group['txid'].isna() | (group['txid'] == '')
            missing_count = missing_txid.sum()
            if missing_count > len(group) * 0.3:
                anomalies.append({
                    'market': market,
                    'type': 'missing_txid',
                    'msg': f'txId 缺失率 {missing_count/len(group):.1%}',
                    'severity': 'medium'
                })
                summary['missing_txid_count'] += 1

        # 6. 未实现盈亏畸高检测（待实现）
        # if 'unrealized_pnl' in group.columns:
        #     pass  # 复杂逻辑暂未实现

    summary['anomaly_count'] = len(anomalies)
    return anomalies, summary

# ============ 3. 拉取交易流水 ============
def fetch_trades(address):
    """获取地址近90天的交易记录"""
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=MAX_DAYS)).strftime('%Y-%m-%d')
    url = f"{API_BASE}/trades"
    params = {
        'user': address,
        'startTime': start_date,
        'endTime': end_date
    }
    trades = []
    try:
        resp = requests.get(url, params=params, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            trades = data if isinstance(data, list) else []
            print(f"  ✓ 拉取到 {len(trades)} 条交易")
        else:
            print(f"  ✗ API error: {resp.status_code}")
    except Exception as e:
        print(f"  ✗ 请求异常: {e}")
    return pd.DataFrame(trades) if trades else pd.DataFrame()

# ============ 4. 主循环 ============
results = []
full_report = []

for info in address_info:
    rank = info['rank']
    addr = info['address']
    print(f"\n{'='*60}")
    print(f"Rank {rank}: {addr[:12]}...")
    print(f"  预期: realized={info['realized_pnl']:.2f}, DD={info['max_dd_pct']:.2f}%")

    # 拉取交易流水
    df_trades = fetch_trades(addr)

    if len(df_trades) == 0:
        print("  ⚠️  无交易数据")
        continue

    # 保存原始流水
    out_csv = OUTPUT_DIR / f"review_trades_rank{rank}_{addr[:12]}.csv"
    df_trades.to_csv(out_csv, index=False)
    print(f"  ✓ 保存流水: {out_csv.name} ({len(df_trades)} 条)")

    # 异常检测
    anomalies, summary = detect_anomalies(df_trades)

    summary.update({
        'rank': rank,
        'address': addr,
        'realized_pnl': info['realized_pnl'],
        'max_dd_pct': info['max_dd_pct']
    })

    full_report.append(summary)

    # 打印异常摘要
    print(f"  异常总数: {summary['anomaly_count']}")
    if anomalies:
        print("  主要异常:")
        for a in anomalies[:5]:
            print(f"    • {a['market'][:30]:30s} {a['type']:20s} {a['msg']}")

    results.append(summary)

# ============ 5. 汇总报告 ============
if full_report:
    df_summary = pd.DataFrame(full_report)
    out_summary_csv = OUTPUT_DIR / 'SUMMARY_11_20.csv'
    df_summary.to_csv(out_summary_csv, index=False)
    print(f"\n✓ 汇总文件: {out_summary_csv.name}")

    with open(REPORT_JSON, 'w') as f:
        json.dump(full_report, f, indent=2, ensure_ascii=False, default=str)
    print(f"✓ JSON报告: {REPORT_JSON.name}")

    # 风险等级评估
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
