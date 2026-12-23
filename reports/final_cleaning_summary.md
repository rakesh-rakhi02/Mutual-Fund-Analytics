# Mutual Fund Analytics – Final Cleaning Summary

**Generated:** `2026-12-23`  
**Status:** **`10 / 10 (100.0%)` original datasets cleaned, verified, and documented**  
**Raw Data Integrity:** **`16 / 16`** raw CSVs in `data/raw/` verified unchanged via SHA-256 (`0` mismatches)  
**Processed Directory:** `12` CSVs total = **`10` cleaned original datasets** (`*_cleaned.csv`) + `2` supporting/live-MFAPI files (`axis_large_cap_nav_clean.csv`, `scheme_code_crosswalk.csv`)

---

## 1. Complete 10-Dataset Cleaning Matrix

| # | Original File (`data/raw/`) | Orig Rows × Cols | Cleaned File (`data/processed/`) | Clean Rows × Cols | Nulls | Dups | Script | Report | Status |
|---:|---|---:|---|---:|---:|---:|---|---|---|
| 01 | `1788499983024-b042c300-01_fund_master.csv` | `40 × 15` | `fund_master_cleaned.csv` | `40 × 15` | `0` | `0` | `scripts/clean_fund_master.py` | `reports/fund_master_cleaning_report.md` | **PASS** *(notes)* |
| 02 | `1788499983331-4389156d-02_nav_history.csv` | `46,000 × 3` | `nav_history_cleaned.csv` | `64,320 × 3` | `0` | `0` | `scripts/clean_nav.py` | `reports/nav_cleaning_report.md` | **PASS** |
| 03 | `1788499984134-b0cbf625-03_aum_by_fund_house.csv` | `90 × 5` | `aum_by_fund_house_cleaned.csv` | `90 × 5` | `0` | `0` | `scripts/clean_aum_by_fund_house.py` | `reports/aum_by_fund_house_cleaning_report.md` | **PASS** *(notes)* |
| 04 | `1788499984405-d702a6c6-04_monthly_sip_inflows.csv` | `48 × 6` | `monthly_sip_inflows_cleaned.csv` | `48 × 6` | `12`* | `0` | `scripts/clean_monthly_sip_inflows.py` | `reports/monthly_sip_inflows_cleaning_report.md` | **PASS** *(notes)* |
| 05 | `1788499984721-4b860901-05_category_inflows.csv` | `144 × 3` | `category_inflows_cleaned.csv` | `144 × 3` | `0` | `0` | `scripts/clean_category_inflows.py` | `reports/category_inflows_cleaning_report.md` | **PASS** *(notes)* |
| 06 | `1788499985036-da4a0c4a-06_industry_folio_count.csv` | `21 × 6` | `industry_folio_count_cleaned.csv` | `21 × 6` | `0` | `0` | `scripts/clean_industry_folio_count.py` | `reports/industry_folio_count_cleaning_report.md` | **PASS** *(notes)* |
| 07 | `1788499985420-bb134abf-07_scheme_performance.csv` | `40 × 19` | `scheme_performance_cleaned.csv` | `40 × 19` | `0` | `0` | `scripts/clean_scheme_performance.py` | `reports/scheme_performance_cleaning_report.md` | **PASS** *(notes)* |
| 08 | `1788499980509-304c1255-08_investor_transactions (1).csv` | `32,778 × 13` | `investor_transactions_cleaned.csv` | `32,778 × 13` | `0` | `0` | `scripts/clean_transactions.py` | `reports/transaction_cleaning_report.md` | **PASS** |
| 09 | `1788499982117-e3d6ab98-09_portfolio_holdings.csv` | `322 × 8` | `portfolio_holdings_cleaned.csv` | `322 × 8` | `0` | `0` | `scripts/clean_portfolio_holdings.py` | `reports/portfolio_holdings_cleaning_report.md` | **PASS** *(notes)* |
| 10 | `1788499982615-f9647ab2-10_benchmark_indices.csv` | `8,050 × 3` | `benchmark_indices_cleaned.csv` | `8,050 × 3` | `0` | `0` | `scripts/clean_benchmark_indices.py` | `reports/benchmark_indices_cleaning_report.md` | **PASS** *(notes)* |

