# Benchmark Indices Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:32`  
**Script:** `scripts/clean_benchmark_indices.py`  
**Input (Read-Only):** `data/raw/1788499982615-f9647ab2-10_benchmark_indices.csv` (`SHA-256: 0AA6EC112DC9416120CB18B976B69FAC3E2404B68B0DCD15FA74832C2F70F507`)  
**Output (Cleaned):** `data/processed/benchmark_indices_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `8,050 × 3` |
| Cleaned rows × columns | `8,050 × 3` |
| Exact duplicates removed | `0` |
| Missing / Non-numeric | `0` / `0` |
| Invalid dates / Weekend rows | `0` / `0` |
| Unique indices / dates per index | `7` / `[1150]` |
| Date range | `2022-01-03` to `2026-05-29` |
| `close_value` range | `1,444.13` to `79,075.39` |
| Daily return spikes (`|r| > 10%`) | `0` |

## 2. Flagged Synthetic-Data Observations (Preserved Untouched)
- **Near-zero pairwise return correlations:** Max `|r| = 0.0509` across all index pairs (consistent with independent synthetic random walks).
- **No holiday gaps:** `1,150` weekdays per index (`2022-01-03` to `2026-05-29`).
- **Coverage note:** `3` benchmarks named in `fund_master.csv` (`NIFTY Large Midcap 250 TRI`, `NIFTY Midcap 50 TRI`, `CRISIL Short Term Bond Index`) have no series in this dataset.

## 3. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid date values | **PASS** |
| Unique (index_name, date) PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| All close_value > 0 | **PASS** |
| Zero weekend rows | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with synthetic-series notes)** |
