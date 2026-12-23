# Monthly SIP Inflows Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:28`  
**Script:** `scripts/clean_monthly_sip_inflows.py`  
**Input (Read-Only):** `data/raw/1788499984405-d702a6c6-04_monthly_sip_inflows.csv` (`SHA-256: DBB2F03C2DEE75C4391FF07261C325E17E55EA4CB4D231D6149793DA9648C2DE`)  
**Output (Cleaned):** `data/processed/monthly_sip_inflows_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `48 × 6` |
| Cleaned rows × columns | `48 × 6` |
| Exact duplicates removed | `0` |
| Duplicate months | `0` |
| Missing values (`yoy_growth_pct`, preserved) | `12` |
| Missing values (all other columns) | `0` |
| Non-numeric values | `0` |
| Month range | `2022-01` to `2025-12` (`YYYY-MM`, no day invented) |
| `sip_inflow_crore` range | `11,438` to `31,002` |

## 2. Missing YoY Values & Flagged Anomalies (Preserved Untouched)
- **Expected missing `yoy_growth_pct` (`12` rows):** `2022-01`..`2022-12` (no 2021 baseline; preserved as `NaN`).
- **`new_sip_accounts_lakh` `3×IQR` outliers (`1`):** 2025-04: new_sip_accounts_lakh=46.0 (3×IQR upper fence=11.92)
- **Large `sip_aum_lakh_crore` MoM jumps (`|chg| > 20%`, `1`):** 2025-01: sip_aum_lakh_crore MoM +34.02% (9.7 -> 13.0)

## 3. Validation Results
| Check | Status |
|---|---|
| Zero non-numeric values | **PASS** |
| Valid YYYY-MM month values | **PASS** |
| Unique month PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| Zero unexpected nulls (non-YoY) | **PASS** |
| Preserved 12 2022 YoY NaNs (not imputed) | **PASS** |
| Positive inflow/account/AUM metrics | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with flagged outliers & expected 2022 YoY NaNs preserved)** |
