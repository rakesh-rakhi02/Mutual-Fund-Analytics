# Mutual Fund Analytics – Data Dictionary

**Database:** `data/bluestock_mf.db` (`bluestock_mf.db`, SQLite `3.50.4`)  
**Schema DDL:** [`schema.sql`](schema.sql) *(backup: [`sql/star_schema.sql`](sql/star_schema.sql))*  
**Analytical Queries:** [`queries.sql`](queries.sql) *(backup: [`sql/analytical_queries.sql`](sql/analytical_queries.sql))*  
**ETL Script:** [`scripts/load_star_schema.py`](scripts/load_star_schema.py)  
**Database Status:** **`FULL LOAD PASS (6 / 6 tables loaded, 98,826 total rows)`**  
**Approved Snapshot Date (`fact_performance` & `fact_aum`):** **`2026-05-29`** (`date_key = 20260529`)  
**Last Updated:** `2026-12-23`

*(Prior draft retained at [`reports/data_dictionary.md`](reports/data_dictionary.md).)*

---

## 1. Project Overview
The Mutual Fund Analytics warehouse (`bluestock_mf.db`) consolidates cleaned Indian mutual fund scheme metadata, continuous daily Net Asset Values (NAVs), investor transaction events, trailing risk/return metrics, and scheme-level Assets Under Management (AUM) into a **6-table dimensional Star Schema** (2 dimensions + 4 fact tables) supporting repeatable SQL analytics and BI dashboards.

All `10` original assignment CSV datasets have been cleaned in `data/processed/` without modifying `data/raw/` (`16/16` raw CSV SHA-256 digests unchanged). Three core cleaned datasets feed `bluestock_mf.db` directly; live MFAPI scheme-code discrepancies are tracked separately outside the internal warehouse keys.

---

## 2. Database Summary & Live Row Counts (`bluestock_mf.db`)

| Table | Type | Grain | Live Row Count | Primary Key | Unique Constraint(s) | Status |
|---|---|---|---:|---|---|---|
| `dim_fund` | Dimension | 1 row per mutual fund scheme | `40` | `fund_key` | `amfi_code` | **LOADED** |
| `dim_date` | Dimension | 1 row per calendar date (`2022-01-03`–`2026-05-29`) | `1,608` | `date_key` | `full_date` | **LOADED** |
| `fact_nav` | Fact | 1 row per scheme per calendar date | `64,320` | `nav_key` | `(fund_key, date_key)` | **LOADED** |
| `fact_transactions` | Fact | 1 row per investor transaction event | `32,778` | `transaction_key` | *(none — same-day multi-txn valid)* | **LOADED** |
| `fact_performance` | Fact | 1 row per scheme per snapshot date (`2026-05-29`) | `40` | `performance_key` | `(fund_key, date_key)` | **LOADED** *(approved snapshot)* |
| `fact_aum` | Fact | 1 row per scheme per snapshot date (`2026-05-29`) | `40` | `aum_key` | `(fund_key, date_key)` | **LOADED** *(approved snapshot)* |

- **Database file size:** `8,278,016` bytes
- **Foreign-key enforcement:** `PRAGMA foreign_keys = ON` (`1`) required on every SQLite connection (enforced in `schema.sql` and `scripts/load_star_schema.py`).
- **Explicit FK indexes (`8`):** `idx_fact_nav_fund_key`, `idx_fact_nav_date_key`, `idx_fact_transactions_fund_key`, `idx_fact_transactions_date_key`, `idx_fact_performance_fund_key`, `idx_fact_performance_date_key`, `idx_fact_aum_fund_key`, `idx_fact_aum_date_key`.

---

## 3. Star Schema Relationships

```mermaid
erDiagram
    dim_fund ||--o{ fact_nav : "fund_key (1:N)"
    dim_date ||--o{ fact_nav : "date_key (1:N)"
    dim_fund ||--o{ fact_transactions : "fund_key (1:N)"
    dim_date ||--o{ fact_transactions : "date_key (1:N)"
    dim_fund ||--o{ fact_performance : "fund_key (1:N)"
    dim_date ||--o{ fact_performance : "date_key (1:N)"
    dim_fund ||--o{ fact_aum : "fund_key (1:N)"
    dim_date ||--o{ fact_aum : "date_key (1:N)"
```

- Every fact table links strictly to `dim_fund(fund_key)` and `dim_date(date_key)` via enforced foreign keys.
- No dimension-to-dimension or fact-to-fact joins exist (pure Star Schema).

---

## 4. Source CSV References & Cleaning Scripts

