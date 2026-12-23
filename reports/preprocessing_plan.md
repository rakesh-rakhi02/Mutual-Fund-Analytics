# Phase 1 – Data Cleaning & Preprocessing Plan

**Project:** Mutual Fund Analytics  
**Status:** Planning Document — **Reviewed & Corrected (Ready for Implementation)** *(NO CSV files have been cleaned or modified yet)*  
**Raw Input:** `data/raw/` *(strictly read-only; immutable)*  
**Reference / Mapping Config (Git-tracked):** `config/` *(for `scheme_code_crosswalk.csv`, `benchmark_mapping.csv`, and `raw_sha256_manifest.json` — NOT cleaned datasets)*
**Planned Cleaned Output (Git-ignored):** `data/processed/` *(exclusively for cleaned datasets; currently holds `.gitkeep`, `axis_large_cap_nav_clean.csv`, and local `scheme_code_crosswalk.csv` `6 × 24` pending promotion to `config/`)*
**Last Reviewed:** 2026-12-21 *(Final 15-Point Pre-Implementation Validation Completed)*

---

## 1. Non-Negotiable Engineering Rules
1. **Raw Immutability:** Never modify, overwrite, or delete any file in `data/raw/`.
2. **Isolated Outputs:** Save all cleaned datasets, crosswalk tables, and derived features exclusively inside `data/processed/` (already git-ignored via `data/processed/*.csv`).
3. **Preserve Records:** Never delete rows solely because they are statistical outliers or unusual business records — add boolean **flag columns** (e.g., `is_outlier_3iqr`, `is_pending_kyc`) instead of silently dropping data.
4. **No Fabrication:** Never impute missing historical values with zeros/means where no baseline exists (e.g., 2022 SIP YoY growth stays `NaN`).
5. **No Silent Code Rewriting:** Keep original `amfi_code` values intact in every internal table. Store live MFAPI mappings in a separate, **Git-tracked** crosswalk table (`config/scheme_code_crosswalk.csv`).
6. **Classify Every Finding:** Explicitly distinguish **genuine data errors** (fix/flag in processed copy) from **synthetic-data characteristics** (document as analytical limitations — do not "repair" them to look real).

### Error Classification Quick Reference
| Issue | Type | Planned Handling |
|---|---|---|
| Axis live NAV `2013-04-07` (Sunday) `nav = 0.0` | **Genuine upstream data error** | Keep raw verbatim; exclude only in `axis_large_cap_nav_clean.csv` (already built) |
| `Noida → Delhi` (838 rows), `Gurugram → Delhi` (873 rows), `Chandigarh → Punjab` (1,437 rows) | **Genuine geographic mapping / UT classification issues** | Keep raw `state` untouched; add `state_standardized` (`Noida → Uttar Pradesh`, `Gurugram → Haryana`, `Chandigarh → Chandigarh` [Union Territory]) + `geo_corrected` flag |
| `amfi_code` collisions between assignment CSVs and live MFAPI | **Synthetic/placeholder ID mismatch** | Preserve internal `amfi_code` for internal joins; create separate `scheme_code_crosswalk.csv` for live API joins |
| `monthly_sip_inflows.yoy_growth_pct` 12 `NaN`s (`2022-01`..`2022-12`) | **Expected boundary condition** | Preserve as `NaN` (no 2021 baseline); add `yoy_available` flag |
| `monthly_sip_inflows.new_sip_accounts_lakh` (`2025-04 = 46.0`) | **Extreme outlier (unexplained spike)** | Preserve raw value; add `is_new_sip_outlier` flag |
| `aum_by_fund_house` (`3m/6m/9m`) & `industry_folio_count` (`1m/2m/3m`) irregular dates | **Reporting cadence limitation** | Do not interpolate missing months; compute `months_gap` & normalized monthly rates |
| `industry_folio_count` fixed `70/14/6/10%` shares | **Synthetic-data characteristic** | Preserve raw; document caveat in metadata/report |
| `portfolio_holdings` `weight_pct` vs `market_value_cr` (`r = 0.0585`) | **Synthetic-data inconsistency** | Preserve both columns; add warning metadata; never compute implied AUM from their ratio |
| `benchmark_indices` near-zero correlations (`|r| <= 0.051`), no holiday gaps | **Synthetic-data characteristic** | Preserve raw; do not extrapolate synthetic beta/correlation to live markets |
| `scheme_performance` `sharpe_ratio` (`Rf=0%`, std floored at `1.0`), `40/40` positive alpha, fixed category `std_dev` | **Synthetic-data characteristic** | Preserve raw columns; add clearly labeled `*_recomputed` columns only if needed downstream |

