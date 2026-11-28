"""
Automated unit tests for src/numpy_metrics.py.
"""

import numpy as np
import pandas as pd
import pytest

from src.data_acquisition import DataValidationError
from src.numpy_metrics import (
    compute_descriptive_stats,
    compute_period_growth_rate,
    compute_regional_shares,
    compute_yield_dataframe,
    compute_yield_mt_per_ha,
    run_numpy_metrics_pipeline,
)


def test_compute_yield_mt_per_ha_normal_and_zero_guard():
    """Verify MT/ha yield calculation and safe NaN handling for zero/NaN area."""
    prod = np.array([1000.0, 500.0, np.nan, 300.0])
    area = np.array([250.0, 0.0, 100.0, np.nan])

    yld = compute_yield_mt_per_ha(prod, area)
    assert yld[0] == pytest.approx(4.0)
    assert np.isnan(yld[1])
    assert np.isnan(yld[2])
    assert np.isnan(yld[3])


def test_compute_yield_rejects_shape_mismatch_and_negatives():
    """Verify DataValidationError on mismatched shapes or negative inputs."""
    with pytest.raises(DataValidationError):
        compute_yield_mt_per_ha(np.array([100.0, 200.0]), np.array([50.0]))

    with pytest.raises(DataValidationError):
        compute_yield_mt_per_ha(np.array([-10.0]), np.array([50.0]))


def test_compute_period_growth_rate():
    """Verify YoY percentage growth calculation and NaN padding on initial periods."""
    series = np.array([100.0, 120.0, 90.0, 0.0, 50.0])
    growth = compute_period_growth_rate(series, lag=1)

    assert np.isnan(growth[0])
    assert growth[1] == pytest.approx(20.0)
    assert growth[2] == pytest.approx(-25.0)
    assert growth[3] == pytest.approx(-100.0)
    assert np.isnan(growth[4])  # division by 0.0 previous value -> NaN


def test_compute_regional_shares():
    """Verify regional percentage contribution relative to National totals."""
    regional = np.array(
        [
            [250.0, 300.0],
            [750.0, 700.0],
        ]
    )
    national = np.array([1000.0, 1000.0])

    shares = compute_regional_shares(regional, national)
    assert shares.shape == (2, 2)
    assert shares[0, 0] == pytest.approx(25.0)
    assert shares[1, 0] == pytest.approx(75.0)
    assert shares[0, 1] == pytest.approx(30.0)
    assert shares[1, 1] == pytest.approx(70.0)


def test_compute_descriptive_stats():
    """Verify NaN-safe descriptive statistics."""
    arr = np.array([10.0, 20.0, 30.0, 40.0, np.nan])
    stats = compute_descriptive_stats(arr)

    assert stats["count"] == 4
    assert stats["mean"] == pytest.approx(25.0)
    assert stats["median"] == pytest.approx(25.0)
    assert stats["min"] == pytest.approx(10.0)
    assert stats["max"] == pytest.approx(40.0)
    assert stats["iqr"] == pytest.approx(15.0)


def test_compute_yield_dataframe_alignment():
    """Verify exact 1-to-1 key merge and yield output DataFrame."""
    keys = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Palay", "Corn"],
            "is_aggregate_crop": [True, True],
            "geo_level": ["National", "National"],
            "Geolocation": ["PHILIPPINES", "PHILIPPINES"],
        }
    )
    prod_df = keys.assign(**{"2020 Annual": [20000.0, 8000.0]})
    area_df = keys.assign(**{"2020 Annual": [5000.0, 2000.0]})

    yield_df = compute_yield_dataframe(prod_df, area_df)
    assert yield_df.shape == (2, 5)
    assert yield_df.loc[0, "2020 Annual"] == pytest.approx(4.0)
    assert yield_df.loc[1, "2020 Annual"] == pytest.approx(4.0)


def test_run_numpy_metrics_pipeline_on_area_dataset(tmp_path):
    """Verify pipeline generates National Area Harvested summary from processed CSV."""
    import shutil

    shutil.copy(
        "data/processed/area_cleaned_2016_2026.csv",
        tmp_path / "area_cleaned_2016_2026.csv",
    )
    res = run_numpy_metrics_pipeline(processed_dir=tmp_path)
    assert res["area_summary_rows"] == 6
    assert res["yield_computed"] is False