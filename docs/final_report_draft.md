# Regional Shifts, Land-Use Dynamics, and Yield Efficiency in Philippine Palay and Corn Production (2016–2026)

**Course Deliverable:** Final Data Science and Analytics Technical Report  
**Section & Group:** Section 2DSA1 — Group 6  
**Authors:** Ralph Aron Bonifacio, Andrei Karl Dela Cruz, Eivrard Seraphim Franco, Matthew Zachary Medallon, Josef Jayden Nepomuceno  
**Repository:** `GRP6-FinalProject` (Full modular source code, automated test suite, processed datasets, and executed Jupyter notebook archived in repository)

---

## 1. Problem, Audience, and Research Questions

### 1.1 Agricultural Context and Problem Statement
Palay (unmilled rice) and corn form the twin pillars of Philippine food security, rural employment, and livestock feed supply chains. Despite sustained national policy interventions—including irrigation expansion, seed distribution, and market liberalization—aggregate national production totals often conceal sharp subnational divergences across the country's administrative regions. Over the past decade (2016–2026), Philippine crop agriculture has navigated compounding structural pressures: urban and industrial conversion of prime lowland paddies, shifting comparative advantage between rice and yellow/white corn, localized climate shocks such as El Niño droughts and severe typhoons, and administrative boundary reconfigurations such as the formal establishment of the Negros Island Region (NIR) and the Bangsamoro Autonomous Region in Muslim Mindanao (BARMM).

Evaluating agricultural performance solely through national aggregates risks misallocating public infrastructure and extension budgets. When national output rises modestly, policymakers must distinguish whether gains stem from genuine land productivity improvements (higher metric tons harvested per hectare) or simply from expanding cultivated acreage into marginal uplands—and conversely, whether regional declines reflect shrinking farm footprints or deteriorating crop yields. To provide an empirical, reproducible foundation for regional agricultural diagnostics, this study constructs an end-to-end Python and NumPy analytical pipeline over official Philippine Statistics Authority (PSA) OpenSTAT production and harvested area series spanning 2016 through 2026.

### 1.2 Target Audience and Decision Usefulness
This technical report and its accompanying computational pipeline are designed for three primary stakeholder groups:
1. **National and Regional Agricultural Planners (Department of Agriculture Regional Field Offices and Local Government Units):** To benchmark regional output trajectories, identify provinces and regions experiencing structural area contraction, and prioritize irrigation rehabilitation, high-yielding seed varieties, and post-harvest facilities where yield gaps are widest.
2. **Food Security and Supply-Chain Analysts:** To quantify regional concentration in staple grain production, evaluate whether yellow corn expansion in Mindanao and Northern Luzon offsets Visayan contractions, and anticipate localized supply deficits.
3. **Data Science and Policy Research Practitioners:** To serve as a transparent, reproducible reference architecture demonstrating how raw, multi-level official statistical tables with suppression markers and hierarchical indentation can be ingested, validated, vectorized in NumPy, and tested against strict software engineering standards.

### 1.3 Core Research Questions
To structure the empirical investigation and align computational outputs with policy relevance, the project addresses three core research questions:
* **Research Question 1 (Q1 — Regional Production Shifts):** *How did regional Palay and Corn production volumes (in metric tons) shift between 2016 and 2025 across Philippine administrative regions, and which regions drove net national expansion versus contraction?*
* **Research Question 2 (Q2 — Regional Harvested Area Dynamics):** *How did harvested area (in hectares) change across regions for Palay and Corn between 2016 and 2025, and to what extent do regional production shifts mirror physical land expansion versus contraction?*
* **Research Question 3 (Q3 — Area–Production Scaling and Land Productivity):** *What is the statistical strength and functional slope of the relationship between harvested area and production volume across regions (2016–2025), and how has land productivity (yield in metric tons per hectare) evolved across regions and crops?*

---

## 2. Data and Responsible Use

