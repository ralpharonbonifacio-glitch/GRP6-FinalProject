"""Publication-quality visualizations for Philippine Palay and Corn analysis."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

matplotlib.use("Agg")



def _short_region(name: str) -> str:
    """Shorten long PSA region names for clean chart axis labels."""
    replacements = {
        "Region I (Ilocos Region)": "Region I (Ilocos)",
        "Region II (Cagayan Valley)": "Region II (Cagayan Valley)",
        "Region III (Central Luzon)": "Region III (Central Luzon)",
        "Region IV-A (CALABARZON)": "Region IV-A (CALABARZON)",
        "MIMAROPA Region": "MIMAROPA",
        "Region V (Bicol Region)": "Region V (Bicol)",
        "Region VI (Western Visayas)": "Region VI (W. Visayas)",
        "Region VII (Central Visayas)": "Region VII (C. Visayas)",
        "Region VIII (Eastern Visayas)": "Region VIII (E. Visayas)",
        "Region IX (Zamboanga Peninsula)": "Region IX (Zamboanga)",
        "Region X (Northern Mindanao)": "Region X (N. Mindanao)",
        "Region XI (Davao Region)": "Region XI (Davao)",
        "Region XII (SOCCSKSARGEN)": "Region XII (SOCCSKSARGEN)",
        "Region XIII (Caraga)": "Region XIII (Caraga)",
        "Cordillera Administrative Region (CAR)": "CAR",
        "Bangsamoro Autonomous Region in Muslim Mindanao (BARMM)": "BARMM",
        "National Capital Region (NCR)": "NCR",
    }
    return replacements.get(name, name)