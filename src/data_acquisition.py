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