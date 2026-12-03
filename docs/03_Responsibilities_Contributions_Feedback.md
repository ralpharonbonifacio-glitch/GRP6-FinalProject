# Collaboration Records: Responsibilities, Contributions, Peer Review & Individual Statements

**Course:** DSA4153 ? Data Science and Analytics Final Project (Section 2DSA1)  
**Study Group:** Group 6

---

## 1. Responsibility Matrix

| Member | Primary Role & Personally Implemented Code | Peer Reviewer | Status |
| :--- | :--- | :--- | :--- |
| **Ralph Aron Bonifacio** | Data acquisition & validation (`src/data_acquisition.py`), efficiency benchmark (`src/benchmark.py`), edge-case hardening, and test suites (`tests/test_data_acquisition.py`, `tests/test_end_to_end_pipeline.py`, `tests/test_edge_cases_hardening.py`) | Josef Jayden Nepomuceno | Completed |
| **Andrei Karl Dela Cruz** | Volume of Production cleaning pipeline (`src/clean_production.py`) and unit tests (`tests/test_clean_production.py`) | Ralph Aron Bonifacio | Completed |
| **Eivrard Seraphim Franco** | Area Harvested cleaning pipeline (`src/clean_area.py`), vectorized NumPy metrics (`src/numpy_metrics.py`), and unit tests (`tests/test_clean_area.py`, `tests/test_numpy_metrics.py`) | Andrei Karl Dela Cruz | Completed |
| **Matthew Zachary Medallon** | Multi-table dataset integration (`src/integrate.py`), regional statistical analysis (`src/analysis.py`), and integration/analysis tests (`tests/test_integrate_and_analysis.py`) | Eivrard Seraphim Franco | Completed |
| **Josef Jayden Nepomuceno** | Publication visualizations (`src/visualize.py`), visualization test suite (`tests/test_visualize.py`), and final executed analysis notebook (`notebooks/final_palay_corn_analysis.ipynb`) | Matthew Zachary Medallon | Completed |

---

## 2. Contribution, Peer Review & Feedback Response Log

| Date | Author | Artifact Reviewed | Reviewer | Review Findings & Action Taken |
| :--- | :--- | :--- | :--- | :--- |
| Week 8 | Group 6 | Week 8 Check-in 1 Proposal & Inspection Notebook | Instructor | Approved PSA OpenSTAT datasets, 2016–2026 scope, and 3 analytical questions; proceeded to modular `src/` implementation. |
| 2026-12-03 | Andrei Karl Dela Cruz | `src/clean_production.py` & `tests/test_clean_production.py` | Ralph Aron Bonifacio | Verified 2016–2026 column filtering, `".."` sentinel conversion to `NaN`, negative/non-numeric rejection, and 4 passing unit tests. |
| 2026-12-03 | Eivrard Seraphim Franco | `src/clean_area.py` & `src/numpy_metrics.py` | Andrei Karl Dela Cruz | Confirmed dot-prefix hierarchy parsing (`National`, `Region`, `Province`), zero-area yield guarding, and 12 passing unit tests. |
| 2026-12-03 | Matthew Zachary Medallon | `src/integrate.py` & `src/analysis.py` | Eivrard Seraphim Franco & Ralph Aron Bonifacio | Aligned `_infer_geo_level` with `classify_geo_level`, dynamically populated summary stats in `docs/analysis_findings.md`, and added dotted-prefix regression tests. |
| 2026-12-03 | Josef Jayden Nepomuceno | `src/visualize.py`, `tests/test_visualize.py`, & `notebooks/final_palay_corn_analysis.ipynb` | Matthew Zachary Medallon & Ralph Aron Bonifacio | Verified 300-DPI export of `fig1`?`fig5`, added 30% x-axis bar label padding to prevent clipping, added `Dict` typing import, and verified 6/6 visualization tests. |
| 2026-12-03 | Ralph Aron Bonifacio | Full `src/` pipeline & `tests/test_edge_cases_hardening.py` | Group 6 | Hardened all 7 modules against `header=0` CSVs, comma-formatted numbers, `"N/A"`/`"-"` sentinels, `?inf` traps, and empty inputs (`51/51` `pytest` tests passing). |

---

## 3. Individual Contribution Statements

- **Ralph Aron Bonifacio:** I personally implemented `src/data_acquisition.py` (`load_psa_csv`, `inspect_raw_quality`, `validate_integration_keys`, `generate_sample_datasets`), `src/benchmark.py`, `tests/test_data_acquisition.py`, `tests/test_end_to_end_pipeline.py`, and `tests/test_edge_cases_hardening.py`, and authored `docs/data_documentation.md` and `docs/efficiency_benchmark.md`. I checked my code via `pytest -v` (51/51 passing), peer-reviewed Andrei's and Matthew's modules, and verified end-to-end reproducibility from raw PSA CSVs to final HTML/PDF deliverables.
- **Andrei Karl Dela Cruz:** I personally implemented `src/clean_production.py` (`clean_production_dataset` and `run_production_cleaning_pipeline`) and `tests/test_clean_production.py`, as well as the Week 8 project timeline. I checked my code by running unit tests covering normal parsing, `".."` sentinel conversion to `np.nan`, negative value rejection, and non-numeric token validation, and peer-reviewed Eivrard's `src/clean_area.py` and `src/numpy_metrics.py` modules.
- **Eivrard Seraphim Franco:** I personally implemented `src/clean_area.py` (`classify_geo_level`, `standardize_geolocation`, `filter_scope_columns`, `clean_area_dataset`) and `src/numpy_metrics.py` (`compute_yield_mt_per_ha`, `compute_period_growth_rate`, `compute_regional_shares`, `compute_descriptive_stats`, `compute_yield_dataframe`), along with `tests/test_clean_area.py` and `tests/test_numpy_metrics.py`. I checked my code by verifying exact array shapes, `NaN`/zero-area division guards, and 12 unit tests, and peer-reviewed Matthew's integration and analysis outputs.
- **Matthew Zachary Medallon:** I personally implemented `src/integrate.py` (`standardize_dataset`, `integrate_datasets`, `write_merge_report`) and `src/analysis.py` (`filter_regional_annual`, `compute_metric_change`, `compute_area_production_relationship`, `write_findings_markdown`), plus `tests/test_integrate_and_analysis.py`. I checked my code by asserting strict `one_to_one` merge cardinality (`46,434` matched rows, `0` duplicates), validating Q1?Q3 tables against national totals, and peer-reviewing Josef's visualizations.
- **Josef Jayden Nepomuceno:** I personally implemented `src/visualize.py` (`plot_q1_production_change`, `plot_q2_area_change`, `plot_q3_area_vs_production_scatter`, `plot_national_temporal_trends`, `plot_regional_yield_heatmap`, `generate_all_figures`), `tests/test_visualize.py`, and the final executed notebook `notebooks/final_palay_corn_analysis.ipynb`. I checked my code by verifying all 5 PNG outputs at 300 DPI, running `pytest tests/test_visualize.py` (6/6 passing), executing the notebook top-to-bottom cleanly, and peer-reviewing Ralph's acquisition and benchmark scripts.