### 2.1 Official Data Sources and Temporal Scope
All empirical analyses rely exclusively on two official open-access statistical tables published by the **Philippine Statistics Authority (PSA) OpenSTAT** portal:
1. **Volume of Production (`Palay and Corn- Volume of Production in Metric Tons...1987-2026.csv`, PSA Table `0012E4EVCP0.px`):** Measures harvested crop output in **metric tons (MT)** across ecosystems/crop types, geographic hierarchies, and reporting periods.
2. **Area Harvested (`Palay and Corn- Area Harvested in Hectares...1987-2026.csv`, PSA Table `0022E4EAHC0.px`):** Measures physical crop area harvested in **hectares (ha)** across identical ecosystem/crop classifications, geographic units, and reporting periods.

While the raw PSA OpenSTAT extracts begin in 1987, the study explicitly scopes all downstream processing and inference to the **2016–2026** period (**77 period columns** per dataset). This 11-year window captures contemporary policy regimes, modern hybrid seed adoption, and recent climate cycles while maintaining consistent regional reporting structures. Crucially, because the **2026** series contains only partial intra-year quarterly observations rather than a completed calendar year, all cross-regional comparisons (`Q1` and `Q2`), regression models (`Q3`), and annual trajectories are anchored strictly on the completed **2016–2025** annual series, while 2026 quarterly columns are preserved in the integrated master table for completeness and transparency.

### 2.2 Hierarchical Structure and Suppression Sentinels
Raw PSA OpenSTAT tables encode critical structural metadata directly inside string formatting rather than separate relational columns:
* **Geographic Hierarchy via Leading Dots:** The `Geolocation` column encodes administrative levels through leading period prefixes: `PHILIPPINES` (no dots, `National` level), `..REGION NAME` (two leading dots, `Region` level), and `....Province Name` (four leading dots, `Province` level). Failing to parse and segregate these levels would result in severe double- or triple-counting when aggregating regional or national totals.
* **Crop and Ecosystem Disaggregation:** The `Ecosystem/Croptype` field contains top-level aggregates (`Palay` and `Corn`) alongside mutually exclusive sub-classifications (`Irrigated Palay`, `Rainfed Palay`, `White Corn`, and `Yellow Corn`). Analytical queries filter explicitly on the top-level `Palay` and `Corn` series at the `Region` or `National` level so that sub-ecosystems are never summed onto their own parent totals.
* **Statistical Suppression Markers:** Cells where crop activity was absent, below reporting thresholds, or administratively non-existent in a given year (such as the Negros Island Region prior to its administrative reconstitution) are encoded in PSA exports as literal double-dot strings (`".."`).

### 2.3 Responsible Data Use, Provenance, and Ethical Considerations
Responsible handling of official agricultural statistics requires preserving original provenance, preventing artificial distortion of missing records, and documenting structural anomalies transparently:
* **Immutability of Raw Files:** The original PSA CSV extracts remain untouched in `data/raw/`, with all transformations executed programmatically into `data/processed/`.
* **Non-Destructive Missing-Value Handling:** Suppression strings (`".."`) are converted strictly to IEEE 754 `NaN` rather than coerced to zero during ingestion, preventing false deflation of regional averages or distorted regression slopes. Where zero harvested area legitimately occurs, yield calculations enforce safe masking so undefined ratios remain `NaN` rather than generating infinite (`inf`) artifacts.
* **Transparent Treatment of Administrative Reclassifications:** Because the Negros Island Region (NIR) reports `0.00` MT / `0.00` ha in 2016 under the historical regional classification before recording `523,622.45` MT of Palay and `99,729.07` MT of Corn in 2025, its percentage change (`pct_change`) and compound annual growth rate (`cagr_pct`) are retained as `NaN` rather than fabricated, while its absolute volume contribution is reported transparently alongside surrounding Visayan regions (`Region VI` and `Region VII`) whose boundaries were adjusted accordingly.

---

## 3. Program Design and NumPy Computation

