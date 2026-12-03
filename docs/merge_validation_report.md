# Dataset Integration & Merge Validation Report

**Author:** Matthew Zachary Medallon (Integration and Analysis)  
**Peer Reviewer:** Eivrard Seraphim Franco (Merge Cardinality & Analytical Validity)  
**Integration Keys:** `ecosystem_croptype, geolocation, year, period`  

## Merge & Cardinality Audit

| Check | Result |
| :--- | ---: |
| Production rows (2016–2026) | 50,358 |
| Area Harvested rows (2016–2026) | 50,358 |
| Pre-merge duplicate keys (Production) | 0 |
| Pre-merge duplicate keys (Area) | 0 |
| Matched rows (`both`, 1:1 validated) | 50,358 |
| Unmatched rows (`left_only` - Production only) | 0 |
| Unmatched rows (`right_only` - Area only) | 0 |
| Post-merge duplicate keys | 0 |
| Overall key match rate | 100.00% |

## Data Quality & Derived Metric Checks

| Metric | Count |
| :--- | ---: |
| Missing `production_mt` values (`NaN`) | 6,291 |
| Missing `area_ha` values (`NaN`) | 6,300 |
| Missing `yield_mt_per_ha` values (`NaN` / zero-area guarded) | 8,519 |
| Zero-area with positive production anomalies | 1 |

## Coverage Summary

- **Years:** [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
- **Periods:** ['Annual', 'Quarter 1', 'Quarter 2', 'Quarter 3', 'Quarter 4', 'Semester 1', 'Semester 2']
- **Geographic Levels:** {'Province': 42042, 'Region': 7854, 'National': 462}
