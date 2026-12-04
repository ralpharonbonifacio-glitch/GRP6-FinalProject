# A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026

- **Course:** DSA4153 — Data Science and Analytics Final Project (Section 2DSA1)
- **Study Group:** Group 6
- **Repository URL:** https://github.com/ralpharonbonifacio-glitch/GRP6-FinalProject (Private/Shared — Instructor access granted)
- **Recorded Verification Commit:** `6dd14f21747a1df78bc325836895b3fc5d930fd2` (code, data, notebook, figures and PDFs verified at this commit). The submitted ZIP is built from tag `final-submission`, the next commit on `main`, which differs only by this README line (check: `git diff --stat 6dd14f2 final-submission`).

## Members
- Ralph Aron Bonifacio
- Andrei Karl Dela Cruz
- Eivrard Seraphim Franco
- Matthew Zachary Medallon
- Josef Jayden Nepomuceno

## Project Title
**A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026**

## Problem & Intended Audience
- **Problem:** Evaluate how Philippine palay and corn production volume (Metric Tons) and harvested area (Hectares) shifted across regions from 2016 to 2026, and quantify the empirical area-to-production relationship (yield, correlation, and linear responsiveness) across crop types and regions.
- **Intended Audience:** Philippine agricultural planners, policymakers (Department of Agriculture / PSA stakeholders), researchers, and data analysts studying regional food-supply trends.

## Analytical Questions
1. **Production Change:** How has the production of palay and corn changed across Philippine regions from 2016 to 2026?
2. **Harvested Area Change:** How has the area harvested for palay and corn changed across Philippine regions from 2016 to 2026?
3. **Area–Production Relationship:** How does harvested area relate to the production of palay and corn across regions and crop types from 2016 to 2026?

## Data Access & Documentation
- **Primary Sources (PSA OpenSTAT PXWeb):**
  - **Volume of Production (Metric Tons):** https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0012E4EVCP0.px/
  - **Area Harvested (Hectares):** https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0022E4EAHC0.px/?rxid=b76dcbcc-f5b8-46db-9a08-cec4d1bad744
