# Mutual Fund Analytics – Day 2 Independent Verification Report

**Audit Date:** `2026-12-23`  
**Project Directory:** `C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`  
**Auditor Posture:** Independent, evidence-based verification against live files, CSV contents, read-only SQLite database (`data/bluestock_mf.db`), live `git ls-remote`, and commit inspection.  
**Side-Effect Disclosure:** Running the requested ETL idempotency test (`python scripts/load_star_schema.py --snapshot-date 2026-05-29`) did **not** modify any database rows or CSVs, but refreshed the header/timestamp of `reports/final_database_loading_report.md` (`20:30:29` → `20:40:00`, revealing stale committed header text inside `c5bc264`). No other project files were modified, deleted, or overwritten; nothing was committed or pushed.

---

## 1. Executive Summary

All technical data-cleaning, schema, database-loading, and SQL-query deliverables **passed independent verification** (`10/10` cleaned CSVs, `6/6` DB tables with `98,826` rows, `0` FK/PK/duplicate/orphan errors, `10/10` live SQL queries `PASS`). However, **GitHub delivery is incomplete** because:
1. Authoritative root **`data_dictionary.md`** was **not committed** in `c5bc264` (only the stale pre-load draft `reports/data_dictionary.md` was committed).
2. Committed **`reports/final_database_loading_report.md`** in `c5bc264` carried a stale header (`SAFE PARTIAL LOAD` / `NONE`) even though all `6/6` tables were already loaded with `2026-05-29`.
3. Earlier commit **`d43b5e6`** (`Add cleaned NAV and transaction datasets`) committed **`2` processed CSVs** (`data/processed/investor_transactions_cleaned.csv` and `data/processed/nav_history_cleaned.csv`) contradicting `.gitignore` (`data/processed/*.csv`).
4. Local untracked legacy empty DB **`data/mutual_fund_analytics.db`** (`0` rows) remains in `data/`.

---

## 2. Task-by-Task Verification Status

| Task | Description | Status | Key Independent Evidence |
|---:|---|---|---|
| **1** | NAV Data Cleaning | **PASS** | `46,000 → 64,320` rows; ISO `YYYY-MM-DD`; sorted `(amfi_code, date)`; `0` dups, `0` nulls, `0` `nav <= 0`; continuous 1-day grid (`0` bad schemes); `46,000/46,000` raw parity (`max |diff| = 0.0`); Fri/Sat/Sun ffill spot-check (`119551`: `55.3692`×3); raw SHA-256 unchanged (`D0E6CAF7...`). |
| **2** | Investor Transaction Cleaning | **PASS** | `32,778 → 32,778` rows; `transaction_type` strictly `{SIP: 19716, Lumpsum: 8095, Redemption: 4967}`; `amount_inr` `400–597,498` (`0` `<= 0`); ISO `YYYY-MM-DD` (`0` invalid); `kyc_status` `{Verified: 30146, Pending: 2632}`; `0` nulls, `0` exact dups; `raw.equals(clean) == True`; raw SHA-256 unchanged (`BF7327D3...`). |
| **3** | Scheme Performance Cleaning | **PASS** | `40 → 40` rows (`19` cols); `0` non-numeric across all 13 numeric cols; `0` nulls, `0` dups, `0` dup `amfi_code`; `expense_ratio_pct` `0.55%–1.64%` (`0` outside `[0.1%, 2.5%]`); `3` Liquid schemes (`120507`, `120844`, `101208`) flagged for Sharpe `> 3`; **`0` date columns added**; raw SHA-256 unchanged (`87088B49...`). |
| **4** | SQLite Star Schema (`schema.sql`) | **PASS** | All `6` tables exist and match live `data/bluestock_mf.db` (`table_info` identical on `6/6` tables); PKs, FKs (`2` per fact table), `UNIQUE` constraints (`amfi_code`, `full_date`, and `(fund_key, date_key)` on `fact_nav`/`fact_performance`/`fact_aum`), and `8` explicit FK indexes verified. |
| **5** | SQLite DB Loading & `bluestock_mf.db` | **PASS** | AST check confirms `create_engine()`, `read_csv()`, `.to_sql()` with **`if_exists='append'` only** (`0` `'replace'` calls). Re-run skipped `6/6` tables (`0` duplicates inserted). Exact counts match all `6` tables. `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`, `0` orphans, `0` dups, `0` CHECK violations. Snapshot `2026-05-29` (`20260529`) is **not** native to `scheme_performance_cleaned.csv`, but is backed by **explicit user approval** recorded in session (`2026-12-23T20:29:08+05:30`) and matches max NAV/benchmark date. |
| **6** | Analytical SQL Queries (`queries.sql`) | **PASS** | Exactly **`10`** SQL statements; **`10/10`** execute cleanly read-only against `data/bluestock_mf.db` returning real rows. `Q3` exposes `months_covered` (`2024`: `12`, `2025`: `5`) so raw `-58.23%` YoY is not misleading; `Q2` notes weekend ffill; `Q4` notes raw `state` anomalies; `Q10` notes `Rf=0%` Liquid Sharpe artifact. |
| **7** | Data Dictionary | **PARTIALLY COMPLETED** | Local root `data_dictionary.md` (`19,493` B) accurately documents **`53/53`** columns, `bluestock_mf.db`, `2026-05-29`, cleaning rules, and limitations — **BUT it is uncommitted (`??`)**. Committed `reports/data_dictionary.md` (`15,780` B) is stale (references empty `data/mutual_fund_analytics.db`, omits `bluestock_mf.db` & `2026-05-29`). |
| **8** | Cleaned CSV Deliverables (`10/10`) | **PASS** | All `10/10` original datasets have matching `*_cleaned.csv` files in `data/processed/` (`cols_eq=True`). Supporting files (`axis_large_cap_nav_clean.csv`, `scheme_code_crosswalk.csv`) are properly excluded from the 10-dataset count. |
| **9** | Git & GitHub | **FAIL** | Remote `origin/main` live SHA matches `c5bc2642d2fc391145f43d58179fd18fea5506bc` with exact message `Day 2: Cleaned data + SQLite DB loaded`, **HOWEVER**: (1) root `data_dictionary.md` is missing from `c5bc264`, (2) working tree is NOT clean (`M reports/final_database_loading_report.md`, `?? data_dictionary.md`, `?? data/mutual_fund_analytics.db`), (3) `c5bc264` captured stale header text in `reports/final_database_loading_report.md`, and (4) `d43b5e6` tracks 2 git-ignored processed CSVs. |

