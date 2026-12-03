# Responsibilities, Contributions, and Feedback

## Week 8 Responsibilities

| Member | Responsibility |
|---|---|
| **Ralph Aron Bonifacio** | Identified the study group, project title, intended audience, problem, and analytical questions. Documented the proposed PSA OpenSTAT datasets, including their providers, coverage, relevant fields, and possible integration keys. Conducted the initial Python inspection by loading both datasets and checking their shape, columns, data types, crop categories, geolocation values, and basic data quality issues. Also performed the initial validation of the proposed integration keys. |
| **Eivrard Seraphim Franco** | Prepared the written explanation of the initial Python inspection, including the dataset structure, data types, identified quality issues, and connection of the inspected variables to the analytical questions. |
| **Matthew Zachary Medallon** | Planned the proposed program workflow, including data acquisition, validation, cleaning, integration, analysis, visualization, testing, and execution, as well as the planned programmer and reviewer for each component. |
| **Josef Jayden Nepomuceno** | Identified possible project risks involving data access, mismatched integration keys, missing information, privacy, project scope, and schedule. Also proposed a feasible fallback approach in case issues arise during the project. |
| **Andrei Karl Dela Cruz** | Prepared the week-by-week project work plan through Week 17 and identified questions for instructor feedback during the Week 8 check-in. |

These responsibilities reflect the group's assigned tasks for the Week 8 Check-in 1 proposal and programming plan. Responsibilities and contributions will be updated as the project progresses.

## Week 8 Contributions

- The group selected two related PSA OpenSTAT datasets covering palay and corn production and harvested area.
- The group defined the 2016–2026 project scope and three analytical questions.
- The group conducted an initial inspection of the datasets and identified basic data quality issues.
- The proposed integration keys were checked for matching records between the two datasets.
- The group prepared the proposal and programming plan for the Week 8 check-in.

## Peer Review and Collaboration

Each member reviews the work of other group members as modules are implemented. Reviews, revisions, and defect resolutions are recorded below.

| Date | Member | Work Reviewed | Reviewer | Comments / Changes |
|---|---|---|---|---|
| 2026-12-03 | Andrei Karl Dela Cruz | `src/clean_production.py` & `tests/test_clean_production.py` | Ralph Aron Bonifacio | Verified 2016–2026 scope filtering, `..` sentinel conversion to `NaN`, negative/non-numeric rejection, and 4 passing unit tests. |
| 2026-12-03 | Matthew Zachary Medallon | `src/integrate.py` & `src/analysis.py` | Ralph Aron Bonifacio | Aligned `_infer_geo_level` with `classify_geo_level`, auto-populated dynamic findings in `docs/analysis_findings.md`, and added a dotted-prefix regression test. |
| Pending | Josef Jayden Nepomuceno | `src/visualize.py` & visualization tests | Matthew Zachary Medallon | Scheduled upon completion of Member 5 visualization figures. |

## Instructor Feedback

| Date | Feedback | Action Taken | Owner | Evidence |
|---|---|---|---|---|
| Week 8 | Check-in 1 approval of PSA OpenSTAT datasets, 2016–2026 scope, and 3 analytical questions | Implemented modular `src/` pipeline (`data_acquisition`, `clean_production`, `clean_area`, `numpy_metrics`, `integrate`, `analysis`, `benchmark`) with `pytest` verification | Group 6 | `src/`, `tests/`, `docs/` |

## Implementation Contributions (Post-Week 8)

### 1. Data Acquisition, Validation & Benchmarking (Member 1)
- **Ralph Aron Bonifacio:** Implemented `src/data_acquisition.py` (`load_psa_csv`, `inspect_raw_quality`, `validate_integration_keys`, `generate_sample_datasets`) and `tests/test_data_acquisition.py` (8 unit tests), documented data provenance in `docs/data_documentation.md`, refactored `notebooks/week8_initial_inspection.ipynb`, pinned dependencies in `requirements.txt`, and built `src/benchmark.py` (`docs/efficiency_benchmark.md`) comparing vectorized NumPy against Python loops.

### 2. Production Dataset Cleaning (Member 2)
- **Andrei Karl Dela Cruz:** Implemented `src/clean_production.py` to filter the 2016–2026 scope, convert `".."` sentinels to `NaN`, validate numeric integrity, standardize geolocation levels, and export `data/processed/prod_cleaned_2016_2026.csv` (`654 x 81`), verified by 4 unit tests in `tests/test_clean_production.py`.

### 3. Area Harvested Cleaning & NumPy Metrics (Member 3)
- **Eivrard Seraphim Franco:** Implemented `src/clean_area.py` (`654 x 81` cleaned output plus `classify_geo_level`/`standardize_geolocation` helpers) and `src/numpy_metrics.py` (vectorized yield `MT/ha`, period growth rates, regional shares, and descriptive statistics), verified by 12 unit tests across `tests/test_clean_area.py` and `tests/test_numpy_metrics.py`.

### 4. Dataset Integration & Regional Analysis (Member 4)
- **Matthew Zachary Medallon:** Implemented `src/integrate.py` (`data/processed/integrated_palay_corn_2016_2026.csv` and `docs/merge_validation_report.md`) and `src/analysis.py` (`analysis_q1_production_change.csv`, `analysis_q2_area_change.csv`, `analysis_q3_area_prod_relationship.csv`, and `docs/analysis_findings.md`), verified by 5 unit tests in `tests/test_integrate_and_analysis.py`.

### 5. Data Visualization & Final Notebook Integration (Member 5 — Pending)
- **Josef Jayden Nepomuceno:** Upcoming implementation of `src/visualize.py` (3 figures answering Q1–Q3), visualization tests, and final analysis notebook assembly.