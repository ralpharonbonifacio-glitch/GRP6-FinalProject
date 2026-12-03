"""
NumPy Numerical Metrics and Agricultural Analytics Module (2016-2026)
Group 6 - DSA4153 Final Project

Computes vectorized agricultural metrics using NumPy:
- Crop yield (Metric Tons per Hectare) with safe zero/NaN division
- Year-over-Year (YoY) and period-over-period growth rates (%)
- Regional percentage share relative to National totals
- Ecosystem and croptype descriptive statistics (mean, std, median, min, max, IQR)
"""

from __future__ import annotations

import logging
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.clean_area import AREA_CLEANED_FILENAME, DEFAULT_PROCESSED_DIR
from src.data_acquisition import DataValidationError

logger = logging.getLogger(__name__)

PROD_CLEANED_FILENAME = "prod_cleaned_2016_2026.csv"
KEY_COLUMNS = ["Ecosystem/Croptype", "is_aggregate_crop", "geo_level", "Geolocation"]


def compute_yield_mt_per_ha(
    production_mt: np.ndarray,
    area_ha: np.ndarray,
) -> np.ndarray:
    """
    Compute crop yield (Metric Tons per Hectare) element-wise using NumPy.

    Guards against zero or negative area values by returning np.nan where
    area <= 0 or either input is NaN.
    """
    prod = np.asarray(production_mt, dtype=np.float64)
    area = np.asarray(area_ha, dtype=np.float64)

    if prod.shape != area.shape:
        raise DataValidationError(
            f"Shape mismatch for yield computation: production {prod.shape} vs area {area.shape}."
        )
    if np.any(np.isinf(prod)) or np.any(np.isinf(area)):
        raise DataValidationError("Infinite values detected in production or area arrays.")
    if np.any(np.isfinite(prod) & (prod < 0)) or np.any(np.isfinite(area) & (area < 0)):
        raise DataValidationError("Negative values detected in production or area arrays.")

    valid_mask = (~np.isnan(prod)) & (~np.isnan(area)) & (area > 0.0)
    yield_arr = np.full(prod.shape, np.nan, dtype=np.float64)
    np.divide(prod, area, out=yield_arr, where=valid_mask)
    return yield_arr


def compute_period_growth_rate(
    values: np.ndarray,
    lag: int = 1,
    axis: int = -1,
) -> np.ndarray:
    """
    Compute percentage growth rate across a time axis: ((V_t - V_{t-lag}) / V_{t-lag}) * 100.

    Returns an array of the same shape where the first `lag` slices along `axis`
    are filled with np.nan.
    """
    if lag < 1:
        raise ValueError("lag must be >= 1.")

    arr = np.asarray(values, dtype=np.float64)
    if arr.ndim == 0:
        raise DataValidationError("Input array for period growth rate must have at least 1 dimension.")
    if np.any(np.isinf(arr)):
        raise DataValidationError("Infinite values detected in growth rate input array.")
    if arr.shape[axis] <= lag:
        raise DataValidationError(
            f"Axis length {arr.shape[axis]} must be greater than lag={lag}."
        )

    arr_moved = np.moveaxis(arr, axis, -1)
    prev_vals = arr_moved[..., :-lag]
    curr_vals = arr_moved[..., lag:]

    valid_mask = (~np.isnan(prev_vals)) & (~np.isnan(curr_vals)) & (prev_vals != 0.0)
    growth_slice = np.full(curr_vals.shape, np.nan, dtype=np.float64)
    np.divide(
        (curr_vals - prev_vals) * 100.0,
        prev_vals,
        out=growth_slice,
        where=valid_mask,
    )

    out_moved = np.full(arr_moved.shape, np.nan, dtype=np.float64)
    out_moved[..., lag:] = growth_slice
    return np.moveaxis(out_moved, -1, axis)


def compute_regional_shares(
    regional_values: np.ndarray,
    national_values: np.ndarray,
) -> np.ndarray:
    """
    Compute each region's percentage share of the national total across periods.

    Args:
        regional_values: 2D array of shape (n_regions, n_periods).
        national_values: 1D array of shape (n_periods,) or 2D (1, n_periods).
    """
    reg = np.asarray(regional_values, dtype=np.float64)
    nat = np.asarray(national_values, dtype=np.float64).reshape(1, -1)

    if reg.ndim != 2:
        raise DataValidationError(f"Expected 2D regional array, got shape {reg.shape}.")
    if reg.shape[1] != nat.shape[1]:
        raise DataValidationError(
            f"Period dimension mismatch: regional {reg.shape[1]} vs national {nat.shape[1]}."
        )

    nat_broadcast = np.broadcast_to(nat, reg.shape)
    valid_mask = (~np.isnan(reg)) & (~np.isnan(nat_broadcast)) & (nat_broadcast > 0.0)
    shares = np.full(reg.shape, np.nan, dtype=np.float64)
    np.divide(reg * 100.0, nat_broadcast, out=shares, where=valid_mask)
    return shares


