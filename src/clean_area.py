"""
Area Harvested Data Cleaning Module (2016-2026 Scope)
Group 6 - DSA4153 Final Project

Cleans and standardizes the PSA OpenSTAT Area Harvested dataset for
integration with the Volume of Production dataset.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.data_acquisition import (
    DEFAULT_AREA_PATH,
    DataValidationError,
    load_psa_csv,
)

logger = logging.getLogger(__name__)

DEFAULT_PROCESSED_DIR = Path("data/processed")
AREA_CLEANED_FILENAME = "area_cleaned_2016_2026.csv"
AGGREGATE_CROPTYPES = {"Palay", "Corn"}


def classify_geo_level(raw_geo: str) -> str:
    """Classify PSA Geolocation hierarchy based on leading dot prefixes."""
    text = str(raw_geo).strip()
    if text == "PHILIPPINES":
        return "National"
    if text.startswith("...."):
        return "Province"
    if text.startswith(".."):
        return "Region"
    return "Other"


def standardize_geolocation(raw_geo: str) -> str:
    """Remove PSA hierarchical dot prefixes ('..', '....') and trim whitespace."""
    return str(raw_geo).strip().lstrip(".").strip()


SENTINEL_TOKENS = {
    "..": np.nan,
    ".": np.nan,
    "-": np.nan,
    "": np.nan,
    "nan": np.nan,
    "NaN": np.nan,
    "NAN": np.nan,
    "None": np.nan,
    "null": np.nan,
    "NULL": np.nan,
    "na": np.nan,
    "NA": np.nan,
    "n/a": np.nan,
    "N/A": np.nan,
}


def parse_numeric_series(series: pd.Series, col_name: str) -> pd.Series:
    """Parse PSA numeric series safely, converting sentinels to NaN and rejecting Inf/non-numeric tokens."""
    if pd.api.types.is_numeric_dtype(series):
        num = pd.to_numeric(series, errors="raise").astype("float64")
    else:
        cleaned = (
            series.astype(str)
            .str.strip()
            .str.replace(",", "", regex=False)
            .replace(SENTINEL_TOKENS)
        )
        try:
            num = pd.to_numeric(cleaned, errors="raise").astype("float64")
        except (ValueError, TypeError) as exc:
            raise DataValidationError(
                f"Non-numeric token encountered in column '{col_name}'."
            ) from exc

    if np.isinf(num.to_numpy(dtype=np.float64)).any():
        raise DataValidationError(
            f"Infinite value encountered in column '{col_name}'."
        )
    return num


def filter_scope_columns(
    df: pd.DataFrame,
    start_year: int = 2016,
    end_year: int = 2026,
) -> pd.DataFrame:
    """Keep identifier columns and period columns within [start_year, end_year]."""
    if start_year > end_year:
        raise DataValidationError(
            f"Invalid year range: start_year ({start_year}) > end_year ({end_year})."
        )
    missing_ids = [c for c in ("Ecosystem/Croptype", "Geolocation") if c not in df.columns]
    if missing_ids:
        raise DataValidationError(f"Missing required identifier columns: {missing_ids}")
    if df.dropna(how="all").empty:
        raise DataValidationError("Input dataset cannot be empty.")

    valid_years = {str(yr) for yr in range(start_year, end_year + 1)}
    period_cols = [
        col for col in df.columns
        if col not in ("Ecosystem/Croptype", "Geolocation")
        and str(col).strip().split()[0] in valid_years
    ]
    if not period_cols:
        raise DataValidationError(
            f"No period columns found for years {start_year}-{end_year}."
        )
    return df[["Ecosystem/Croptype", "Geolocation"] + period_cols].copy()


def clean_area_dataset(
    raw_df: pd.DataFrame,
    start_year: int = 2016,
    end_year: int = 2026,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """
    Clean PSA Area Harvested DataFrame for 2016-2026 analysis.

    Steps:
    1. Filter columns to identifier fields plus 2016-2026 period columns.
    2. Replace PSA '..' sentinel strings with NaN and cast period columns to float64.
    3. Classify geographic hierarchy ('National', 'Region', 'Province') and strip dot prefixes.
    4. Flag aggregate crop categories ('Palay', 'Corn') to prevent double-counting.
    5. Verify uniqueness of (Ecosystem/Croptype, Geolocation) integration keys.

    Returns:
        Tuple of (cleaned DataFrame, before-and-after quality summary dict).
    """
    scoped = filter_scope_columns(raw_df, start_year=start_year, end_year=end_year)
    period_cols = [
        c for c in scoped.columns if c not in ("Ecosystem/Croptype", "Geolocation")
    ]

    sentinel_before = int(scoped[period_cols].eq("..").sum().sum())
    nan_before = int(scoped[period_cols].isna().sum().sum())

    cleaned = scoped.copy()

    if cleaned["Ecosystem/Croptype"].isna().any() or cleaned["Geolocation"].isna().any():
        raise DataValidationError("Missing values found in 'Ecosystem/Croptype' or 'Geolocation'.")

    # Standardize sentinel values and convert numeric columns to float64
    for col in period_cols:
        cleaned[col] = parse_numeric_series(cleaned[col], col)

    # Standardize Geolocation labels and add hierarchy metadata
    cleaned["geo_level"] = cleaned["Geolocation"].apply(classify_geo_level)
    cleaned["Geolocation"] = cleaned["Geolocation"].apply(standardize_geolocation)
    cleaned["Ecosystem/Croptype"] = cleaned["Ecosystem/Croptype"].str.strip()
    cleaned["is_aggregate_crop"] = cleaned["Ecosystem/Croptype"].isin(AGGREGATE_CROPTYPES)

    # Reorder columns so metadata precedes period values
    meta_cols = ["Ecosystem/Croptype", "is_aggregate_crop", "geo_level", "Geolocation"]
    cleaned = cleaned[meta_cols + period_cols]

    # Verify zero duplicate keys after string standardization
    dup_keys = int(cleaned.duplicated(subset=["Ecosystem/Croptype", "Geolocation"]).sum())
    if dup_keys > 0:
        raise DataValidationError(
            f"Cleaning introduced {dup_keys} duplicate (Ecosystem/Croptype, Geolocation) keys."
        )

    nan_after = int(cleaned[period_cols].isna().sum().sum())
    area_mat = cleaned[period_cols].to_numpy(dtype=np.float64)
    negative_values = int(np.sum(np.isfinite(area_mat) & (area_mat < 0)))
    if negative_values > 0:
        raise DataValidationError(
            f"Found {negative_values} negative area harvested values after cleaning."
        )

    summary = {
        "dataset": "Area Harvested (2016-2026)",
        "rows_before": int(raw_df.shape[0]),
        "cols_before": int(raw_df.shape[1]),
        "rows_after": int(cleaned.shape[0]),
        "cols_after": int(cleaned.shape[1]),
        "period_columns_count": len(period_cols),
        "sentinel_double_dot_before": sentinel_before,
        "nan_before": nan_before,
        "nan_after": nan_after,
        "geo_level_counts": cleaned["geo_level"].value_counts().to_dict(),
        "duplicate_keys_after": dup_keys,
    }
    logger.info("Area cleaning summary: %s", summary)
    return cleaned, summary

def run_area_cleaning_pipeline(
    raw_path: str | Path = DEFAULT_AREA_PATH,
    output_dir: str | Path = DEFAULT_PROCESSED_DIR,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load raw Area Harvested CSV, clean 2016-2026 records, and export processed CSV."""
    raw_df = load_psa_csv(raw_path)
    cleaned_df, summary = clean_area_dataset(raw_df)

    out_path = Path(output_dir) / AREA_CLEANED_FILENAME
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(out_path, index=False)
    logger.info(
        "Saved cleaned Area Harvested dataset (%d rows x %d cols) to '%s'.",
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
    run_area_cleaning_pipeline()