"""Automated unit tests for src/clean_area.py."""

import numpy as np
import pandas as pd
import pytest

from src.clean_area import (
    clean_area_dataset,
    classify_geo_level,
    filter_scope_columns,
    run_area_cleaning_pipeline,
    standardize_geolocation,
)
from src.data_acquisition import DataValidationError


def test_classify_and_standardize_geolocation():
    assert classify_geo_level("PHILIPPINES") == "National"
    assert classify_geo_level("..REGION I (ILOCOS REGION)") == "Region"
    assert classify_geo_level("....Ilocos Norte") == "Province"
    assert classify_geo_level("Unknown Area") == "Other"

    assert standardize_geolocation("PHILIPPINES") == "PHILIPPINES"
    assert standardize_geolocation("..REGION I (ILOCOS REGION)") == "REGION I (ILOCOS REGION)"
    assert standardize_geolocation("....Ilocos Norte") == "Ilocos Norte"


def test_clean_area_dataset_normal_and_sentinels():
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Palay", "Irrigated Palay"],
            "Geolocation": ["PHILIPPINES", "....Ilocos Norte"],
            "2015 Annual": ["5000.0", "100.0"],
            "2016 Quarter 1": ["1200.5", ".."],
            "2026 Annual": ["..", "55.25"],
        }
    )
    cleaned, summary = clean_area_dataset(raw, start_year=2016, end_year=2026)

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
    assert summary["sentinel_double_dot_before"] == 2
    assert summary["nan_after"] == 2


def test_clean_area_rejects_negative_values():
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["White Corn"],
            "Geolocation": ["PHILIPPINES"],
            "2020 Annual": ["-15.0"],
        }
    )
    with pytest.raises(DataValidationError):
        clean_area_dataset(raw)


def test_filter_scope_columns_missing_year_range():
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Corn"],
            "Geolocation": ["PHILIPPINES"],
            "1990 Annual": ["100.0"],
        }
    )
    with pytest.raises(DataValidationError):
        filter_scope_columns(raw, start_year=2016, end_year=2026)


def test_run_area_cleaning_pipeline_end_to_end(tmp_path):
    cleaned_df, summary = run_area_cleaning_pipeline(output_dir=tmp_path)
    out_file = tmp_path / "area_cleaned_2016_2026.csv"

    assert out_file.exists()
    assert cleaned_df.shape == (654, 81)
    assert summary["sentinel_double_dot_before"] == 6300
    assert summary["nan_after"] == 6300
    assert summary["duplicate_keys_after"] == 0