- **Included Files:** Complete raw PSA snapshots (`data/raw/`) and lightweight 20-row test subsets (`data/sample/`) are included directly in this repository for offline reproduction. If re-downloading from PSA OpenSTAT (https://openstat.psa.gov.ph/), select all 6 ecosystem/croptypes (`Palay`, `Irrigated Palay`, `Rainfed Palay`, `Corn`, `White Corn`, `Yellow Corn`), all geographic levels (Philippines, Regions, Provinces), and years 1987–2026, exporting as CSV with banner row 0 and column headers on row 1.
- **Integration Key:** Composite key `(Ecosystem/Croptype, Geolocation)` → 654 unique keys per dataset with **100.0% exact match rate** (0 duplicates, 0 unmatched keys) verified pre- and post-cleaning. See `docs/data_documentation.md` and `docs/merge_validation_report.md` for full data dictionaries and provenance details.

## Group Responsibilities & Peer Review Matrix

| Member | Main Responsibility | Peer Reviewer | Status |
| :--- | :--- | :--- | :--- |
| **Ralph Aron Bonifacio** | Data acquisition, validation, edge-case hardening, test suite, and efficiency benchmark | Josef Jayden Nepomuceno | Completed |
| **Andrei Karl Dela Cruz** | Production dataset cleaning and preprocessing (`src/clean_production.py`) | Ralph Aron Bonifacio | Completed |
| **Eivrard Seraphim Franco** | Area harvested dataset cleaning (`src/clean_area.py`) and vectorized NumPy metrics (`src/numpy_metrics.py`) | Andrei Karl Dela Cruz | Completed |
| **Matthew Zachary Medallon** | Dataset integration (`src/integrate.py`) and regional statistical analysis (`src/analysis.py`) | Eivrard Seraphim Franco | Completed |
| **Josef Jayden Nepomuceno** | Data visualization (`src/visualize.py`), final executed notebook, and end-to-end reliability checks | Matthew Zachary Medallon | Completed |

## Repository Structure
```text
data/
├── processed/
│   ├── analysis_q1_production_change.csv
│   ├── analysis_q2_area_change.csv
│   ├── analysis_q3_area_prod_relationship.csv
│   ├── area_cleaned_2016_2026.csv
│   ├── area_national_summary_2016_2025.csv
│   ├── integrated_palay_corn_2016_2026.csv
│   ├── prod_cleaned_2016_2026.csv
│   └── yield_2016_2026.csv
├── raw/
│   ├── Palay and Corn- Area Harvested in Hectares by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv
│   └── Palay and Corn- Volume of Production in Metric Tons by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv
└── sample/
    ├── area_sample.csv
    └── production_sample.csv

docs/
├── 03_Responsibilities_Contributions_Feedback.md
├── analysis_findings.md
├── assistance_disclosure.md
├── data_documentation.md
├── efficiency_benchmark.md
├── final_report_draft.md
├── GRP6_2DSA1_Technical_Report.pdf
├── GRP6_2DSA1_Presentation_Slides.pdf
├── merge_validation_report.md
└── results_and_verification.md

figures/
├── fig1_q1_production_change.png
├── fig2_q2_area_change.png
├── fig3_q3_area_vs_production_scatter.png
├── fig4_national_temporal_trends.png
└── fig5_regional_yield_heatmap.png

notebooks/
├── final_palay_corn_analysis.html
├── final_palay_corn_analysis.ipynb
└── week8_initial_inspection.ipynb

proposal/
└── Week 8 Check-in 1 - GRP6.pdf

src/
├── __init__.py
├── analysis.py
├── benchmark.py
├── clean_area.py
├── clean_production.py
├── data_acquisition.py
├── integrate.py
├── numpy_metrics.py
└── visualize.py

tests/
├── test_clean_area.py
├── test_clean_production.py
├── test_data_acquisition.py
├── test_edge_cases_hardening.py
├── test_end_to_end_pipeline.py
├── test_integrate_and_analysis.py
├── test_numpy_metrics.py
└── test_visualize.py

.gitignore
README.md
pyproject.toml
requirements.txt
```

## Python & Dependency Versions
Tested and verified on **Python 3.14.1 (`win32`)** with:
- `numpy==2.5.3`
- `pandas==3.0.5`
- `matplotlib==3.11.2`
- `pytest==9.2.0`
- `ipykernel==7.3.0`
- `nbconvert==7.17.1`

## Exact Setup, Execution & Test Steps
1. **Install exact dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the full end-to-end data processing, NumPy metrics, integration, analysis, visualization, and benchmark pipeline:**
   ```bash
   python -m src.data_acquisition
   python -m src.clean_production
   python -m src.clean_area
   python -m src.numpy_metrics
   python -m src.integrate
   python -m src.analysis
   python -m src.visualize
   python -m src.benchmark
   ```
3. **Execute the final Jupyter Notebook and export HTML:**
   ```bash
   python -m jupyter nbconvert --to notebook --execute --inplace notebooks/final_palay_corn_analysis.ipynb
   python -m jupyter nbconvert --to html notebooks/final_palay_corn_analysis.ipynb
   ```
4. **Run the automated test suite (`51` unit, integration, visualization, and edge-case tests):**
   ```bash
   pytest -v
   ```

## Output Locations
- **Cleaned & Integrated Tables (`data/processed/`):** `prod_cleaned_2016_2026.csv`, `area_cleaned_2016_2026.csv`, `yield_2016_2026.csv`, `integrated_palay_corn_2016_2026.csv`, `analysis_q1_production_change.csv`, `analysis_q2_area_change.csv`, `analysis_q3_area_prod_relationship.csv`
- **Publication Figures (`figures/`):** `fig1_q1_production_change.png` through `fig5_regional_yield_heatmap.png` (300 DPI)
- **Verification & Technical Reports (`docs/`):** `data_documentation.md`, `merge_validation_report.md`, `analysis_findings.md`, `efficiency_benchmark.md`, `final_report_draft.md`, `results_and_verification.md`, `assistance_disclosure.md`, `GRP6_2DSA1_Technical_Report.pdf`
- **Executed Notebook & HTML (`notebooks/`):** `final_palay_corn_analysis.ipynb` and `final_palay_corn_analysis.html`

## Limitations
1. **Partial 2026 Coverage:** The PSA OpenSTAT snapshot contains quarterly records for 2026 (Q1–Q2) without a finalized 2026 Annual total; therefore, full-year multi-year comparisons (Q1–Q3) span 2016–2025, while 2026 quarterly records are retained in the integrated panel and quarterly trend views.
2. **Regional Aggregation Granularity:** Primary Q1–Q3 rankings aggregate at the regional level (17 administrative regions including NIR and BARMM, excluding NCR), which can mask sub-regional provincial dispersion and ecosystem differences (`Irrigated` vs. `Rainfed` palay; `White` vs. `Yellow` corn).
3. **Descriptive Scope:** Ordinary least squares (OLS) slopes and Pearson/Spearman correlations measure historical statistical association rather than causal agronomic yield response to weather, irrigation, or fertilizer inputs.