---

## 2. Cross-Dataset Schema, Keys & Relationships

```mermaid
erDiagram
    FUND_MASTER ||--o{ NAV_HISTORY : "amfi_code (40/40 match)"
    FUND_MASTER ||--o{ INVESTOR_TRANSACTIONS : "amfi_code (40/40 match)"
    FUND_MASTER ||--o{ PORTFOLIO_HOLDINGS : "amfi_code (34/34 Equity)"
    FUND_MASTER ||--|| SCHEME_PERFORMANCE : "amfi_code (40/40 match)"
    FUND_MASTER }o--o{ AUM_BY_FUND_HOUSE : "fund_house (10/10 exact)"
    FUND_MASTER }o--o| BENCHMARK_INDICES : "via benchmark crosswalk (7/10)"
```

### Cross-Table Standardization Findings (Inspected Live)
- **Whitespace / Case:** `0` leading/trailing whitespace issues detected across all string columns in all 10 CSVs.
- **`fund_house` consistency:** All `10` strings match identically across `fund_master`, `scheme_performance`, and `aum_by_fund_house` — add optional `fund_house_full` only when joining to live MFAPI (`ICICI Prudential Mutual Fund`, `Nippon India Mutual Fund`, `Kotak Mahindra Mutual Fund`, `Aditya Birla Sun Life Mutual Fund`).
- **`category` / `sub_category` naming mismatch:**
  - `fund_master.sub_category` and `scheme_performance.category` share identical 12 labels (incl. `Value`, `Index`, `Index/ETF`).
  - `category_inflows.category` uses `Value/Contra` (vs. `Value`), plus `Hybrid` and `Sectoral/Thematic` (absent from `fund_master`), and lacks `Index` / `Index/ETF`.
  - **Action:** Create a canonical `sub_category_std` + `asset_class_std` mapping without renaming raw values.
- **`benchmark` naming mismatch:**
  - `fund_master.benchmark` has `10` full names (e.g., `NIFTY 50 TRI`, `BSE 250 SmallCap TRI`, `CRISIL Liquid Fund AI Index`).
  - `benchmark_indices.index_name` has `7` short keys (`NIFTY50`, `NIFTY100`, `NIFTY_MIDCAP150`, `BSE_SMALLCAP`, `NIFTY500`, `CRISIL_LIQUID`, `CRISIL_GILT`).
  - **3 benchmarks absent** from `benchmark_indices`: `NIFTY Large Midcap 250 TRI`, `NIFTY Midcap 50 TRI`, `CRISIL Short Term Bond Index`.
  - **Action:** Build **Git-tracked** `config/benchmark_mapping.csv` explicitly documenting mapped (`7`) vs. unmapped (`3`) benchmarks:
  | `fund_master.benchmark` | `benchmark_indices.index_name` | Status |
  |---|---|---|
  | `NIFTY 50 TRI` | `NIFTY50` | Mapped |
  | `NIFTY 100 TRI` | `NIFTY100` | Mapped |
  | `NIFTY 500 TRI` | `NIFTY500` | Mapped |
  | `NIFTY Midcap 150 TRI` | `NIFTY_MIDCAP150` | Mapped |
  | `BSE 250 SmallCap TRI` | `BSE_SMALLCAP` | Mapped |
  | `CRISIL Liquid Fund AI Index` | `CRISIL_LIQUID` | Mapped |
  | `CRISIL Dynamic Gilt Index` | `CRISIL_GILT` | Mapped |
  | `NIFTY Large Midcap 250 TRI` | *(none)* | Unmapped — absent in `benchmark_indices` |
  | `NIFTY Midcap 50 TRI` | *(none)* | Unmapped — absent in `benchmark_indices` |
  | `CRISIL Short Term Bond Index` | *(none)* | Unmapped — absent in `benchmark_indices` |

