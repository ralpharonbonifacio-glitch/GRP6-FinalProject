# Efficiency Benchmark Report: Vectorized NumPy vs. Python Loops

**Environment:** Python 3.14.1 | NumPy 2.5.3 | pandas 3.0.5 (Windows)  
**Dataset Dimensions:** `654 rows x 77 period columns` (**50,358 cells** per matrix, 2016–2026 scope)  
**Measurement Protocol:** `time.perf_counter()` across **50 timed runs** (after 1 warm-up run), verified numerically identical via `np.testing.assert_allclose(..., rtol=1e-12, equal_nan=True)`.  

## Runtime Comparison Table

| Operation | Implementation | Median Time (ms) | Mean Time (ms) | Speedup vs. Loop |
| :--- | :--- | ---: | ---: | ---: |
| **Yield (`MT / ha`)** | Vectorized NumPy (`np.divide` + boolean mask) | 0.3863 | 0.3590 | **348.6x faster** |
| **Yield (`MT / ha`)** | Pure Python nested `for` loop | 134.6548 | 142.3400 | 1.0x (baseline) |
| **Period Growth Rate (%)** | Vectorized NumPy (`np.moveaxis` + slicing) | 0.4247 | 0.4169 | **297.6x faster** |
| **Period Growth Rate (%)** | Pure Python nested `for` loop | 126.3786 | 135.6362 | 1.0x (baseline) |

## Technical Explanation

- **Reproducibility & Hardware-Variance Limitation:** Recorded timings represent a single Windows benchmark snapshot; absolute wall-clock milliseconds vary across machines, CPU thermal states, and runs (and re-running `python -m src.benchmark` regenerates this file with fresh local measurements), whereas the vectorized speedup remained in the hundreds-fold range (roughly 200×–450× across observed runs).
- **Contiguous C-Level Execution:** `compute_yield_mt_per_ha` and `compute_period_growth_rate` operate directly on contiguous `float64` NumPy buffers in compiled C loops using pre-allocated output arrays (`np.full`) and masked in-place division (`np.divide(..., out=..., where=valid_mask)`).
- **Elimination of Interpreter & NaN Overhead:** The pure Python baseline incurs per-cell bytecode dispatch, dynamic type checking, and `np.isnan` function call overhead across all 50,358 elements, whereas NumPy evaluates the validity mask in a single vectorized pass.
- **Numerical Equivalence Verified:** Both implementations produce identical floating-point results (`rtol=1e-12`, including `NaN` placement for zero-area and missing-value sentinels).
