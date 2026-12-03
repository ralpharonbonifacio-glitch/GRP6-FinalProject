# GRP6-FinalProject

### Members

- Ralph Aron Bonifacio
- Andrei Karl Dela Cruz
- Eivrard Seraphim Franco
- Matthew Zachary Medallon
- Josef Jayden Nepomuceno

## Project Title

Analyzing Palay and Corn Production and Harvested Area Across Philippine Regions, 2016–2026

## Project Overview

This project analyzes palay and corn production and harvested area across Philippine regions from 2016 to 2026 using two related datasets from the Philippine Statistics Authority (PSA) OpenSTAT: **Volume of Production** (Metric Tons) and **Area Harvested** (Hectares).

Although the raw PSA OpenSTAT datasets span 1987 to 2026 (`654 x 282`), this study scopes the analysis to **2016–2026** (`654 x 81` cleaned wide format; `2016–2025` full annual series plus partial 2026 quarterly records) to examine recent regional production shifts, harvested area dynamics, and area-to-production yield relationships.

### Intended Audience

Philippine agricultural planners, policymakers, researchers, and other stakeholders interested in regional palay and corn production.

### Problem

This project examines changes in palay and corn production and harvested area across Philippine regions from 2016 to 2026, and evaluates the empirical relationship between harvested area and output volume across crops and regions.

## Analytical Questions

1. How has the production of palay and corn changed across Philippine regions from 2016 to 2026?
2. How has the area harvested for palay and corn changed across Philippine regions from 2016 to 2026?
3. How does harvested area relate to the production of palay and corn across regions and crop types from 2016 to 2026?

## Datasets & Integration Keys

- **Volume of Production:** PSA OpenSTAT (`data/raw/Palay_and_Corn-_Volume_of_Production_1987-2026.csv`, Metric Tons)
- **Area Harvested:** PSA OpenSTAT (`data/raw/Palay_and_Corn-_Area_Harvested_1987-2026.csv`, Hectares)
- **Integration Keys:** Composite key `(Ecosystem/Croptype, Geolocation)` — **654 unique keys** per dataset with **100.0% exact match rate** (`0` duplicates, `0` unmatched keys) verified both pre-cleaning and post-cleaning.

## Group Responsibilities

| Member | Main Responsibility | Peer Reviewer | Status |
|---|---|---|---|
| Ralph | Data acquisition, validation, test suite, and efficiency benchmark | Josef | Completed |
| Andrei | Production dataset cleaning and preprocessing | Ralph | Completed |
| Eivrard | Area harvested dataset cleaning and vectorized NumPy metrics | Andrei | Completed |
| Matthew | Dataset integration and regional statistical analysis | Eivrard | Completed |
| Josef | Data visualization, final notebook assembly, and reliability checks | Matthew | Pending |

## Repository Structure

```text
data/
├── processed/
│   ├── analysis_q1_production_change.csv
│   ├── analysis_q2_area_change.csv
│   ├── analysis_q3_area_prod_relationship.csv
│   ├── area_cleaned_2016_2026.csv
│   ├── area_national_summary_2016_2026.csv
│   ├── integrated_palay_corn_2016_2026.csv
│   ├── prod_cleaned_2016_2026.csv
│   └── yield_2016_2026.csv
├── raw/
│   ├── Palay and Corn- Area Harvested 1987-2026.csv
│   └── Palay and Corn- Volume of Production 1987-2026.csv
└── sample/
    ├── area_sample.csv
    └── production_sample.csv

docs/
├── analysis_findings.md
├── data_documentation.md
├── efficiency_benchmark.md
└── merge_validation_report.md

notebooks/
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
└── numpy_metrics.py

tests/
├── test_clean_area.py
├── test_clean_production.py
├── test_data_acquisition.py
├── test_integrate_and_analysis.py
└── test_numpy_metrics.py

.gitignore
03_Responsibilities_Contributions_Feedback.md
README.md
pyproject.toml
requirements.txt

```

## Setup & Reproduction Instructions

1. **Install exact dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the full data processing, integration, analysis, and benchmark pipeline:**
   ```bash
   python -m src.data_acquisition
   python -m src.clean_production
   python -m src.clean_area
   python -m src.numpy_metrics
   python -m src.integrate
   python -m src.analysis
   python -m src.benchmark
   ```
3. **Run the automated test suite (`29` unit & regression tests):**
   ```bash
   pytest -v
   ```

## Project Status

- **Completed (Members 1–4):** Data acquisition, validation, cleaning pipelines, vectorized NumPy metrics (`266.2x` faster yield computation and `335.7x` faster growth-rate computation vs. Python loops), one-to-one integration, Q1–Q3 regional analysis, and `29/29` passing `pytest` tests.
- **In Progress (Member 5):** Visualization figures (`src/visualize.py`), final executed analysis notebook, and final technical report/slides compilation.