"""Unit tests for visualization helpers and figure generation."""

from src.visualize import _short_region


def test_short_region_abbreviates_known_psa_labels() -> None:
    assert _short_region("Bangsamoro Autonomous Region in Muslim Mindanao (BARMM)") == "BARMM"
    assert _short_region("Cordillera Administrative Region (CAR)") == "CAR"
    assert _short_region("Region VI (Western Visayas)") == "Region VI (W. Visayas)"
    assert _short_region("Custom Region") == "Custom Region"