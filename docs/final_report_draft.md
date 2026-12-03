# Final Technical Report Draft: Analyzing Palay and Corn Production and Harvested Area Across Philippine Regions (2016?2026)

**Group 6 ? DSA4153**  
**Authors:** Ralph Aron Bonifacio, Andrei Karl Dela Cruz, Eivrard Seraphim Franco, Matthew Zachary Medallon, Josef Jayden Nepomuceno  

---

## 1. Executive Summary

This study examines regional dynamics in Philippine **Palay** and **Corn** production (Metric Tons) and harvested area (Hectares) from **2016 to 2026** using official Philippine Statistics Authority (PSA) OpenSTAT time-series records. Across all 654 composite `(Ecosystem/Croptype, Geolocation)` keys, our modular Python pipeline achieved a **100.0% one-to-one integration match rate**, computed vectorized NumPy yield and growth metrics over **260x faster** than pure Python loops, and verified every module via **30 automated unit and end-to-end tests**.

---

## 2. Data Sources, Scope & Preprocessing Methodology

1. **Data Sources:**
   - **Volume of Production:** PSA OpenSTAT (`1987?2026`, `654 rows x 282 columns`, Metric Tons).
   - **Area Harvested:** PSA OpenSTAT (`1987?2026`, `654 rows x 282 columns`, Hectares).
2. **Temporal Scoping & Standardization:**
   - Scoped to **2016?2026** (`654 rows x 81 columns` wide format; `77` period columns spanning `2016?2025` full annual/quarterly/semestral series plus partial `2026` quarters).
   - PSA suppression sentinels (`".."`) were converted to `NaN` (`6,291` cells in Production; `6,300` cells in Area Harvested).
   - Geolocation entries were classified into `National` (`6` rows), `Region` (`102` rows), and `Province` (`546` rows) to prevent double-counting during regional aggregation.
3. **One-to-One Integration:**
   - Merged on `(Ecosystem/Croptype, Geolocation)` into a long panel (`50,358` crop-location-period records) with **0 duplicate keys** and **0 unmatched records**.

---

## 3. Empirical Findings (2016?2025 Full Annual Window)

### 3.1 Q1: Regional Production Dynamics (2016 vs. 2025)

**Top 5 Regional Production Gainers (Metric Tons):**

| crop | region | val_2016 | val_2025 | abs_change | pct_change |
| --- | --- | ---: | ---: | ---: | ---: |
| Palay | REGION II (CAGAYAN VALLEY) | 2,332,654.04 | 3,014,907.27 | 682,253.23 | 29.25 |
| Corn | BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)d/ | 590,579.86 | 1,267,587.89 | 677,008.03 | 114.63 |
| Palay | NEGROS ISLAND REGION | 0.00 | 523,622.45 | 523,622.45 | nan |
| Palay | BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)d/ | 544,486.40 | 944,951.43 | 400,465.03 | 73.55 |
| Corn | REGION X (NORTHERN MINDANAO) | 1,223,116.09 | 1,527,567.36 | 304,451.27 | 24.89 |

**Largest Regional Production Contractions (Metric Tons):**

| crop | region | val_2016 | val_2025 | abs_change | pct_change |
| --- | --- | ---: | ---: | ---: | ---: |
| Palay | REGION VI (WESTERN VISAYAS) | 1,896,230.00 | 1,485,758.03 | -410,471.97 | -21.65 |
| Palay | REGION VIII (EASTERN VISAYAS) | 954,844.36 | 803,050.19 | -151,794.17 | -15.90 |
| Corn | REGION VII (CENTRAL VISAYAS) | 156,729.00 | 69,054.11 | -87,674.89 | -55.94 |
| Corn | REGION VI (WESTERN VISAYAS) | 283,671.45 | 201,858.58 | -81,812.87 | -28.84 |
| Corn | REGION IX (ZAMBOANGA PENINSULA) | 258,951.24 | 200,776.02 | -58,175.22 | -22.47 |

> *[Placeholder: Insert Figure 1 from `src/visualize.py` ? Regional Production Change (2016 vs. 2025)]*

---

### 3.2 Q2: Regional Harvested Area Dynamics (2016 vs. 2025)

**Top 5 Regional Harvested Area Expansions (Hectares):**

