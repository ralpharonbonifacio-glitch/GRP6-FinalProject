# Data Documentation

**Project:** A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026  
**Group:** Group 6 (DSA4153)  
**Document Maintainer:** Ralph Aron Bonifacio (Data Acquisition & Validation Lead)

---

## 1. Data Sources & Provenance

Both datasets were acquired from the **Philippine Statistics Authority (PSA) OpenSTAT** portal (`https://openstat.psa.gov.ph/`).

| Dataset Name | Local Raw Filename (`data/raw/`) | Metric & Unit | Temporal Coverage | Access / Download Date |
| :--- | :--- | :--- | :--- | :--- |
| **Volume of Production** | `Palay and Corn- Volume of Production in Metric Tons by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv` | Volume of Production in Metric Tons (MT) | 1987 Q1 – 2026 Annual (Project scope: 2016–2026) | November 2026 (Week 8 Check-in 1) |
| **Area Harvested** | `Palay and Corn- Area Harvested in Hectares by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv` | Area Harvested in Hectares (ha) | 1987 Q1 – 2026 Annual (Project scope: 2016–2026) | November 2026 (Week 8 Check-in 1) |

### Acquisition & Access Notes
- **Download Method:** Manual CSV export from PSA OpenSTAT tables, preserved unmodified under `data/raw/`.
- **Header Offset:** Row `0` in both raw CSV files contains the table title metadata; actual column headers begin at row index `1` (`pd.read_csv(..., header=1)`).
- **Usage & Redistribution Conditions:** Public statistical data released by the Philippine Statistics Authority (PSA) OpenSTAT for research and educational use with proper source attribution. No personally identifiable information (PII) is present.
- **Testing Snapshot:** `data/sample/production_sample.csv` and `data/sample/area_sample.csv` (first 20 rows across the 79 columns covering `Ecosystem/Croptype`, `Geolocation`, and `2016–2026` periods) are stored in `data/sample/` for rapid pipeline testing.

---

## 2. Data Dictionary

Each raw file contains **654 rows** and **282 columns**:

| Column / Pattern | Raw Data Type | Target Clean Type | Description & Valid Values |
| :--- | :--- | :--- | :--- |
| `Ecosystem/Croptype` | `str` | `str` (category) | Crop and ecosystem classification (6 unique values: `Irrigated Palay`, `Rainfed Palay`, `Palay`, `White Corn`, `Yellow Corn`, `Corn`). Note: `Palay` and `Corn` represent aggregate totals of their respective subcategories. |
| `Geolocation` | `str` | `str` | Hierarchical geographic level (109 unique values): National (`PHILIPPINES`), 17 Regions prefixed with `..` (e.g., `..CORDILLERA ADMINISTRATIVE REGION (CAR)`), and Provinces prefixed with `....` (e.g., `....Abra`). |
| `<YYYY> Quarter <1-4>` | `str` | `float64` | Quarterly production (metric tons) or area harvested (hectares) from `1987 Quarter 1` to `2026 Quarter 4`. |
| `<YYYY> Semester <1-2>` | `str` | `float64` | Semestral totals (`Semester 1` = Q1 + Q2; `Semester 2` = Q3 + Q4) from `1987 Semester 1` to `2026 Semester 2`. |
| `<YYYY> Annual` | `str` | `float64` | Annual total (`Semester 1 + Semester 2`) from `1987 Annual` to `2026 Annual`. |

---

## 3. Initial Quality & Integration Validation Evidence

Programmatic inspection via `src/data_acquisition.py` confirmed the following baseline metrics:

| Validation Check | Volume of Production | Area Harvested | Status / Notes |
| :--- | :---: | :---: | :--- |
| **Row Count** | 654 | 654 | Exact match across both files |
| **Column Count** | 282 | 282 | Exact match across both files |
| **Standard `NaN` Count** | 0 | 0 | Missing values are encoded as `".."` instead of `NaN` |
| **Sentinel `".."` Count** | 17,253 | 17,262 | Includes future unrecorded periods (`2026 Q3`, `2026 Q4`, `2026 Sem 2`, `2026 Annual` = 654 rows each) and historical/regional gaps (e.g., 54 rows in 2022–2023) |
| **Unique `Ecosystem/Croptype`** | 6 | 6 | Identical sets across both files |
| **Unique `Geolocation`** | 109 | 109 | Identical sets; contains hierarchical dot prefixes (`..`, `....`) to be standardized during cleaning |
| **Unique Integration Keys** | 654 | 654 | `Ecosystem/Croptype` + `Geolocation` |
| **Matched Key Combinations** | 654 (100%) | 654 (100%) | `0` left-only, `0` right-only, `0` duplicate keys |

---

## 4. Post-Cleaning Key Re-Validation Protocol

Once cleaned datasets are produced in `data/processed/` (filtered to `2016–2026` with standardized `Geolocation` labels), `validate_integration_keys()` in `src/data_acquisition.py` must be re-executed to verify:
1. Zero duplicate `(Ecosystem/Croptype, Geolocation)` keys (or `(Ecosystem/Croptype, Geolocation, Year, Period)` if reshaped to long format).
2. 100% key alignment (`left_only == 0` and `right_only == 0`) prior to dataset integration.