- **Totals:** Original rows **`87,533`** → Cleaned rows **`105,853`** (`+18,320` forward-filled calendar dates in `nav_history_cleaned.csv`; **`0`** original rows deleted across all 10 datasets).
- **`*`** Only nulls across all 10 cleaned files: the **`12` expected `NaN`s in `monthly_sip_inflows_cleaned.csv` (`yoy_growth_pct`, `2022-01`..`2022-12`)**, preserved intentionally because no 2021 baseline exists.
- **Schema Preservation:** Every cleaned CSV retains the **exact original column names and column order** (no invented columns, values, or reporting dates).

---

## 2. Key Flagged Observations Preserved (Not Silently Altered)

1. **`fund_master_cleaned.csv`:** Consecutive `+1` placeholder `amfi_code` blocks across `8` of `10` AMCs; `118632` is `Regular` internally vs. `Direct` on live MFAPI; shared `sebi_category_code`s (`DC02`, `EC04`, `EI01`).
2. **`nav_history_cleaned.csv`:** Reindexed from `46,000` trading rows to `64,320` continuous daily rows (`+18,320` weekend/holiday rows forward-filled strictly within `amfi_code`); filter to weekdays/trading days before computing volatility/Sharpe.
3. **`aum_by_fund_house_cleaned.csv`:** Irregular `3m/6m/9m` snapshot cadence (not interpolated); static `num_schemes`; fund-house grain (no `amfi_code`).
4. **`monthly_sip_inflows_cleaned.csv`:** `12` expected `2022` YoY `NaN`s preserved; `2025-04 new_sip_accounts_lakh = 46.0` (`3×IQR` outlier) and `2025-01 sip_aum_lakh_crore` `+34.02%` MoM jump flagged.
5. **`category_inflows_cleaned.csv`:** `Value/Contra` label difference vs. `fund_master.sub_category = Value`; `12`-month FY 2024–25 span (no YoY baseline); large MoM swings flagged.
6. **`industry_folio_count_cleaned.csv`:** Irregular `1m/2m/3m` cadence (not interpolated); `13/21` valid exact 12-month YoY months, `8/21` unavailable; synthetic constant proportional shares (~70/14/6/10%).
7. **`scheme_performance_cleaned.csv`:** No reporting date column (none invented); `3` Liquid funds (`120507`, `120844`, `101208`) flagged for `Rf=0%` Sharpe/Sortino artifact; `40/40` positive alpha; ratings `{3, 4, 5}`; fixed category `std_dev_ann_pct`.
8. **`investor_transactions_cleaned.csv`:** `transaction_type` validated strictly to `{SIP, Lumpsum, Redemption}`, `kyc_status` to `{Verified, Pending}` (`2,632` Pending retained); geographic `state` anomalies (`Noida→Delhi`, `Gurugram→Delhi`, `Chandigarh→Punjab` UT) preserved untouched in raw column.
9. **`portfolio_holdings_cleaned.csv`:** `149 / 322` rows `weight_pct > 10%` flagged as analytical concentration indicator only (not a regulatory violation); `weight_pct` vs. `market_value_cr` synthetic non-proportionality (`pooled r = 0.0495`, `avg within-scheme r = 0.0585`); `6` Debt schemes absent (expected).
10. **`benchmark_indices_cleaned.csv`:** Synthetic near-zero pairwise return correlations, no holiday gaps, and `3` `fund_master` benchmark names absent from this series.

---

## 3. Supporting / Non-Original Files in `data/processed/` (Excluded from 10-Dataset Count)
- `axis_large_cap_nav_clean.csv` (`3,444 × 5`) — cleaned copy of live MFAPI `data/raw/axis_large_cap_nav.csv` (`3,445 × 5`; removes upstream Sunday `2013-04-07` `nav = 0.0`).
- `scheme_code_crosswalk.csv` (`6 × 24`) — supporting MFAPI scheme-code mapping reference table.

---

## 4. Verification Summary
- **`7 / 7`** newly created cleaning scripts ran cleanly with exit code **`0`**.
- **`10 / 10`** cleaned CSVs reload cleanly with Pandas (`cols identical = True`, `0` exact duplicates, `0` unexpected nulls).
- **`16 / 16`** raw CSV SHA-256 digests in `data/raw/` match baseline identically (`0` bytes changed).
- **`10 / 10`** individual cleaning reports exist in `reports/`.