def compute_descriptive_stats(
    values: np.ndarray,
    axis: int | None = None,
) -> dict[str, Any]:
    """Compute NaN-safe NumPy descriptive statistics along the requested axis."""
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0 or np.all(np.isnan(arr)):
        return {
            "count": 0,
            "mean": np.nan,
            "std": np.nan,
            "median": np.nan,
            "min": np.nan,
            "max": np.nan,
            "iqr": np.nan,
        }

    valid_counts = np.sum(~np.isnan(arr), axis=axis)
    q75, q25 = np.nanpercentile(arr, [75, 25], axis=axis)
    if axis is None:
        std_val = np.nanstd(arr, ddof=1) if int(valid_counts) > 1 else np.nan
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            std_raw = np.nanstd(arr, axis=axis, ddof=1)
        std_val = np.where(valid_counts > 1, std_raw, np.nan)
    return {
        "count": int(valid_counts) if axis is None else valid_counts,
        "mean": np.nanmean(arr, axis=axis),
        "std": std_val,
        "median": np.nanmedian(arr, axis=axis),
        "min": np.nanmin(arr, axis=axis),
        "max": np.nanmax(arr, axis=axis),
        "iqr": q75 - q25,
    }


def summarize_annual_area_metrics(area_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate a clean per-croptype summary table of National Annual Area Harvested
    (2016-2025 complete annual columns) using NumPy descriptive & growth functions.
    """
    annual_cols = sorted(
        [c for c in area_df.columns if c.endswith("Annual") and c != "2026 Annual"]
    )
    nat_df = area_df[area_df["geo_level"] == "National"].copy()

    rows: list[dict[str, Any]] = []
    for _, row in nat_df.iterrows():
        vals = row[annual_cols].to_numpy(dtype=np.float64)
        stats = compute_descriptive_stats(vals)
        yoy = compute_period_growth_rate(vals, lag=1)
        rows.append(
            {
                "Ecosystem/Croptype": row["Ecosystem/Croptype"],
                "years_covered": f"{annual_cols[0].split()[0]}-{annual_cols[-1].split()[0]}",
                "mean_area_ha": round(float(stats["mean"]), 2),
                "std_area_ha": round(float(stats["std"]), 2),
                "median_area_ha": round(float(stats["median"]), 2),
                "min_area_ha": round(float(stats["min"]), 2),
                "max_area_ha": round(float(stats["max"]), 2),
                "mean_yoy_growth_pct": round(float(np.nanmean(yoy)), 2),
            }
        )
    return pd.DataFrame(rows)


def compute_yield_dataframe(
    prod_df: pd.DataFrame,
    area_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Align Production and Area Harvested DataFrames on exact keys and return
    a matching DataFrame containing computed Yield (MT/ha) for all period columns.
    """
    merged = pd.merge(
        prod_df,
        area_df,
        on=KEY_COLUMNS,
        suffixes=("_prod", "_area"),
        how="inner",
        validate="one_to_one",
    )
    if len(merged) != len(prod_df) or len(merged) != len(area_df):
        raise DataValidationError(
            f"Key alignment mismatch: merged {len(merged)} rows vs "
            f"prod={len(prod_df)}, area={len(area_df)}."
        )

    period_cols = [c for c in area_df.columns if c not in KEY_COLUMNS]
    prod_mat = merged[[f"{c}_prod" for c in period_cols]].to_numpy(dtype=np.float64)
    area_mat = merged[[f"{c}_area" for c in period_cols]].to_numpy(dtype=np.float64)

    yield_mat = compute_yield_mt_per_ha(prod_mat, area_mat)
    yield_df = pd.concat(
        [
            merged[KEY_COLUMNS].reset_index(drop=True),
            pd.DataFrame(yield_mat, columns=period_cols),
        ],
        axis=1,
    )
    return yield_df


def run_numpy_metrics_pipeline(
    processed_dir: str | Path = DEFAULT_PROCESSED_DIR,
) -> dict[str, Any]:
    """
    Execute NumPy metrics pipeline on available processed datasets.

    Always computes National Area Harvested statistics and Regional Shares.
    If prod_cleaned_2016_2026.csv is present, also computes and saves
    yield_2016_2026.csv (MT/ha).
    """
    proc_path = Path(processed_dir)
    area_path = proc_path / AREA_CLEANED_FILENAME
    prod_path = proc_path / PROD_CLEANED_FILENAME

    area_df = pd.read_csv(area_path)
    summary_table = summarize_annual_area_metrics(area_df)
    summary_out = proc_path / "area_national_summary_2016_2025.csv"
    summary_table.to_csv(summary_out, index=False)
    logger.info("Saved National Area Harvested summary to '%s'.", summary_out)

    results: dict[str, Any] = {
        "area_summary_path": str(summary_out),
        "area_summary_rows": len(summary_table),
        "yield_computed": False,
    }

    if prod_path.exists():
        prod_df = pd.read_csv(prod_path)
        yield_df = compute_yield_dataframe(prod_df, area_df)
        yield_out = proc_path / "yield_2016_2026.csv"
        yield_df.to_csv(yield_out, index=False)
        logger.info(
            "Saved computed Yield (MT/ha) dataset (%d rows x %d cols) to '%s'.",
            yield_df.shape[0],
            yield_df.shape[1],
            yield_out,
        )
        results["yield_computed"] = True
        results["yield_path"] = str(yield_out)
        results["yield_shape"] = yield_df.shape
    else:
        logger.info(
            "Production dataset '%s' not yet present; skipped Yield (MT/ha) export.",
            prod_path,
        )

    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )
    run_numpy_metrics_pipeline()