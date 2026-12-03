"""
Data Acquisition and Validation Module for Palay and Corn Datasets (PSA OpenSTAT).
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

DEFAULT_PROD_PATH = Path(
    "data/raw/Palay and Corn- Volume of Production in Metric Tons by "
    "Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv"
)
DEFAULT_AREA_PATH = Path(
    "data/raw/Palay and Corn- Area Harvested in Hectares by "
    "Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv"
)

EXPECTED_KEY_COLUMNS = ["Ecosystem/Croptype", "Geolocation"]
EXPECTED_CROPTYPES = {
    "Irrigated Palay",
    "Rainfed Palay",
    "Palay",
    "White Corn",
    "Yellow Corn",
    "Corn",
}


class DataValidationError(Exception):
    """Custom exception raised when dataset validation checks fail."""


def resolve_repo_path(relative_path: Path | str) -> Path:
    """Resolve a path relative to the repository root regardless of working directory."""
    path = Path(relative_path)
    if path.exists():
        return path
    parent_candidate = Path("..") / path
    if parent_candidate.exists():
        return parent_candidate
    raise FileNotFoundError(f"Dataset file not found at '{path}' or '{parent_candidate}'.")


def load_psa_csv(
    filepath: Path | str,
    header_row: int = 1,
    required_columns: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Load a PSA OpenSTAT CSV file and validate required columns and basic structure.

    Parameters
    ----------
    filepath : Path or str
        Path to the raw or sample CSV file.
    header_row : int, default=1
        Row index containing column names (row 0 in PSA CSVs is the dataset title).
    required_columns : list of str, optional
        Columns required to exist in the loaded DataFrame. Defaults to EXPECTED_KEY_COLUMNS.

    Returns
    -------
    pd.DataFrame
        Loaded dataset with validated required columns.
    """
    resolved_path = resolve_repo_path(filepath)
    req_cols = required_columns or EXPECTED_KEY_COLUMNS

    logger.info("Loading PSA dataset from: %s", resolved_path)
    try:
        df = pd.read_csv(resolved_path, header=header_row, dtype=str)
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError(f"Loaded dataset from '{resolved_path}' is empty.") from exc

    df.columns = [str(c).strip() for c in df.columns]
    missing_cols = [col for col in req_cols if col not in df.columns]

    # Auto-fallback to header=0 if a synthetic/test CSV omits the PSA title banner row
    if missing_cols and header_row == 1:
        df_alt = pd.read_csv(resolved_path, header=0, dtype=str)
        df_alt.columns = [str(c).strip() for c in df_alt.columns]
        if not [col for col in req_cols if col not in df_alt.columns]:
            df = df_alt
            missing_cols = []

    if df.dropna(how="all").empty:
        raise DataValidationError(f"Loaded dataset from '{resolved_path}' is empty.")

    if missing_cols:
        raise DataValidationError(
            f"Missing required columns {missing_cols} in '{resolved_path}'."
        )

    logger.info(
        "Successfully loaded '%s' with shape %s (rows=%d, cols=%d).",
        resolved_path.name,
        df.shape,
        df.shape[0],
        df.shape[1],
    )
    return df


def inspect_raw_quality(df: pd.DataFrame, dataset_name: str = "Dataset") -> Dict[str, object]:
    """Generate a structural and data quality summary for a raw PSA dataset."""
    if df.empty:
        raise DataValidationError(f"{dataset_name} cannot be empty during inspection.")

    nan_count = int(df.isna().sum().sum())
    double_dot_count = int((df == "..").sum().sum())
    unique_crops = set(df["Ecosystem/Croptype"].dropna().unique())
    unique_geos = int(df["Geolocation"].nunique())
    dup_keys = int(df.duplicated(subset=EXPECTED_KEY_COLUMNS).sum())

    if unique_crops != EXPECTED_CROPTYPES:
        logger.warning(
            "%s croptypes differ from expected set. Found: %s",
            dataset_name,
            unique_crops,
        )

    summary = {
        "dataset": dataset_name,
        "rows": df.shape[0],
        "columns": df.shape[1],
        "nan_count": nan_count,
        "double_dot_sentinel_count": double_dot_count,
        "unique_croptype_count": len(unique_crops),
        "unique_geolocation_count": unique_geos,
        "duplicate_key_rows": dup_keys,
    }
    logger.info("Quality summary for %s: %s", dataset_name, summary)
    return summary


