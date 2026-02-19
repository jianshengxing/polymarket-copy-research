#!/usr/bin/env python3
"""Fetch Polymarket leaderboard snapshot via data-api.

Uses the public endpoint:
  https://data-api.polymarket.com/v1/leaderboard?timePeriod=all&orderBy=VOL&limit=20&offset=0&category=overall

We page over `offset` to collect a larger slice (e.g. top 300), then write:
  leaderboard_snapshot_YYYYMMDD.csv
with columns:
  rank,label,address,pnl_total,volume_total

This snapshot can then be used to expand traders.json and drive the
selection pipeline in pipeline.py.
"""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import requests

BASE_URL = "https://data-api.polymarket.com/v1/leaderboard"
ROOT = Path(__file__).resolve().parent


def fetch_page(offset: int, limit: int = 20, order_by: str = "VOL") -> List[dict]:
    params = {
        "timePeriod": "all",
        "orderBy": order_by,
        "limit": str(limit),
        "offset": str(offset),
        "category": "overall",
    }
    resp = requests.get(BASE_URL, params=params, timeout=15, headers={"User-Agent": "leaderboard-fetch"})
    resp.raise_for_status()
    data = resp.json()
    # PNL leaderboard returns a flat list of objects with proxyWallet/userName/vol/pnl
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "users" in data:
        return data["users"]
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-rank", type=int, default=300, help="Fetch up to this rank (approx)")
    ap.add_argument("--page-size", type=int, default=20, help="API page size (limit)")
    ap.add_argument("--order-by", choices=["VOL", "PNL"], default="VOL", help="Leaderboard order: VOL or PNL")
    args = ap.parse_args()

    rows = []
    offset = 0
    while offset < args.max_rank:
        page = fetch_page(offset=offset, limit=args.page_size, order_by=args.order_by)
        if not page:
            break
        for i, u in enumerate(page):
            rank = offset + i + 1
            if args.order_by == "PNL":
                # PNL leaderboard shape: rank, proxyWallet, userName, vol, pnl
                label = u.get("userName") or u.get("username") or u.get("proxyWallet") or ""
                address = u.get("proxyWallet") or u.get("address") or ""
                pnl = u.get("pnl") or 0
                volume = u.get("vol") or 0
            else:
                # VOL leaderboard or legacy shape
                label = u.get("username") or u.get("ens") or u.get("address") or ""
                address = u.get("address") or u.get("proxyWallet") or ""
                pnl = u.get("profitUsd") or u.get("profit") or u.get("pnl") or 0
                volume = u.get("volumeUsd") or u.get("volume") or u.get("vol") or 0
            rows.append({
                "rank": rank,
                "label": label,
                "address": address,
                "pnl_total": pnl,
                "volume_total": volume,
            })
        if len(page) < args.page_size:
            break
        offset += args.page_size

    if not rows:
        print("[warn] no leaderboard rows fetched")
        return

    ts = datetime.now(timezone.utc).strftime("%Y%m%d")
    out = ROOT / f"leaderboard_snapshot_{ts}.csv"
    with out.open("w", newline="") as f:
        fieldnames = ["rank", "label", "address", "pnl_total", "volume_total"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"[info] wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