| crop | region | val_2016 | val_2025 | abs_change | pct_change |
| --- | --- | ---: | ---: | ---: | ---: |
| Palay | NEGROS ISLAND REGION | 0.00 | 160,166.00 | 160,166.00 | nan |
| Corn | BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)d/ | 261,157.00 | 372,622.35 | 111,465.35 | 42.68 |
| Corn | NEGROS ISLAND REGION | 0.00 | 81,168.00 | 81,168.00 | nan |
| Palay | REGION II (CAGAYAN VALLEY) | 556,884.09 | 617,122.38 | 60,238.29 | 10.82 |
| Palay | BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)d/ | 212,927.00 | 261,859.20 | 48,932.20 | 22.98 |

> *[Placeholder: Insert Figure 2 from `src/visualize.py` ? Regional Harvested Area Change (2016 vs. 2025)]*

---

### 3.3 Q3: Relationship Between Harvested Area and Output Volume

**Sample Regional Area?Production Correlation & Yield Elasticity Summary:**

| scope | crop | region | n_obs | mean_yield_mt_per_ha | yield_2016 | yield_2025 | pearson_r | spearman_r | ols_slope_mt_per_ha | r_squared | yield_change_mt_per_ha | yield_pct_change |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All Regions (Pooled) | Corn | ALL REGIONS | 162.0000 | 3.1684 | 2.9583 | 3.3223 | 0.9357 | 0.7978 | 3.6282 | 0.8755 | 0.3639 | 12.3023 |
| All Regions (Pooled) | Palay | ALL REGIONS | 162.0000 | 3.8927 | 3.7047 | 3.9625 | 0.9681 | 0.9876 | 4.6065 | 0.9371 | 0.2578 | 6.9591 |
| Regional Time Series | Corn | BANGSAMORO AUTONOMOUS REGION IN MUSLIM MINDANAO (BARMM)d/ | 10.0000 | 3.0832 | 2.2614 | 3.4018 | 0.9814 | 0.9515 | 5.4694 | 0.9631 | 1.1404 | 50.4292 |
| Regional Time Series | Corn | CORDILLERA ADMINISTRATIVE REGION (CAR) | 10.0000 | 3.5800 | 3.2657 | 3.7021 | 0.8938 | 0.9152 | 4.9892 | 0.7989 | 0.4364 | 13.3644 |
| Regional Time Series | Corn | MIMAROPA REGION | 10.0000 | 4.0895 | 3.7563 | 4.8400 | 0.3273 | 0.4182 | 1.5716 | 0.1072 | 1.0837 | 28.8505 |
| Regional Time Series | Corn | NEGROS ISLAND REGION | 2.0000 | 1.2774 | nan | 1.2287 | nan | nan | nan | nan | nan | nan |
| Regional Time Series | Corn | REGION I (ILOCOS REGION) | 10.0000 | 5.9191 | 5.6592 | 6.0108 | 0.9781 | 0.9879 | 8.9204 | 0.9567 | 0.3515 | 6.2118 |
| Regional Time Series | Corn | REGION II (CAGAYAN VALLEY) | 10.0000 | 4.3612 | 4.0507 | 4.4880 | 0.9341 | 0.9758 | 6.5034 | 0.8725 | 0.4373 | 10.7961 |

> *[Placeholder: Insert Figure 3 from `src/visualize.py` ? Harvested Area vs. Production Scatter & Trendlines]*

---

## 4. Computational Efficiency Benchmark

Vectorized NumPy array operations were benchmarked against pure Python nested loops across the `654 x 77` (`50,358`-cell) matrices over 50 runs (`docs/efficiency_benchmark.md`):

| Operation | Implementation | Median Time (ms) | Mean Time (ms) | Speedup vs. Loop |
| :--- | :--- | ---: | ---: | ---: |
| **Yield (`MT / ha`)** | Vectorized NumPy (`np.divide` + boolean mask) | 0.3863 | 0.3590 | **348.6x faster** |
| **Yield (`MT / ha`)** | Pure Python nested `for` loop | 134.6548 | 142.3400 | 1.0x (baseline) |
| **Period Growth Rate (%)** | Vectorized NumPy (`np.moveaxis` + slicing) | 0.4247 | 0.4169 | **297.6x faster** |
| **Period Growth Rate (%)** | Pure Python nested `for` loop | 126.3786 | 135.6362 | 1.0x (baseline) |

---

## 5. Limitations & Next Steps

- **Partial 2026 Coverage:** Year 2026 contains partial quarterly releases rather than a full annual total; multi-year trend comparisons therefore anchor on the complete `2016?2025` annual window while retaining `2026` quarters in the cleaned and integrated datasets.
- **Final Assembly:** Pending integration of Member 5's three publication figures (`src/visualize.py`) into Section 3 and `notebooks/final_palay_corn_analysis.ipynb`.
