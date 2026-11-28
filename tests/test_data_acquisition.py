"""
Automated unit tests for src/data_acquisition.py.
Author: Ralph Aron Bonifacio (Group 6 - DSA4153)
"""

import pandas as pd
import pytest

from src.data_acquisition import (
    DataValidationError,
    generate_sample_datasets,
    inspect_raw_quality,
    load_both_raw_datasets,
    load_psa_csv,
    validate_integration_keys,
)


def test_load_both_raw_datasets_normal():
    """Verify both raw PSA CSVs load with expected 654 x 282 shape and required columns."""
    prod, area = load_both_raw_datasets()
    assert prod.shape == (654, 282)
    assert area.shape == (654, 282)
    assert "Ecosystem/Croptype" in prod.columns
    assert "Geolocation" in area.columns


def test_load_psa_csv_missing_file():
    """Verify FileNotFoundError is raised when a file path does not exist."""
    with pytest.raises(FileNotFoundError):
        load_psa_csv("data/raw/non_existent_file.csv")


def test_load_psa_csv_missing_required_column(tmp_path):
    """Verify DataValidationError is raised when required key columns are missing."""
    bad_csv = tmp_path / "bad_header.csv"
    bad_csv.write_text("Title Row\nWrongCol1,WrongCol2\nval1,val2\n", encoding="utf-8")

    with pytest.raises(DataValidationError):
        load_psa_csv(bad_csv, header_row=1)


def test_load_psa_csv_empty_dataset(tmp_path):
    """Verify DataValidationError is raised when CSV has headers but zero rows."""
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("Title Row\nEcosystem/Croptype,Geolocation\n", encoding="utf-8")

    with pytest.raises(DataValidationError):
        load_psa_csv(empty_csv, header_row=1)


def test_inspect_raw_quality_counts():
    """Verify quality summary accurately counts sentinel '..' values and unique keys."""
    sample_df = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Irrigated Palay", "White Corn"],
            "Geolocation": ["PHILIPPINES", "..REGION I (ILOCOS REGION)"],
            "2026 Quarter 1": ["100.0", ".."],
            "2026 Annual": ["..", ".."],
        }
    )
    summary = inspect_raw_quality(sample_df, "Test Dataset")
    assert summary["rows"] == 2
    assert summary["nan_count"] == 0
    assert summary["double_dot_sentinel_count"] == 3
    assert summary["duplicate_key_rows"] == 0


def test_validate_integration_keys_detects_mismatch():
    """Verify strict key validation catches unmatched records between datasets."""
    prod = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Irrigated Palay", "White Corn"],
            "Geolocation": ["PHILIPPINES", "PHILIPPINES"],
        }
    )
    area = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Irrigated Palay", "Yellow Corn"],
            "Geolocation": ["PHILIPPINES", "PHILIPPINES"],
        }
    )
    with pytest.raises(DataValidationError):
        validate_integration_keys(prod, area, strict=True)


def test_validate_integration_keys_detects_duplicates():
    """Verify strict key validation catches duplicate (Ecosystem/Croptype, Geolocation) keys."""
    dup_df = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Irrigated Palay", "Irrigated Palay"],
            "Geolocation": ["PHILIPPINES", "PHILIPPINES"],
        }
    )
    with pytest.raises(DataValidationError):
        validate_integration_keys(dup_df, dup_df, strict=True)


def test_generate_sample_datasets(tmp_path):
    """Verify sample generator writes 2016-2026 subset CSVs with expected dimensions."""
    prod, area = load_both_raw_datasets()
    prod_out, area_out = generate_sample_datasets(prod, area, output_dir=tmp_path, n_rows=10)

    assert prod_out.exists()
    assert area_out.exists()

    prod_sample = pd.read_csv(prod_out)
    assert prod_sample.shape == (10, 79)
    assert "1987 Annual" not in prod_sample.columns
    assert "2026 Annual" in prod_sample.columns
    