---

## 3. Dataset-by-Dataset Preprocessing Plan

### 1. Fund Master (`1788499983024-b042c300-01_fund_master.csv`)
- **Shape:** `(40, 15)` | **PK:** `amfi_code` (`40/40` unique)
- **Cleaning Operations:** Parse `launch_date` (`YYYY-MM-DD` `str → datetime64`); trim/verify string enums; **never overwrite or modify raw `amfi_code`**. Add `fund_house_full` and a separate nullable `mfapi_verified_code` reference column (via crosswalk) strictly for live lookups only.
- **Missing / Duplicates:** `0` missing, `0` duplicates — add assertion checks.
- **Numeric / Invalid / Outliers:** Confirm `expense_ratio_pct` ∈ `(0, 5]`, `exit_load_pct >= 0`, `min_sip_amount > 0`, `min_lumpsum_amount > 0`.
- **Standardization:** Align `plan` (`Regular`, `Direct`), `category` (`Equity`, `Debt`), `risk_category` (`Low`..`Very High`), and keep `sebi_category_code` (`9` codes; note `DC02`, `EC04`, `EI01` map to multiple sub-categories).
- **Known Anomalies:** 8 of 10 AMCs use consecutive `+1` placeholder `amfi_code` blocks (root cause of live MFAPI collisions; `118632` labeled `Regular` internally vs. `Direct` live on MFAPI).

