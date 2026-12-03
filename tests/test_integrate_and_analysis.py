"""Unit tests for integration and analytical modules"""

import numpy as np
import pandas as pd
import pytest

from src.analysis import (
    compute_area_production_relationship,
    compute_metric_change,
    filter_regional_annual,
)
from src.integrate import MERGE_KEYS, integrate_datasets


def _sample_cleaned_frames():
    prod = pd.DataFrame({
        "Ecosystem/Croptype": ["Palay", "Palay", "Palay", "Corn", "Corn", "Corn"],
        "Geolocation": ["Region I", "Region I", "Region I", "Region I", "Region I", "Region I"],
        "year": [2016, 2017, 2018, 2016, 2017, 2018],
        "period": ["Annual"] * 6,
        "production": [1000.0, 1200.0, 1500.0, 500.0, 550.0, 600.0],
    })
    area = pd.DataFrame({
        "Ecosystem/Croptype": ["Palay", "Palay", "Palay", "Corn", "Corn", "Corn"],
        "Geolocation": ["Region I", "Region I", "Region I", "Region I", "Region I", "Region I"],
        "year": [2016, 2017, 2018, 2016, 2017, 2018],
        "period": ["Annual"] * 6,
        "area_harvested": [250.0, 300.0, 300.0, 200.0, 220.0, 240.0],
    })
    return prod, area


def test_integrate_exact_match_and_yield():
    prod, area = _sample_cleaned_frames()
    integrated, qa = integrate_datasets(prod, area)

    assert qa["matched_both_rows"] == 6
    assert qa["unmatched_left_only_rows"] == 0
    assert qa["unmatched_right_only_rows"] == 0
    assert qa["post_merge_duplicate_keys"] == 0
    assert not integrated.duplicated(subset=MERGE_KEYS).any()

    palay_2016 = integrated[
        (integrated["ecosystem_croptype"] == "Palay") & (integrated["year"] == 2016)
    ]
    assert np.isclose(palay_2016["yield_mt_per_ha"].iloc[0], 4.0)


def test_integrate_raises_on_duplicate_keys():
    prod, area = _sample_cleaned_frames()
    prod_dup = pd.concat([prod, prod.iloc[[0]]], ignore_index=True)

    with pytest.raises(ValueError, match="Duplicate integration keys"):
        integrate_datasets(prod_dup, area)


def test_integrate_tracks_unmatched_and_zero_area_safe_yield():
    prod, area = _sample_cleaned_frames()
    area.loc[0, "area_harvested"] = 0.0
    area = area.iloc[:-1].copy()

    integrated, qa = integrate_datasets(prod, area)
    assert qa["unmatched_left_only_rows"] == 1
    assert qa["matched_both_rows"] == 5
    assert np.isnan(integrated.loc[integrated["area_ha"] == 0.0, "yield_mt_per_ha"].iloc[0])


def test_analysis_outputs_valid_changes_and_correlations():
    prod, area = _sample_cleaned_frames()
    integrated, _ = integrate_datasets(prod, area)
    regional, start_year, end_year = filter_regional_annual(integrated)

    assert (start_year, end_year) == (2016, 2018)

    q1 = compute_metric_change(regional, "production_mt", start_year, end_year)
    palay_q1 = q1[q1["crop"] == "Palay"].iloc[0]
    assert np.isclose(palay_q1["abs_change"], 500.0)
    assert np.isclose(palay_q1["pct_change"], 50.0)

    q3 = compute_area_production_relationship(regional, start_year, end_year)
    corn_r = q3[(q3["scope"] == "Regional Time Series") & (q3["crop"] == "Corn")]["pearson_r"].iloc[0]
    assert np.isclose(corn_r, 1.0)
    assert q3["pearson_r"].dropna().between(-1.0, 1.0).all()

def test_integrate_infers_dotted_geo_levels_accurately():
    """Regression test: verify '..' maps to Region and '....' maps to Province."""
    prod = pd.DataFrame({
        "Ecosystem/Croptype": ["Palay", "Palay", "Palay"],
        "Geolocation": ["PHILIPPINES", "..REGION I (ILOCOS REGION)", "....Ilocos Norte"],
        "year": [2020, 2020, 2020],
        "period": ["Annual", "Annual", "Annual"],
        "production": [10000.0, 2000.0, 500.0],
    })
    area = pd.DataFrame({
        "Ecosystem/Croptype": ["Palay", "Palay", "Palay"],
        "Geolocation": ["PHILIPPINES", "..REGION I (ILOCOS REGION)", "....Ilocos Norte"],
        "year": [2020, 2020, 2020],
        "period": ["Annual", "Annual", "Annual"],
        "area_harvested": [2500.0, 500.0, 125.0],
    })
    integrated, _ = integrate_datasets(prod, area)
    levels = dict(zip(integrated["geo_name"], integrated["geo_level"]))
    assert levels == {
        "PHILIPPINES": "National",
        "REGION I (ILOCOS REGION)": "Region",
        "Ilocos Norte": "Province",
    }