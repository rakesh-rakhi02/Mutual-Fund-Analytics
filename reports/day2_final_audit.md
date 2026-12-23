# Mutual Fund Analytics – Day 2 Final Audit Report

**Audit Date:** `2026-12-23`  
**Project Root:** `C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`  
**Overall Verdict:** **`PASS — ALL 5 CORE DAY 2 DELIVERABLES COMPLETE & VERIFIED`**

---

## 1. Completed Deliverables (`5 / 5`)

| # | Deliverable | Path | Size / Counts | Status |
|---:|---|---|---:|---|
| 1 | `10` cleaned CSV datasets (original 10) | `data/processed/*_cleaned.csv` *(git-ignored)* | `10 / 10` (`105,853` total rows) | **PASS** |
| 2 | Populated SQLite Star Schema DB | `data/bluestock_mf.db` | `8,278,016` B (`6 / 6` tables, `98,826` rows) | **PASS** |
| 3 | Authoritative Star Schema DDL | `schema.sql` *(backup: `sql/star_schema.sql`)* | `8,102` B (`6` tables, `8` FK indexes) | **PASS** |
| 4 | Analytical SQL Query Suite | `queries.sql` *(backup: `sql/analytical_queries.sql`)* | `9,708` B (`10 / 10` live queries `PASS`) | **PASS** |
| 5 | Final Data Dictionary | `data_dictionary.md` *(prior draft: `reports/data_dictionary.md`)* | `19,493` B (`53 / 53` DB cols documented) | **PASS** |

*Additional Day 2 scripts & reports created:* `8` new scripts in `scripts/` (`clean_fund_master.py`, `clean_aum_by_fund_house.py`, `clean_monthly_sip_inflows.py`, `clean_category_inflows.py`, `clean_industry_folio_count.py`, `clean_portfolio_holdings.py`, `clean_benchmark_indices.py`, `clean_scheme_performance.py`, `load_star_schema.py` — plus earlier `clean_nav.py` & `clean_transactions.py`) and `13` Day 2 Markdown reports in `reports/`.

---

## 2. Missing Deliverables
- **None (`0`).** All 5 requested Day 2 deliverables exist and pass live verification.

---

## 3. Failed Validations
- **None (`0`).** Every automated check passed (`10/10` CSVs, `16/16` raw SHA-256 hashes, schema parity, `PRAGMA integrity_check`, `PRAGMA foreign_key_check`, `10/10` live SQL queries, `53/53` dictionary column coverage).

---

## 4. Detailed Verification Results

### A. 10 Cleaned CSV Datasets (`data/processed/`, Pandas reload verified)
| Cleaned File | Rows × Cols | Nulls | Exact Dups | Columns Match Raw? | Status |
|---|---:|---:|---:|---|---|
| `fund_master_cleaned.csv` | `40 × 15` | `0` | `0` | `True` | **PASS** |
| `nav_history_cleaned.csv` | `64,320 × 3` | `0` | `0` | `True` | **PASS** |
| `aum_by_fund_house_cleaned.csv` | `90 × 5` | `0` | `0` | `True` | **PASS** |
| `monthly_sip_inflows_cleaned.csv` | `48 × 6` | `12`* | `0` | `True` | **PASS** |
| `category_inflows_cleaned.csv` | `144 × 3` | `0` | `0` | `True` | **PASS** |
| `industry_folio_count_cleaned.csv` | `21 × 6` | `0` | `0` | `True` | **PASS** |
| `scheme_performance_cleaned.csv` | `40 × 19` | `0` | `0` | `True` | **PASS** |
| `investor_transactions_cleaned.csv` | `32,778 × 13` | `0` | `0` | `True` | **PASS** |
| `portfolio_holdings_cleaned.csv` | `322 × 8` | `0` | `0` | `True` | **PASS** |
| `benchmark_indices_cleaned.csv` | `8,050 × 3` | `0` | `0` | `True` | **PASS** |

- **`*`** `12` expected `NaN`s in `monthly_sip_inflows_cleaned.csv` (`yoy_growth_pct`, `2022-01`..`2022-12`) preserved intentionally (no 2021 baseline).
- **Non-counted supporting files in `data/processed/`:** `axis_large_cap_nav_clean.csv` (`3,444 × 5`, live MFAPI Axis cleanup), `scheme_code_crosswalk.csv` (`6 × 24`, MFAPI reference table).

