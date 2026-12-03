"""
Efficiency Benchmark Module: Vectorized NumPy vs. Python Loop Implementation
Group 6 - DSA4153 Final Project

Compares runtime behavior on the 654 x 77 (50,358-cell) PSA 2016-2026
production and area harvested matrices:
1. Vectorized NumPy (compute_yield_mt_per_ha & compute_period_growth_rate)
2. Pure Python nested loops (element-by-element scalar iteration)

Also verifies numerical equivalence between both implementations.
"""

from __future__ import annotations

import platform
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.clean_area import AREA_CLEANED_FILENAME, DEFAULT_PROCESSED_DIR
from src.numpy_metrics import (
    KEY_COLUMNS,
    PROD_CLEANED_FILENAME,
    compute_period_growth_rate,
    compute_yield_mt_per_ha,
)

BENCHMARK_MD_OUT = Path("docs/efficiency_benchmark.md")


def python_loop_yield_mt_per_ha(
    production_mt: np.ndarray,
    area_ha: np.ndarray,
) -> np.ndarray:
    """Baseline element-by-element nested Python loop for yield computation."""
    rows, cols = production_mt.shape
    out = np.full((rows, cols), np.nan, dtype=np.float64)
    prod_list = production_mt.tolist()
    area_list = area_ha.tolist()

    for i in range(rows):
        for j in range(cols):
            p = prod_list[i][j]
            a = area_list[i][j]
            if not np.isnan(p) and not np.isnan(a) and a > 0.0:
                out[i, j] = p / a
    return out


def python_loop_growth_rate(values: np.ndarray, lag: int = 1) -> np.ndarray:
    """Baseline element-by-element nested Python loop for period growth rate (%)."""
    rows, cols = values.shape
    out = np.full((rows, cols), np.nan, dtype=np.float64)
    val_list = values.tolist()

    for i in range(rows):
        for j in range(lag, cols):
            prev_v = val_list[i][j - lag]
            curr_v = val_list[i][j]
            if not np.isnan(prev_v) and not np.isnan(curr_v) and prev_v != 0.0:
                out[i, j] = ((curr_v - prev_v) / prev_v) * 100.0
    return out


def _time_callable(fn, *args, n_runs: int = 50) -> tuple[float, float, Any]:
    """Measure median and mean execution time in milliseconds across n_runs."""
    result = fn(*args)
    timings_ms: list[float] = []
    for _ in range(n_runs):
        t0 = time.perf_counter()
        result = fn(*args)
        t1 = time.perf_counter()
        timings_ms.append((t1 - t0) * 1000.0)
    return float(np.median(timings_ms)), float(np.mean(timings_ms)), result