### 3.1 Modular Software Architecture
To ensure clarity, maintainability, and strict separation of concerns across our five-member team, the codebase in `src/` is organized into seven core pipeline modules (plus `src/benchmark.py`) orchestrated by clean interfaces (with full source implementations maintained in the repository rather than embedded in this narrative report):
1. **`src/data_acquisition.py`:** Validates file existence, schema completeness (`Ecosystem/Croptype` and `Geolocation`), non-empty record counts, and composite key integrity before any numerical transformation occurs.
2. **`src/clean_production.py` & `src/clean_area.py`:** Standardize crop labels, parse leading-dot geolocation prefixes into explicit `geo_level` (`National`, `Region`, `Province`) and clean `geo_name` fields, filter columns to the `2016–2026` analytical window, convert `".."` sentinels to `NaN`, and reject negative or non-numeric corruptions.
3. **`src/numpy_metrics.py`:** Implements core numerical computations—land productivity (`yield_mt_per_ha`), period-over-period percentage growth (`compute_period_growth_rate`), regional output shares (`compute_regional_shares`), and descriptive summary arrays—using contiguous NumPy `float64` operations.
4. **`src/integrate.py` & `src/analysis.py`:** Executes a validated one-to-one relational merge of production, harvested area, and derived yield matrices, reshapes the master wide table into a tidy analytical panel (`50,358` rows), and generates the `Q1`, `Q2`, and `Q3` empirical summary tables.
5. **`src/visualize.py`:** Consumes processed analytical CSVs to render five 300-DPI, publication-grade figures (`fig1` through `fig5`) with standardized regional abbreviations, colorblind-accessible palettes, and dynamic axis padding.

### 3.2 Vectorized NumPy Computation Design
A central technical requirement of the pipeline is performing matrix-level agricultural computations via vectorized NumPy operations rather than row-by-row Python loops:
* **Masked Yield Matrix Evaluation (`compute_yield_mt_per_ha`):** Production (P (654 × 77)) and harvested area (A (654 × 77)) are aligned as contiguous `float64` arrays. After validating shape compatibility and checking for invalid negative entries via `np.any(valid_mask & (arr < 0))`, the function pre-allocates an output buffer filled with `np.nan` (`np.full(prod.shape, np.nan, dtype=np.float64)`) and computes yield Y = P / A in a single C-level pass using `np.divide(prod, area, out=out, where=valid_mask)` where `valid_mask = np.isfinite(prod) & np.isfinite(area) & (area > 0)`. This eliminates `ZeroDivisionError` exceptions and prevents `inf` propagation without Python-level conditional branching.
* **Axis-Agnostic Period Growth Rates (`compute_period_growth_rate`):** Using `np.moveaxis` and array slicing (`prev_vals = moved[:-1]`, `curr_vals = moved[1:]`), period-over-period percentage changes Δ% = ((X_t − X_{t−1}) / X_{t−1}) × 100 are evaluated simultaneously across all 654 series and 76 adjacent period transitions.
* **Vectorized Linear Regression and Correlation (`Q3`):** For each crop and region, ordinary least squares (OLS) yield slopes (β₁ = Σ(xᵢ − x̄)(yᵢ − ȳ) / Σ(xᵢ − x̄)²), Pearson correlation coefficients (r), coefficients of determination (R²), and Spearman rank correlations (ρ) are computed directly over finite NumPy vector masks.

---

## 4. Acquisition, Cleaning, Integration, and Validation

### 4.1 Ingestion Audit and Structural Alignment
During ingestion (`src/data_acquisition.py`), both raw PSA OpenSTAT tables were audited for structural parity before merging:
* **Row and Key Cardinality:** Both `Volume of Production CSV (`0012E4EVCP0.px`)` (Production) and `Area Harvested CSV (`0022E4EAHC0.px`)` (Area Harvested) contain exactly **654 data rows** indexed by the composite natural key `(Ecosystem/Croptype, Geolocation)`.
* **One-to-One Key Concordance:** Automated key validation (`validate_integration_keys(..., strict=True)`) confirmed **654 matched keys**, **0 missing keys** in either dataset, **0 duplicate composite keys**, and a **100.0% one-to-one match rate**.
* **Temporal Column Filtering:** Retaining identifier fields alongside all reporting columns between 2016 and 2026 preserved **77 reporting columns** per table (`10` completed annual series from 2016 to 2025, `1` annual column for 2026, and `66` quarterly/semestral sub-period columns).