### B. Database & Schema Checks (`data/bluestock_mf.db` vs. `schema.sql`)
- **`schema.sql` == live DB (`table_info` across all `6` tables):** **`True`**
- **Table row counts (`98,826` total rows):**
  - `dim_fund`: **`40`**
  - `dim_date`: **`1,608`** (`2022-01-03` to `2026-05-29`)
  - `fact_nav`: **`64,320`**
  - `fact_transactions`: **`32,778`**
  - `fact_performance`: **`40`** (`date_key = 20260529` — user-approved snapshot `2026-05-29`)
  - `fact_aum`: **`40`** (`date_key = 20260529` — user-approved snapshot `2026-05-29`)
- **Explicit FK indexes:** **`8`**
- **`PRAGMA integrity_check`:** `[('ok',)]`
- **`PRAGMA foreign_key_check`:** `[]` (`0` violations)

### C. Queries, Data Dictionary & Data Integrity
- **`queries.sql` live execution (read-only on `data/bluestock_mf.db`):** **`10 / 10 PASS`** (all return meaningful live rows; see `reports/sql_query_validation_report.md`).
- **`data_dictionary.md` vs. actual DB schema:** **`53 / 53`** columns documented (`0` missing).
- **Raw CSV immutability (`data/raw/`):** **`16 / 16`** SHA-256 digests unchanged (`0` mismatches).
- **No fabricated data or reporting dates:** `scheme_performance_cleaned.csv` contains **`0`** date columns; `2026-05-29` in `fact_performance` and `fact_aum` was explicitly approved by the user and transparently documented in `data_dictionary.md` and `reports/final_database_loading_report.md`.

---

## 5. Pending / Optional Housekeeping Tasks (Non-Blocking)
1. **Commit & push Day 2 deliverables** to `origin/main` using commit message `Day 2: Cleaned data + SQLite DB loaded` (commands below — **not executed automatically**).
2. **Legacy empty DB cleanup (optional):** `data/mutual_fund_analytics.db` (`0` rows, untracked) is superseded by `data/bluestock_mf.db` — **do not stage it**; delete locally if no longer needed.
3. **Optional `.gitignore` decision:** Decide whether `data/bluestock_mf.db` (`8.28 MB`) should be committed to the private repository or ignored via `data/*.db`.
4. **Prior draft report note:** `reports/star_schema_loading_report.md` and `reports/data_dictionary.md` represent pre-load drafts; authoritative final versions are `reports/final_database_loading_report.md` and root `data_dictionary.md`.
5. **Known analytical caveats (already documented):** Forward-filled weekend/holiday rows in `fact_nav`; partial-year `2025` (`5` months) in `fact_transactions`; raw `state` geo anomalies; `2,632` Pending-KYC rows; `Rf=0%` Liquid Sharpe artifact; consecutive `+1` placeholder internal `amfi_code` clusters.

---

## 6. Exact Git Commands (Commit Message: `Day 2: Cleaned data + SQLite DB loaded`)

```powershell
# 1. Stage final Day 2 deliverables, scripts, SQL, and reports
#    (Excludes legacy empty data/mutual_fund_analytics.db and git-ignored CSVs)
git add schema.sql queries.sql data_dictionary.md `
    data/bluestock_mf.db `
    scripts/clean_fund_master.py `
    scripts/clean_aum_by_fund_house.py `
    scripts/clean_monthly_sip_inflows.py `
    scripts/clean_category_inflows.py `
    scripts/clean_industry_folio_count.py `
    scripts/clean_portfolio_holdings.py `
    scripts/clean_benchmark_indices.py `
    scripts/clean_scheme_performance.py `
    scripts/load_star_schema.py `
    sql/star_schema.sql sql/analytical_queries.sql `
    reports/fund_master_cleaning_report.md `
    reports/aum_by_fund_house_cleaning_report.md `
    reports/monthly_sip_inflows_cleaning_report.md `
    reports/category_inflows_cleaning_report.md `
    reports/industry_folio_count_cleaning_report.md `
    reports/portfolio_holdings_cleaning_report.md `
    reports/scheme_performance_cleaning_report.md `
    reports/benchmark_indices_cleaning_report.md `
    reports/final_cleaning_summary.md `
    reports/dataset_completion_audit.md `
    reports/data_dictionary.md `
    reports/star_schema_loading_report.md `
    reports/final_database_loading_report.md `
    reports/sql_query_validation_report.md `
    reports/day2_final_audit.md

# 2. Double-check staged files (confirm NO CSVs and NO mutual_fund_analytics.db)
git status -sb

# 3. Commit with exact required message
git commit -m "Day 2: Cleaned data + SQLite DB loaded"

# 4. Push to origin main (when ready)
git push origin main
```

*(If you prefer NOT to commit the `8.28 MB` binary database `data/bluestock_mf.db`, omit `data/bluestock_mf.db` from `git add` — it can be rebuilt cleanly anytime via `python scripts/load_star_schema.py --snapshot-date 2026-05-29`.)*