def validate_integration_keys(
    prod_df: pd.DataFrame,
    area_df: pd.DataFrame,
    key_columns: Optional[List[str]] = None,
    strict: bool = True,
) -> Dict[str, object]:
    """
    Validate key alignment, uniqueness, and match rate between Production and Area datasets.
    Used both on raw datasets and after cleaning/filtering to 2016-2026.
    """
    keys = key_columns or EXPECTED_KEY_COLUMNS

    for name, df in [("Production", prod_df), ("Area Harvested", area_df)]:
        missing = [k for k in keys if k not in df.columns]
        if missing:
            raise DataValidationError(f"{name} dataset is missing key columns: {missing}")

    prod_dups = int(prod_df.duplicated(subset=keys).sum())
    area_dups = int(area_df.duplicated(subset=keys).sum())

    prod_keys = prod_df[keys].drop_duplicates()
    area_keys = area_df[keys].drop_duplicates()

    merged_keys = prod_keys.merge(area_keys, on=keys, how="outer", indicator=True)
    both_count = int((merged_keys["_merge"] == "both").sum())
    left_only = merged_keys.loc[merged_keys["_merge"] == "left_only", keys].to_dict("records")
    right_only = merged_keys.loc[merged_keys["_merge"] == "right_only", keys].to_dict("records")

    report = {
        "key_columns": keys,
        "production_unique_keys": len(prod_keys),
        "area_unique_keys": len(area_keys),
        "production_duplicate_keys": prod_dups,
        "area_duplicate_keys": area_dups,
        "matched_keys": both_count,
        "unmatched_in_production": len(left_only),
        "unmatched_in_area": len(right_only),
        "match_rate_pct": round((both_count / max(len(prod_keys), 1)) * 100, 2),
    }

    logger.info("Integration key validation report: %s", report)

    if strict and (prod_dups > 0 or area_dups > 0 or left_only or right_only):
        raise DataValidationError(
            f"Integration key validation failed: {report} | "
            f"Left-only sample: {left_only[:3]} | Right-only sample: {right_only[:3]}"
        )

    return report


def generate_sample_datasets(
    prod_df: pd.DataFrame,
    area_df: pd.DataFrame,
    output_dir: Path | str = "data/sample",
    start_year: int = 2016,
    end_year: int = 2026,
    n_rows: int = 20,
) -> Tuple[Path, Path]:
    """Create reproducible 2016-2026 sample CSVs for rapid testing by group members."""
    year_prefixes = tuple(str(y) for y in range(start_year, end_year + 1))
    selected_cols = [
        col
        for col in prod_df.columns
        if col in EXPECTED_KEY_COLUMNS or col.startswith(year_prefixes)
    ]

    out_path = Path(output_dir)
    if not out_path.exists() and (Path("..") / out_path).exists():
        out_path = Path("..") / out_path
    out_path.mkdir(parents=True, exist_ok=True)

    prod_sample_path = out_path / "production_sample.csv"
    area_sample_path = out_path / "area_sample.csv"

    prod_df[selected_cols].head(n_rows).to_csv(prod_sample_path, index=False)
    area_df[selected_cols].head(n_rows).to_csv(area_sample_path, index=False)

    logger.info(
        "Saved sample datasets (%d rows x %d cols) to '%s' and '%s'.",
        n_rows,
        len(selected_cols),
        prod_sample_path,
        area_sample_path,
    )
    return prod_sample_path, area_sample_path


def load_both_raw_datasets(
    prod_path: Path | str = DEFAULT_PROD_PATH,
    area_path: Path | str = DEFAULT_AREA_PATH,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Convenience wrapper to load and validate both PSA raw datasets together."""
    prod_df = load_psa_csv(prod_path)
    area_df = load_psa_csv(area_path)
    validate_integration_keys(prod_df, area_df, strict=True)
    return prod_df, area_df


if __name__ == "__main__":
    prod, area = load_both_raw_datasets()
    inspect_raw_quality(prod, "Volume of Production")
    inspect_raw_quality(area, "Area Harvested")
    generate_sample_datasets(prod, area)