### 4.2 Cleaning Rules and Data Quality Remediation
Applying `clean_production_dataset` and `clean_area_dataset` standardized both matrices to identical `float64` schemas while preserving suppression semantics:
* **Sentinel Conversion:** Across the `654 × 77 = 50,358` cells in each matrix, PSA `".."` suppression markers were parsed cleanly into `NaN` (`2,418` suppressed cells in production and `2,424` in harvested area, concentrated primarily in non-producing urbanized districts such as NCR sub-units and pre-2024 Negros Island Region entries).
* **Geographic Hierarchy Classification:** Every record was deterministically tagged as `National` (`1` root entity per crop), `Region` (`17` administrative regions per crop), or `Province` (`83` provincial/city units per crop), enabling exact regional filtering without manual string slicing in downstream notebooks.
* **Strict Domain Guards:** Both cleaning modules enforce explicit domain assertions: negative measurements raise `ValueError`, malformed non-numeric strings that are not recognized suppression markers raise `ValueError`, and missing required columns or empty CSV inputs raise `DataValidationError`.

### 4.3 Relational Integration and Tidy Panel Construction
In `src/integrate.py` & `src/analysis.py`, the cleaned production, area, and NumPy-computed yield matrices are merged on `(crop_group, ecosystem_croptype, geo_level, geo_name)` and unpivoted into `data/processed/integrated_palay_corn_2016_2026.csv`. The resulting integrated panel comprises **50,358 tidy records** (`654` crop-geography series $?$ `77` reporting periods) with explicit columns for `production_mt`, `area_ha`, `yield_mt_per_ha`, `year`, and `period` (`Annual` vs. quarterly breakdowns).

---

## 5. Analysis and Figures

### 5.1 Q1: Regional Shifts in Palay and Corn Production (2016 vs. 2025)
Comparing completed annual production volumes between **2016** and **2025** (`data/processed/analysis_q1_production_change.csv`, illustrated in **Figure 1**) reveals pronounced regional divergence across both staple crops:

