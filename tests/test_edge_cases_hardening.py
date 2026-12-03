from pathlib import Path
from typing import get_type_hints
import numpy as np
import pandas as pd
import pytest

import src.visualize as viz_mod
from src.analysis import filter_regional_annual, compute_area_production_relationship
from src.clean_area import clean_area_dataset, filter_scope_columns
from src.clean_production import clean_production_dataset
from src.data_acquisition import DataValidationError, load_psa_csv
from src.integrate import integrate_datasets
from src.numpy_metrics import (
    compute_descriptive_stats,
    compute_period_growth_rate,
    compute_yield_mt_per_ha,
)


def test_load_psa_csv_auto_fallback_header_zero(tmp_path: Path) -> None:
    csv_file = tmp_path / "no_banner.csv"
    csv_file.write_text(
        "Ecosystem/Croptype,Geolocation,2016 Annual,2025 Annual\n"
        "Palay,PHILIPPINES,17600000,20000000\n",
        encoding="utf-8",
    )
    df = load_psa_csv(csv_file)
    assert len(df) == 1
    assert df.loc[0, "Ecosystem/Croptype"] == "Palay"


def test_load_psa_csv_whitespace_only_raises(tmp_path: Path) -> None:
    csv_file = tmp_path / "blank_rows.csv"
    csv_file.write_text("Title Row\nEcosystem/Croptype,Geolocation,2016 Annual\n,,\n", encoding="utf-8")
    with pytest.raises(DataValidationError):
        load_psa_csv(csv_file)


def test_clean_handles_commas_and_alt_sentinels() -> None:
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["  Palay ", "Corn"],
            "Geolocation": ["PHILIPPINES", "..REGION I (ILOCOS REGION)"],
            "2016 Annual": ["17,627,245.50", "N/A"],
            "2025 Annual": ["-", "572,157.93"],
        }
    )
    cleaned_prod, _ = clean_production_dataset(raw)
    cleaned_area, _ = clean_area_dataset(raw)

    assert cleaned_prod.loc[0, "2016 Annual"] == pytest.approx(17627245.50)
    assert np.isnan(cleaned_prod.loc[0, "2025 Annual"])
    assert np.isnan(cleaned_area.loc[1, "2016 Annual"])
    assert cleaned_area.loc[1, "2025 Annual"] == pytest.approx(572157.93)


@pytest.mark.parametrize("bad_token", ["inf", "-inf", "Infinity", "abc"])
def test_clean_rejects_inf_and_corrupt_tokens(bad_token: str) -> None:
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": ["Palay"],
            "Geolocation": ["PHILIPPINES"],
            "2016 Annual": [bad_token],
        }
    )
    with pytest.raises(DataValidationError):
        clean_production_dataset(raw)
    with pytest.raises(DataValidationError):
        clean_area_dataset(raw)


def test_filter_scope_columns_rejects_inverted_years_and_missing_ids() -> None:
    df = pd.DataFrame({"Ecosystem/Croptype": ["Palay"], "Geolocation": ["PHILIPPINES"], "2020 Annual": ["100"]})
    with pytest.raises(DataValidationError):
        filter_scope_columns(df, start_year=2025, end_year=2020)

    with pytest.raises(DataValidationError):
        filter_scope_columns(pd.DataFrame({"2020 Annual": ["100"]}))


def test_clean_rejects_nan_key_identifiers() -> None:
    raw = pd.DataFrame(
        {
            "Ecosystem/Croptype": [np.nan],
            "Geolocation": ["PHILIPPINES"],
            "2016 Annual": ["100"],
        }
    )
    with pytest.raises(DataValidationError):
        clean_area_dataset(raw)
    with pytest.raises(DataValidationError):
        clean_production_dataset(raw)


def test_numpy_metrics_rejects_infinite_arrays() -> None:
    with pytest.raises(DataValidationError):
        compute_yield_mt_per_ha(np.array([100.0, np.inf]), np.array([50.0, 20.0]))
    with pytest.raises(DataValidationError):
        compute_period_growth_rate(np.array([100.0, np.inf, 120.0]))


def test_descriptive_stats_axis_single_valid_slice_no_warning() -> None:
    mat = np.array([[10.0, 20.0], [np.nan, 30.0], [np.nan, 40.0]])
    stats = compute_descriptive_stats(mat, axis=0)
    assert stats["count"].tolist() == [1, 3]
    assert np.isnan(stats["std"][0])
    assert stats["std"][1] == pytest.approx(10.0)


def test_integrate_raises_on_zero_matched_keys() -> None:
    prod = pd.DataFrame({"Ecosystem/Croptype": ["Palay"], "Geolocation": ["PHILIPPINES"], "2016 Annual": [100.0]})
    area = pd.DataFrame({"Ecosystem/Croptype": ["Corn"], "Geolocation": ["PHILIPPINES"], "2016 Annual": [50.0]})
    with pytest.raises(ValueError, match="0 matched records"):
        integrate_datasets(prod, area)


def test_analysis_raises_cleanly_when_no_valid_annual_rows() -> None:
    empty_panel = pd.DataFrame(
        {
            "ecosystem_croptype": ["Palay"],
            "geolocation": ["..REGION I"],
            "geo_name": ["REGION I"],
            "geo_level": ["Region"],
            "year": [2026],
            "period": ["Annual"],
            "production_mt": [np.nan],
            "area_ha": [np.nan],
            "yield_mt_per_ha": [np.nan],
        }
    )
    with pytest.raises(ValueError, match="No valid regional annual records"):
        filter_regional_annual(empty_panel)


def test_analysis_constant_series_returns_nan_correlations() -> None:
    df = pd.DataFrame(
        {
            "ecosystem_croptype": ["Palay"] * 4,
            "geo_name": ["REGION I"] * 4,
            "geo_level": ["Region"] * 4,
            "year": [2016, 2017, 2018, 2019],
            "period": ["Annual"] * 4,
            "production_mt": [1000.0] * 4,
            "area_ha": [250.0] * 4,
            "yield_mt_per_ha": [4.0] * 4,
        }
    )
    rel = compute_area_production_relationship(df, 2016, 2019)
    assert np.isnan(rel.loc[0, "pearson_r"])
    assert np.isnan(rel.loc[0, "spearman_r"])


def test_visualize_type_annotations_and_all_nan_heatmap(tmp_path: Path) -> None:
    hints = get_type_hints(viz_mod.generate_all_figures)
    assert "return" in hints

    nan_df = pd.DataFrame(
        {
            "crop": ["Palay", "Corn"],
            "geo_name": ["Region I", "Region II"],
            "geo_level": ["Region", "Region"],
            "period": ["Annual", "Annual"],
            "year": [2020, 2020],
            "production_mt": [np.nan, np.nan],
            "area_ha": [0.0, 0.0],
        }
    )
    out = viz_mod.plot_regional_yield_heatmap(nan_df, tmp_path / "nan_hm.png")
    assert out.exists() and out.stat().st_size > 5_000
