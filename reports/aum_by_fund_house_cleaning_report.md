# AUM by Fund House Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:27`  
**Script:** `scripts/clean_aum_by_fund_house.py`  
**Input (Read-Only):** `data/raw/1788499984134-b0cbf625-03_aum_by_fund_house.csv` (`SHA-256: 9A087F59B44E9321AF4D586D1B905969E38AA18C1200B23DE1B63BA2632A9C33`)  
**Output (Cleaned):** `data/processed/aum_by_fund_house_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `90 × 5` |
| Cleaned rows × columns | `90 × 5` |
| Exact duplicates removed | `0` |
| Missing values / Non-numeric | `0` / `0` |
| Invalid dates | `0` |
| Unique fund houses / snapshot dates | `10` / `9` |
| Date range | `2022-03-31` to `2025-12-31` |
| `aum_crore` range | `105,000` to `1,250,000` |
| Unit mismatches (`lakh Cr` vs `Cr`) | `0` |

## 2. Flagged Observations (Preserved Untouched)
- **Irregular reporting cadence (NOT interpolated):** Snapshot gaps in months = `[3, 6, 9]` (not strictly monthly or quarterly).
- **Static `num_schemes` across all snapshots:** `True`.
- **Flat or declining periods (`4`):** Aditya Birla Sun Life MF (2023-03-31: -3.51%), Axis Mutual Fund (2022-09-30: -4.00%), Nippon India MF (2025-03-31: -1.75%), SBI Mutual Fund (2025-12-31: 0.00%)
- **Granularity note:** Dataset is fund-house-level (no `amfi_code`) — cannot populate scheme-level `fact_aum`.

## 3. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid date values | **PASS** |
| Unique (fund_house, date) PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| All AUM & scheme counts > 0 | **PASS** |
| Unit consistency (lakh Cr vs Cr) | **PASS** |
| fund_house matches fund_master | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with irregular-cadence observations documented)** |
