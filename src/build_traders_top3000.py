#!/usr/bin/env python3
"""Build traders_top3000.json from PNL leaderboard snapshot only.

This ignores any existing traders.json content and uses only the current
leaderboard_snapshot_YYYYMMDD.csv (PNL-ordered, top 3000) to construct
an independent trader set:

  [ {"label": <userName>, "address": <proxyWallet>, "rank": <rank> }, ... ]

It resolves proxyWallet via /trades?user=<address> when needed.

Usage:
    python -m src.build_traders_top3000
    python -m src.build_traders_top3000 --rank-start 50 --rank-end 200
"""

import argparse
import csv
import json
import time
from pathlib import Path
from typing import List, Dict

import requests

ROOT = Path(__file__).resolve().parent
DATA_API = "https://data-api.polymarket.com"
CACHE_PATH = ROOT / "proxy_cache_top3000.json"


def latest_leaderboard_snapshot() -> Path:
    snaps = sorted(ROOT.glob("leaderboard_snapshot_*.csv"))
    if not snaps:
        raise SystemExit(
            "leaderboard_snapshot_*.csv not found; run fetch_leaderboard.py first"
        )
    return snaps[-1]


def load_cache() -> Dict[str, str]:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text())
        except Exception:
            return {}
    return {}


def save_cache(cache: Dict[str, str]) -> None:
    CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")


def fetch_proxy_wallet(user: str, cache: Dict[str, str]) -> str | None:
    key = user.lower()
    if key in cache:
        return cache[key]
    url = f"{DATA_API}/trades?user={user}&limit=1&offset=0"
    resp = requests.get(url, timeout=10, headers={"User-Agent": "build-top3000"})
    if resp.status_code != 200:
        return None
    data = resp.json()
    if not isinstance(data, list) or not data:
        return None
    proxy = data[0].get("proxyWallet") or data[0].get("proxy")
    if proxy:
        cache[key] = proxy
        return proxy
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rank-start", type=int, default=1, help="Start rank (inclusive)")
    ap.add_argument("--rank-end", type=int, default=None, help="End rank (inclusive)")
    ap.add_argument("--out", default="traders_top3000.json", help="Output filename")
    ap.add_argument(
        "--force", action="store_true", help="Force rebuild, ignore existing file"
    )
    args = ap.parse_args()

    snapshot = latest_leaderboard_snapshot()
    print(f"[info] using leaderboard snapshot: {snapshot}")
    print(f"[info] rank range: {args.rank_start} - {args.rank_end or 'end'}")

    rows: List[Dict] = []
    with snapshot.open() as f:
        reader = csv.DictReader(f)
        for r in reader:
            try:
                rank = int(r.get("rank", 0) or 0)
            except ValueError:
                continue

            if rank < args.rank_start:
                continue
            if args.rank_end and rank > args.rank_end:
                continue

            addr = (r.get("address") or "").strip()
            label = (r.get("label") or "").strip()
            if not addr:
                continue
            rows.append({"rank": rank, "label": label or addr, "address": addr})

    rows.sort(key=lambda x: x["rank"])
    total = len(rows)
    print(f"[info] loaded {total} leaderboard rows in range")

    cache = load_cache()
    print(f"[info] proxy cache entries: {len(cache)}")

    traders: List[Dict] = []
    seen_proxies: set[str] = set()

    out = ROOT / args.out
    if args.force or not out.exists():
        print(f"[info] starting fresh (--force or no existing file)")
        traders = []
        seen_proxies = set()
    else:
        try:
            traders = json.loads(out.read_text())
            for t in traders:
                addr = t.get("address")
                if addr:
                    seen_proxies.add(addr.lower())
            print(f"[info] resuming from existing {out}, traders={len(traders)}")
        except Exception:
            print(f"[warn] could not read existing {out}, starting fresh")
            traders = []
            seen_proxies = set()

    start_time = time.time()
    for i, r in enumerate(rows, 1):
        user = r["address"]
        label = r["label"]
        rank = r["rank"]

        elapsed = time.time() - start_time
        rate = i / elapsed if elapsed > 0 else 0
        eta = (total - i) / rate if rate > 0 else 0
        progress = f"[{i}/{total}] ({i / total * 100:.0f}%) ETA: {eta / 60:.1f}m"

        proxy = fetch_proxy_wallet(user, cache)
        if not proxy:
            if i % 50 == 0:
                print(f"{progress} processed, traders: {len(traders)}")
            continue
        proxy_l = proxy.lower()
        if proxy_l in seen_proxies:
            continue
        seen_proxies.add(proxy_l)
        traders.append({"label": label, "address": proxy, "rank": rank})

        if i % 50 == 0:
            print(f"{progress} traders so far: {len(traders)}")
            save_cache(cache)
            out.write_text(json.dumps(traders, indent=2), encoding="utf-8")

    save_cache(cache)
    traders.sort(key=lambda x: x.get("rank", 9999))
    out.write_text(json.dumps(traders, indent=2), encoding="utf-8")
    elapsed = time.time() - start_time
    print(f"[done] wrote {len(traders)} traders to {out} in {elapsed / 60:.1f} minutes")


if __name__ == "__main__":
    main()
