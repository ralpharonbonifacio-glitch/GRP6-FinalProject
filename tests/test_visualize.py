"""Unit and smoke tests for visualization generation."""

from pathlib import Path

import pandas as pd

from src.visualize import (
    generate_all_figures,
    plot_national_temporal_trends,
    plot_q1_production_change,
    plot_q2_area_change,
    plot_q3_area_vs_production_scatter,
    plot_regional_yield_heatmap,
)



def _sample_change_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "crop": ["Palay", "Palay", "Corn", "Corn"],
            "region": [
                "Region III (Central Luzon)",
                "Region VI (Western Visayas)",
                "Region II (Cagayan Valley)",
                "Region X (Northern Mindanao)",
            ],
            "abs_change": [500_000.0, -120_000.0, 350_000.0, -45_000.0],
            "pct_change": [15.1, -6.2, 20.5, -4.8],
        }
    )



def test_plot_q1_production_change(tmp_path: Path) -> None:
    out = plot_q1_production_change(_sample_change_df(), tmp_path / "f1.png")
    assert out.exists()
    assert out.stat().st_size > 10_000



def test_plot_q2_area_change(tmp_path: Path) -> None:
    out = plot_q2_area_change(_sample_change_df(), tmp_path / "f2.png")
    assert out.exists()
    assert out.stat().st_size > 10_000



def _sample_integrated_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "crop": ["Palay", "Palay", "Palay", "Palay", "Corn", "Corn", "Corn", "Corn"],
            "geolocation": [
                "PHILIPPINES",
                "PHILIPPINES",
                "Region III (Central Luzon)",
                "Region III (Central Luzon)",
                "PHILIPPINES",
                "PHILIPPINES",
                "Region II (Cagayan Valley)",
                "Region II (Cagayan Valley)",
            ],
            "geo_level": ["National", "National", "Region", "Region", "National", "National", "Region", "Region"],
            "period_type": ["Annual"] * 8,
            "year": [2016, 2025, 2016, 2025, 2016, 2025, 2016, 2025],
            "production_mt": [17_600_000.0, 20_000_000.0, 3_300_000.0, 3_800_000.0, 7_200_000.0, 8_500_000.0, 1_700_000.0, 2_050_000.0],
            "area_ha": [4_550_000.0, 4_800_000.0, 680_000.0, 730_000.0, 2_480_000.0, 2_600_000.0, 420_000.0, 460_000.0],
            "yield_mt_per_ha": [3.87, 4.17, 4.85, 5.21, 2.90, 3.27, 4.05, 4.46],
        }
    )



def test_plot_q3_area_vs_production_scatter(tmp_path: Path) -> None:
    out = plot_q3_area_vs_production_scatter(_sample_integrated_df(), output_path=tmp_path / "f3.png")
    assert out.exists()
    assert out.stat().st_size > 10_000



def test_plot_national_temporal_trends(tmp_path: Path) -> None:
    out = plot_national_temporal_trends(_sample_integrated_df(), tmp_path / "f4.png")
    assert out.exists()
    assert out.stat().st_size > 10_000



def test_plot_regional_yield_heatmap(tmp_path: Path) -> None:
    out = plot_regional_yield_heatmap(_sample_integrated_df(), tmp_path / "f5.png")
    assert out.exists()
    assert out.stat().st_size > 10_000



def test_generate_all_figures_from_processed_data(tmp_path: Path) -> None:
    outputs = generate_all_figures(processed_dir="data/processed", figures_dir=tmp_path)
    assert len(outputs) == 5
    for path in outputs.values():
        assert path.exists()
        assert path.stat().st_size > 20_000