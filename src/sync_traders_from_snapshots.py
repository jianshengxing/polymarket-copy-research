#!/usr/bin/env python3
"""Sync traders.json from latest leaderboard/biggest-winners snapshots.

Flow:
  1) Find latest leaderboard_snapshot_*.csv and biggest_winners_snapshot_*.csv
  2) Load rows, merge & dedupe by address
  3) Apply coarse filters (by volume/pnl if available)
  4) For new addresses, query data-api /trades?user=... to obtain proxyWallet
  5) Append {label, address=proxyWallet} entries into traders.json

This expands the candidate trader set before running pipeline.py full-scan.
"""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests

ROOT = Path(__file__).resolve().parent
DATA_API = "https://data-api.polymarket.com"


@dataclass
class LeaderboardRow:
    label: str
    address: str
    pnl_total: float
    volume_total: float


def latest_snapshot(prefix: str) -> Optional[Path]:
    candidates = sorted(ROOT.glob(prefix + "_*.csv"))
    return candidates[-1] if candidates else None


def load_snapshot(path: Path) -> List[LeaderboardRow]:
    rows: List[LeaderboardRow] = []
    with path.open() as f:
        reader = csv.DictReader(f)
        for r in reader:
            addr = (r.get("address") or "").strip()
            if not addr:
                continue
            label = (r.get("label") or "").strip()
            try:
                pnl = float(r.get("pnl_total") or 0)
            except Exception:
                pnl = 0.0
            try:
                vol = float(r.get("volume_total") or 0)
            except Exception:
                vol = 0.0
            rows.append(LeaderboardRow(label=label, address=addr, pnl_total=pnl, volume_total=vol))
    return rows


def fetch_proxy_wallet(user: str) -> Optional[str]:
    url = f"{DATA_API}/trades?user={user}&limit=1&offset=0"
    resp = requests.get(url, timeout=10, headers={"User-Agent": "sync-traders"})
    if resp.status_code != 200:
        return None
    data = resp.json()
    if not isinstance(data, list) or not data:
        return None
    proxy = data[0].get("proxyWallet") or data[0].get("proxy")
    if proxy:
        return str(proxy)
    return None


def main() -> None:
    lb_path = latest_snapshot("leaderboard_snapshot")
    bw_path = latest_snapshot("biggest_winners_snapshot")

    if not lb_path and not bw_path:
        print("[warn] no leaderboard or biggest_winners snapshots found")
        print("[hint] run fetch_leaderboard.py and/or fetch_biggest_winners.py first")
        return

    print("[info] using leaderboard snapshot:", lb_path)
    print("[info] using biggest-winners snapshot:", bw_path)

    rows: Dict[str, LeaderboardRow] = {}
    for path in [lb_path, bw_path]:
        if not path:
            continue
        for r in load_snapshot(path):
            # prefer row with larger pnl/volume if duplicates
            prev = rows.get(r.address)
            if not prev:
                rows[r.address] = r
            else:
                if r.pnl_total + r.volume_total > prev.pnl_total + prev.volume_total:
                    rows[r.address] = r

    print(f"[info] merged unique addresses from snapshots: {len(rows)}")

    # NOTE: For this run we ignore volume-based filtering and rely on
    # downstream behaviour + backtest filters instead.
    filtered: List[LeaderboardRow] = list(rows.values())
    print(f"[info] after volume filter (disabled): {len(filtered)} candidates")

    # Load existing traders.json
    traders_path = ROOT / "traders.json"
    if traders_path.exists():
        import json

        traders = json.loads(traders_path.read_text())
    else:
        traders = []

    existing_proxies = {t.get("address").lower(): t for t in traders if t.get("address")}
    existing_labels = {t.get("label").lower(): t for t in traders if t.get("label")}

    added: List[Tuple[str, str]] = []
    for r in filtered:
        # skip if label or address already present in traders.json
        if r.address.lower() in existing_proxies or r.label.lower() in existing_labels:
            continue
        proxy = fetch_proxy_wallet(r.address)
        if not proxy:
            print(f"[warn] could not resolve proxy for {r.label} ({r.address})")
            continue
        if proxy.lower() in existing_proxies:
            # already tracked under some label
            continue
        traders.append({"label": r.label or r.address, "address": proxy})
        existing_proxies[proxy.lower()] = traders[-1]
        existing_labels[(r.label or r.address).lower()] = traders[-1]
        added.append((r.label or r.address, proxy))
        print(f"[info] added {r.label or r.address} -> {proxy}")

    if added:
        import json

        traders_path.write_text(json.dumps(traders, indent=2), encoding="utf-8")
        print(f"[info] traders.json updated with {len(added)} new entries")
    else:
        print("[info] no new traders added from snapshots")


if __name__ == "__main__":
    main()
