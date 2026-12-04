"""Publication-quality visualizations for Philippine Palay and Corn analysis (2016-2026)."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Dict

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import numpy as np


matplotlib.use("Agg")



def _short_region(name: str) -> str:
    """Normalize and shorten long PSA region names for clean chart axis labels."""
    cleaned = re.sub(r"[a-z0-9]+/$", "", str(name).strip()).strip()
    key = re.sub(r"\s+", " ", cleaned).upper()

    replacements = {
        "REGION I (ILOCOS REGION)": "Region I (Ilocos)",
        "REGION II (CAGAYAN VALLEY)": "Region II (Cagayan Valley)",
        "REGION III (CENTRAL LUZON)": "Region III (Central Luzon)",
        "REGION IV-A (CALABARZON)": "Region IV-A (CALABARZON)",
        "MIMAROPA REGION": "MIMAROPA",
        "REGION V (BICOL REGION)": "Region V (Bicol)",
        "REGION VI (WESTERN VISAYAS)": "Region VI (W. Visayas)",
        "REGION VII (CENTRAL VISAYAS)": "Region VII (C. Visayas)",
        "REGION VIII (EASTERN VISAYAS)": "Region VIII (E. Visayas)",
        "REGION IX (ZAMBOANGA PENINSULA)": "Region IX (Zamboanga)",
        "REGION X (NORTHERN MINDANAO)": "Region X (N. Mindanao)",
        "REGION XI (DAVAO REGION)": "Region XI (Davao)",
        "REGION XII (SOCCSKSARGEN)": "Region XII (SOCCSKSARGEN)",
        "REGION XIII (CARAGA)": "Region XIII (Caraga)",
        "CORDILLERA ADMINISTRATIVE REGION (CAR)": "CAR",
        "BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)": "BARMM",
        "NATIONAL CAPITAL REGION (NCR)": "NCR",
        "NEGROS ISLAND REGION": "Negros Island (NIR)",
    }
    return replacements.get(key, cleaned)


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
    fig_height = max(6.2, max_rows * 0.46 + 2.0)

    fig, axes = plt.subplots(1, len(crops), figsize=(17.5, fig_height), dpi=300, sharey=False)
    if len(crops) == 1:
        axes = [axes]

    for ax, crop in zip(axes, crops):
        sub = df[df["crop"] == crop].dropna(subset=["abs_change"]).copy()
        sub["short_region"] = sub["region"].map(_short_region)
        sub = sub.sort_values("abs_change", ascending=True)

        vals_scaled = sub["abs_change"] / scale_divisor
        colors = [pos_color if v >= 0 else neg_color for v in vals_scaled]
        bars = ax.barh(sub["short_region"], vals_scaled, color=colors, edgecolor="none", height=0.64)

        ax.axvline(0, color="#222222", linewidth=1.0)
        ax.set_title(f"{crop}: {unit_label} Change (2016 to 2025)", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel(f"Change in {unit_label} (Thousands)", fontsize=10)
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", labelsize=9.5, pad=6)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        v_min = float(vals_scaled.min()) if not vals_scaled.empty else -1.0
        v_max = float(vals_scaled.max()) if not vals_scaled.empty else 1.0
        left_bound = min(v_min, 0.0)
        right_bound = max(v_max, 0.0)
        span = max(right_bound - left_bound, 1.0)
        ax.set_xlim(left_bound - 0.55 * span, right_bound + 0.42 * span)

        pad_offset = 0.015 * span
        for bar, (_, row) in zip(bars, sub.iterrows()):
            val = row["abs_change"] / scale_divisor
            pct = row["pct_change"]
            pct_str = f" ({pct:+.1f}%)" if pd.notna(pct) and np.isfinite(pct) else " (N/A base)"
            label = f"{val:+,.1f}k{pct_str}" if val >= 0 else f"{val:,.1f}k{pct_str}"
            x_pos = val + pad_offset if val >= 0 else val - pad_offset
            ha = "left" if val >= 0 else "right"
            ax.text(
                x_pos,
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
    plt.subplots_adjust(left=0.16, right=0.97, top=0.89, bottom=0.09, wspace=0.45)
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



def plot_q3_area_vs_production_scatter(
    integrated_df: pd.DataFrame,
    q3_df: pd.DataFrame | None = None,
    output_path: Path | str = Path("figures/fig3_q3_area_vs_production_scatter.png"),
) -> Path:
    """Figure 3 (Q3): Harvested Area vs. Production Scatter & OLS Regression Trendlines (2016-2025)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    df = integrated_df.copy()
    if "crop" not in df.columns and "crop_group" in df.columns:
        df["crop"] = df["crop_group"]
    if "ecosystem_croptype" in df.columns:
        df = df[df["ecosystem_croptype"].isin(["Palay", "Corn"])]
    if "geo_level" in df.columns:
        df = df[df["geo_level"] == "Region"]
    if "period" in df.columns:
        df = df[df["period"] == "Annual"]
    elif "period_type" in df.columns:
        df = df[df["period_type"] == "Annual"]
    if "year" in df.columns:
        df = df[df["year"].between(2016, 2025)]

    df = df.dropna(subset=["area_ha", "production_mt"])

    crops = [c for c in ["Palay", "Corn"] if c in df["crop"].unique()]
    if not crops:
        crops = sorted(df["crop"].unique().tolist())

    palette = {"Palay": "#1b7837", "Corn": "#d95f02"}
    fig, axes = plt.subplots(1, len(crops), figsize=(14, 6), dpi=300)
    if len(crops) == 1:
        axes = [axes]

    for ax, crop in zip(axes, crops):
        sub = df[df["crop"] == crop].copy()
        x = sub["area_ha"].to_numpy(dtype=float) / 1_000.0
        y = sub["production_mt"].to_numpy(dtype=float) / 1_000.0
        color = palette.get(crop, "#1d65a6")

        ax.scatter(x, y, alpha=0.68, s=42, color=color, edgecolors="white", linewidth=0.5, label="Regional-Year Obs.")

        if len(x) >= 2 and np.std(x) > 0 and np.std(y) > 0:
            slope, intercept = np.polyfit(x, y, 1)
            x_line = np.linspace(x.min(), x.max(), 100)
            y_line = slope * x_line + intercept
            r_val = float(np.corrcoef(x, y)[0, 1])
            r2_val = r_val ** 2
            ax.plot(x_line, y_line, color="#111111", linestyle="--", linewidth=1.6, label=f"OLS Fit (Slope={slope:.2f} MT/ha)")

            stats_text = f"Pearson r = {r_val:.3f}\nR² = {r2_val:.3f}\nAvg Yield Slope = {slope:.2f} MT/ha"
            ax.text(
                0.05,
                0.93,
                stats_text,
                transform=ax.transAxes,
                va="top",
                ha="left",
                fontsize=9,
                bbox=dict(boxstyle="round,pad=0.4", facecolor="#f8f9fa", edgecolor="#cccccc"),
            )

        geo_col = "geo_name" if "geo_name" in sub.columns else ("geolocation" if "geolocation" in sub.columns else "region")
        if geo_col in sub.columns and not sub.empty:
            reg_means = (
                sub.groupby(geo_col, as_index=False)[["area_ha", "production_mt"]]
                .mean()
                .sort_values("production_mt", ascending=False)
                .head(3)
            )
            for _, r_row in reg_means.iterrows():
                ax.annotate(
                    _short_region(str(r_row[geo_col])),
                    (r_row["area_ha"] / 1_000.0, r_row["production_mt"] / 1_000.0),
                    xytext=(6, 4),
                    textcoords="offset points",
                    fontsize=8,
                    fontweight="bold",
                    color="#222222",
                )

        ax.set_title(f"{crop}: Harvested Area vs. Output Volume", fontsize=12, fontweight="bold", pad=10)
        ax.set_xlabel("Harvested Area (Thousand Hectares)", fontsize=10)
        ax.set_ylabel("Volume of Production (Thousand Metric Tons)", fontsize=10)
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(loc="lower right", fontsize=8.5)

    fig.suptitle(
        "Q3: Linear Scaling Between Harvested Area and Production Across Philippine Regions (2016–2025)",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Source: PSA OpenSTAT (Regional Annual Records, 2016–2025) | Points above dashed line indicate above-average land productivity",
        ha="center",
        fontsize=8.8,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out



def plot_national_temporal_trends(
    integrated_df: pd.DataFrame,
    output_path: Path | str = Path("figures/fig4_national_temporal_trends.png"),
) -> Path:
    """Figure 4: Multi-Year National Trajectory of Production, Harvested Area, and Yield (2016-2025)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    df = integrated_df.copy()
    if "crop" not in df.columns and "crop_group" in df.columns:
        df["crop"] = df["crop_group"]
    if "ecosystem_croptype" in df.columns:
        df = df[df["ecosystem_croptype"].isin(["Palay", "Corn"])]
    if "geo_level" in df.columns and (df["geo_level"] == "National").any():
        df = df[df["geo_level"] == "National"]
    elif "geo_level" in df.columns:
        df = df[df["geo_level"] == "Region"]
    if "period" in df.columns:
        df = df[df["period"] == "Annual"]
    elif "period_type" in df.columns:
        df = df[df["period_type"] == "Annual"]
    if "year" in df.columns:
        df = df[df["year"].between(2016, 2025)]

    agg = (
        df.groupby(["crop", "year"], as_index=False)[["production_mt", "area_ha"]]
        .sum()
        .sort_values(["crop", "year"])
    )
    agg["yield_mt_per_ha"] = np.where(
        agg["area_ha"] > 0, agg["production_mt"] / agg["area_ha"], np.nan
    )
    agg["prod_million_mt"] = agg["production_mt"] / 1_000_000.0
    agg["area_million_ha"] = agg["area_ha"] / 1_000_000.0

    metrics = [
        ("prod_million_mt", "Production Volume (Million MT)", "A. Total Annual Production"),
        ("area_million_ha", "Harvested Area (Million Hectares)", "B. Total Harvested Area"),
        ("yield_mt_per_ha", "Average Yield (MT / Hectare)", "C. Land Productivity (Yield)"),
    ]
    colors = {"Palay": "#1b7837", "Corn": "#d95f02"}

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=300)
    for ax, (col, ylabel, panel_title) in zip(axes, metrics):
        for crop in [c for c in ["Palay", "Corn"] if c in agg["crop"].unique()]:
            sub = agg[agg["crop"] == crop]
            c_hex = colors.get(crop, "#1d65a6")
            ax.plot(sub["year"], sub[col], marker="o", linewidth=2.2, markersize=5.5, color=c_hex, label=crop)
            if not sub.empty:
                for row in (sub.iloc[0], sub.iloc[-1]):
                    ax.annotate(
                        f"{row[col]:.2f}",
                        (row["year"], row[col]),
                        xytext=(0, 7),
                        textcoords="offset points",
                        ha="center",
                        fontsize=8,
                        color=c_hex,
                        fontweight="bold",
                    )

        ax.set_title(panel_title, fontsize=11.5, fontweight="bold", pad=10)
        ax.set_ylabel(ylabel, fontsize=9.5)
        ax.set_xlabel("Year", fontsize=9.5)
        ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        ax.tick_params(axis="x", rotation=45, labelsize=8.5)
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        y_min, y_max = ax.get_ylim()
        ax.set_ylim(y_min * 0.92, y_max * 1.10)
        ax.legend(loc="best", fontsize=9)

    fig.suptitle(
        "National Temporal Trajectory: Philippine Palay vs. Corn Performance (2016–2025)",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Source: PSA OpenSTAT National Annual Series (2016–2025; 2026 excluded from annual trend due to partial quarterly coverage)",
        ha="center",
        fontsize=8.8,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out



def plot_regional_yield_heatmap(
    integrated_df: pd.DataFrame,
    output_path: Path | str = Path("figures/fig5_regional_yield_heatmap.png"),
) -> Path:
    """Figure 5: Regional Land Productivity (Yield in MT/ha) Heatmap Across Years (2016-2025)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    df = integrated_df.copy()
    if "crop" not in df.columns and "crop_group" in df.columns:
        df["crop"] = df["crop_group"]
    if "ecosystem_croptype" in df.columns:
        df = df[df["ecosystem_croptype"].isin(["Palay", "Corn"])]
    if "geo_level" in df.columns:
        df = df[df["geo_level"] == "Region"]
    if "period" in df.columns:
        df = df[df["period"] == "Annual"]
    elif "period_type" in df.columns:
        df = df[df["period_type"] == "Annual"]
    if "year" in df.columns:
        df = df[df["year"].between(2016, 2025)]

    geo_col = "geo_name" if "geo_name" in df.columns else ("geolocation" if "geolocation" in df.columns else "region")
    df["short_region"] = df[geo_col].map(_short_region)
    if "yield_mt_per_ha" not in df.columns:
        df["yield_mt_per_ha"] = np.where(df["area_ha"] > 0, df["production_mt"] / df["area_ha"], np.nan)

    crops = [c for c in ["Palay", "Corn"] if c in df["crop"].unique()]
    if not crops:
        crops = sorted(df["crop"].unique().tolist())

    fig, axes = plt.subplots(1, len(crops), figsize=(16, 7.5), dpi=300)
    if len(crops) == 1:
        axes = [axes]

    cmaps = {"Palay": "YlGn", "Corn": "YlOrBr"}

    for ax, crop in zip(axes, crops):
        sub = df[df["crop"] == crop]
        piv = sub.pivot_table(index="short_region", columns="year", values="yield_mt_per_ha", aggfunc="mean")
        piv = piv.loc[piv.mean(axis=1).sort_values(ascending=False).index]

        data = piv.to_numpy(dtype=float)
        im = ax.imshow(data, aspect="auto", cmap=cmaps.get(crop, "viridis"))
        ax.set_xlim(-0.5, max(data.shape[1] - 0.5, 0.5))
        ax.set_ylim(max(data.shape[0] - 0.5, 0.5), -0.5)

        ax.set_xticks(np.arange(piv.shape[1]))
        ax.set_xticklabels([str(int(c)) for c in piv.columns], fontsize=8.5, rotation=45)
        ax.set_yticks(np.arange(piv.shape[0]))
        ax.set_yticklabels(piv.index, fontsize=8.8)
        ax.set_title(f"{crop}: Annual Yield (MT/ha) by Region", fontsize=12, fontweight="bold", pad=10)

        finite_vals = data[np.isfinite(data)]
        thresh = float(np.percentile(finite_vals, 78)) if finite_vals.size > 0 else np.inf
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                val = data[i, j]
                if np.isfinite(val):
                    txt_color = "white" if val > thresh else "#111111"
                    ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=7.2, color=txt_color)

        cbar = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.03)
        cbar.set_label("Yield (MT/ha)", fontsize=9)

    fig.suptitle(
        "Regional Agricultural Productivity Heatmap: Palay and Corn Yield (MT/ha, 2016–2025)",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.01,
        "Source: PSA OpenSTAT | Regions ordered from highest to lowest 10-year mean yield (MT/ha)",
        ha="center",
        fontsize=9,
        color="#555555",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def generate_all_figures(
    processed_dir: Path | str = Path("data/processed"),
    figures_dir: Path | str = Path("figures"),
) -> Dict[str, Path]:
    """Generate all 5 publication figures directly from processed analytical datasets."""
    proc = Path(processed_dir)
    figs = Path(figures_dir)
    figs.mkdir(parents=True, exist_ok=True)

    q1_df = pd.read_csv(proc / "analysis_q1_production_change.csv")
    q2_df = pd.read_csv(proc / "analysis_q2_area_change.csv")
    q3_df = pd.read_csv(proc / "analysis_q3_area_prod_relationship.csv")
    integrated_df = pd.read_csv(proc / "integrated_palay_corn_2016_2026.csv")

    return {
        "fig1_q1_production_change": plot_q1_production_change(q1_df, figs / "fig1_q1_production_change.png"),
        "fig2_q2_area_change": plot_q2_area_change(q2_df, figs / "fig2_q2_area_change.png"),
        "fig3_q3_area_vs_production_scatter": plot_q3_area_vs_production_scatter(
            integrated_df, q3_df, figs / "fig3_q3_area_vs_production_scatter.png"
        ),
        "fig4_national_temporal_trends": plot_national_temporal_trends(
            integrated_df, figs / "fig4_national_temporal_trends.png"
        ),
        "fig5_regional_yield_heatmap": plot_regional_yield_heatmap(
            integrated_df, figs / "fig5_regional_yield_heatmap.png"
        ),
    }


if __name__ == "__main__":
    outputs = generate_all_figures()
    for name, path in outputs.items():
        print(f"Generated {name}: {path}")