| Target Table(s) | Cleaned Source CSV | Cleaning Script | Original → Cleaned Rows |
|---|---|---|---:|
| `dim_fund`, `fact_performance`, `fact_aum` | `data/processed/scheme_performance_cleaned.csv` | `scripts/clean_scheme_performance.py` | `40` → `40` |
| `dim_date`, `fact_nav` | `data/processed/nav_history_cleaned.csv` | `scripts/clean_nav.py` | `46,000` → `64,320` |
| `dim_date`, `fact_transactions` | `data/processed/investor_transactions_cleaned.csv` | `scripts/clean_transactions.py` | `32,778` → `32,778` |

*Not loaded into `bluestock_mf.db` (separate cleaned CSVs exist in `data/processed/`):* `fund_master_cleaned.csv`, `aum_by_fund_house_cleaned.csv` *(fund-house grain, no `amfi_code` — cannot feed scheme-level `fact_aum`)*, `monthly_sip_inflows_cleaned.csv`, `category_inflows_cleaned.csv`, `industry_folio_count_cleaned.csv`, `portfolio_holdings_cleaned.csv`, `benchmark_indices_cleaned.csv`.

---

## 5. Table-by-Table Column Definitions

### 5.1 `dim_fund` (`40` rows)
**Business purpose:** Master scheme dimension providing AMC, category, plan, risk, fee, and rating attributes for all fact tables.

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `fund_key` | `INTEGER` | `PK (AUTOINCREMENT)` | Surrogate warehouse key for each mutual fund scheme. | Auto-generated by SQLite on insert. |
| `amfi_code` | `INTEGER` | `UNIQUE NOT NULL` | Natural internal scheme identifier (`40` unique schemes). | `scheme_performance_cleaned.csv` (`amfi_code`). |
| `scheme_name` | `TEXT` | `NOT NULL` | Full scheme name with plan/growth label. | `scheme_performance_cleaned.csv` (`scheme_name`). |
| `fund_house` | `TEXT` | Nullable | Asset Management Company (`10` unique AMCs). | `scheme_performance_cleaned.csv` (`fund_house`). |
| `category` | `TEXT` | Nullable | Granular scheme category (`12` values: e.g., `Large Cap`, `Mid Cap`, `Small Cap`, `Liquid`, `Gilt`). | `scheme_performance_cleaned.csv` (`category`). |
| `plan` | `TEXT` | Nullable | Distribution plan (`2` values: `Direct`, `Regular`). | `scheme_performance_cleaned.csv` (`plan`). |
| `risk_grade` | `TEXT` | Nullable | Risk label (`Low`, `Moderate`, `Moderately High`, `High`, `Very High`). | `scheme_performance_cleaned.csv` (`risk_grade`). |
| `expense_ratio_pct` | `REAL` | Nullable | Annual Total Expense Ratio (%) (`0.55%`–`1.64%`). | `scheme_performance_cleaned.csv` (`expense_ratio_pct`). |
| `morningstar_rating` | `INTEGER` | Nullable | Star rating (`1`–`5`; observed values strictly `{3, 4, 5}`). | `scheme_performance_cleaned.csv` (`morningstar_rating`). |

---

### 5.2 `dim_date` (`1,608` rows)
**Business purpose:** Conformed calendar dimension covering `2022-01-03` through `2026-05-29` (`1,608` consecutive calendar days).

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `date_key` | `INTEGER` | `PK` | Smart integer key formatted as `YYYYMMDD` (e.g., `20260529`). | Derived: `int(full_date.strftime('%Y%m%d'))`. |
| `full_date` | `TEXT` | `UNIQUE NOT NULL` | ISO-8601 calendar date (`YYYY-MM-DD`). | Union of unique dates from `nav_history_cleaned.csv` (`date`), `investor_transactions_cleaned.csv` (`transaction_date`), and approved snapshot `2026-05-29`. |
| `day` | `INTEGER` | Nullable | Day of month (`1`–`31`). | Derived from `full_date`. |
| `month` | `INTEGER` | Nullable | Calendar month number (`1`–`12`). | Derived from `full_date`. |
| `month_name` | `TEXT` | Nullable | Full English month name (`January`–`December`). | Derived: `strftime('%B')`. |
| `quarter` | `INTEGER` | Nullable | Calendar quarter (`1`–`4`). | Derived from `full_date`. |
| `year` | `INTEGER` | Nullable | Four-digit calendar year (`2022`–`2026`). | Derived from `full_date`. |
| `day_of_week` | `TEXT` | Nullable | Weekday name (`Monday`–`Sunday`). | Derived: `strftime('%A')`. |
| `is_weekend` | `INTEGER` | Nullable | Weekend flag (`0` = Mon–Fri, `1` = Sat–Sun). | Derived: `1 if day_of_week >= 5 else 0`. |

