# Data Documentation

**Project:** A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026  
**Group:** Group 6 ? Section 2DSA1 (DSA4153)  
**Document Maintainer:** Ralph Aron Bonifacio (Data Acquisition & Validation Lead)

---

## 1. Data Sources, URLs, Access Dates & Provenance

Both datasets were acquired from the **Philippine Statistics Authority (PSA) OpenSTAT** PXWeb statistical portal under *Agriculture, Forestry, Fisheries → Crops → Palay and Corn*:
- **Volume of Production (`0012E4EVCP0.px`):** `https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0012E4EVCP0.px/?rxid=bdf9d8da-`
- **Area Harvested (`0022E4EAHC0.px`):** `https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0022E4EAHC0.px/?rxid=b76dcbcc-f5b8-46db-9a08-cec4d1bad744`

| Dataset Name | Local Raw Filename (`data/raw/`) | Metric & Unit | Temporal Coverage | Access Date | Input Version / Date |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Volume of Production** | `Palay and Corn- Volume of Production in Metric Tons by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv` | Volume of Production in Metric Tons (MT) | 1987 Q1 ? 2026 Annual (Project scope: 2016–2026) | November 14, 2026 | PSA OpenSTAT 1987–2026 Release (through 2026 Q2) |
| **Area Harvested** | `Palay and Corn- Area Harvested in Hectares by Ecosystem-Croptype, Quarter, Semester, Region and Province, 1987-2026.csv` | Area Harvested in Hectares (ha) | 1987 Q1 ? 2026 Annual (Project scope: 2016–2026) | November 14, 2026 | PSA OpenSTAT 1987–2026 Release (through 2026 Q2) |

### Acquisition & Usage Conditions
- **Provenance & Usage Conditions:** Official public statistical releases published by the Philippine Statistics Authority (PSA) OpenSTAT for non-commercial academic, policy, and research use with proper source attribution. Both tables contain macro-level agricultural aggregates and zero personally identifiable information (PII).
- **Header Structure:** Row `0` contains the PSA dataset title banner; actual column headers begin at row index `1` (`pd.read_csv(..., header=1)`).
- **Permitted Raw-Data Snapshots & Re-Acquisition Instructions:** Both unmodified raw CSV snapshots (`data/raw/`) and 20-row lightweight sample subsets (`data/sample/production_sample.csv` and `data/sample/area_sample.csv`, covering the 81 columns for `2016–2026`) are included in this repository for offline reproduction. To re-download from `https://openstat.psa.gov.ph/`, query the Palay and Corn Production and Area Harvested tables selecting all 6 ecosystem/croptypes, all geographic levels (`Philippines`, `Regions`, `Provinces`), and years `1987–2026`, exporting as CSV.

---

## 2. Data Dictionary

### A. Raw & Cleaned Wide Datasets (`654 rows x 282 cols` raw; `654 rows x 81 cols` cleaned 2016–2026)

| Column / Pattern | Raw Type | Clean Type | Description & Valid Values |
| :--- | :--- | :--- | :--- |
| `Ecosystem/Croptype` | `str` | `str` | Crop and ecosystem classification (6 unique values: `Irrigated Palay`, `Rainfed Palay`, `Palay`, `White Corn`, `Yellow Corn`, `Corn`). `Palay` and `Corn` are aggregate totals. |
| `is_aggregate_crop` *(added)* | ? | `bool` | `True` for aggregate categories (`Palay`, `Corn`); `False` for disaggregated ecosystem/variety rows. |
| `geo_level` *(added)* | ? | `str` | Geographic hierarchy inferred from PSA dot prefixes: `National` (`PHILIPPINES`, 6 rows), `Region` (`..` prefix, 102 rows across 17 regions), `Province` (`....` prefix, 546 rows across 91 provinces). |
| `Geolocation` | `str` | `str` | Standardized geographic name (109 unique values) with leading PSA hierarchical dots (`..`, `....`) stripped. |
| `<YYYY> Quarter <1-4>` | `str` | `float64` | Quarterly production (MT) or area harvested (ha) for `2016 Quarter 1` through `2026 Quarter 4` (44 columns). |
| `<YYYY> Semester <1-2>` | `str` | `float64` | Semestral totals (`Semester 1` = Q1+Q2; `Semester 2` = Q3+Q4) for `2016–2026` (22 columns). |
| `<YYYY> Annual` | `str` | `float64` | Annual total (`Semester 1 + Semester 2`) for `2016–2026` (11 columns; `2026 Annual` is `NaN` due to partial-year release). |

### B. Integrated Analytical Panel (`data/processed/integrated_palay_corn_2016_2026.csv`, `50,358 rows x 10 cols`)

| Column | Type | Description |
| :--- | :--- | :--- |
| `ecosystem_croptype` | `str` | Crop/ecosystem category (`Palay`, `Irrigated Palay`, `Rainfed Palay`, `Corn`, `White Corn`, `Yellow Corn`). |
| `geolocation` | `str` | Standardized geographic identifier matching cleaned wide tables. |
| `year` | `int64` | Calendar year (`2016` to `2026`). |
| `period` | `str` | Temporal granularity (`Annual`, `Quarter 1`?`Quarter 4`, `Semester 1`?`Semester 2`). |
| `geo_level` | `str` | Geographic level (`National`, `Region`, `Province`). |
| `production_mt` | `float64` | Volume of Production in Metric Tons (MT). |
| `area_ha` | `float64` | Area Harvested in Hectares (ha). |
| `geo_name` | `str` | Clean display name for regional/national charts. |
| `crop_group` | `str` | Top-level commodity grouping (`Palay` or `Corn`). |
| `yield_mt_per_ha` | `float64` | Derived crop yield (`production_mt / area_ha`), guarded to `NaN` when `area_ha <= 0` or inputs are missing. |

---

## 3. Quality & Integration Verification Checks

| Validation Check | Volume of Production | Area Harvested | Post-Cleaning / Integrated Status |
| :--- | :---: | :---: | :--- |
| **Raw Dimensions** | `654 x 282` | `654 x 282` | Scoped cleanly to `654 x 81` (`2016–2026`) |
| **Raw Standard `NaN` Count** | 0 | 0 | Missing values encoded as `".."` |
| **Raw Sentinel `".."` Count** | 17,253 | 17,262 | Converted to IEEE-754 `np.nan` (`4,884` `NaN`s in 2016–2026 scope) |
| **Unique Integration Keys** | 654 | 654 | `(Ecosystem/Croptype, Geolocation)` ? **100.0% exact match** (`0` duplicates, `0` unmatched) |
| **Long Panel One-to-One Merge** | `50,358` rows | `50,358` rows | `50,358` matched rows (`100.0%` key alignment across 11 years ? 7 periods ? 654 keys; `0` post-merge duplicates; `0` negative values) |
