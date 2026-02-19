# run_slices.py（单 slice 版）
import argparse
import subprocess
from pathlib import Path

ROOT = Path("/home/jason/polymarket-copy-research")

def run(cmd: str):
    print(f"[run] {cmd}")
    subprocess.run(cmd, shell=True, check=True, cwd=ROOT)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start-rank", type=int, required=True,
                    help="起始排名（1-based），例如 1, 51, 101")
    ap.add_argument("--batch-size", type=int, default=50)
    args = ap.parse_args()

    start_rank = args.start_rank
    limit = args.batch_size
    offset = start_rank - 1
    tag = f"{start_rank}_{start_rank + limit - 1}"
    traders_json = f"traders_{tag}.json"

    print(f"=== Slice {tag} (offset={offset}, limit={limit}) ===")

    # 1) 切片
    run(
        f"python slice_traders.py "
        f"--source traders_top3000.json "
        f"--offset {offset} --limit {limit} "
        f"--out {traders_json}"
    )

    # 2) 刷新 summary
    run(f"python pipeline.py refresh-summary --source {traders_json}")

    # 3) 模板粗筛
    run(
        "python pipeline.py rank-sustained "
        "--days 90 --min-days 3 "
        "--min-median 5 --max-median 1000 "
        f"--top-n 20 --source {traders_json}"
    )
    run(f"cp signals_ranked.csv signals_ranked_{tag}.csv")

    # 4) 1% 实盘复制回测
    run(
        f"python backtest_copy_1pct.py "
        f"--source {traders_json} "
        f"--days 90 --copy-pct 1.0 --min-order 1.0 "
        f"> backtest_{tag}.txt"
    )

if __name__ == "__main__":
    main()