### 2. NAV History (`1788499983331-4389156d-02_nav_history.csv`)
- **Shape:** `(46,000, 3)` | **PK:** `(amfi_code, date)` (`40` schemes × `1,150` dates, `2022-01-03` to `2026-05-29`)
- **Cleaning Operations:** Parse `date` (`str → datetime64`); enforce `nav` as `float64`; sort by `(amfi_code, date)`. Optional derived columns: `daily_return_pct`, `drawdown_pct`.
- **Missing / Duplicates:** `0` missing, `0` duplicate rows, `0` duplicate `(amfi_code, date)` pairs — enforce uniqueness assertion.
- **Numeric / Invalid / Outliers:** Assert `nav > 0`; verify `0` weekend rows (`Sat/Sun`). Note high NAV of Kotak Liquid (`120844`: `₹3,180.63`–`₹4,268.55`) is **valid** (not an error — cumulative Liquid fund NAV).
- **FK:** `amfi_code → fund_master.amfi_code` (`40/40` match).
- **Known Anomalies:** Placeholder internal AMFI codes (never mix directly with live MFAPI `*_nav.csv` files without crosswalk). Note: separate live Axis CSV (`data/raw/axis_large_cap_nav.csv`, code `120465`) has `1` upstream Sunday `2013-04-07` `nav = 0.0` anomaly — handled separately in `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows).

### 3. Investor Transactions (`1788499980509-304c1255-08_investor_transactions (1).csv`)
- **Shape:** `(32,778, 13)` | **PK:** None (composite check on `(investor_id, transaction_date, amfi_code, transaction_type, amount_inr)` has `0` duplicates — add surrogate `txn_id` in processed copy).
- **Cleaning Operations:** Parse `transaction_date` (`str → datetime64`, `2024-01-01` to `2025-05-30`); add `year_month`, `year`, `flow_group` (`Purchase` = `SIP + Lumpsum`, `Redemption` = `Redemption`), and `is_partial_year_2025` flag.
- **Missing / Duplicates:** `0` missing, `0` exact duplicates, `0` near-duplicates.
- **Numeric / Invalid / Outliers:** Assert `amount_inr > 0`, `annual_income_lakh > 0`. Do **NOT** delete `1,063` SIP rows above SIP `3×IQR` fence (`₹47,866.75`, max `₹59,998`) — add `is_sip_3iqr_outlier` flag. Keep `2,632` `kyc_status == 'Pending'` rows (`₹28.74 Cr`, incl. `378` Redemptions) with `is_pending_kyc` flag.
- **Standardization (Preserve Raw `state`):** Keep the original `state` column completely untouched. Add `state_standardized`, `is_union_territory`, `geo_corrected`, and `geo_note`:
  - `Noida` (`838` rows, raw `Delhi`) → `state_standardized = 'Uttar Pradesh'` (`geo_corrected = True`).
  - `Gurugram` (`873` rows raw `Delhi`, `1,253` rows already `Haryana`) → `state_standardized = 'Haryana'` (`geo_corrected = True` for the `873` Delhi rows).
  - **`Chandigarh` (`1,437` rows, raw `Punjab`) → `state_standardized = 'Chandigarh'`** (`is_union_territory = True`, `geo_corrected = True`, treated as a **Union Territory**, NOT Punjab).
- **FK:** `amfi_code → fund_master.amfi_code` (`40/40` match). Check demographic invariance per `investor_id` (already `0` inconsistencies).

### 4. Portfolio Holdings (`1788499982117-e3d6ab98-09_portfolio_holdings.csv`)
- **Shape:** `(322, 8)` | **PK:** `(amfi_code, stock_symbol, portfolio_date)` (`34` Equity schemes, `30` stocks, `14` sectors, snapshot `2025-12-31`). **No `investor_id` column.**
- **Cleaning Operations:** Parse `portfolio_date` (`str → datetime64`); sort by `(amfi_code, -weight_pct)`.
- **Missing / Duplicates:** `0` missing, `0` exact or composite duplicates.
- **Numeric / Invalid / Outliers:** Assert `weight_pct > 0`, `market_value_cr > 0`, `current_price_inr > 0`, per-scheme weight sum ∈ `[99.5, 100.5]` (actual `99.98%`–`100.02%`). Add **`is_high_single_stock_weight_gt10`** (`149 / 322` rows across all `34` Equity schemes) strictly as an **analytical concentration indicator** — **do NOT automatically label it a regulatory violation** (actual SEBI caps vary by scheme type and passive/drift rules).
- **FK:** `amfi_code → fund_master.amfi_code` (`34/34` Equity match; `6` Debt funds intentionally absent because they hold fixed-income instruments).
- **Known Anomalies (Synthetic Inconsistency):** `weight_pct` and `market_value_cr` are **not proportional** (avg within-scheme Pearson `r = 0.0585`; pooled `r = 0.0495`; avg CV of implied AUM `0.7995`). Do **NOT** rescale either column to force proportionality — add `data_caveat` documentation and prohibit implied-AUM calculations.

### 5. Benchmark Indices (`1788499982615-f9647ab2-10_benchmark_indices.csv`)
- **Shape:** `(8,050, 3)` | **PK:** `(index_name, date)` (`7` indices × `1,150` dates, `2022-01-03` to `2026-05-29`).
- **Cleaning Operations:** Parse `date` (`str → datetime64`); sort by `(index_name, date)`; compute optional derived columns (`daily_return_pct`, `cum_return_pct`, `drawdown_pct`).
- **Missing / Duplicates:** `0` missing, `0` duplicate `(index_name, date)`, `0` weekend rows.
- **Numeric / Invalid / Outliers:** Assert `close_value > 0` and flag any `|daily_return| > 10%` (currently `0`).
- **Standardization:** Map `index_name` to `fund_master.benchmark` via `benchmark_mapping.csv` (`3` fund-master benchmarks have no series here).
- **Known Anomalies (Synthetic):** All pairwise daily return correlations near zero (`-0.051` to `+0.040`, even `NIFTY50` vs `NIFTY100` = `-0.051`), and `0` Indian market holidays missing. Flag as synthetic random-walk series.

### 6. Scheme Performance (`1788499985420-bb134abf-07_scheme_performance.csv`)
- **Shape:** `(40, 19)` | **PK:** `amfi_code` (`40/40` unique)
- **Cleaning Operations:** Keep raw metrics intact; rename/alias `category → sub_category` only in a merged analytics view (keep raw column in cleaned CSV); join `asset_class` (`Equity`/`Debt`) from `fund_master`.
- **Missing / Duplicates:** `0` missing, `0` duplicates.
- **Numeric / Invalid / Outliers:** Assert `expense_ratio_pct` ∈ `(0, 5]` (actual `0.55`–`1.64`), `aum_crore > 0`, `morningstar_rating` ∈ `{1..5}` (actual values only `{3, 4, 5}` — note absence of 1–2 star funds), `max_drawdown_pct <= 0`.
- **FK:** `amfi_code → fund_master.amfi_code` (`40/40` match; `0` mismatches on `expense_ratio_pct` or `risk_grade`).
- **Known Anomalies (Synthetic):**
  - `sharpe_ratio` = `return_3yr_pct / max(std_dev_ann_pct, 1.0)` (`Rf = 0%`) — inflates Liquid funds (`5.14`–`7.68`). Do **not** overwrite; if needed in modeling, add `sharpe_recomputed_rf6` with explicitly stated `Rf = 6%`.
  - `40/40` schemes beat `benchmark_3yr_pct` (`alpha = +0.51%` to `+1.98%`).
  - `std_dev_ann_pct` is hardcoded per sub-category.
  - Pooled `expense_ratio_pct` vs `return_3yr_pct` (`r = +0.515`) is confounded by Debt vs Equity (`Equity-only r = +0.123`).

### 7. AUM by Fund House (`1788499984134-b0cbf625-03_aum_by_fund_house.csv`)
- **Shape:** `(90, 5)` | **PK:** `(fund_house, date)` (`10` AMCs × `9` irregular snapshots, `2022-03-31` to `2025-12-31`).
- **Cleaning Operations:** Parse `date` (`str → datetime64`); sort by `(fund_house, date)`; add `months_gap` (`3`, `6`, or `9`), `period_pct_chg`, `avg_monthly_rate_pct`, `market_share_pct` (within same comparable `date`), and `is_flat_or_decline` flag. Do **NOT** interpolate missing months.
- **Missing / Duplicates:** `0` missing, `0` duplicates.
- **Numeric / Invalid / Outliers:** Assert `aum_lakh_crore > 0`, `aum_crore > 0`, `|aum_lakh_crore * 100000 - aum_crore| <= 1` (`0` mismatches).
- **FK:** `fund_house → fund_master.fund_house` (`10/10` exact match).
- **Known Anomalies:** Irregular cadence (`3m`/`6m`/`9m` — NOT monthly); `num_schemes` constant across all 9 snapshots for all 10 AMCs; 3 small declines (`Axis -4.0%`, `ABSL -3.5%`, `Nippon -1.8%`) and `SBI` flat `0.0%` (`2025-03` → `2025-12`).

### 8. Monthly SIP Inflows (`1788499984405-d702a6c6-04_monthly_sip_inflows.csv`)
- **Shape:** `(48, 6)` | **PK:** `month` (`2022-01` to `2025-12`, complete consecutive grid).
- **Cleaning Operations:** Parse `month` (`YYYY-MM → month_start_date` `datetime64`); compute `mom_growth_pct`, `avg_inflow_per_active_inr`, `yoy_available` boolean flag (`False` for 2022, `True` for 2023–2025), `is_new_sip_outlier`, and `is_sip_aum_jump`.
- **Missing / Duplicates:** Preserve **12 `NaN`s in `yoy_growth_pct` (`2022-01`..`2022-12`)** — NEVER fill with `0`. `0` duplicate months.
- **Numeric / Invalid / Outliers:** Assert `sip_inflow_crore > 0`, `active_sip_accounts_crore > 0`, `new_sip_accounts_lakh > 0`, `sip_aum_lakh_crore > 0`. Flag **`2025-04 new_sip_accounts_lakh = 46.0`** (3×IQR fence `6.41–11.92`) and **`2025-01 sip_aum_lakh_crore +34.02%` MoM jump** (`9.70 → 13.00 L Cr`) without altering raw values.

### 9. Category Inflows (`1788499984721-4b860901-05_category_inflows.csv`)
- **Shape:** `(144, 3)` | **PK:** `(month, category)` (`12` categories × `12` months: `2024-04` to `2025-03`, FY 2024–25).
- **Cleaning Operations:** Parse `month` (`YYYY-MM → month_start_date` `datetime64`); sort by `(category, month)`; compute `mom_growth_pct` per category, `share_of_month_pct`, and `broad_asset_group` (`Equity` / `Debt` / `Hybrid`, clearly tagged as derived SEBI grouping). Do **NOT** compute or fill YoY growth (`0/144` baseline exists).
- **Missing / Duplicates:** `0` missing, `0` duplicate `(month, category)`.
- **Numeric / Invalid / Outliers:** Note negative `net_inflow_crore` would represent valid outflows (currently `0` negative, `0` zero). Flag `6` legitimate `|MoM| > 25%` swings (`is_large_mom_swing`).
- **Standardization:** Map `Value/Contra` explicitly when comparing against `fund_master.sub_category` (`Value`).

### 10. Industry Folio Count (`1788499985036-da4a0c4a-06_industry_folio_count.csv`)
- **Shape:** `(21, 6)` | **PK:** `month` (`2022-01` to `2025-12`, irregular `1m/2m/3m` cadence — `27` months absent).
- **Cleaning Operations:** Parse `month` (`YYYY-MM → month_start_date` `datetime64`); add `months_gap`, `period_pct_chg`, `avg_monthly_rate_pct`, **exact calendar-matched `exact_yoy_pct`** (`t` vs `t - 12m` ONLY), and `segment_sum_diff_cr`. Optionally export a tidy long-format companion table (`industry_folio_long_clean.csv`) for BI/SQL charting. Do **NOT** interpolate missing months.
  - **Verified Exact YoY Availability (recalculated directly from original CSV, `n = 21`):**
    - **Valid YoY (`13 / 21`):** `2023-01`, `2023-04`, `2023-07`, `2023-10`, `2024-01`, `2024-04`, `2024-07`, `2024-10`, `2025-01`, `2025-04`, `2025-07`, `2025-10`, `2025-12`
    - **Unavailable YoY (`8 / 21`, preserved as `NaN`):** `2022-01`, `2022-04`, `2022-07`, `2022-10`, `2024-12`, `2025-03`, `2025-08`, `2025-09`
- **Missing / Duplicates:** `0` missing, `0` duplicates.
- **Numeric / Invalid / Outliers:** Assert all 5 folio columns `> 0` and `|sum(segments) - total| <= 0.02 Cr` (actual `±0.01 Cr` rounding). Flag `2022-07` decline (`-0.43%`).
- **Known Anomalies (Synthetic):** Constant segment proportions (`~70%` Equity, `~14%` Debt, `~6%` Hybrid, `~10%` Others) across all 21 snapshots.

---

## 4. Live MFAPI NAV Data Note (Outside Original 10)
The 6 live MFAPI CSVs in `data/raw/` remain untouched and separate from internal assignment tables:
- **Scheme-code crosswalk (`config/scheme_code_crosswalk.csv`, Git-tracked):** Explicitly map internal assignment codes (`125497`, `119551`, `120503`, `118632`, `119092`, `120841`) to verified live MFAPI codes (`119018`, `119598`, `120586`, `118632`, `120465`, `120152`) with ISINs and plan mismatches (e.g., `118632` is `Regular` in `fund_master.csv` vs `Direct` live).
- **Axis `120465` zero-NAV error:** Raw `data/raw/axis_large_cap_nav.csv` (`3,445` rows) preserved verbatim; `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows, removing only Sunday `2013-04-07` `nav = 0.0`) already exists and passes all checks.

