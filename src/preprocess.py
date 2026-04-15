from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


REGION_COLUMNS = ["시도명", "시군구명", "법정동명"]
POPULATION_COLUMN = "인구수"


def read_csv(path: str | Path) -> pd.DataFrame:
    """Read a Korean CSV file with common encodings."""
    path = Path(path)
    last_error: Exception | None = None
    for encoding in ("utf-8-sig", "utf-8", "cp949", "euc-kr"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error:
        raise last_error
    raise ValueError(f"Unable to read file: {path}")


def clean_region_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize region key columns used for law-dong level joins."""
    result = df.copy()
    for col in REGION_COLUMNS:
        if col in result.columns:
            result[col] = (
                result[col]
                .astype(str)
                .str.replace(r"\s+", "", regex=True)
                .str.strip()
            )
    return result


def numeric_indicator_columns(df: pd.DataFrame) -> list[str]:
    """Return numeric columns excluding region and population metadata."""
    excluded = set(REGION_COLUMNS + [POPULATION_COLUMN, "인구수전체비중"])
    return [
        col
        for col in df.columns
        if col not in excluded and pd.api.types.is_numeric_dtype(df[col])
    ]


def coerce_numeric_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Convert non-key columns to numeric where possible."""
    result = df.copy()
    for col in result.columns:
        if col in REGION_COLUMNS:
            continue
        if result[col].dtype == "object":
            result[col] = (
                result[col]
                .astype(str)
                .str.replace("%", "", regex=False)
                .str.replace(",", "", regex=False)
            )
        result[col] = pd.to_numeric(result[col], errors="coerce")
    return result


def add_per_capita_features(df: pd.DataFrame, indicators: list[str] | None = None) -> pd.DataFrame:
    """Create per-capita indicators to reduce population-size bias."""
    result = df.copy()
    if POPULATION_COLUMN not in result.columns:
        return result

    pop = result[POPULATION_COLUMN].replace(0, np.nan)
    indicators = indicators or numeric_indicator_columns(result)
    for col in indicators:
        if col == POPULATION_COLUMN or col.endswith("_1인당"):
            continue
        result[f"{col}_1인당"] = result[col] / pop
    return result


def minmax_scale(df: pd.DataFrame, indicators: list[str] | None = None) -> pd.DataFrame:
    """Apply Min-Max scaling to selected numeric indicators."""
    result = df.copy()
    indicators = indicators or numeric_indicator_columns(result)
    for col in indicators:
        series = result[col].astype(float)
        min_value = series.min(skipna=True)
        max_value = series.max(skipna=True)
        if pd.isna(min_value) or pd.isna(max_value) or min_value == max_value:
            result[col] = 0.0
        else:
            result[col] = (series - min_value) / (max_value - min_value)
    return result


def preprocess_lawdong_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Run the lightweight preprocessing pipeline for sample execution."""
    result = clean_region_columns(df)
    result = coerce_numeric_indicators(result)
    result = result.fillna(0)
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Preprocess law-dong indicator data.")
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--output", required=True, help="Output CSV path")
    args = parser.parse_args()

    input_df = read_csv(args.input)
    output_df = preprocess_lawdong_indicators(input_df)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    output_df.to_csv(args.output, index=False, encoding="utf-8-sig")
