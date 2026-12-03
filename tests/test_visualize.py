"""Unit and smoke tests for visualization generation."""

from pathlib import Path

import pandas as pd

from src.visualize import plot_q1_production_change, plot_q2_area_change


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