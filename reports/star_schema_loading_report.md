# Star Schema Loading Report

**Generated:** `2026-12-23 18:05:11`  
**Script:** `scripts/load_star_schema.py`  
**Database:** `data/mutual_fund_analytics.db`  
**Approved Snapshot Date:** `MISSING (BLOCKED)`  
**Overall Status:** **BLOCKED - AWAITING APPROVED SNAPSHOT DATE**  

---

## Blocker(s) Requiring Approval

- `data/processed/scheme_performance_cleaned.csv` has **no reporting date column** for `fact_performance` or its scheme-level `aum_crore` column (`fact_aum`). Refusing to invent a snapshot date.
- `data/raw/1788499984134-b0cbf625-03_aum_by_fund_house.csv` is **fund-house-level** (columns: `date`, `fund_house`, `aum_lakh_crore`, `aum_crore`, `num_schemes`; **no `amfi_code`**) and cannot populate scheme-level `fact_aum`.

### Observed Reference Dates in Repository (For User Approval — NOT Applied)
- `2025-12-31`: Latest reporting date in `aum_by_fund_house.csv`, `portfolio_holdings.csv`, and `monthly_sip_inflows.csv`.
- `2026-05-29`: Latest date in `nav_history_cleaned.csv` and `benchmark_indices.csv`.

### Command to Execute Once Snapshot Date Is Approved
```powershell
python scripts/load_star_schema.py --snapshot-date <YYYY-MM-DD>
```

## 1. Source CSVs & Row Count Reconciliation

| Target Table | Source File(s) | Source Rows | Inserted | Skipped / Rejected | Final DB Rows | Status |
|---|---|---:|---:|---:|---:|---|
| `dim_fund` | `data/processed/scheme_performance_cleaned.csv` | `40` | `0` | `0` | `0` | **READY (waiting for approved load)** |
| `dim_date` | `nav_history_cleaned.csv + investor_transactions_cleaned.csv (+ pending snapshot date)` | `1,608` | `0` | `0` | `0` | **BLOCKED (missing snapshot date)** |
| `fact_nav` | `data/processed/nav_history_cleaned.csv` | `64,320` | `0` | `0` | `0` | **READY (waiting for approved load)** |
| `fact_transactions` | `data/processed/investor_transactions_cleaned.csv` | `32,778` | `0` | `0` | `0` | **READY (waiting for approved load)** |
| `fact_performance` | `data/processed/scheme_performance_cleaned.csv` | `40` | `0` | `0` | `0` | **BLOCKED (no reporting date)** |
| `fact_aum` | `data/processed/scheme_performance_cleaned.csv (aum_crore)` | `40` | `0` | `0` | `0` | **BLOCKED (no reporting date)** |

## 2. Mapping, Duplicate & Foreign-Key Validation

| Check | Result |
|---|---|
| Missing `fund_key` mappings (`nav` / `tx` / `perf` / `aum`) | `0 / 0 / 0 / 0` |
| Missing `date_key` mappings (`nav` / `tx` / `perf` / `aum`) | `N/A (blocked before load)` |
| Duplicate `dim_fund.amfi_code` rows | `0` |
| Duplicate `dim_date.full_date` rows | `0` |
| Duplicate `(fund_key, date_key)` in `fact_nav` | `0` |
| Duplicate `(fund_key, date_key)` in `fact_performance` | `0` |
| Duplicate `(fund_key, date_key)` in `fact_aum` | `0` |
| SQLite `PRAGMA foreign_keys` | `ON (1)` |
| SQLite `PRAGMA foreign_key_check` violations | `0` |
| Source CSVs preserved unchanged (SHA-256) | `PASS (3/3)` |

## 3. Source Notes

- `data/processed/scheme_performance_cleaned.csv` (`40` rows) provides both `fact_performance` metrics and scheme-level `aum_crore` for `fact_aum`, as well as the `dim_fund` attributes (`category` uses the 12 granular sub-categories matching `scheme_performance`).
- `data/raw/1788499984134-b0cbf625-03_aum_by_fund_house.csv` (`90` rows) is **fund-house-level** (`fund_house`, no `amfi_code`) and therefore **cannot** populate scheme-level `fact_aum`.
- No source rows are silently dropped; loading runs inside a single atomic SQLAlchemy transaction (`if_exists='append'`, `index=False`) and stops if any target table already contains data.