---

## 3. Actual Database Row Counts & Integrity (`data/bluestock_mf.db`)

| Table | Expected | Actual | `schema.sql` Match? | Orphans (`fund` / `date`) | Duplicate PK/Keys |
|---|---:|---:|---|---|---:|
| `dim_fund` | `40` | **`40`** | `True` | — | `0` |
| `dim_date` | `1,608` | **`1,608`** | `True` | — | `0` |
| `fact_nav` | `64,320` | **`64,320`** | `True` | `0 / 0` | `0` |
| `fact_transactions` | `32,778` | **`32,778`** | `True` | `0 / 0` | `0` *(exact)* |
| `fact_performance` | `40` | **`40`** | `True` | `0 / 0` | `0` |
| `fact_aum` | `40` | **`40`** | `True` | `0 / 0` | `0` |

- **`PRAGMA integrity_check`:** `[('ok',)]` · **`PRAGMA foreign_key_check`:** `[]` · **Explicit FK indexes:** `8`
- **CHECK violations:** `fact_nav <= 0`: `0` · `fact_tx <= 0`: `0` · `fact_aum < 0`: `0`
- **Snapshot `date_key`:** `fact_performance = [(20260529,)]`, `fact_aum = [(20260529,)]` *(approved snapshot `2026-05-29`; source CSV has `[]` date columns)*.
- **Loader `if_exists` AST check:** `[(434, "'append'"), (452, "'append'"), (479, "'append'"), (511, "'append'"), (546, "'append'"), (567, "'append'")]` — zero `'replace'` calls.

---

## 4. CSV Verification Results (`10 / 10` Originals + `2` Excluded Supporting)