### `.gitignore` Policy Verification
Current `.gitignore` (lines 1–19) correctly keeps:
- **Tracked:** scripts (`*.py`), validation code, reports (`reports/*.md`), and curated mapping/integrity files when stored in **`config/`** (`scheme_code_crosswalk.csv`, `benchmark_mapping.csv`, `raw_sha256_manifest.json`).
- **Ignored:** `venv/`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.env`, `data/raw/*.csv`, `data/processed/*.csv`, `reports/ingestion_output.txt`, and temp/OS files (`*.tmp`, `*.log`, `*.pyc`, `.DS_Store`, `Thumbs.db`).
- **Important correction:** Earlier draft placed `scheme_code_crosswalk.csv` and `benchmark_mapping.csv` inside `data/processed/`, which would have been silently ignored by `data/processed/*.csv`. Promoting the existing local `data/processed/scheme_code_crosswalk.csv` (`6 × 24`) to **`config/scheme_code_crosswalk.csv`** (and writing `benchmark_mapping.csv` there) ensures mapping files stay version-controlled without weakening the ignore rule on generated processed CSVs.

---

## 4B. Consolidated PK / FK / Date / Duplicate / Dtype Validation Matrix

> **CSV Date-Persistence Note:** Plain CSV files serialize dates as ISO strings (`YYYY-MM-DD`). Preprocessing converts and validates all date columns as `datetime64` in memory, writes ISO-8601 strings to `data/processed/*.csv`, and `preprocessing_validation.py` re-parses every date column (`format` explicit) on reload to confirm zero `NaT` values.

| # | Dataset | Cleaned Output (`data/processed/`) | Primary / Composite Key | Foreign Key | Date Column (`Raw Format → datetime64`) | Required Numeric Dtypes |
|---:|---|---|---|---|---|---|
| 1 | Fund Master | `fund_master_clean.csv` | `amfi_code` (unique, 40) | — | `launch_date` (`YYYY-MM-DD`) | `amfi_code` int64; `expense_ratio_pct`, `exit_load_pct` float64; `min_sip_amount`, `min_lumpsum_amount` int64 |
| 2 | NAV History | `nav_history_clean.csv` | `(amfi_code, date)` (unique, 46,000) | `amfi_code → fund_master` (40/40) | `date` (`YYYY-MM-DD`) | `amfi_code` int64; `nav` float64 (`> 0`) |
| 3 | Investor Transactions | `investor_transactions_clean.csv` | surrogate `txn_id` + composite check `(investor_id, transaction_date, amfi_code, transaction_type, amount_inr)` (0 dups) | `amfi_code → fund_master` (40/40) | `transaction_date` (`YYYY-MM-DD`) | `amfi_code`, `amount_inr` int64 (`> 0`); `annual_income_lakh` float64 (`> 0`) |
| 4 | Portfolio Holdings | `portfolio_holdings_clean.csv` | `(amfi_code, stock_symbol, portfolio_date)` (unique, 322) | `amfi_code → fund_master` (34/34 Equity) | `portfolio_date` (`YYYY-MM-DD`) | `amfi_code` int64; `weight_pct`, `market_value_cr`, `current_price_inr` float64 (`> 0`) |
| 5 | Benchmark Indices | `benchmark_indices_clean.csv` | `(index_name, date)` (unique, 8,050) | `index_name → benchmark_mapping` (7/7) | `date` (`YYYY-MM-DD`) | `close_value` float64 (`> 0`) |
| 6 | Scheme Performance | `scheme_performance_clean.csv` | `amfi_code` (unique, 40) | `amfi_code → fund_master` (40/40) | *(none)* | returns, `alpha`, `beta`, `sharpe_ratio`, `sortino_ratio`, `std_dev_ann_pct`, `max_drawdown_pct`, `expense_ratio_pct` float64; `aum_crore`, `morningstar_rating` numeric |
| 7 | AUM by Fund House | `aum_by_fund_house_clean.csv` | `(fund_house, date)` (unique, 90) | `fund_house → fund_master` (10/10) | `date` (`YYYY-MM-DD`) | `aum_lakh_crore` float64; `aum_crore`, `num_schemes` int64 (`> 0`) |
| 8 | Monthly SIP Inflows | `monthly_sip_inflows_clean.csv` | `month` (unique, 48) | — | `month` (`YYYY-MM → month_start_date`) | inflow/accounts/AUM float64 (`> 0`); `yoy_growth_pct` float64 (12 `NaN` preserved) |
| 9 | Category Inflows | `category_inflows_clean.csv` | `(month, category)` (unique, 144) | `category → sub_category_std` | `month` (`YYYY-MM → month_start_date`) | `net_inflow_crore` float64 |
| 10 | Industry Folio Count | `industry_folio_count_clean.csv` (+ optional `industry_folio_long_clean.csv`) | `month` (unique, 21) | — | `month` (`YYYY-MM → month_start_date`) | 5 folio cols float64 (`> 0`); `exact_yoy_pct` float64 (13 valid, 8 `NaN`) |

---

## 5. Safest Order of Implementation
Execute preprocessing strictly in **dependency order** (integrity baseline → dimensions & crosswalks → core facts → industry aggregates → post-run validation):

0. **Stage 0 – Raw-File SHA-256 Baseline Manifest (Before Any Processing):**
   - Compute SHA-256 hashes for **all `16` CSV files in `data/raw/`** (`10` original assignment CSVs + `6` live MFAPI NAV CSVs) and save to **`config/raw_sha256_manifest.json`** (Git-tracked). Every file size and digest is locked before Stage 1 begins.
1. **Stage 1 – Dimension & Crosswalk Tables (Foundations):**
   - `data/processed/fund_master_clean.csv` (PK `amfi_code`, generated/ignored)
   - `config/scheme_code_crosswalk.csv` (promoted from existing local `data/processed/scheme_code_crosswalk.csv` `6 × 24`, **tracked**)
   - `config/benchmark_mapping.csv` (`fund_master.benchmark` ↔ `benchmark_indices.index_name`, 7 mapped + 3 unmapped, **tracked**)
2. **Stage 2 – Scheme-Level Time Series & Cross-Sections:**
   - `data/processed/nav_history_clean.csv` (validated against `fund_master_clean`)
   - `data/processed/benchmark_indices_clean.csv` (aligned date grid with `nav_history_clean`)
   - `data/processed/scheme_performance_clean.csv` (joined with `asset_class`, synthetic flags documented)
   - `data/processed/portfolio_holdings_clean.csv` (34 Equity schemes verified; `is_high_single_stock_weight_gt10` concentration indicator + non-proportionality caveat)
3. **Stage 3 – Transaction Fact Table:**
   - `data/processed/investor_transactions_clean.csv` (surrogate `txn_id`, `flow_group`, raw `state` preserved + `state_standardized` for Noida/Gurugram/Chandigarh UT, `is_pending_kyc`, `is_sip_3iqr_outlier`)
4. **Stage 4 – Industry Macro Tables (Independent):**
   - `data/processed/monthly_sip_inflows_clean.csv` (preserve 12 `2022` YoY `NaN`s; flag `2025-04` & `2025-01`)
   - `data/processed/category_inflows_clean.csv` (MoM only; explicit derived `broad_asset_group`)
   - `data/processed/aum_by_fund_house_clean.csv` (`months_gap` & normalized monthly rate; no interpolation)
   - `data/processed/industry_folio_count_clean.csv` + optional `data/processed/industry_folio_long_clean.csv` (exact `t-12m` YoY: 13 valid, 8 `NaN`)
5. **Stage 5 – Automated Post-Cleaning Validation & Audit:**
   - Implement `preprocess_data.py` (Stages 0–4 orchestrator) and `preprocessing_validation.py` (checks row counts, PK uniqueness, FK integrity, date re-parse dtypes, preserved `NaN`s, Axis raw `3,445` vs. clean `3,444` parity, and **re-hashes all 16 files in `data/raw/` against `config/raw_sha256_manifest.json`** — failing immediately on any 1-byte raw change), emitting `reports/preprocessing_summary.md`.
