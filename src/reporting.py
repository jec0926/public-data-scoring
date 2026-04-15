from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from preprocess import read_csv


REGION_COLUMNS = ["시도명", "시군구명", "법정동명"]
SCORE_COLUMN = "생활편의_종합점수"


def build_rank_report(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Create top and bottom ranking tables for portfolio reporting."""
    if SCORE_COLUMN not in df.columns:
        raise ValueError(f"Missing required column: {SCORE_COLUMN}")

    cols = [col for col in REGION_COLUMNS + [SCORE_COLUMN] if col in df.columns]
    top = df.sort_values(SCORE_COLUMN, ascending=False).head(top_n)[cols].copy()
    bottom = df.sort_values(SCORE_COLUMN, ascending=True).head(top_n)[cols].copy()

    top.insert(0, "구분", "상위")
    top.insert(1, "순위", range(1, len(top) + 1))
    bottom.insert(0, "구분", "하위")
    bottom.insert(1, "순위", range(1, len(bottom) + 1))

    return pd.concat([top, bottom], ignore_index=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build ranking report from scored data.")
    parser.add_argument("--input", required=True, help="Input score CSV path")
    parser.add_argument("--output", required=True, help="Output report CSV path")
    parser.add_argument("--top-n", type=int, default=20, help="Number of top/bottom rows")
    args = parser.parse_args()

    input_df = read_csv(args.input)
    report = build_rank_report(input_df, args.top_n)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.output, index=False, encoding="utf-8-sig")