| # | Original Filename (`data/raw/`) | Orig Rows | Cleaned Filename (`data/processed/`) | Clean Rows | Exists? | Cols Match? | Status |
|---:|---|---:|---|---:|---|---|---|
| 1 | `1788499983024-b042c300-01_fund_master.csv` | `40` | `fund_master_cleaned.csv` | `40` | `True` | `True` | **PASS** |
| 2 | `1788499983331-4389156d-02_nav_history.csv` | `46,000` | `nav_history_cleaned.csv` | `64,320` | `True` | `True` | **PASS** |
| 3 | `1788499984134-b0cbf625-03_aum_by_fund_house.csv` | `90` | `aum_by_fund_house_cleaned.csv` | `90` | `True` | `True` | **PASS** |
| 4 | `1788499984405-d702a6c6-04_monthly_sip_inflows.csv` | `48` | `monthly_sip_inflows_cleaned.csv` | `48` | `True` | `True` | **PASS** |
| 5 | `1788499984721-4b860901-05_category_inflows.csv` | `144` | `category_inflows_cleaned.csv` | `144` | `True` | `True` | **PASS** |
| 6 | `1788499985036-da4a0c4a-06_industry_folio_count.csv` | `21` | `industry_folio_count_cleaned.csv` | `21` | `True` | `True` | **PASS** |
| 7 | `1788499985420-bb134abf-07_scheme_performance.csv` | `40` | `scheme_performance_cleaned.csv` | `40` | `True` | `True` | **PASS** |
| 8 | `1788499980509-304c1255-08_investor_transactions (1).csv` | `32,778` | `investor_transactions_cleaned.csv` | `32,778` | `True` | `True` | **PASS** |
| 9 | `1788499982117-e3d6ab98-09_portfolio_holdings.csv` | `322` | `portfolio_holdings_cleaned.csv` | `322` | `True` | `True` | **PASS** |
| 10 | `1788499982615-f9647ab2-10_benchmark_indices.csv` | `8,050` | `benchmark_indices_cleaned.csv` | `8,050` | `True` | `True` | **PASS** |

*Excluded supporting files:* `axis_large_cap_nav_clean.csv`, `scheme_code_crosswalk.csv`.

---

## 5. SQL Query Execution Results (`queries.sql` — `10 / 10 PASS`)

| # | Query | Status | Cols | Rows | Sample Live Row |
|---:|---|---|---:|---:|---|
| 1 | Top 5 Funds by AUM | **PASS** | `6` | `5` | `('2026-05-29', 148568, 'Mirae Asset Emerging Bluechip Fund - Regular - Growth', 'Mirae Asset MF', 'Large & Mid Cap', 49046.0)` |
| 2 | Average NAV per Month | **PASS** | `5` | `53` | `(2022, 1, 'January', 1160, 207.0465)` |
| 3 | SIP Year-over-Year Growth | **PASS** | `6` | `2` | `(2024, 12, 13958, 153233052.0, None, None)` |
| 4 | Transactions by State | **PASS** | `4` | `12` | `('Punjab', 2965, 315780459.0, 106502.68)` |
| 5 | Funds with Expense Ratio `< 1%` | **PASS** | `6` | `14` | `(118636, 'Nippon India Gilt Securities Fund - Regular - Growth', 'Nippon India MF', 'Gilt', 'Regular', 0.55)` |
| 6 | Transaction Distribution by Type | **PASS** | `4` | `3` | `('Lumpsum', 8095, 2059821448.0, 58.49)` |
| 7 | Top 10 Funds by SIP Investment | **PASS** | `6` | `10` | `(125498, 'HDFC Mid-Cap Opportunities Fund - Direct - Growth', 'HDFC Mutual Fund', 'Mid Cap', 540, 6318042.0)` |
| 8 | Monthly Transaction Amount | **PASS** | `5` | `17` | `(2024, 1, 'January', 1949, 217648305.0)` |
| 9 | Fund Performance vs. Benchmark | **PASS** | `6` | `40` | `(119598, 'SBI Small Cap Fund - Regular Plan - Growth', 'Small Cap', 23.39, 22.16, 1.23)` |
| 10 | Fund Risk and Return Analysis | **PASS** | `8` | `40` | `(120507, 'ICICI Pru Liquid Fund - Regular - Growth', 'Liquid', 0.26, 7.68, 10.37, 0.5, -2.62)` |

---

