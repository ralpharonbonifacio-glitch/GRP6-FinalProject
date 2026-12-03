"""Regional analysis of Philippine Palay and Corn production and harvested area (2016-2026).

Answers the three analytical questions from the Group 6 proposal:
1. Production change by region and crop (2016-2026)
2. Harvested area change by region and crop (2016-2026)
3. Area-vs-production relationship (yield, correlation, slope, crop/region comparisons)"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_PROCESSED = Path("data/processed")
DOCS_DIR = Path("docs")

INTEGRATED_PATH = DATA_PROCESSED / "integrated_palay_corn_2016_2026.csv"
Q1_OUT = DATA_PROCESSED / "analysis_q1_production_change.csv"
Q2_OUT = DATA_PROCESSED / "analysis_q2_area_change.csv"
Q3_OUT = DATA_PROCESSED / "analysis_q3_area_prod_relationship.csv"
FINDINGS_MD_OUT = DOCS_DIR / "analysis_findings.md"

TOP_LEVEL_CROPS = {"Palay", "Corn"}


def filter_regional_annual(df: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    """Filter to regional annual records and detect baseline & latest full annual year."""
    annual = df[df["period"].str.contains("Annual", case=False, na=False)].copy()
    if annual.empty:
        annual = df.copy()

    regional = annual[annual["geo_level"] == "Region"].copy()
    if regional.empty:
        regional = annual[~annual["geo_name"].str.upper().str.contains("PHILIPPINES", na=False)].copy()

    if regional["ecosystem_croptype"].isin(TOP_LEVEL_CROPS).any():
        regional = regional[regional["ecosystem_croptype"].isin(TOP_LEVEL_CROPS)].copy()

    valid_years = regional.dropna(subset=["production_mt", "area_ha"]).groupby("year").size()
    if valid_years.empty:
        raise ValueError("No valid regional annual records with non-null production and area found.")
    start_year = int(valid_years.index.min())
    end_year = int(valid_years.index.max())

    return regional, start_year, end_year


def compute_metric_change(
    regional_df: pd.DataFrame,
    metric_col: str,
    start_year: int,
    end_year: int,
) -> pd.DataFrame:
    """Compute baseline, latest, absolute change, % change, CAGR, and multi-year average."""
    pivot = (
        regional_df.pivot_table(
            index=["ecosystem_croptype", "geo_name"],
            columns="year",
            values=metric_col,
            aggfunc="sum",
        )
        .reset_index()
    )

    n_years = max(end_year - start_year, 1)
    start_vals = pivot.get(start_year, pd.Series(np.nan, index=pivot.index))
    end_vals = pivot.get(end_year, pd.Series(np.nan, index=pivot.index))
    year_cols = [c for c in pivot.columns if isinstance(c, (int, np.integer))]

    result = pd.DataFrame({
        "crop": pivot["ecosystem_croptype"],
        "region": pivot["geo_name"],
        f"val_{start_year}": start_vals,
        f"val_{end_year}": end_vals,
        "abs_change": end_vals - start_vals,
        "pct_change": np.where(start_vals > 0, ((end_vals - start_vals) / start_vals) * 100, np.nan),
        "cagr_pct": np.where(
            (start_vals > 0) & (end_vals > 0),
            ((end_vals / start_vals) ** (1 / n_years) - 1) * 100,
            np.nan,
        ),
        "mean_annual": pivot[year_cols].mean(axis=1),
        "std_annual": pivot[year_cols].std(axis=1),
    })

    return result.sort_values(["crop", "abs_change"], ascending=[True, False]).reset_index(drop=True)


def _spearman_corr(x: pd.Series, y: pd.Series) -> float:
    """Compute Spearman rank correlation using pure pandas (no scipy required)."""
    rx, ry = x.rank(), y.rank()
    if rx.nunique() <= 1 or ry.nunique() <= 1:
        return float("nan")
    return float(rx.corr(ry, method="pearson"))


def compute_area_production_relationship(
    regional_df: pd.DataFrame,
    start_year: int,
    end_year: int,
) -> pd.DataFrame:
    """Compute yield trends, Pearson/Spearman correlations, and linear slope by crop & region."""
    rows = []

    for crop, grp in regional_df.groupby("ecosystem_croptype"):
        clean = grp.dropna(subset=["area_ha", "production_mt"])
        if len(clean) >= 3 and clean["area_ha"].nunique() > 1:
            pearson_r = float(clean["area_ha"].corr(clean["production_mt"], method="pearson"))
            spearman_r = _spearman_corr(clean["area_ha"], clean["production_mt"])
            slope, _ = np.polyfit(clean["area_ha"], clean["production_mt"], 1)
        else:
            pearson_r = spearman_r = slope = np.nan

        rows.append({
            "scope": "All Regions (Pooled)",
            "crop": crop,
            "region": "ALL REGIONS",
            "n_obs": len(clean),
            "mean_yield_mt_per_ha": float(clean["yield_mt_per_ha"].mean()),
            f"yield_{start_year}": float(clean.loc[clean["year"] == start_year, "yield_mt_per_ha"].mean()),
            f"yield_{end_year}": float(clean.loc[clean["year"] == end_year, "yield_mt_per_ha"].mean()),
            "pearson_r": pearson_r,
            "spearman_r": spearman_r,
            "ols_slope_mt_per_ha": float(slope),
            "r_squared": float(pearson_r ** 2) if pd.notna(pearson_r) else np.nan,
        })

    for (crop, region), grp in regional_df.groupby(["ecosystem_croptype", "geo_name"]):
        clean = grp.dropna(subset=["area_ha", "production_mt"]).sort_values("year")
        if len(clean) >= 3 and clean["area_ha"].nunique() > 1 and clean["production_mt"].nunique() > 1:
            pearson_r = float(clean["area_ha"].corr(clean["production_mt"], method="pearson"))
            spearman_r = _spearman_corr(clean["area_ha"], clean["production_mt"])
            slope, _ = np.polyfit(clean["area_ha"], clean["production_mt"], 1)
        else:
            pearson_r = spearman_r = slope = np.nan

        y_start = clean.loc[clean["year"] == start_year, "yield_mt_per_ha"]
        y_end = clean.loc[clean["year"] == end_year, "yield_mt_per_ha"]

        rows.append({
            "scope": "Regional Time Series",
            "crop": crop,
            "region": region,
            "n_obs": len(clean),
            "mean_yield_mt_per_ha": float(clean["yield_mt_per_ha"].mean()),
            f"yield_{start_year}": float(y_start.iloc[0]) if not y_start.empty else np.nan,
            f"yield_{end_year}": float(y_end.iloc[0]) if not y_end.empty else np.nan,
            "pearson_r": pearson_r,
            "spearman_r": spearman_r,
            "ols_slope_mt_per_ha": float(slope),
            "r_squared": float(pearson_r ** 2) if pd.notna(pearson_r) else np.nan,
        })

    rel_df = pd.DataFrame(rows)
    rel_df["yield_change_mt_per_ha"] = rel_df[f"yield_{end_year}"] - rel_df[f"yield_{start_year}"]
    rel_df["yield_pct_change"] = np.where(
        rel_df[f"yield_{start_year}"] > 0,
        (rel_df["yield_change_mt_per_ha"] / rel_df[f"yield_{start_year}"]) * 100,
        np.nan,
    )
    return rel_df


def _df_to_md_table(df: pd.DataFrame, float_fmt: str = ",.2f") -> str:
    cols = df.columns.tolist()
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = []
    for _, row in df.iterrows():
        formatted = []
        for c in cols:
            v = row[c]
            if pd.isna(v):
                formatted.append("N/A")
            elif isinstance(v, (float, np.floating)):
                formatted.append(format(v, float_fmt))
            elif isinstance(v, (int, np.integer)):
                formatted.append(f"{v:,}")
            else:
                formatted.append(str(v))
        body.append("| " + " | ".join(formatted) + " |")
    return "\n".join([header, sep] + body)


def write_findings_markdown(
    q1: pd.DataFrame,
    q2: pd.DataFrame,
    q3: pd.DataFrame,
    start_year: int,
    end_year: int,
    has_2026_partial: bool,
    output_path: Path = FINDINGS_MD_OUT,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pooled_q3 = q3[q3["scope"] == "All Regions (Pooled)"].copy()
    regional_q3 = q3[q3["scope"] == "Regional Time Series"].copy()

    partial_note = (
        f"Note: Annual comparisons span **{start_year}–{end_year}** because 2026 contains partial quarterly records only (`Annual 2026` is `NaN`)."
        if has_2026_partial and end_year < 2026
        else f"Annual comparisons span **{start_year}–{end_year}**."
    )

    lines = [
        "# Analytical Findings: Philippine Palay and Corn Production & Harvested Area (2016–2026)",
        "",
        "**Source Dataset:** `data/processed/integrated_palay_corn_2016_2026.csv` (PSA OpenSTAT)  ",
        "",
        partial_note,
        "",
        "---",
        "",
        "## 1. Production Change by Region and Crop",
        "",
    ]

    for crop in sorted(q1["crop"].unique()):
        sub = q1[q1["crop"] == crop]
        top5 = sub.head(5)[["region", f"val_{start_year}", f"val_{end_year}", "abs_change", "pct_change", "cagr_pct"]]
        bot5 = sub.tail(5)[["region", f"val_{start_year}", f"val_{end_year}", "abs_change", "pct_change", "cagr_pct"]]
        lines += [
            f"### {crop} – Largest Increases (Metric Tons)",
            "",
            _df_to_md_table(top5),
            "",
            f"### {crop} – Largest Declines / Smallest Gains (Metric Tons)",
            "",
            _df_to_md_table(bot5),
            "",
        ]

    lines += ["---", "", "## 2. Harvested Area Change by Region and Crop", ""]

    for crop in sorted(q2["crop"].unique()):
        sub = q2[q2["crop"] == crop]
        top5 = sub.head(5)[["region", f"val_{start_year}", f"val_{end_year}", "abs_change", "pct_change", "cagr_pct"]]
        bot5 = sub.tail(5)[["region", f"val_{start_year}", f"val_{end_year}", "abs_change", "pct_change", "cagr_pct"]]
        lines += [
            f"### {crop} – Largest Harvested Area Expansion (Hectares)",
            "",
            _df_to_md_table(top5),
            "",
            f"### {crop} – Largest Harvested Area Contraction (Hectares)",
            "",
            _df_to_md_table(bot5),
            "",
        ]

    lines += [
        "---",
        "",
        "## 3. Area-vs-Production Relationship (Yield, Correlation & Slope)",
        "",
        "### Pooled Relationship by Crop Across Regions",
        "",
        _df_to_md_table(
            pooled_q3[
                [
                    "crop",
                    "n_obs",
                    "mean_yield_mt_per_ha",
                    f"yield_{start_year}",
                    f"yield_{end_year}",
                    "yield_pct_change",
                    "pearson_r",
                    "spearman_r",
                    "ols_slope_mt_per_ha",
                    "r_squared",
                ]
            ]
        ),
        "",
        "### Top 5 Highest-Yielding Regions per Crop",
        "",
    ]

    for crop in sorted(regional_q3["crop"].unique()):
        sub = (
            regional_q3[regional_q3["crop"] == crop]
            .sort_values("mean_yield_mt_per_ha", ascending=False)
            .head(5)[
                [
                    "region",
                    "mean_yield_mt_per_ha",
                    f"yield_{start_year}",
                    f"yield_{end_year}",
                    "yield_pct_change",
                    "pearson_r",
                ]
            ]
        )
        lines += [f"#### {crop}", "", _df_to_md_table(sub), ""]

    top_palay = q1[q1["crop"] == "Palay"].iloc[0]
    top_corn = q1[q1["crop"] == "Corn"].iloc[0]
    palay_pool = pooled_q3[pooled_q3["crop"] == "Palay"].iloc[0]
    corn_pool = pooled_q3[pooled_q3["crop"] == "Corn"].iloc[0]

    lines += [
        "---",
        "",
        "## 4. Key Takeaways for Visualization & Policy Interpretation",
        "",
        (
            f"- **Production vs. Area Drivers:** Between {start_year} and {end_year}, "
            f"**{top_palay['region']}** recorded the largest Palay production gain "
            f"({top_palay['abs_change']:+,.2f} MT, {top_palay['pct_change']:+.2f}%), while "
            f"**{top_corn['region']}** led Corn production growth "
            f"({top_corn['abs_change']:+,.2f} MT, {top_corn['pct_change']:+.2f}%)."
        ),
        (
            f"- **Crop Productivity Gap:** Across all regions ({start_year}–{end_year}), "
            f"Palay averaged **{palay_pool['mean_yield_mt_per_ha']:.2f} MT/ha** "
            f"($r = {palay_pool['pearson_r']:.3f}$, $R^2 = {palay_pool['r_squared']:.3f}$), "
            f"compared to Corn at **{corn_pool['mean_yield_mt_per_ha']:.2f} MT/ha** "
            f"($r = {corn_pool['pearson_r']:.3f}$, $R^2 = {corn_pool['r_squared']:.3f}$)."
        ),
        "- **Handoff to Visualization (`Nepomuceno`):** Use `analysis_q1_production_change.csv`, `analysis_q2_area_change.csv`, and `analysis_q3_area_prod_relationship.csv` to build the three core figures.",
        "",
    ]

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    df = pd.read_csv(INTEGRATED_PATH)
    regional, start_year, end_year = filter_regional_annual(df)
    has_2026_partial = bool((df["year"] == 2026).any() and end_year < 2026)

    q1 = compute_metric_change(regional, "production_mt", start_year, end_year)
    q2 = compute_metric_change(regional, "area_ha", start_year, end_year)
    q3 = compute_area_production_relationship(regional, start_year, end_year)

    q1.to_csv(Q1_OUT, index=False)
    q2.to_csv(Q2_OUT, index=False)
    q3.to_csv(Q3_OUT, index=False)
    write_findings_markdown(q1, q2, q3, start_year, end_year, has_2026_partial, FINDINGS_MD_OUT)

    print(f"Analysis complete ({start_year}-{end_year}).")
    print(f"  Q1 -> {Q1_OUT} ({len(q1)} rows)")
    print(f"  Q2 -> {Q2_OUT} ({len(q2)} rows)")
    print(f"  Q3 -> {Q3_OUT} ({len(q3)} rows)")
    print(f"  Findings write-up -> {FINDINGS_MD_OUT}")


if __name__ == "__main__":
    main()