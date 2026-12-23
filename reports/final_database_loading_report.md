# Final Database Loading Report (`data/bluestock_mf.db`)

**Generated:** `2026-12-23 20:40:00`  
**Script:** `scripts/load_star_schema.py`  
**Schema DDL Used:** `schema.sql` (`CREATE TABLE IF NOT EXISTS`; never `if_exists='replace'`)  
**Database:** `data/bluestock_mf.db` (`8,278,016` bytes)  
**Loading Mode:** **FULL LOAD (APPROVED SNAPSHOT DATE)**  
**Approved Snapshot Date:** `2026-05-29 (explicitly approved)`  
**Overall Status:** **FULL LOAD PASS (6/6 loaded)**  

---

## 1. Table-by-Table Loading Summary

| Table | Source File | Source Rows | Inserted This Run | Skipped (Already Loaded) | Final DB Rows | Status |
|---|---|---:|---:|---:|---:|---|
| `dim_fund` | `data/processed/scheme_performance_cleaned.csv` | `40` | `0` | `40` | `40` | **ALREADY LOADED (SKIPPED)** |
| `dim_date` | `nav_history_cleaned.csv + investor_transactions_cleaned.csv + snapshot` | `1,608` | `0` | `1,608` | `1,608` | **ALREADY LOADED (SKIPPED)** |
| `fact_nav` | `data/processed/nav_history_cleaned.csv` | `64,320` | `0` | `64,320` | `64,320` | **ALREADY LOADED (SKIPPED)** |
| `fact_transactions` | `data/processed/investor_transactions_cleaned.csv` | `32,778` | `0` | `32,778` | `32,778` | **ALREADY LOADED (SKIPPED)** |
| `fact_performance` | `data/processed/scheme_performance_cleaned.csv` | `40` | `0` | `40` | `40` | **ALREADY LOADED (SKIPPED)** |
| `fact_aum` | `data/processed/scheme_performance_cleaned.csv (aum_crore)` | `40` | `0` | `40` | `40` | **ALREADY LOADED (SKIPPED)** |

## 2. Mapping, Constraint & Integrity Verification

| Check | Result | Status |
|---|---|---|
| Missing `fund_key` mappings (`nav` / `tx` / `perf` / `aum`) | `0 / 0 / 0 / 0` | **PASS** |
| Missing `date_key` mappings (`nav` / `tx` / `perf` / `aum`) | `0 / 0 / 0 / 0` | **PASS** |
| SQLite `PRAGMA foreign_keys` | `1` | **PASS** |
| SQLite `PRAGMA foreign_key_check` violations | `0` | **PASS** |
| SQLite `PRAGMA integrity_check` | `[('ok',)]` | **PASS** |
| Source CSVs preserved unchanged (SHA-256) | `PASS (3/3)` | **PASS** |

## 3. Primary Key / Unique / Duplicate Record Checks

| Constraint / Scope | Duplicate Groups Found | Status |
|---|---:|---|
| `dim_fund.amfi_code` | `0` | **PASS** |
| `dim_date.full_date` | `0` | **PASS** |
| `fact_nav.(fund_key,date_key)` | `0` | **PASS** |
| `fact_performance.(fund_key,date_key)` | `0` | **PASS** |
| `fact_aum.(fund_key,date_key)` | `0` | **PASS** |
| `fact_transactions.exact_rows` | `0` | **PASS** |

## 4. Notes

- `dim_fund` uses `scheme_performance_cleaned.csv` (`40` unique `amfi_code` schemes, preserving internal assignment codes; see `reports/mfapi_code_verification_report.md` for live MFAPI crosswalk).
- `dim_date` is built from unique dates across `nav_history_cleaned.csv` (`1,608` calendar dates, `2022-01-03` to `2026-05-29`) and `investor_transactions_cleaned.csv` (`516` dates, all contained within the NAV range), plus the approved snapshot date when provided.
- `fact_nav` (`64,320` rows) includes forward-filled weekend/holiday rows; filter `dim_date.is_weekend = 0` for weekday-only analytics.
- Re-running `python scripts/load_star_schema.py` skips already-loaded tables without inserting duplicate records.