---

### 5.3 `fact_nav` (`64,320` rows)
**Business purpose:** Daily NAV time series for all `40` schemes across `1,608` continuous calendar dates (`2022-01-03`–`2026-05-29`, range `26.1366`–`4268.5497`).

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `nav_key` | `INTEGER` | `PK (AUTOINCREMENT)` | Surrogate key for each NAV observation. | Auto-generated by SQLite. |
| `fund_key` | `INTEGER` | `NOT NULL`, `FK → dim_fund(fund_key)`, `UNIQUE(fund_key, date_key)` | Scheme foreign key. | Mapped from `amfi_code` via `dim_fund`. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK → dim_date(date_key)`, `UNIQUE(fund_key, date_key)` | Calendar date foreign key. | Mapped from `date` via `dim_date`. |
| `nav` | `REAL` | `NOT NULL`, `CHECK (nav > 0)` | Net Asset Value per unit in INR. | `nav_history_cleaned.csv` (`nav`; weekends/holidays forward-filled within `amfi_code`). |

---

### 5.4 `fact_transactions` (`32,778` rows)
**Business purpose:** Investor transaction ledger (`2024-01-01`–`2025-05-30`, amounts `₹400`–`₹597,498`) with inline investor demographic attributes.

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `transaction_key` | `INTEGER` | `PK (AUTOINCREMENT)` | Surrogate key per transaction event. | Auto-generated by SQLite. |
| `investor_id` | `TEXT` | `NOT NULL` | Anonymized investor identifier (e.g., `INV003054`). | `investor_transactions_cleaned.csv`. |
| `fund_key` | `INTEGER` | `NOT NULL`, `FK → dim_fund(fund_key)` | Scheme foreign key. | Mapped from `amfi_code` via `dim_fund`. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK → dim_date(date_key)` | Transaction date foreign key. | Mapped from `transaction_date` via `dim_date`. |
| `transaction_type` | `TEXT` | `CHECK IN ('SIP','Lumpsum','Redemption')` | Standardized transaction category. | `investor_transactions_cleaned.csv` (`SIP`: `19,716`; `Lumpsum`: `8,095`; `Redemption`: `4,967`). |
| `amount_inr` | `REAL` | `CHECK (amount_inr > 0)` | Gross transaction amount in INR. | `investor_transactions_cleaned.csv`. |
| `state` | `TEXT` | Nullable | Reported Indian state (preserved verbatim from source). | `investor_transactions_cleaned.csv`. |
| `city` | `TEXT` | Nullable | Reported investor city. | `investor_transactions_cleaned.csv`. |
| `city_tier` | `TEXT` | Nullable | City tier (`Tier 1`, `Tier 2`, `Tier 3`). | `investor_transactions_cleaned.csv`. |
| `age_group` | `TEXT` | Nullable | Investor age bracket. | `investor_transactions_cleaned.csv`. |
| `gender` | `TEXT` | Nullable | Reported investor gender. | `investor_transactions_cleaned.csv`. |
| `annual_income_lakh` | `REAL` | Nullable | Annual investor income (INR lakhs). | `investor_transactions_cleaned.csv`. |
| `payment_mode` | `TEXT` | Nullable | Payment method (`UPI`, `Net Banking`, `Mandate`, `Cheque`). | `investor_transactions_cleaned.csv`. |
| `kyc_status` | `TEXT` | `CHECK IN ('Verified','Pending')` | Standardized KYC status (`Verified`: `30,146`; `Pending`: `2,632`). | `investor_transactions_cleaned.csv`. |

---