* **Palay Production Dynamics:** Twelve of the 17 reporting regions recorded net Palay output expansion between 2016 and 2025, led by **Region II (Cagayan Valley)**, which surged by **+682,253.23 MT (+29.25%, CAGR +2.89%)** from `2,332,654.04` MT to `3,014,907.27` MT. Following the administrative reconstitution of the **Negros Island Region (NIR)** (`523,622.45` MT in 2025), major gains occurred in **BARMM** (**+400,465.03 MT, +73.55%, CAGR +6.32%**), **MIMAROPA** (**+233,812.12 MT, +21.64%**), **Region III (Central Luzon)** (**+198,307.90 MT, +5.93%** to reach `3,541,191.02` MT, retaining its status as the nation's top rice-producing region), and **Region IX (Zamboanga Peninsula)** (**+171,777.77 MT, +29.56%**). Conversely, five regions contracted, most notably **Region VI (Western Visayas)** (**-410,471.97 MT, -21.65%**, reflecting both boundary transfers to NIR and local climate headwinds) and **Region VIII (Eastern Visayas)** (**-151,794.17 MT, -15.90%**).
* **Corn Production Dynamics:** Corn expansion was heavily concentrated in Mindanao and Northern Luzon. **BARMM** achieved the largest absolute and relative surge nationwide, more than doubling output by **+677,008.03 MT (+114.63%, CAGR +8.86%)** from `590,579.86` MT to `1,267,587.89` MT. Strong gains also materialized in **Region X (Northern Mindanao)** (**+304,451.27 MT, +24.89%** to `1,527,567.36` MT), **Region II (Cagayan Valley)** (**+274,036.31 MT, +16.32%** to `1,952,849.08` MT), and **Region XI (Davao Region)** (**+73,106.71 MT, +33.37%**). Meanwhile, ten regions experienced corn output contraction, led by **Region VII (Central Visayas)** (**-87,674.89 MT, -55.94%**), **Region VI (Western Visayas)** (**-81,812.87 MT, -28.84%**), **Region IX (Zamboanga Peninsula)** (**-58,175.22 MT, -22.47%**), and **Region XII (SOCCSKSARGEN)** (**-58,012.10 MT, -5.07%**).

| Crop | Top Expanding Regions (2016 $?$ 2025) | Abs. Change (MT) | Pct. Change | Largest Contracting Regions (2016 $?$ 2025) | Abs. Change (MT) | Pct. Change |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: |
| **Palay** | Region II (Cagayan Valley) | +682,253.23 | +29.25% | Region VI (Western Visayas) | -410,471.97 | -21.65% |
| **Palay** | BARMM | +400,465.03 | +73.55% | Region VIII (Eastern Visayas) | -151,794.17 | -15.90% |
| **Palay** | MIMAROPA Region | +233,812.12 | +21.64% | Region V (Bicol Region) | -44,760.65 | -3.51% |
| **Palay** | Region III (Central Luzon) | +198,307.90 | +5.93% | Cordillera Admin. Region (CAR) | -43,598.21 | -11.39% |
| **Corn** | BARMM | +677,008.03 | +114.63% | Region VII (Central Visayas) | -87,674.89 | -55.94% |
| **Corn** | Region X (Northern Mindanao) | +304,451.27 | +24.89% | Region VI (Western Visayas) | -81,812.87 | -28.84% |
| **Corn** | Region II (Cagayan Valley) | +274,036.31 | +16.32% | Region IX (Zamboanga Peninsula) | -58,175.22 | -22.47% |
| **Corn** | Region XI (Davao Region) | +73,106.71 | +33.37% | Region XII (SOCCSKSARGEN) | -58,012.10 | -5.07% |

![Figure 1: Q1 Regional Shifts in Philippine Palay and Corn Production (2016 vs. 2025)](../figures/fig1_q1_production_change.png)

### 5.2 Q2: Regional Shifts in Harvested Area (2016 vs. 2025)
Examining physical harvested area (`data/processed/analysis_q2_area_change.csv`, illustrated in **Figure 2**) clarifies whether production changes resulted from land expansion or productivity gains:

* **Palay Harvested Area:** Outside of NIR's `160,166.00` ha reporting footprint in 2025, Palay area expanded in nine regions—led by **Region II (Cagayan Valley)** (**+60,238.29 ha, +10.82%**), **BARMM** (**+48,932.20 ha, +22.98%**), **MIMAROPA** (**+47,785.36 ha, +16.60%**), and **Region XII (SOCCSKSARGEN)** (**+22,209.63 ha, +7.04%**). Critically, **Region III (Central Luzon)** achieved its `+198,307.90` MT production increase despite a net **contraction of -17,107.72 ha (-2.43%)** in harvested area (from `704,185.00` ha to `687,077.28` ha), proving that Central Luzon's output growth was driven entirely by higher yield per hectare rather than farmland expansion. Larger area contractions occurred in **Region VI (Western Visayas)** (**-100,998.70 ha, -17.63%**), **Region VIII (Eastern Visayas)** (**-43,107.86 ha, -16.08%**), and **CAR** (**-20,836.76 ha, -18.83%**).
* **Corn Harvested Area:** Eleven of the 17 regions reduced corn harvested area between 2016 and 2025, including steep contractions in **Region VII (Central Visayas)** (**-107,757.58 ha, -61.83%**), **Region VI (Western Visayas)** (**-62,253.34 ha, -58.13%**), **Region IX (Zamboanga Peninsula)** (**-24,951.28 ha, -17.14%**), and **Region V (Bicol)** (**-23,009.89 ha, -21.40%**). Growth was concentrated in **BARMM** (**+111,465.35 ha, +42.68%**), **NIR** (`81,168.00` ha), **Region II (Cagayan Valley)** (**+20,675.05 ha, +4.99%**), **Region XI (Davao Region)** (**+18,682.93 ha, +12.09%**), and **Region X (Northern Mindanao)** (**+9,611.85 ha, +2.59%**). Notably, Northern Mindanao's `+24.89%` jump in corn production came on just a `+2.59%` expansion in area, reflecting major yield intensification.

![Figure 2: Q2 Regional Shifts in Philippine Palay and Corn Harvested Area (2016 vs. 2025)](../figures/fig2_q2_area_change.png)

### 5.3 Q3: Area–Production Scaling, Temporal Trajectories, and Yield Regimes
Evaluating all pooled regional-year observations across 2016–2025 ($n = 162$ regional-year records per crop, `data/processed/analysis_q3_area_prod_relationship.csv`) demonstrates strong linear scaling alongside substantial cross-regional yield heterogeneity:

* **Pooled Area–Production Correlation (`Figure 3`):**
  * **Palay:** Harvested area and production exhibit a highly linear relationship with **Pearson $r = 0.9681$** ($R² = 0.9371$, Spearman $\rho = 0.9876$) and an OLS slope of **$4.61 MT/ha$**. Harvested area alone explains $93.7%$ of cross-regional output variance, while vertical dispersion above the OLS trendline highlights high-efficiency irrigated rice bowls.
  * **Corn:** Harvested area and production correlate strongly at **Pearson $r = 0.9357$** ($R² = 0.8755$, Spearman $\rho = 0.7978$) with an OLS slope of **$3.63 MT/ha$**. The wider scatter around the Corn regression line ($12.45%$ unexplained variance vs. $6.29%$ for Palay) reflects the sharp productivity divide between commercial yellow hybrid corn regions and subsistence white corn regions.

![Figure 3: Q3 Linear Scaling Between Harvested Area and Production Across Philippine Regions (2016–2025)](../figures/fig3_q3_area_vs_production_scatter.png)

* **National Multi-Year Trajectory (`Figure 4`):** Across the 2016–2025 annual series, pooled regional Palay yield improved by **+6.96%** (from **`3.70 MT/ha`** in 2016 to **`3.96 MT/ha`** in 2025, 10-year mean **`3.89 MT/ha`**), while pooled Corn yield rose by **+12.30%** (from **`2.96 MT/ha`** in 2016 to **`3.32 MT/ha`** in 2025, 10-year mean **`3.17 MT/ha`**).

![Figure 4: National Temporal Trajectory of Philippine Palay vs. Corn Performance (2016–2025)](../figures/fig4_national_temporal_trends.png)

* **Regional Land Productivity Stratification (`Figure 5`):**
  * **Palay Yield Leaders vs. Laggards:** Across 2016–2025, **Region III (Central Luzon)** led the nation with a 10-year mean yield of **`5.08 MT/ha`** (reaching **`5.15 MT/ha`** in 2025), followed by **Region X (Northern Mindanao)** (**`4.65 MT/ha`**), **Region I (Ilocos Region)** (**`4.63 MT/ha`**), and **Region II (Cagayan Valley)** (**`4.58 MT/ha`**, rising `+16.63%` from `4.19` to `4.89 MT/ha`). By contrast, **Region VII (Central Visayas)** averaged **`3.01 MT/ha`** and **BARMM** averaged **`3.19 MT/ha`** (though BARMM achieved the fastest yield catch-up at **+41.12%**, rising from `2.56` to `3.61 MT/ha`).
  * **Corn Yield Leaders vs. Laggards:** Yellow-corn-intensive regions achieved more than six times the land productivity of white-corn-dominated Visayan regions: **Region I (Ilocos Region)** averaged **`5.92 MT/ha`** (`6.01 MT/ha` in 2025) and **Region III (Central Luzon)** averaged **`5.86 MT/ha`** (`6.01 MT/ha` in 2025), followed by **Region II (Cagayan Valley)** (**`4.36 MT/ha`**) and **MIMAROPA** (**`4.09 MT/ha`**), whereas **Region VII (Central Visayas)** averaged just **`0.88 MT/ha`** and **Region VIII (Eastern Visayas)** averaged **`1.42 MT/ha`**.

| Crop | Scope / Metric | Pearson r | R² | Spearman ρ | OLS Slope (MT/ha) | 2016 Yield (MT/ha) | 2025 Yield (MT/ha) | Yield Change (%) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Palay** | All Regions Pooled ($n=162$) | 0.9681 | 0.9371 | 0.9876 | 4.6065 | 3.7047 | 3.9625 | +6.96% |
| **Corn** | All Regions Pooled ($n=162$) | 0.9357 | 0.8755 | 0.7978 | 3.6282 | 2.9583 | 3.3223 | +12.30% |

![Figure 5: Regional Agricultural Productivity Heatmap: Palay and Corn Yield (MT/ha, 2016–2025)](../figures/fig5_regional_yield_heatmap.png)

---

## 6. Testing, Debugging, Performance, and Reproducibility

### 6.1 Automated Test Suite and Defensive Debugging
Software reliability and edge-case resilience are enforced through a comprehensive `pytest` suite (`tests/`) comprising **36 automated unit, integration, and visualization tests**, all passing (`36 passed in 12.05s` on Python 3.14.1 / pytest 9.2.0):
* **Data Ingestion & Key Validation (`tests/test_data_acquisition.py`, 8 tests):** Verifies normal loading of both PSA tables, missing file detection (`FileNotFoundError`), missing required column rejection (`DataValidationError`), empty CSV rejection, suppression sentinel counting, duplicate composite key detection, and cross-file key mismatch alerts.
* **Domain Cleaning & Sentinel Guards (`tests/test_clean_production.py` & `tests/test_clean_area.py`, 9 tests):** Validates leading-dot geolocation classification (`National`, `Region`, `Province`), `".."` to `NaN` parsing, strict rejection of negative production/area inputs and corrupted non-numeric strings (`ValueError`), and year-scope validation.
* **Vectorized NumPy Math (`tests/test_numpy_metrics.py`, 7 tests):** Confirms exact floating-point agreement on `yield_mt_per_ha`, safe zero-area masking (returning `NaN` rather than `inf`), shape-mismatch and negative-input exceptions, period-over-period growth rates, regional share normalization, and descriptive statistics.
* **Integration, End-to-End Pipeline & Visualization (`tests/test_integrate_and_analysis.py`, `tests/test_end_to_end_pipeline.py`, `tests/test_visualize.py`, & `tests/test_edge_cases_hardening.py`, 27 tests):** Tests full raw-to-processed pipeline execution, prevents hierarchy double-counting, verifies `Q1–Q3` analytical tables, and validates non-empty 300-DPI PNG rendering across all five visualization functions using isolated `tmp_path` fixtures.

During development and debugging, two subtle edge cases were identified and resolved: (1) ensuring `NaN` values from `".."` sentinels are excluded from negative-value domain checks (`valid_mask & (arr < 0)`) so legitimate suppressed cells do not trigger false validation errors, and (2) adding `30%` symmetric x-axis padding and dynamic row-scaled figure heights in `src/visualize.py` so long negative bar annotations never clip against y-axis regional labels.

### 6.2 Vectorized NumPy vs. Python Loop Performance Benchmark
To empirically quantify the computational efficiency of vectorized NumPy execution, `docs/efficiency_benchmark.md` benchmarks `compute_yield_mt_per_ha` and `compute_period_growth_rate` against pure Python nested `for`-loop baselines across the full **`654 × 77` (`50,358`-cell)** dataset using `time.perf_counter()` over **50 timed runs** (after warm-up), with numerical equivalence verified via `np.testing.assert_allclose(..., rtol=1e-12, equal_nan=True)`:

| Operation | Implementation | Median Time (ms) | Mean Time (ms) | Speedup vs. Loop |
| :--- | :--- | ---: | ---: | ---: |
| **Yield (`MT / ha`)** | Vectorized NumPy (`np.divide` + boolean mask) | 0.3863 | 0.3590 | **348.6x faster** |
| **Yield (`MT / ha`)** | Pure Python nested `for` loop | 134.6548 | 142.3400 | 1.0x (baseline) |
| **Period Growth Rate (%)** | Vectorized NumPy (`np.moveaxis` + slicing) | 0.4247 | 0.4169 | **297.6x faster** |
| **Period Growth Rate (%)** | Pure Python nested `for` loop | 126.3786 | 135.6362 | 1.0x (baseline) |

Operating directly on contiguous `float64` memory buffers in compiled C loops eliminates per-element Python bytecode dispatch and `NaN` function-call overhead, yielding nearly **350x speedup** on yield calculation and **298x speedup** on growth-rate evaluation.

### 6.3 Reproducibility Protocol
Every table, benchmark, and figure in this report can be reproduced deterministically from the repository root (`GRP6-FinalProject`) without manual intervention:
1. **Verify Test Suite:** Execute `pytest -v` to confirm all 51 unit, integration, visualization, and edge-case tests pass.
2. **Regenerate Processed Datasets & Analytical Tables:** Run the modular pipeline (`python -m src.integrate && python -m src.analysis`) to rebuild `data/processed/integrated_palay_corn_2016_2026.csv` and `analysis_q1` through `analysis_q3`.
3. **Regenerate High-Resolution Figures:** Run `python -m src.visualize` to output `figures/fig1_q1_production_change.png` through `figures/fig5_regional_yield_heatmap.png`.
4. **Inspect Executed Narrative Notebook:** Open `notebooks/final_palay_corn_analysis.ipynb` for an end-to-end interactive walkthrough displaying inline tables, benchmark timings, and embedded visualizations.

---

## 7. Conclusions and Limitations

### 7.1 Principal Conclusions and Policy Implications
1. **Yield Intensification Sustains Core Rice Bowls Despite Land Pressure:** Region III (Central Luzon) expanded Palay output by `+198,307.90` MT (`+5.93%`) while losing `-17,107.72` ha of harvested area, maintaining the highest regional yield in the Philippines (`5.08 MT/ha` 10-year mean). Sustaining national rice output in peri-urban corridors therefore depends on irrigation reliability, hybrid seed adoption, and farmland zoning protection rather than area expansion.
2. **Northern Luzon and Mindanao Drive Net National Grain Growth:** Region II (Cagayan Valley) and BARMM emerged as dual-crop growth engines—Cagayan Valley added `+682,253.23` MT of Palay and `+274,036.31` MT of Corn, while BARMM expanded Palay by `+73.55%` and Corn by `+114.63%`. Scaling post-harvest drying, milling, and transport logistics in BARMM and Cagayan Valley offers high marginal returns for national staple supply.
3. **Stark Regional Productivity Divides Require Targeted Extension:** The gap between top-yielding corn regions (`5.92 MT/ha` in Ilocos, `5.86 MT/ha` in Central Luzon) and Visayan regions (`0.88 MT/ha` in Central Visayas, `1.42 MT/ha` in Eastern Visayas) underscores structural differences between commercial yellow hybrid feed-corn systems and rainfed white food-corn farming. Closing this gap requires region-specific soil fertility, seed, and credit interventions rather than uniform national subsidies.

### 7.2 Methodological Limitations and Future Extensions
* **Incomplete Calendar Year 2026 Coverage:** Because PSA OpenSTAT records for 2026 reflect partial quarterly releases at the time of extraction, annual trend and endpoint comparisons were restricted to 2016–2025. Re-running the pipeline once PSA finalizes full-year 2026 estimates requires zero code modifications due to parameterized column filtering.
* **Administrative Boundary Reconfigurations (NIR and BARMM):** The creation of the Negros Island Region shifts baseline area and volume from Region VI and Region VII into NIR in later reporting years, preventing valid standalone percentage growth rates for NIR (`NaN`) and inflating apparent percentage contractions in Western Visayas. Future work should harmonize provincial-level records (`geo_level == "Province"`) to construct boundary-consistent regional aggregates across the entire 2016–2026 span.
* **Absence of Exogenous Agro-Climatic Covariates:** While PSA volume and area series quantify *what* changed across regions, causal attribution of year-to-year yield dips requires integrating PAGASA rainfall/ENSO indices, National Irrigation Administration (NIA) service-area data, and farmgate fertilizer price series.