def run_benchmark(
    processed_dir: str | Path = DEFAULT_PROCESSED_DIR,
    output_md: Path = BENCHMARK_MD_OUT,
    n_runs: int = 50,
) -> dict[str, Any]:
    """Execute benchmark on processed 2016-2026 datasets and write Markdown report."""
    proc_path = Path(processed_dir)
    prod_df = pd.read_csv(proc_path / PROD_CLEANED_FILENAME)
    area_df = pd.read_csv(proc_path / AREA_CLEANED_FILENAME)

    merged = pd.merge(
        prod_df,
        area_df,
        on=KEY_COLUMNS,
        suffixes=("_prod", "_area"),
        how="inner",
        validate="one_to_one",
    )
    period_cols = [c for c in area_df.columns if c not in KEY_COLUMNS]
    prod_mat = merged[[f"{c}_prod" for c in period_cols]].to_numpy(dtype=np.float64)
    area_mat = merged[[f"{c}_area" for c in period_cols]].to_numpy(dtype=np.float64)

    n_rows, n_cols = prod_mat.shape
    total_cells = n_rows * n_cols

    vec_y_med, vec_y_mean, vec_y_res = _time_callable(
        compute_yield_mt_per_ha, prod_mat, area_mat, n_runs=n_runs
    )
    loop_y_med, loop_y_mean, loop_y_res = _time_callable(
        python_loop_yield_mt_per_ha, prod_mat, area_mat, n_runs=n_runs
    )
    np.testing.assert_allclose(vec_y_res, loop_y_res, rtol=1e-12, atol=1e-12, equal_nan=True)
    yield_speedup = loop_y_med / max(vec_y_med, 1e-9)

    vec_g_med, vec_g_mean, vec_g_res = _time_callable(
        compute_period_growth_rate, prod_mat, 1, -1, n_runs=n_runs
    )
    loop_g_med, loop_g_mean, loop_g_res = _time_callable(
        python_loop_growth_rate, prod_mat, 1, n_runs=n_runs
    )
    np.testing.assert_allclose(vec_g_res, loop_g_res, rtol=1e-12, atol=1e-12, equal_nan=True)
    growth_speedup = loop_g_med / max(vec_g_med, 1e-9)

    output_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Efficiency Benchmark Report: Vectorized NumPy vs. Python Loops",
        "",
        f"**Environment:** Python {platform.python_version()} | NumPy {np.__version__} | pandas {pd.__version__} ({platform.system()})  ",
        f"**Dataset Dimensions:** `{n_rows} rows x {n_cols} period columns` (**{total_cells:,} cells** per matrix, 2016–2026 scope)  ",
        f"**Measurement Protocol:** `time.perf_counter()` across **{n_runs} timed runs** (after 1 warm-up run), verified numerically identical via `np.testing.assert_allclose(..., rtol=1e-12, equal_nan=True)`.  ",
        "",
        "## Runtime Comparison Table",
        "",
        "| Operation | Implementation | Median Time (ms) | Mean Time (ms) | Speedup vs. Loop |",
        "| :--- | :--- | ---: | ---: | ---: |",
        f"| **Yield (`MT / ha`)** | Vectorized NumPy (`np.divide` + boolean mask) | {vec_y_med:.4f} | {vec_y_mean:.4f} | **{yield_speedup:.1f}x faster** |",
        f"| **Yield (`MT / ha`)** | Pure Python nested `for` loop | {loop_y_med:.4f} | {loop_y_mean:.4f} | 1.0x (baseline) |",
        f"| **Period Growth Rate (%)** | Vectorized NumPy (`np.moveaxis` + slicing) | {vec_g_med:.4f} | {vec_g_mean:.4f} | **{growth_speedup:.1f}x faster** |",
        f"| **Period Growth Rate (%)** | Pure Python nested `for` loop | {loop_g_med:.4f} | {loop_g_mean:.4f} | 1.0x (baseline) |",
        "",
        "## Technical Explanation",
        "",
        "- **Contiguous C-Level Execution:** `compute_yield_mt_per_ha` and `compute_period_growth_rate` operate directly on contiguous `float64` NumPy buffers in compiled C loops using pre-allocated output arrays (`np.full`) and masked in-place division (`np.divide(..., out=..., where=valid_mask)`).",
        "- **Elimination of Interpreter & NaN Overhead:** The pure Python baseline incurs per-cell bytecode dispatch, dynamic type checking, and `np.isnan` function call overhead across all 50,358 elements, whereas NumPy evaluates the validity mask in a single vectorized pass.",
        "- **Numerical Equivalence Verified:** Both implementations produce identical floating-point results (`rtol=1e-12`, including `NaN` placement for zero-area and missing-value sentinels).",
        "",
    ]
    output_md.write_text("\n".join(lines), encoding="utf-8")

    return {
        "shape": (n_rows, n_cols),
        "total_cells": total_cells,
        "yield_numpy_median_ms": round(vec_y_med, 4),
        "yield_loop_median_ms": round(loop_y_med, 4),
        "yield_speedup": round(yield_speedup, 1),
        "growth_numpy_median_ms": round(vec_g_med, 4),
        "growth_loop_median_ms": round(loop_g_med, 4),
        "growth_speedup": round(growth_speedup, 1),
        "report_path": str(output_md),
    }


if __name__ == "__main__":
    summary = run_benchmark()
    print("Benchmark complete:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
