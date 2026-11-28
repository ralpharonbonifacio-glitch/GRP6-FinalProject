"""
Data Acquisition and Validation Module for PSA OpenSTAT Palay and Corn Datasets.
Author: Ralph Aron Bonifacio (Group 6 - DSA4153)
"""

import logging
from pathlib import Path
from typing import List, Optional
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
    """Load a PSA OpenSTAT CSV file and check required columns."""
    resolved_path = resolve_repo_path(filepath)
    req_cols = required_columns or EXPECTED_KEY_COLUMNS

    logger.info("Loading PSA dataset from: %s", resolved_path)
    df = pd.read_csv(resolved_path, header=header_row, dtype=str)

    if df.empty:
        raise DataValidationError(f"Loaded dataset from '{resolved_path}' is empty.")

    missing_cols = [col for col in req_cols if col not in df.columns]
    if missing_cols:
        raise DataValidationError(
            f"Missing required columns {missing_cols} in '{resolved_path}'."
        )

    logger.info("Loaded '%s' with shape %s.", resolved_path.name, df.shape)
    return df


if __name__ == "__main__":
    prod = load_psa_csv(DEFAULT_PROD_PATH)
    area = load_psa_csv(DEFAULT_AREA_PATH)

"""
Data Acquisition and Validation Module for PSA OpenSTAT Palay and Corn Datasets.
Author: Ralph Aron Bonifacio (Group 6 - DSA4153)
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional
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
    """Load a PSA OpenSTAT CSV file and check required columns."""
    resolved_path = resolve_repo_path(filepath)
    req_cols = required_columns or EXPECTED_KEY_COLUMNS

    logger.info("Loading PSA dataset from: %s", resolved_path)
    df = pd.read_csv(resolved_path, header=header_row, dtype=str)

    if df.empty:
        raise DataValidationError(f"Loaded dataset from '{resolved_path}' is empty.")

    missing_cols = [col for col in req_cols if col not in df.columns]
    if missing_cols:
        raise DataValidationError(
            f"Missing required columns {missing_cols} in '{resolved_path}'."
        )

    logger.info("Loaded '%s' with shape %s.", resolved_path.name, df.shape)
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


if __name__ == "__main__":
    prod = load_psa_csv(DEFAULT_PROD_PATH)
    area = load_psa_csv(DEFAULT_AREA_PATH)
    inspect_raw_quality(prod, "Volume of Production")
    inspect_raw_quality(area, "Area Harvested")
    validate_integration_keys(prod, area, strict=True)