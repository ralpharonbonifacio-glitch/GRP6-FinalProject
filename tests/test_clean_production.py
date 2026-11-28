
"""
Automated unit tests for src/clean_production.py.
"""

import numpy as np
import pandas as pd
import pytest

from src.clean_production import (
    clean_production_dataset,
    run_production_cleaning_pipeline,
)

from src.data_acquisition import DataValidationError


def test_clean_production_dataset_normal_and_sentinels():
    """Verify year filtering, sentinel conversion, dtypes, and flags."""

    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Palay", "Rainfed Palay"],
            "Geolocation": ["PHILIPPINES", "....Ilocos Sur"],
            "2015 Annual": ["18000.0", "400.0"],
            "2016 Quarter 1": ["4500.75", ".."],
            "2026 Annual": ["..", "120.5"],
        }
    )

    cleaned, summary = clean_production_dataset(
        raw,
        start_year=2016,
        end_year=2026,
    )

    assert "2015 Annual" not in cleaned.columns

    assert list(cleaned.columns) == [
        "Ecosystem/Croptype",
        "is_aggregate_crop",
        "geo_level",
        "Geolocation",
        "2016 Quarter 1",
        "2026 Annual",
    ]

    assert cleaned["2016 Quarter 1"].dtype == np.float64
    assert cleaned["2026 Annual"].dtype == np.float64

    assert pd.isna(cleaned.loc[1, "2016 Quarter 1"])
    assert pd.isna(cleaned.loc[0, "2026 Annual"])

    assert bool(cleaned.loc[0, "is_aggregate_crop"]) is True
    assert bool(cleaned.loc[1, "is_aggregate_crop"]) is False

    assert cleaned.loc[1, "geo_level"] == "Province"
    assert cleaned.loc[1, "Geolocation"] == "Ilocos Sur"

    assert summary["sentinel_double_dot_before"] == 2
    assert summary["nan_after"] == 2


def test_clean_production_rejects_negative_values():
    """Verify negative production values raise DataValidationError."""

    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Yellow Corn"],
            "Geolocation": ["PHILIPPINES"],
            "2021 Annual": ["-25.0"],
        }
    )

    with pytest.raises(DataValidationError):
        clean_production_dataset(raw)


def test_clean_production_rejects_non_numeric_values():
    """Verify corrupted non-numeric values raise DataValidationError."""

    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Corn"],
            "Geolocation": ["PHILIPPINES"],
            "2021 Annual": ["invalid_text"],
        }
    )

    with pytest.raises(DataValidationError):
        clean_production_dataset(raw)


def test_run_production_cleaning_pipeline_end_to_end(tmp_path):
    """Verify the full pipeline exports the expected cleaned dataset."""

    cleaned_df, summary = run_production_cleaning_pipeline(
        output_dir=tmp_path
    )

    out_file = tmp_path / "prod_cleaned_2016_2026.csv"

    assert out_file.exists()
    assert cleaned_df.shape == (654, 81)

    assert summary["duplicate_keys_after"] == 0

    assert summary["geo_level_counts"] == {
        "Province": 546,
        "Region": 102,
        "National": 6,
    }
