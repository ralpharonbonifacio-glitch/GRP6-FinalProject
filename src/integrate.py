"""Integration module for PSA OpenSTAT Palay and Corn datasets (2016-2026)"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
from src.clean_area import classify_geo_level

DATA_PROCESSED = Path("data/processed")
DOCS_DIR = Path("docs")

PROD_PATH = DATA_PROCESSED / "prod_cleaned_2016_2026.csv"
AREA_PATH = DATA_PROCESSED / "area_cleaned_2016_2026.csv"
INTEGRATED_OUT = DATA_PROCESSED / "integrated_palay_corn_2016_2026.csv"
MERGE_REPORT_OUT = DOCS_DIR / "merge_validation_report.md"

MERGE_KEYS = ["ecosystem_croptype", "geolocation", "year", "period"]

COLUMN_ALIASES = {
    "ecosystem/croptype": "ecosystem_croptype",
    "ecosystem_croptype": "ecosystem_croptype",
    "crop_type": "ecosystem_croptype",
    "crop": "ecosystem_croptype",
    "geolocation": "geolocation",
    "region": "geolocation",
    "location": "geolocation",
    "year": "year",
    "period": "period",
    "quarter": "period",
    "time_period": "period",
    "geo_level": "geo_level",
}

PROD_VALUE_CANDIDATES = [
    "production",
    "volume_of_production",
    "production_mt",
    "volume",
    "value",
]
AREA_VALUE_CANDIDATES = [
    "area_harvested",
    "area",
    "area_ha",
    "harvested_area",
    "value",
]


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    rename_map = {}
    for col in df.columns:
        key = col.strip().lower().replace(" ", "_")
        if key in COLUMN_ALIASES:
            rename_map[col] = COLUMN_ALIASES[key]
    return df.rename(columns=rename_map)


def _infer_geo_level(raw_geo: pd.Series) -> pd.Series:
    """Classify PSA OpenSTAT Geolocation into National, Region, or Province."""
    return raw_geo.map(classify_geo_level)


def _clean_key_text(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)


def _to_numeric_clean(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace(",", "", regex=False)
        .replace({"..": np.nan, "": np.nan, "nan": np.nan, "None": np.nan})
    )
    return pd.to_numeric(cleaned, errors="coerce")


def _reshape_if_wide(df: pd.DataFrame, value_col_name: str) -> pd.DataFrame:
    """Convert wide PSA OpenSTAT format (year/period columns) into long format."""
    if "year" in df.columns:
        return df

    id_cols = [c for c in ["ecosystem_croptype", "geolocation", "geo_level"] if c in df.columns]
    period_cols = [c for c in df.columns if c not in id_cols and re.search(r"(201\d|202\d)", str(c))]

    if not period_cols:
        raise ValueError(
            f"Could not detect 'year' column or wide 2016-2026 columns. "
            f"Found columns: {df.columns.tolist()}"
        )

    long_df = df.melt(
        id_vars=id_cols,
        value_vars=period_cols,
        var_name="raw_period",
        value_name=value_col_name,
    )

    extracted = long_df["raw_period"].astype(str).str.extract(r"(?P<year>20\d{2})[\s_-]*(?P<period>.*)")
    long_df["year"] = pd.to_numeric(extracted["year"], errors="coerce").astype("Int64")
    long_df["period"] = extracted["period"].fillna("").str.strip().replace("", "Annual")
    return long_df.drop(columns=["raw_period"])


def standardize_dataset(
    df: pd.DataFrame,
    value_candidates: list[str],
    target_value_col: str,
) -> pd.DataFrame:
    """Standardize keys, geo_level, temporal fields, and numeric value column."""
    out = _normalize_columns(df)

    if "geo_level" not in out.columns and "geolocation" in out.columns:
        out["geo_level"] = _infer_geo_level(out["geolocation"])

    out = _reshape_if_wide(out, target_value_col)

    if target_value_col not in out.columns:
        lower_map = {c.strip().lower().replace(" ", "_"): c for c in out.columns}
        matched = next((lower_map[c] for c in value_candidates if c in lower_map), None)
        if matched is None:
            raise ValueError(
                f"Could not find value column for {target_value_col}. "
                f"Columns available: {out.columns.tolist()}"
            )
        out = out.rename(columns={matched: target_value_col})

    if "period" not in out.columns:
        out["period"] = "Annual"

    out["ecosystem_croptype"] = _clean_key_text(out["ecosystem_croptype"])
    out["geolocation"] = _clean_key_text(out["geolocation"])
    out["period"] = _clean_key_text(out["period"])
    out["year"] = pd.to_numeric(out["year"], errors="coerce").astype("Int64")
    out[target_value_col] = _to_numeric_clean(out[target_value_col])

    out = out[out["year"].between(2016, 2026)].copy()
    return out[MERGE_KEYS + ["geo_level", target_value_col]]


def integrate_datasets(
    prod_df: pd.DataFrame,
    area_df: pd.DataFrame,
) -> Tuple[pd.DataFrame, dict]:
    """Merge standardized production and area datasets with full QA validation."""
    prod = standardize_dataset(prod_df, PROD_VALUE_CANDIDATES, "production_mt")
    area = standardize_dataset(area_df, AREA_VALUE_CANDIDATES, "area_ha")

    prod_dups = int(prod.duplicated(subset=MERGE_KEYS).sum())
    area_dups = int(area.duplicated(subset=MERGE_KEYS).sum())

    if prod_dups > 0:
        raise ValueError(f"Duplicate integration keys found in production dataset: {prod_dups}")
    if area_dups > 0:
        raise ValueError(f"Duplicate integration keys found in area dataset: {area_dups}")

    audit = pd.merge(
        prod,
        area.drop(columns=["geo_level"]),
        on=MERGE_KEYS,
        how="outer",
        indicator=True,
        validate="one_to_one",
    )

    merge_counts = audit["_merge"].value_counts().to_dict()
    both_count = int(merge_counts.get("both", 0))
    left_only = int(merge_counts.get("left_only", 0))
    right_only = int(merge_counts.get("right_only", 0))
    post_dups = int(audit.duplicated(subset=MERGE_KEYS).sum())

    integrated = audit[audit["_merge"] == "both"].drop(columns=["_merge"]).copy()

    if integrated["geo_level"].isna().any():
        integrated["geo_level"] = _infer_geo_level(integrated["geolocation"])

    integrated["geo_name"] = integrated["geolocation"].str.lstrip(".").str.strip()
    integrated["crop_group"] = np.where(
        integrated["ecosystem_croptype"].str.contains("palay", case=False, na=False),
        "Palay",
        np.where(
            integrated["ecosystem_croptype"].str.contains("corn", case=False, na=False),
            "Corn",
            "Other",
        ),
    )

    integrated["yield_mt_per_ha"] = np.where(
        (integrated["area_ha"].notna()) & (integrated["area_ha"] > 0) & (integrated["production_mt"].notna()),
        integrated["production_mt"] / integrated["area_ha"],
        np.nan,
    )

    if both_count == 0:
        raise ValueError("Integration produced 0 matched records between production and area datasets.")

    neg_prod = int((integrated["production_mt"] < 0).sum())
    neg_area = int((integrated["area_ha"] < 0).sum())
    zero_area_pos_prod = int(((integrated["area_ha"] == 0) & (integrated["production_mt"] > 0)).sum())

    if post_dups > 0:
        raise ValueError(f"Post-merge duplicate keys detected: {post_dups}")
    if neg_prod > 0:
        raise ValueError(f"Negative production values detected: {neg_prod}")
    if neg_area > 0:
        raise ValueError(f"Negative harvested area values detected: {neg_area}")

    integrated = integrated.sort_values(MERGE_KEYS).reset_index(drop=True)

    qa_summary = {
        "prod_rows": len(prod),
        "area_rows": len(area),
        "prod_duplicate_keys": prod_dups,
        "area_duplicate_keys": area_dups,
        "matched_both_rows": both_count,
        "unmatched_left_only_rows": left_only,
        "unmatched_right_only_rows": right_only,
        "post_merge_duplicate_keys": post_dups,
        "match_rate_pct": round((both_count / max(len(audit), 1)) * 100, 2),
        "missing_production_rows": int(integrated["production_mt"].isna().sum()),
        "missing_area_rows": int(integrated["area_ha"].isna().sum()),
        "missing_yield_rows": int(integrated["yield_mt_per_ha"].isna().sum()),
        "zero_area_positive_production_rows": zero_area_pos_prod,
        "years_covered": sorted(integrated["year"].dropna().unique().tolist()),
        "periods_covered": sorted(integrated["period"].dropna().unique().tolist()),
        "geo_levels": integrated["geo_level"].value_counts().to_dict(),
    }

    return integrated, qa_summary


def write_merge_report(qa: dict, output_path: Path = MERGE_REPORT_OUT) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Dataset Integration & Merge Validation Report",
        "",
        "**Author:** Matthew Zachary Medallon (Integration and Analysis)  ",
        "**Peer Reviewer:** Eivrard Seraphim Franco (Merge Cardinality & Analytical Validity)  ",
        f"**Integration Keys:** `{', '.join(MERGE_KEYS)}`  ",
        "",
        "## Merge & Cardinality Audit",
        "",
        "| Check | Result |",
        "| :--- | ---: |",
        f"| Production rows (2016–2026) | {qa['prod_rows']:,} |",
        f"| Area Harvested rows (2016–2026) | {qa['area_rows']:,} |",
        f"| Pre-merge duplicate keys (Production) | {qa['prod_duplicate_keys']:,} |",
        f"| Pre-merge duplicate keys (Area) | {qa['area_duplicate_keys']:,} |",
        f"| Matched rows (`both`, 1:1 validated) | {qa['matched_both_rows']:,} |",
        f"| Unmatched rows (`left_only` - Production only) | {qa['unmatched_left_only_rows']:,} |",
        f"| Unmatched rows (`right_only` - Area only) | {qa['unmatched_right_only_rows']:,} |",
        f"| Post-merge duplicate keys | {qa['post_merge_duplicate_keys']:,} |",
        f"| Overall key match rate | {qa['match_rate_pct']:.2f}% |",
        "",
        "## Data Quality & Derived Metric Checks",
        "",
        "| Metric | Count |",
        "| :--- | ---: |",
        f"| Missing `production_mt` values (`NaN`) | {qa['missing_production_rows']:,} |",
        f"| Missing `area_ha` values (`NaN`) | {qa['missing_area_rows']:,} |",
        f"| Missing `yield_mt_per_ha` values (`NaN` / zero-area guarded) | {qa['missing_yield_rows']:,} |",
        f"| Zero-area with positive production anomalies | {qa['zero_area_positive_production_rows']:,} |",
        "",
        "## Coverage Summary",
        "",
        f"- **Years:** {qa['years_covered']}",
        f"- **Periods:** {qa['periods_covered']}",
        f"- **Geographic Levels:** {qa['geo_levels']}",
        "",
    ]
    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    prod_raw = pd.read_csv(PROD_PATH)
    area_raw = pd.read_csv(AREA_PATH)

    integrated, qa = integrate_datasets(prod_raw, area_raw)

    INTEGRATED_OUT.parent.mkdir(parents=True, exist_ok=True)
    integrated.to_csv(INTEGRATED_OUT, index=False)
    write_merge_report(qa, MERGE_REPORT_OUT)

    print("Integration complete.")
    for k, v in qa.items():
        print(f"  {k}: {v}")
    print(f"Saved integrated dataset -> {INTEGRATED_OUT}")
    print(f"Saved validation report  -> {MERGE_REPORT_OUT}")


if __name__ == "__main__":
    main()