# Mutual Fund Analytics – Dataset Completion Audit

**Audit Date:** `2026-12-23`  
**Project Folder:** `C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`  
**Objective:** `10 / 10` cleaned CSV datasets in `data/processed/` corresponding 1-to-1 with the `10` original assignment CSV datasets in `data/raw/`.  
**Current Progress:** **`3 / 10 (30.0%)`** original datasets cleaned · **`7 / 10 (70.0%)`** remaining.

> **Counting Rule:** Supporting and live-MFAPI files (`scheme_code_crosswalk.csv`, `axis_large_cap_nav_clean.csv`) are **excluded** from the `10`-dataset completion count because they do not correspond to any of the `10` original assignment source CSVs.

---

## 1. Original 10 Source Datasets vs. Cleaned Outputs

| # | Original Filename (`data/raw/`) | Orig Rows | Orig Cols | Cleaned Filename (`data/processed/`) | Clean Rows | Clean Cols | Cleaning Status | Script / Report |
|---:|---|---:|---:|---|---:|---:|---|---|
| 01 | `1788499983024-b042c300-01_fund_master.csv` | 40 | 15 | *(missing — expected `fund_master_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 02 | `1788499983331-4389156d-02_nav_history.csv` | 46,000 | 3 | `nav_history_cleaned.csv` | 64,320 | 3 | **CLEANED** | `scripts/clean_nav.py` · `reports/nav_cleaning_report.md` |
| 03 | `1788499984134-b0cbf625-03_aum_by_fund_house.csv` | 90 | 5 | *(missing — expected `aum_by_fund_house_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 04 | `1788499984405-d702a6c6-04_monthly_sip_inflows.csv` | 48 | 6 | *(missing — expected `monthly_sip_inflows_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 05 | `1788499984721-4b860901-05_category_inflows.csv` | 144 | 3 | *(missing — expected `category_inflows_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 06 | `1788499985036-da4a0c4a-06_industry_folio_count.csv` | 21 | 6 | *(missing — expected `industry_folio_count_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 07 | `1788499985420-bb134abf-07_scheme_performance.csv` | 40 | 19 | `scheme_performance_cleaned.csv` | 40 | 19 | **CLEANED** | `scripts/clean_scheme_performance.py` · `reports/scheme_performance_cleaning_report.md` |
| 08 | `1788499980509-304c1255-08_investor_transactions (1).csv` | 32,778 | 13 | `investor_transactions_cleaned.csv` | 32,778 | 13 | **CLEANED** | `scripts/clean_transactions.py` · `reports/transaction_cleaning_report.md` |
| 09 | `1788499982117-e3d6ab98-09_portfolio_holdings.csv` | 322 | 8 | *(missing — expected `portfolio_holdings_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |
| 10 | `1788499982615-f9647ab2-10_benchmark_indices.csv` | 8,050 | 3 | *(missing — expected `benchmark_indices_cleaned.csv`)* | — | — | **NOT CLEANED** | None yet |

*Original 10-dataset totals:* **`87,533` rows, `81` columns**.

---

## 2. Other Files in `data/raw/` (6 Live MFAPI NAV CSVs — Outside Original 10)

| Raw Filename (`data/raw/`) | Rows | Cols | Size (Bytes) | Corresponding File in `data/processed/` | Notes |
|---|---:|---:|---:|---|---|
| `hdfc_top100_nav.csv` | 3,437 | 5 | 323,444 | *(none needed — raw passes 9/9 checks)* | Live MFAPI `119018` |
| `sbi_large_cap_nav.csv` | 3,446 | 5 | 292,902 | *(none needed — raw passes 9/9 checks)* | Live MFAPI `119598` |
| `icici_large_cap_nav.csv` | 3,436 | 5 | 464,293 | *(none needed — raw passes 9/9 checks)* | Live MFAPI `120586` |
| `nippon_large_cap_nav.csv` | 3,436 | 5 | 377,920 | *(none needed — raw passes 9/9 checks)* | Live MFAPI `118632` |
| `axis_large_cap_nav.csv` | 3,445 | 5 | 316,635 | `axis_large_cap_nav_clean.csv` (`3,444 × 5`) | Removes only upstream Sunday `2013-04-07` `nav = 0.0` |
| `kotak_large_cap_nav.csv` | 3,435 | 5 | 336,293 | *(none needed — raw passes 9/9 checks)* | Live MFAPI `120152` |

---

## 3. Complete Inventory of `data/processed/` (`5` CSV Files + `.gitkeep`)

| Filename (`data/processed/`) | Rows | Cols | Size (Bytes) | Classification | Counts Toward 10? |
|---|---:|---:|---:|---|---|
| `nav_history_cleaned.csv` | 64,320 | 3 | 1,769,520 | Cleaned original dataset (#02) | **Yes** |
| `investor_transactions_cleaned.csv` | 32,778 | 13 | 3,160,703 | Cleaned original dataset (#08) | **Yes** |
| `scheme_performance_cleaned.csv` | 40 | 19 | 6,633 | Cleaned original dataset (#07) | **Yes** |
| `axis_large_cap_nav_clean.csv` | 3,444 | 5 | 316,545 | Cleaned live MFAPI dataset (Axis `120465`) | **No** |
| `scheme_code_crosswalk.csv` | 6 | 24 | 2,943 | Supporting MFAPI reference crosswalk | **No** |

---

## 4. Naming & Consistency Checks

1. **No misnamed core cleaned CSVs:** All `3` existing cleaned original datasets follow the consistent **`<dataset>_cleaned.csv`** pattern:
   - `nav_history_cleaned.csv`
   - `investor_transactions_cleaned.csv`
   - `scheme_performance_cleaned.csv`
2. **Minor naming discrepancy vs. earlier documents:**
   - `axis_large_cap_nav_clean.csv` uses `_clean.csv` (not `_cleaned.csv`) — harmless since it is a live-MFAPI dataset outside the 10 originals.
   - `reports/preprocessing_plan.md` drafted filenames with `*_clean.csv`, whereas the implemented Day 2 scripts write `*_cleaned.csv`. Standardize on **`*_cleaned.csv`** for the remaining `7` datasets so all 10 follow one convention.
3. **Supporting file exclusion:** `scheme_code_crosswalk.csv` (`6 × 24`) is a reference table mapping original prompt codes to verified live MFAPI codes — **not** one of the 10 cleaned source datasets.

---

## 5. Missing Cleaning Tasks (7 Datasets Remaining)

| Priority | Original Dataset | Target Output (`data/processed/`) | Key Cleaning Tasks Required |
|---:|---|---|---|
| **1** | `01_fund_master.csv` (`40 × 15`) | `fund_master_cleaned.csv` | Parse `launch_date` (`YYYY-MM-DD`); verify `amfi_code` uniqueness (`40/40`, keep raw codes unchanged); validate `expense_ratio_pct`, `exit_load_pct`, `min_sip_amount`, `min_lumpsum_amount`, string enums, and `sebi_category_code`; report `+1` placeholder code clusters. |
| **2** | `10_benchmark_indices.csv` (`8,050 × 3`) | `benchmark_indices_cleaned.csv` | Parse `date` (`YYYY-MM-DD`); verify `(index_name, date)` uniqueness (`7 × 1,150`), `close_value > 0`, sort order, and document synthetic near-zero correlations + 3 unmapped fund-master benchmarks. |
| **3** | `09_portfolio_holdings.csv` (`322 × 8`) | `portfolio_holdings_cleaned.csv` | Parse `portfolio_date` (`YYYY-MM-DD`); verify `(amfi_code, stock_symbol, portfolio_date)` uniqueness, `weight_pct > 0`, per-scheme weight sums (`~100%`), `34/34` Equity FK match; flag `weight_pct > 10%` as an analytical concentration indicator (not a violation); document `weight_pct` vs. `market_value_cr` non-proportionality. |
| **4** | `03_aum_by_fund_house.csv` (`90 × 5`) | `aum_by_fund_house_cleaned.csv` | Parse `date` (`YYYY-MM-DD`); verify `(fund_house, date)` uniqueness, `aum_lakh_crore * 100000 ≈ aum_crore`, `10/10` `fund_house` FK match; document irregular `3m/6m/9m` cadence and static `num_schemes` without interpolating missing months. |
| **5** | `04_monthly_sip_inflows.csv` (`48 × 6`) | `monthly_sip_inflows_cleaned.csv` | Parse `month` (`YYYY-MM → YYYY-MM-01`); verify unique months & positive metrics; **preserve all `12` `yoy_growth_pct` `NaN`s (`2022-01`..`2022-12`)**; flag `2025-04` `new_sip_accounts_lakh = 46.0` outlier and `2025-01` `+34.02%` AUM jump without modifying raw values. |
| **6** | `05_category_inflows.csv` (`144 × 3`) | `category_inflows_cleaned.csv` | Parse `month` (`YYYY-MM → YYYY-MM-01`); verify `(month, category)` uniqueness, numeric `net_inflow_crore`; document `Value/Contra` vs. `fund_master.sub_category = Value` and lack of YoY baseline (`12` months only). |
| **7** | `06_industry_folio_count.csv` (`21 × 6`) | `industry_folio_count_cleaned.csv` | Parse `month` (`YYYY-MM → YYYY-MM-01`); verify unique months, positive counts, segment sum tolerance (`±0.02 Cr`); compute **exact calendar-matched 12-month YoY** (`13/21` valid, `8/21` `NaN` preserved); document synthetic constant proportional shares without interpolating missing months. |

*(Optional downstream enrichment — not required for the 10-dataset count: adding `state_standardized` for Noida/Gurugram/Chandigarh UT on `investor_transactions_cleaned.csv`, which was intentionally left unmodified under Task 2 scope.)*

---

## 6. Summary Verdict

- **Original CSVs in `data/raw/`:** `10` (plus `6` live MFAPI NAV CSVs = `16` total)
- **Cleaned original CSVs in `data/processed/`:** **`3 / 10 (30.0%)`**
- **Supporting / non-original CSVs in `data/processed/`:** `2` (`axis_large_cap_nav_clean.csv`, `scheme_code_crosswalk.csv`)
- **Missing cleaned CSVs:** **`7 / 10 (70.0%)`**
- **Existing files modified, overwritten, or deleted during this audit:** **`0`**
