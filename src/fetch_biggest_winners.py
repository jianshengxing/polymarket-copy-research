#!/usr/bin/env python3
"""Fetch Polymarket biggest winners snapshot via data-api.

Uses the public endpoint, e.g.:
  https://data-api.polymarket.com/v1/biggest-winners?timePeriod=all&limit=20&offset=0&category=overall

We page over `offset` to collect a larger slice (e.g. top 200), then write:
  biggest_winners_snapshot_YYYYMMDD.csv
with columns:
  rank,label,address,pnl_total,volume_total

This can be combined with leaderboard snapshots when expanding the
candidate trader set.
"""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import requests

BASE_URL = "https://data-api.polymarket.com/v1/biggest-winners"
ROOT = Path(__file__).resolve().parent


def fetch_page(offset: int, limit: int = 20) -> List[dict]:
    params = {
        "timePeriod": "all",
        "limit": str(limit),
        "offset": str(offset),
        "category": "overall",
    }
    resp = requests.get(BASE_URL, params=params, timeout=15, headers={"User-Agent": "winners-fetch"})
    resp.raise_for_status()
    data = resp.json()
    # winners endpoint returns a flat list of winner objects
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "users" in data:
        return data["users"]
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-rank", type=int, default=200, help="Fetch up to this rank (approx)")
    ap.add_argument("--page-size", type=int, default=20, help="API page size (limit)")
    args = ap.parse_args()

    rows = []
    offset = 0
    while offset < args.max_rank:
        page = fetch_page(offset=offset, limit=args.page_size)
        if not page:
            break
        for i, u in enumerate(page):
            rank = offset + i + 1
            # winners objects use userName/proxyWallet and pnl/initial/final values
            label = u.get("userName") or u.get("username") or u.get("proxyWallet") or ""
            address = u.get("proxyWallet") or u.get("address") or ""
            pnl = u.get("pnl") or 0
            volume = u.get("initialValue") or 0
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
        print("[warn] no biggest-winners rows fetched")
        return

    ts = datetime.now(timezone.utc).strftime("%Y%m%d")
    out = ROOT / f"biggest_winners_snapshot_{ts}.csv"
    with out.open("w", newline="") as f:
        fieldnames = ["rank", "label", "address", "pnl_total", "volume_total"]
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"[info] wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
