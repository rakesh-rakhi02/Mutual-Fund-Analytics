# Portfolio Holdings Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:31`  
**Script:** `scripts/clean_portfolio_holdings.py`  
**Input (Read-Only):** `data/raw/1788499982117-e3d6ab98-09_portfolio_holdings.csv` (`SHA-256: 2EB072F61852FCADEAD305EDF78E8DDE556E112E6CA0F33BEED7C17CD9EC3571`)  
**Output (Cleaned):** `data/processed/portfolio_holdings_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `322 × 8` |
| Cleaned rows × columns | `322 × 8` |
| Exact duplicates removed | `0` |
| Missing / Non-numeric | `0` / `0` |
| Invalid `portfolio_date` | `0` |
| Snapshot date(s) | `['2025-12-31']` |
| Unique schemes / stocks / sectors | `34` / `30` / `14` |
| Per-scheme `weight_pct` sum range | `99.98%` to `100.02%` |

## 2. Flagged Observations (Preserved Untouched)
- **Analytical concentration indicator (`weight_pct > 10%`):** `149` / `322` rows across `34` schemes *(indicator only — NOT automatically labeled a regulatory violation)*.
- **Synthetic non-proportionality:** `weight_pct` vs. `market_value_cr` pooled Pearson `r = 0.0495`, avg within-scheme `r = 0.0585` — do not derive implied AUM from their ratio.
- **Absent `fund_master` schemes (`6`):** `{'Debt': 6}` (fixed-income Debt schemes expectedly have no equity holdings).
- **Schema note:** No `investor_id` column exists in this dataset.

## 3. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid portfolio_date values | **PASS** |
| Unique (amfi_code, stock_symbol, portfolio_date) PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| All weight/value/price > 0 | **PASS** |
| Per-scheme weight sums in [99.5%, 100.5%] | **PASS** |
| All amfi_code match fund_master | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with analytical concentration & synthetic-data notes)** |
