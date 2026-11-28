
"""
Cleans the PSA Volume of Production dataset for 2016-2026.
Group 6 - DSA4153 Final Project.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.clean_area import (
    AGGREGATE_CROPTYPES,
    DEFAULT_PROCESSED_DIR,
    classify_geo_level,
    filter_scope_columns,
    standardize_geolocation,
)

from src.data_acquisition import (
    DEFAULT_PROD_PATH,
    DataValidationError,
    load_psa_csv,
)

logger = logging.getLogger(__name__)

PROD_CLEANED_FILENAME = "prod_cleaned_2016_2026.csv"

PERIOD_COL_PATTERN = re.compile(r"^(19|20)\d{2}\s+")


def clean_production_dataset(
    raw_df: pd.DataFrame,
    start_year: int = 2016,
    end_year: int = 2026,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw PSA Volume of Production data for the requested year window."""

    scoped_df = filter_scope_columns(
        raw_df,
        start_year=start_year,
        end_year=end_year,
    )

    period_cols = [
        col for col in scoped_df.columns
        if PERIOD_COL_PATTERN.match(col)
    ]

    sentinel_double_dot_before = int(
        (scoped_df[period_cols] == "..").sum().sum()
    )

    nan_before = int(scoped_df[period_cols].isna().sum().sum())

    cleaned = scoped_df.copy()

    cleaned["Ecosystem/Croptype"] = (
        cleaned["Ecosystem/Croptype"].astype(str).str.strip()
    )

    cleaned["Geolocation"] = (
        cleaned["Geolocation"].astype(str).str.strip()
    )

    # Convert missing-value sentinels and numeric columns
    for col in period_cols:
        series_str = cleaned[col].astype(str).str.strip()

        series_str = series_str.replace({
            "..": np.nan,
            "": np.nan,
            "nan": np.nan,
            "None": np.nan,
        })

        try:
            cleaned[col] = pd.to_numeric(
                series_str,
                errors="raise",
            ).astype(np.float64)

        except (ValueError, TypeError) as exc:
            raise DataValidationError(
                f"Non-numeric token encountered in production column '{col}'."
            ) from exc

    # Reject negative production values
    numeric_matrix = cleaned[period_cols].to_numpy(dtype=np.float64)

    if np.any(numeric_matrix < 0):
        raise DataValidationError(
            "Negative Volume of Production values detected after cleaning."
        )

    # Standardize geographic information
    cleaned["geo_level"] = cleaned["Geolocation"].map(
        classify_geo_level
    )

    cleaned["Geolocation"] = cleaned["Geolocation"].map(
        standardize_geolocation
    )

    # Identify aggregate crop categories
    cleaned["is_aggregate_crop"] = (
        cleaned["Ecosystem/Croptype"].isin(AGGREGATE_CROPTYPES)
    )

    # Arrange columns in the required order
    ordered_cols = [
        "Ecosystem/Croptype",
        "is_aggregate_crop",
        "geo_level",
        "Geolocation",
        *period_cols,
    ]

    cleaned = cleaned[ordered_cols].reset_index(drop=True)

    # Check for duplicate integration keys
    duplicate_keys = int(
        cleaned.duplicated(
            subset=[
                "Ecosystem/Croptype",
                "geo_level",
                "Geolocation",
            ]
        ).sum()
    )

    if duplicate_keys > 0:
        raise DataValidationError(
            f"Found {duplicate_keys} duplicate production keys."
        )

    # Generate cleaning summary
    nan_after = int(cleaned[period_cols].isna().sum().sum())

    geo_counts = cleaned["geo_level"].value_counts().to_dict()

    summary: dict[str, Any] = {
        "dataset": f"Volume of Production ({start_year}-{end_year})",
        "rows_before": int(raw_df.shape[0]),
        "cols_before": int(raw_df.shape[1]),
        "rows_after": int(cleaned.shape[0]),
        "cols_after": int(cleaned.shape[1]),
        "period_columns_count": len(period_cols),
        "sentinel_double_dot_before": sentinel_double_dot_before,
        "nan_before": nan_before,
        "nan_after": nan_after,
        "geo_level_counts": geo_counts,
        "duplicate_keys_after": duplicate_keys,
    }

    logger.info("Production cleaning summary: %s", summary)

    return cleaned, summary


def run_production_cleaning_pipeline(
    raw_path: str | Path = DEFAULT_PROD_PATH,
    output_dir: str | Path = DEFAULT_PROCESSED_DIR,
    start_year: int = 2016,
    end_year: int = 2026,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load, clean, validate, and save the production dataset."""

    raw_df = load_psa_csv(raw_path)

    cleaned_df, summary = clean_production_dataset(
        raw_df,
        start_year=start_year,
        end_year=end_year,
    )

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    out_path = out_dir / PROD_CLEANED_FILENAME

    cleaned_df.to_csv(out_path, index=False)

    logger.info(
        "Saved cleaned Volume of Production dataset (%d rows x %d cols) to '%s'.",
        cleaned_df.shape[0],
        cleaned_df.shape[1],
        out_path,
    )

    return cleaned_df, summary


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )

    run_production_cleaning_pipeline()
