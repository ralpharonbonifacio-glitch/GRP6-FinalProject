# Efficiency Benchmark Report: Vectorized NumPy vs. Python Loops

**Environment:** Python 3.14.1 | NumPy 2.5.3 | pandas 3.0.5 (Windows)  
**Dataset Dimensions:** `654 rows x 77 period columns` (**50,358 cells** per matrix, 2016–2026 scope)  
**Measurement Protocol:** `time.perf_counter()` across **50 timed runs** (after 1 warm-up run), verified numerically identical via `np.testing.assert_allclose(..., rtol=1e-12, equal_nan=True)`.  

## Runtime Comparison Table

| Operation | Implementation | Median Time (ms) | Mean Time (ms) | Speedup vs. Loop |
| :--- | :--- | ---: | ---: | ---: |
| **Yield (`MT / ha`)** | Vectorized NumPy (`np.divide` + boolean mask) | 0.1923 | 0.2080 | **366.9x faster** |
| **Yield (`MT / ha`)** | Pure Python nested `for` loop | 70.5311 | 72.6667 | 1.0x (baseline) |
| **Period Growth Rate (%)** | Vectorized NumPy (`np.moveaxis` + slicing) | 0.1761 | 0.2029 | **448.7x faster** |
| **Period Growth Rate (%)** | Pure Python nested `for` loop | 79.0159 | 78.6509 | 1.0x (baseline) |

## Technical Explanation

- **Contiguous C-Level Execution:** `compute_yield_mt_per_ha` and `compute_period_growth_rate` operate directly on contiguous `float64` NumPy buffers in compiled C loops using pre-allocated output arrays (`np.full`) and masked in-place division (`np.divide(..., out=..., where=valid_mask)`).
- **Elimination of Interpreter & NaN Overhead:** The pure Python baseline incurs per-cell bytecode dispatch, dynamic type checking, and `np.isnan` function call overhead across all 50,358 elements, whereas NumPy evaluates the validity mask in a single vectorized pass.
- **Numerical Equivalence Verified:** Both implementations produce identical floating-point results (`rtol=1e-12`, including `NaN` placement for zero-area and missing-value sentinels).