## 6. Data Dictionary Verification
- **Local `data_dictionary.md`:** `19,493` B · `53/53` live DB columns documented (`missing_cols = []`) · references `bluestock_mf.db` & `2026-05-29` accurately — **NOT committed in Git**.
- **Committed `reports/data_dictionary.md`:** `15,780` B · `53/53` columns documented, **but stale** (`mentions_bluestock = False`, `mentions_2026_05_29 = False`, describes empty `data/mutual_fund_analytics.db`).

---

## 7. Git Commit & Push Verification
- **Repository:** `https://github.com/rakesh-rakhi02/Mutual-Fund-Analytics.git`
- **Branch:** `main` tracking `origin/main`
- **Latest commit ID (local & live `git ls-remote origin main`):** `c5bc2642d2fc391145f43d58179fd18fea5506bc` (`c5bc264`)
- **Commit message:** `Day 2: Cleaned data + SQLite DB loaded` *(exact match)*
- **Pushed to GitHub:** **Yes** (`origin/main` == `HEAD`)
- **Committed files in `c5bc264`:** `29` files (`data/bluestock_mf.db`, `schema.sql`, `queries.sql`, all scripts & reports) — **MISSING `data_dictionary.md`**.
- **Working tree clean?:** **NO** (`M reports/final_database_loading_report.md`, `?? data_dictionary.md`, `?? data/mutual_fund_analytics.db`, plus this new report `?? reports/day2_independent_verification_report.md`).
- **Policy issue in earlier commit `d43b5e6`:** `git ls-files "*.csv"` returned **`2` tracked processed CSVs** (`data/processed/investor_transactions_cleaned.csv`, `data/processed/nav_history_cleaned.csv`) contradicting `.gitignore`.

---

## 8. Missing / Incorrect Deliverables & Data-Quality Issues
1. **Uncommitted authoritative `data_dictionary.md`** (committed `reports/data_dictionary.md` is stale).
2. **Stale header in committed `reports/final_database_loading_report.md`** (`SAFE PARTIAL LOAD` / `NONE` instead of `FULL LOAD` / `2026-05-29` — already refreshed locally by our idempotency check).
3. **`2` processed CSVs tracked in Git (`d43b5e6`)** violating `data/processed/*.csv` ignore rule.
4. **Legacy empty `data/mutual_fund_analytics.db`** (`0` rows) sitting untracked in `data/`.
5. **Known analytical data-quality caveats (preserved transparently):** `18,320` forward-filled weekend/holiday rows in `fact_nav`; partial-year `2025` (`5` mo vs `12` mo `2024`) in `fact_transactions`; raw `state` geo anomalies (`Noida/Gurugram → Delhi`, `Chandigarh → Punjab` UT); `2,632` Pending-KYC rows; `Rf=0%` Liquid Sharpe/Sortino artifact (`120507`, `120844`, `101208`); consecutive `+1` placeholder internal `amfi_code` clusters; `12` expected `2022` SIP YoY `NaN`s.

---

## 9. Exact Actions Needed to Fix Failed Checks (User-Approved Follow-Up)
```powershell
# 1. Stage & commit missing authoritative data_dictionary.md, refreshed loading report, and this verification report
git add data_dictionary.md reports/final_database_loading_report.md reports/day2_independent_verification_report.md
git commit -m "Add root data_dictionary.md and sync final loading report"

# 2. (Recommended) Untrack the 2 git-ignored processed CSVs without deleting local copies
git rm --cached data/processed/investor_transactions_cleaned.csv data/processed/nav_history_cleaned.csv
git commit -m "Untrack processed CSV datasets ignored by .gitignore"

# 3. Push fixes
git push origin main

# 4. Optional local cleanup: remove obsolete empty DB (never commit it)
Remove-Item -LiteralPath "data\mutual_fund_analytics.db"
```

---

## Final Scorecard

```text
TOTAL TASKS: 7/8
COMPLETION PERCENTAGE: 87.5%
DELIVERABLES: 4/5
DATABASE TABLES: 6/6
SQL QUERIES: 10/10
GIT STATUS: FAIL

FINAL VERDICT: PARTIALLY COMPLETED
```
*(Note: Once `data_dictionary.md` and the refreshed `reports/final_database_loading_report.md` are committed/pushed, and `data/mutual_fund_analytics.db` + the 2 tracked processed CSVs are cleaned up, all checks become `8/8`, `5/5`, `100%`, `GIT STATUS: PASS`, and `FULLY COMPLETED`.)*