### 5.5 `fact_performance` (`40` rows — snapshot `2026-05-29`)
**Business purpose:** Scheme trailing returns, benchmark comparison, and risk-adjusted metrics loaded under approved snapshot date **`2026-05-29`** (`date_key = 20260529`).

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `performance_key` | `INTEGER` | `PK (AUTOINCREMENT)` | Surrogate key per snapshot row. | Auto-generated by SQLite. |
| `fund_key` | `INTEGER` | `NOT NULL`, `FK → dim_fund(fund_key)`, `UNIQUE(fund_key, date_key)` | Scheme foreign key. | Mapped from `amfi_code` via `dim_fund`. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK → dim_date(date_key)`, `UNIQUE(fund_key, date_key)` | Approved snapshot date (`20260529`). | Explicitly approved by user (`--snapshot-date 2026-05-29`; absent from source CSV). |
| `return_1yr_pct` | `REAL` | Nullable | Trailing 1-year return (%). | `scheme_performance_cleaned.csv`. |
| `return_3yr_pct` | `REAL` | Nullable | Trailing 3-year annualized return (%). | `scheme_performance_cleaned.csv`. |
| `return_5yr_pct` | `REAL` | Nullable | Trailing 5-year annualized return (%). | `scheme_performance_cleaned.csv`. |
| `benchmark_3yr_pct` | `REAL` | Nullable | Trailing 3-year benchmark return (%). | `scheme_performance_cleaned.csv`. |
| `alpha` | `REAL` | Nullable | Excess 3Y return over benchmark (`return_3yr_pct - benchmark_3yr_pct`). | `scheme_performance_cleaned.csv`. |
| `beta` | `REAL` | Nullable | Benchmark sensitivity coefficient. | `scheme_performance_cleaned.csv`. |
| `sharpe_ratio` | `REAL` | Nullable | Reported risk-adjusted return ratio (see limitations). | `scheme_performance_cleaned.csv`. |
| `sortino_ratio` | `REAL` | Nullable | Reported downside-risk-adjusted ratio (see limitations). | `scheme_performance_cleaned.csv`. |
| `std_dev_ann_pct` | `REAL` | Nullable | Annualized volatility (%). | `scheme_performance_cleaned.csv`. |
| `max_drawdown_pct` | `REAL` | Nullable | Maximum peak-to-trough decline (%) (negative). | `scheme_performance_cleaned.csv`. |

---

### 5.6 `fact_aum` (`40` rows — snapshot `2026-05-29`)
**Business purpose:** Scheme-level Assets Under Management (INR crores) loaded under approved snapshot date **`2026-05-29`** (`date_key = 20260529`).

| Column | SQLite Type | Key / Constraints | Business Definition | Source / Derivation |
|---|---|---|---|---|
| `aum_key` | `INTEGER` | `PK (AUTOINCREMENT)` | Surrogate key per AUM snapshot row. | Auto-generated by SQLite. |
| `fund_key` | `INTEGER` | `NOT NULL`, `FK → dim_fund(fund_key)`, `UNIQUE(fund_key, date_key)` | Scheme foreign key. | Mapped from `amfi_code` via `dim_fund`. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK → dim_date(date_key)`, `UNIQUE(fund_key, date_key)` | Approved snapshot date (`20260529`). | Explicitly approved by user (`--snapshot-date 2026-05-29`; absent from source CSV). |
| `aum_crore` | `REAL` | `NOT NULL`, `CHECK (aum_crore >= 0)` | Scheme AUM in INR crores (`979`–`49,046` Cr). | `scheme_performance_cleaned.csv` (`aum_crore`). |

---

## 6. Data Cleaning Rules Applied

1. **`nav_history_cleaned.csv` (`scripts/clean_nav.py`):** Parsed `date` to ISO `YYYY-MM-DD`, coerced `nav` to float, treated zero/negative/invalid NAVs as missing before filling, sorted by `(amfi_code, date)`, deduplicated keeping last **valid** record (`0` removed), reindexed each scheme independently to a continuous daily calendar grid (`+18,320` weekend/holiday rows), forward-filled strictly within `amfi_code` (zero cross-scheme fill, zero backfill), verified `NAV > 0` (`min = 26.1366`, `max = 4268.5497`).
2. **`investor_transactions_cleaned.csv` (`scripts/clean_transactions.py`):** Standardized `transaction_type` strictly into `{'SIP','Lumpsum','Redemption'}` (`0` unknown), normalized `kyc_status` into existing categories `{'Verified','Pending'}` (`0` unknown), validated `amount_inr > 0` and `transaction_date` (`YYYY-MM-DD`), removed exact duplicate rows only (`0` removed; `469` repeated `investor_id+date` rows preserved), left unrelated columns untouched.
3. **`scheme_performance_cleaned.csv` (`scripts/clean_scheme_performance.py`):** Validated all 12 numeric return/risk/AUM/expense columns + `morningstar_rating` (`0` non-numeric, `0` missing), checked `expense_ratio_pct` in `[0.1%, 2.5%]` (`0.55%`–`1.64%`, `0` violations), removed exact duplicates only (`0` removed), flagged suspicious synthetic values without deleting or altering records, and did **not** add any date column to the CSV.
4. **ETL loading (`scripts/load_star_schema.py`):** Used SQLAlchemy `create_engine()`, `pd.read_csv()`, `DataFrame.to_sql(..., if_exists='append', index=False)` inside atomic transactions with `PRAGMA foreign_keys = ON` and per-table idempotent skip guards (never uses `if_exists='replace'`).

