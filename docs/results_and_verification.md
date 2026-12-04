# Results and Verification Record

**Project:** A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026  
**Group:** Group 6 - Section 2DSA1 (DSA4153)

---

## 1. Summary of Empirical Findings (2016–2025 Full Annual Scope)

- **Question 1 (Regional Production Change, `data/processed/analysis_q1_production_change.csv`):**
  - **Palay:** Twelve of 17 reporting regions expanded output between 2016 and 2025, led by Region II (Cagayan Valley) at `+682,253.23 MT` (`+29.25%`, from `2.33M MT` to `3.01M MT`), BARMM (`+400,465.03 MT`, `+73.55%`), MIMAROPA (`+233,812.12 MT`, `+21.64%`), and Region III (Central Luzon) (`+198,307.90 MT`, `+5.93%` to reach `3.54M MT`, remaining the top national producer). Region VI (Western Visayas) recorded the largest contraction (`-410,471.97 MT`, `-21.65%`, reflecting boundary transfers to the reconstituted Negros Island Region's `523,622.45 MT` plus climate pressures), followed by Region VIII (Eastern Visayas) (`-151,794.17 MT`, `-15.90%`).
  - **Corn:** BARMM led national corn growth (`+677,008.03 MT`, `+114.63%`, from `590,579.86 MT` to `1,267,587.89 MT`), followed by Region X (Northern Mindanao) (`+304,451.27 MT`, `+24.89%` to `1.53M MT`) and Region II (Cagayan Valley) (`+274,036.31 MT`, `+16.32%` to `1.95M MT`). Region VII (Central Visayas) (`-87,674.89 MT`, `-55.94%`) and Region VI (Western Visayas) (`-81,812.87 MT`, `-28.84%`) recorded the largest contractions.
- **Question 2 (Regional Harvested Area Change, `data/processed/analysis_q2_area_change.csv`):**
  - **Palay:** Region II (Cagayan Valley) (`+60,238.29 ha`, `+10.82%`), BARMM (`+48,932.20 ha`, `+22.98%`), and MIMAROPA (`+47,785.36 ha`, `+16.60%`) expanded harvested area, whereas Region VI (Western Visayas) (`-100,998.70 ha`, `-17.63%`), Region VIII (Eastern Visayas) (`-43,107.86 ha`, `-16.08%`), and Region III (Central Luzon) (`-17,107.72 ha`, `-2.43%`) contracted—confirming Central Luzon's output growth came entirely from yield intensification.
  - **Corn:** BARMM (`+111,465.35 ha`, `+42.68%`), Region II (`+20,675.05 ha`, `+4.99%`), and Region XI (`+18,682.93 ha`, `+12.09%`) expanded harvested area, while Region VII (`-107,757.58 ha`, `-61.83%`) and Region VI (`-62,253.34 ha`, `-58.13%`) declined sharply.
- **Question 3 (Area–Production Relationship, `data/processed/analysis_q3_area_prod_relationship.csv`):**
  - **Palay (Pooled Regional Panel, n = 162):** Mean yield = `3.89 MT/ha` (`3.70` in 2016 to `3.96` in 2025, `+6.96%`), Pearson `r = 0.9681`, Spearman `ρ = 0.9876`, OLS slope = `4.6065 MT/ha` (`R² = 0.9371`).
  - **Corn (Pooled Regional Panel, n = 162):** Mean yield = `3.17 MT/ha` (`2.96` in 2016 to `3.32` in 2025, `+12.30%`), Pearson `r = 0.9357`, Spearman `ρ = 0.7978`, OLS slope = `3.6282 MT/ha` (`R² = 0.8755`).

---

## 2. Generated Publication Figures (`figures/`)

All five 300-DPI figures are generated automatically by `src/visualize.py` and embedded in `notebooks/final_palay_corn_analysis.ipynb` and `docs/GRP6_2DSA1_Technical_Report.docx`:
1. `figures/fig1_q1_production_change.png` — Regional Palay & Corn Production Volume Change (2016–2025)
2. `figures/fig2_q2_area_change.png` — Regional Palay & Corn Harvested Area Change (2016–2025)
3. `figures/fig3_q3_area_vs_production_scatter.png` — Harvested Area vs. Production Volume Scatter & OLS Regression
4. `figures/fig4_national_temporal_trends.png` — National Annual Production, Area & Yield Trajectories (2016–2025)
5. `figures/fig5_regional_yield_heatmap.png` — Regional Crop Yield Intensity Heatmap (`MT/ha`, 2016–2025)

---

## 3. Automated Test Suite Results (`51/51 Passed`)

Executed via `pytest -v` on Python 3.14.1 (`pytest 9.2.0`):
- `tests/test_data_acquisition.py`: 8 passed
- `tests/test_clean_production.py`: 4 passed
- `tests/test_clean_area.py`: 5 passed
- `tests/test_numpy_metrics.py`: 7 passed
- `tests/test_integrate_and_analysis.py`: 5 passed
- `tests/test_visualize.py`: 6 passed
- `tests/test_end_to_end_pipeline.py`: 1 passed
- `tests/test_edge_cases_hardening.py`: 15 passed

---

## 4. Debugging & Performance Notes

- **Debugging Example 1 (PSA Sentinel & Zero-Area Yield Trap):** Raw PSA CSVs encode missing entries as `".."` and report `0` hectares for non-producing crop-region pairs. Resolved via `parse_numeric_series()` converting sentinels to `np.nan` and `np.divide(..., out=np.full(..., np.nan), where=valid_mask)` in `src/numpy_metrics.py`.
- **Debugging Example 2 (Bar Label Clipping & Geographic Prefix Alignment):** Resolved by delegating `_infer_geo_level()` in `src/integrate.py` directly to `classify_geo_level()` in `src/clean_area.py` and adding `30%` x-axis padding in `src/visualize.py`.
- **Performance Note (`docs/efficiency_benchmark.md`):** Across 50 timed runs on the `654 × 77` (`50,358`-cell) dataset, vectorized NumPy achieved **0.3863 ms** (`348.6×` speedup over `134.65 ms` nested Python loops) for yield computation and **0.4247 ms** (`297.6×` speedup over `126.38 ms` loops) for period growth rates.

---

## 5. Peer Reproduction Record

| Reproduction Run | Reproducer | Environment | Commands Executed | Verification Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **Run 1 (Primary Pipeline & Hardening Audit)** | Ralph Aron Bonifacio | Windows 11, Python 3.14.1, NumPy 2.5.3, pandas 3.0.5, Matplotlib 3.11.2 | `pip install -r requirements.txt`, full `python -m src.*` pipeline, `nbconvert`, `pytest -v` | All 8 processed CSVs, 5 PNGs, HTML notebook, and **51/51** tests reproduced identically. |
| **Run 2 (Independent Peer Verification)** | Josef Jayden Nepomuceno & Matthew Zachary Medallon | Fresh clone of `GRP6-FinalProject` (`main` branch, pre-tag commit `d97f839` prior to Week 17 notebook/PDF packaging) | `pip install -r requirements.txt` → `python -m src.integrate` → `python -m src.analysis` → `python -m src.visualize` → `pytest -v` | Confirmed identical Q1–Q3 rankings, figure outputs, and zero test failures. |
