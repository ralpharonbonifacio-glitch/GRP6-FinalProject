"""Publication-quality visualizations for Philippine Palay and Corn analysis (2016-2026)."""

from __future__ import annotations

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



def _plot_diverging_change(
    df: pd.DataFrame,
    output_path: Path | str,
    scale_divisor: float,
    unit_label: str,
    title_prefix: str,
    pos_color: str,
    neg_color: str,
    legend_note: str,
) -> Path:
    """Shared helper for Q1 and Q2 regional horizontal diverging bar charts."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    crops = [c for c in ["Palay", "Corn"] if c in df["crop"].unique()]
    if not crops:
        crops = sorted(df["crop"].unique().tolist())

    max_rows = max(int((df["crop"] == c).sum()) for c in crops) if crops else 1
    fig_height = max(5.2, max_rows * 0.44 + 1.8)

    fig, axes = plt.subplots(1, len(crops), figsize=(15, fig_height), dpi=300, sharey=False)
    if len(crops) == 1:
        axes = [axes]

    for ax, crop in zip(axes, crops):
        sub = df[df["crop"] == crop].dropna(subset=["abs_change"]).copy()
        sub["short_region"] = sub["region"].map(_short_region)
        sub = sub.sort_values("abs_change", ascending=True)

        vals_scaled = sub["abs_change"] / scale_divisor
        colors = [pos_color if v >= 0 else neg_color for v in vals_scaled]
        bars = ax.barh(sub["short_region"], vals_scaled, color=colors, edgecolor="none", height=0.65)

        ax.axvline(0, color="#222222", linewidth=1.0)
        ax.set_title(f"{crop}: {unit_label} Change (2016 to 2025)", fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel(f"Change in {unit_label} (Thousands)", fontsize=10)
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", labelsize=9.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        v_min = float(vals_scaled.min()) if not vals_scaled.empty else -1.0
        v_max = float(vals_scaled.max()) if not vals_scaled.empty else 1.0
        left_bound = min(v_min, 0.0)
        right_bound = max(v_max, 0.0)
        span = max(right_bound - left_bound, 1.0)
        ax.set_xlim(left_bound - 0.30 * span, right_bound + 0.30 * span)

        for bar, (_, row) in zip(bars, sub.iterrows()):
            val = row["abs_change"] / scale_divisor
            pct = row["pct_change"]
            label = f" {val:+,.1f}k ({pct:+.1f}%)" if val >= 0 else f"{val:,.1f}k ({pct:+.1f}%) "
            ha = "left" if val >= 0 else "right"
            ax.text(
                val,
                bar.get_y() + bar.get_height() / 2.0,
                label,
                va="center",
                ha=ha,
                fontsize=8.2,
                color="#111111",
            )

    fig.suptitle(title_prefix, fontsize=14, fontweight="bold", y=0.98)
    fig.text(
        0.5,
        0.01,
        f"Source: Philippine Statistics Authority (PSA) OpenSTAT | {legend_note}",
        ha="center",
        fontsize=9,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out



def plot_q1_production_change(
    q1_df: pd.DataFrame,
    output_path: Path | str = Path("figures/fig1_q1_production_change.png"),
) -> Path:
    """Figure 1 (Q1): Regional Palay & Corn Production Change (2016 vs. 2025)."""
    return _plot_diverging_change(
        df=q1_df,
        output_path=output_path,
        scale_divisor=1_000.0,
        unit_label="Production (Metric Tons)",
        title_prefix="Q1: Regional Shifts in Philippine Palay and Corn Production (2016 vs. 2025)",
        pos_color="#1b7837",
        neg_color="#c51b7d",
        legend_note="Green = Net Output Expansion, Magenta = Net Output Contraction",
    )



def plot_q2_area_change(
    q2_df: pd.DataFrame,
    output_path: Path | str = Path("figures/fig2_q2_area_change.png"),
) -> Path:
    """Figure 2 (Q2): Regional Palay & Corn Harvested Area Change (2016 vs. 2025)."""
    return _plot_diverging_change(
        df=q2_df,
        output_path=output_path,
        scale_divisor=1_000.0,
        unit_label="Harvested Area (Hectares)",
        title_prefix="Q2: Regional Shifts in Philippine Palay and Corn Harvested Area (2016 vs. 2025)",
        pos_color="#1d65a6",
        neg_color="#d95f02",
        legend_note="Blue = Harvested Area Expansion, Orange = Harvested Area Contraction",
    )