---

## 7. Derived Columns & Analytical Calculations

- **`dim_date` attributes:** `date_key` (`YYYYMMDD`), `day`, `month`, `month_name`, `quarter`, `year`, `day_of_week`, and `is_weekend` are all derived deterministically from `full_date`.
- **Surrogate keys:** `fund_key`, `nav_key`, `transaction_key`, `performance_key`, and `aum_key` are SQLite `AUTOINCREMENT` integers.
- **SQL query calculations ([`queries.sql`](queries.sql)):**
  - `avg_nav` (Q2), `yoy_growth_pct` via `LAG()` + `months_covered` (Q3), `share_of_amount_pct` via `SUM() OVER ()` (Q6), latest-snapshot filtering for `fact_aum` (Q1) and `fact_performance` (Q9–Q10).

---

## 8. Data Quality Checks (Live Verified)

| Check | Result | Status |
|---|---|---|
| SQLite `PRAGMA integrity_check` | `[('ok',)]` | **PASS** |
| SQLite `PRAGMA foreign_keys` / `foreign_key_check` | `1` / `0` violations | **PASS** |
| Missing `fund_key` mappings (`nav` / `tx` / `perf` / `aum`) | `0 / 0 / 0 / 0` | **PASS** |
| Missing `date_key` mappings (`nav` / `tx` / `perf` / `aum`) | `0 / 0 / 0 / 0` | **PASS** |
| Duplicate PK / `UNIQUE` / exact transaction rows | `0` across all `6` tables | **PASS** |
| Idempotent re-run (`--snapshot-date 2026-05-29`) | `0` duplicate inserts across all `6` tables | **PASS** |
| Analytical SQL query suite ([`queries.sql`](queries.sql)) | **`10 / 10 PASS`** returning live rows | **PASS** |
| Raw CSV SHA-256 immutability (`16/16` files in `data/raw/`) | `0` mismatches | **PASS** |

---

## 9. Known Data Limitations & Reporting-Date Assumptions

### Reporting-Date Assumption (Explicitly Approved)
- **`data/processed/scheme_performance_cleaned.csv` contains no native reporting date column** (neither for `fact_performance` nor for its scheme-level `aum_crore` feeding `fact_aum`).
- Per user approval, **`2026-05-29`** (`date_key = 20260529`, matching the latest date in `nav_history_cleaned.csv` and `benchmark_indices_cleaned.csv`) was applied during ETL loading into `bluestock_mf.db`. Because this date was **externally approved rather than sourced from the CSV**, treat `fact_performance` and `fact_aum` as a single cross-sectional snapshot.

### Data Limitations & Unresolved Issues
1. **Forward-filled weekends/holidays in `fact_nav`:** `18,320` non-trading calendar rows repeat the prior trading-day NAV. Filter `dim_date.is_weekend = 0` before computing daily return volatility or Sharpe ratios.
2. **Partial-year `2025` in `fact_transactions`:** Covers `2024-01-01` through `2025-05-30` (`12` months in `2024` vs. **`5` months in `2025`**); Query 3 exposes `months_covered` to prevent misreading the `-58.23%` raw YoY drop.
3. **Unresolved geographic `state` labels in `fact_transactions`:** Preserves raw `Noida → Delhi` (`838` rows), `Gurugram → Delhi` (`873` rows), and `Chandigarh → Punjab` (`1,437` rows, Union Territory).
4. **Pending-KYC rows retained:** `2,632` rows carry `kyc_status = 'Pending'` (retained for audit transparency).
5. **Synthetic-data artifacts in `fact_performance`:** `sharpe_ratio` follows `return_3yr_pct / max(std_dev_ann_pct, 1.0)` (`Rf = 0%`), inflating the `3` Liquid funds (`120507`: `7.68`, `120844`: `6.18`, `101208`: `5.14`); `alpha` is strictly positive for all `40/40` schemes; `std_dev_ann_pct` is fixed per category; and `morningstar_rating` contains only `{3, 4, 5}`.
6. **Internal vs. live MFAPI `amfi_code` mismatch (unresolved externally):** `8` of `10` AMCs use consecutive `+1` placeholder `amfi_code` clusters internally (`5/6` prompt codes differ from live MFAPI; see [`reports/mfapi_code_verification_report.md`](reports/mfapi_code_verification_report.md)).
7. **Legacy/duplicate DB file:** An empty earlier database file `data/mutual_fund_analytics.db` (`0` rows) still exists locally; **`data/bluestock_mf.db`** is the authoritative populated database.
