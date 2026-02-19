#!/usr/bin/env python3
"""Build traders_top3000.json from PNL leaderboard snapshot only.

This ignores any existing traders.json content and uses only the current
leaderboard_snapshot_YYYYMMDD.csv (PNL-ordered, top 3000) to construct
an independent trader set:

  [ {"label": <userName>, "address": <proxyWallet> }, ... ]

It resolves proxyWallet via /trades?user=<address> when needed.
"""

import csv
import json
from pathlib import Path
from typing import List, Dict

import requests

ROOT = Path(__file__).resolve().parent
DATA_API = "https://data-api.polymarket.com"
CACHE_PATH = ROOT / "proxy_cache_top3000.json"


def latest_leaderboard_snapshot() -> Path:
    snaps = sorted(ROOT.glob("leaderboard_snapshot_*.csv"))
    if not snaps:
        raise SystemExit("leaderboard_snapshot_*.csv not found; run fetch_leaderboard.py first")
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
    snapshot = latest_leaderboard_snapshot()
    print("[info] using leaderboard snapshot:", snapshot)

    rows: List[Dict] = []
    with snapshot.open() as f:
        reader = csv.DictReader(f)
        for r in reader:
            addr = (r.get("address") or "").strip()
            label = (r.get("label") or "").strip()
            if not addr:
                continue
            rows.append({"label": label or addr, "address": addr})

    print(f"[info] loaded {len(rows)} leaderboard rows")

    # Load or init cache
    cache = load_cache()
    print(f"[info] proxy cache entries: {len(cache)}")

    traders: List[Dict] = []
    seen_proxies: set[str] = set()

    # If an existing traders_top3000.json exists, load it so we can resume
    out = ROOT / "traders_top3000.json"
    if out.exists():
        try:
            traders = json.loads(out.read_text())
            for t in traders:
                addr = t.get("address")
                if addr:
                    seen_proxies.add(addr.lower())
            print(f"[info] resuming from existing {out}, traders={len(traders)}")
        except Exception:
            print("[warn] could not read existing traders_top3000.json, starting fresh")
            traders = []
            seen_proxies = set()

    for i, r in enumerate(rows, 1):
        user = r["address"]
        label = r["label"]
        proxy = fetch_proxy_wallet(user, cache)
        if not proxy:
            # keep going; cache will avoid retrying users that never resolve
            continue
        proxy_l = proxy.lower()
        if proxy_l in seen_proxies:
            continue
        seen_proxies.add(proxy_l)
        traders.append({"label": label, "address": proxy})
        # Periodically flush cache + traders for resumability
        if i % 100 == 0:
            print(f"[info] processed {i} leaderboard rows, traders so far: {len(traders)}; flushing state...")
            save_cache(cache)
            out.write_text(json.dumps(traders, indent=2), encoding="utf-8")

    # Final write
    save_cache(cache)
    out.write_text(json.dumps(traders, indent=2), encoding="utf-8")
    print(f"[info] wrote {len(traders)} traders to {out}")


if __name__ == "__main__":
    main()
