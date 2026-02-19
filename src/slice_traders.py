#!/usr/bin/env python3
"""Slice traders_top3000.json into smaller chunks (e.g. first 500).

Usage:
  python slice_traders.py --source traders_top3000.json --out traders_top500.json --limit 500
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="traders_top3000.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--offset", type=int, default=0, help="Number of traders to skip from start")
    args = ap.parse_args()

    src = ROOT / args.source
    if not src.exists():
        raise SystemExit(f"source not found: {src}")

    traders = json.loads(src.read_text())
    start = args.offset
    end = args.offset + args.limit
    sliced = traders[start:end]

    out_path = ROOT / args.out
    out_path.write_text(json.dumps(sliced, indent=2), encoding="utf-8")
    print(f"[info] wrote {len(sliced)} traders to {out_path} (offset={start})")


if __name__ == "__main__":
    main()
