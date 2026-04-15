from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from preprocess import minmax_scale, preprocess_lawdong_indicators, read_csv


CATEGORY_INDICATORS = {
    "소비접근성": ["대규모점포", "일반음식점"],
    "서비스인프라": ["관광숙박", "동물병원", "목욕탕", "미용업", "세탁업", "약국", "병원", "의원", "헬스장"],
    "공공문화인프라": ["공연장", "박물관,미술관", "영화관", "우체국", "공원", "주민센터"],
    "교육": ["고등학교", "중학교", "초등학교"],
    "교통": ["지하철", "버스정류장", "버스터미널", "철도역"],
    "디지털": ["배달금액", "배달건수", "온라인금액", "온라인건수"],
}

CATEGORY_WEIGHTS = {
    "소비접근성": 0.20,
    "서비스인프라": 0.20,
    "공공문화인프라": 0.15,
    "교육": 0.15,
    "교통": 0.15,
    "디지털": 0.15,
}

REGION_COLUMNS = ["시도명", "시군구명", "법정동명"]


def available_columns(df: pd.DataFrame, columns: list[str]) -> list[str]:
    return [col for col in columns if col in df.columns]


def calculate_category_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate category-level and total location convenience scores."""
    result = df.copy()

    scale_targets: list[str] = []
    for columns in CATEGORY_INDICATORS.values():
        scale_targets.extend(available_columns(result, columns))
    result = minmax_scale(result, sorted(set(scale_targets)))

    total = 0
    used_weight_sum = 0
    for category, columns in CATEGORY_INDICATORS.items():
        cols = available_columns(result, columns)
        score_col = f"{category}_점수"
        if not cols:
            result[score_col] = 0.0
            continue

        result[score_col] = result[cols].mean(axis=1)
        weight = CATEGORY_WEIGHTS.get(category, 0)
        total = total + result[score_col] * weight
        used_weight_sum += weight

    if used_weight_sum:
        result["생활편의_종합점수"] = total / used_weight_sum * 100
    else:
        result["생활편의_종합점수"] = 0.0

    return result


def score_file(input_path: str | Path, output_path: str | Path) -> pd.DataFrame:
    df = read_csv(input_path)
    preprocessed = preprocess_lawdong_indicators(df)
    scored = calculate_category_scores(preprocessed)
    scored = scored.sort_values("생활편의_종합점수", ascending=False)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(output_path, index=False, encoding="utf-8-sig")
    return scored


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Calculate law-dong location convenience scores.")
    parser.add_argument("--input", required=True, help="Input indicator CSV path")
    parser.add_argument("--output", required=True, help="Output score CSV path")
    args = parser.parse_args()

    score_file(args.input, args.output)
