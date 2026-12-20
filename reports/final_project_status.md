# Mutual Fund Analytics – Final Project Status Report

**Updated:** 2026-12-20

## Completion Scores (Separated Metrics)

| Metric | Score | Details |
|---|---:|---|
| **Technical Implementation Completion** | **100%** | `3/5 PASS`, `2/5 PASS WITH DOCUMENTED EXCEPTION` (all engineering work completed honestly) |
| **Exact Assignment Compliance (Literal Prompt)** | **60%** | `3/5 PASS` (`Task 1`, `Task 2`, `Task 3`). `Tasks 4 & 5` had verified upstream MFAPI discrepancies. |
| **External API Code Discrepancies** | **5 / 6 mismatched** | Only Nippon (`118632`) matched its literal prompt code; `125497`, `119551`, `120503`, `119092`, `120841` pointed to unrelated funds. |
| **External API NAV Anomalies** | **1 upstream record** | Axis `120465` raw CSV preserves `2013-04-07` (Sunday), `nav = 0.0`; cleaned copy (`3,444` rows) passes all checks. |

## Summary Table

| Assignment Task | Status | Summary |
|---|---|---|
| **Task 1:** Project structure, Git init, GitHub push | **PASS** | All 6 folders exist; `.gitignore` protects CSVs/secrets/temp files; repo synced with `origin/main` (keep GitHub visibility **PRIVATE**). |
| **Task 2:** Dependencies & `requirements.txt` | **PASS** | All 9 required packages listed, `pip install -r requirements.txt` succeeded, all 9 import cleanly in `venv`. |
| **Task 3:** Load & inspect 10 original CSV datasets | **PASS** | 10/10 datasets loaded (`87,533` rows, `81` cols); 0 duplicates, 0 empty cols. Expected `12` `NaN`s in `monthly_sip_inflows.yoy_growth_pct` and `2025-04` outlier (`46.0`) in `new_sip_accounts_lakh` documented and preserved. |
| **Task 4:** Fetch HDFC Top 100 Direct (`125497` → `119018`) | **PASS WITH DOCUMENTED EXCEPTION** | Assignment code `125497` returns **SBI Small Cap Fund** (`INF200K01T51`). Official HDFC rename verified (`119018`, `HDFC Large Cap Fund`, `INF179K01YV8`, Jan 1, 2025). `live_nav_fetch.py` checks `125497` first, refuses to mislabel it, and fetches `119018` (`3,437` rows, 9/9 PASS). |
| **Task 5:** Fetch 5 key Large Cap NAV datasets | **PASS WITH DOCUMENTED EXCEPTION** | 4/5 original prompt codes pointed to unrelated schemes; all 5 verified Direct–Growth Large Cap schemes saved in `data/raw/`. Raw Axis CSV (`120465`, `3,445` rows) preserves 1 upstream Sunday zero-NAV record (`2013-04-07`, `0.0`); cleaned copy (`3,444` rows) passes all checks. |

---

### Task 1 – Project Structure, Git Initialization & GitHub Status
- **Status:** **Completed**
- Folders verified: `data/raw/`, `data/processed/`, `notebooks/`, `sql/`, `dashboard/`, `reports/`.
- Remote `origin`: `https://github.com/rakesh-rakhi02/Mutual-Fund-Analytics.git`.
- Branch status: `main...origin/main` at commit `fc0f659` (*"Complete pending Mutual Fund Analytics tasks"*).
- `.gitignore` excludes `venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.env`, `data/raw/*.csv`, `data/processed/*.csv`, and `reports/ingestion_output.txt`.
- **Keep repository private:** raw datasets are ignored going forward, and existing visibility must remain private.

### Task 2 – Dependency Installation & `requirements.txt`
- **Status:** **Completed**
- `requirements.txt` is cleanly formatted (`package==version`, 109 pinned lines) and includes all 9 required packages:
  - `pandas==3.1.2`
  - `numpy==2.5.5`
  - `matplotlib==3.11.2`
  - `seaborn==0.13.2`
  - `plotly==7.2.0`
  - `SQLAlchemy==2.1.10`
  - `requests==2.34.2`
  - `scipy==1.18.1`
  - `jupyter==1.1.1`
- `.\venv\Scripts\python.exe -m pip install -r requirements.txt` exited `0` (all requirements satisfied).
- Direct imports of all 9 modules succeeded inside `venv`.

### Task 3 – Original 10 CSV Datasets
- **Status:** **Completed with data-quality warning**
- Script: `python data_ingestion.py` (processes strictly the 10 original CSVs; excludes the 6 live `*_nav.csv` files).
- Totals: **10 / 10 datasets**, **87,533 rows**, **81 columns**, **0 duplicate rows**, **0 completely empty columns**.

| Dataset File | Shape | Data Types Summary | Missing | Duplicates | Data-Quality Anomalies |
|---|---|---|---:|---:|---|
| `1788499983024-b042c300-01_fund_master.csv` | `(40, 15)` | `int64` (3), `float64` (2), `str` (10) | 0 | 0 | `launch_date` stored as `str` (parse to datetime in preprocessing) |
| `1788499983331-4389156d-02_nav_history.csv` | `(46000, 3)` | `int64` (1), `float64` (1), `str` (1) | 0 | 0 | `date` stored as `str` |
| `1788499984134-b0cbf625-03_aum_by_fund_house.csv` | `(90, 5)` | `int64` (2), `float64` (1), `str` (2) | 0 | 0 | `date` stored as `str` |
| `1788499984405-d702a6c6-04_monthly_sip_inflows.csv` | `(48, 6)` | `int64` (1), `float64` (4), `str` (1) | **12** | 0 | `yoy_growth_pct`: 12 expected `NaN`s (`2022-01`..`2022-12`, no 2021 baseline — **NOT filled**); `new_sip_accounts_lakh` extreme outlier: `2025-04 = 46.0` (typical IQR: `8.78`–`9.56`); `month` stored as `str` |
| `1788499984721-4b860901-05_category_inflows.csv` | `(144, 3)` | `float64` (1), `str` (2) | 0 | 0 | `month` stored as `str` |
| `1788499985036-da4a0c4a-06_industry_folio_count.csv` | `(21, 6)` | `float64` (5), `str` (1) | 0 | 0 | `month` stored as `str` |
| `1788499985420-bb134abf-07_scheme_performance.csv` | `(40, 19)` | `int64` (3), `float64` (11), `str` (5) | 0 | 0 | None detected |
| `1788499980509-304c1255-08_investor_transactions (1).csv` | `(32778, 13)` | `int64` (2), `float64` (1), `str` (10) | 0 | 0 | `transaction_date` stored as `str` |
| `1788499982117-e3d6ab98-09_portfolio_holdings.csv` | `(322, 8)` | `int64` (1), `float64` (3), `str` (4) | 0 | 0 | `portfolio_date` stored as `str` |
| `1788499982615-f9647ab2-10_benchmark_indices.csv` | `(8050, 3)` | `float64` (1), `str` (2) | 0 | 0 | `date` stored as `str` |

### Task 4 – HDFC Scheme Code Discrepancy (`125497` vs. Verified `119018`)
- **Status:** **Completed (using verified alternative `119018`; discrepancy flagged)**
- **Assignment-provided code (`125497`):** Incorrect — returns **`SBI Mutual Fund` – `SBI SMALL CAP FUND - Direct Plan - Growth`** (`ISIN: INF200K01T51`, `3,230` rows). Never used as HDFC data.
- **Official rename verification:** *HDFC Top 100 Fund* was officially renamed ***HDFC Large Cap Fund*** effective **January 1, 2025** (strategy, fund managers, and ISIN **`INF179K01YV8`** unchanged).
- **MFAPI search evidence:** `"HDFC Top 100"` returns **`0` results**; `"Top 100 Direct"` returns **`0` HDFC funds**; `"HDFC Large Cap"` returns **`119018`** (`HDFC Large Cap Fund - Direct Plan - Growth Option`, `Equity Scheme - Large Cap Fund`, ISIN `INF179K01YV8`).
- **Implementation:** `live_nav_fetch.py` fetches `119018` with strict validation (`scheme_code`, `fund_house`, `scheme_category`, `scheme_name`, `isin_growth`) and saves `data/raw/hdfc_top100_nav.csv` (`3,437` rows, `2013-01-01` to `2026-12-18`, NAV range `187.712`–`1309.433`, 0 missing, 0 duplicates, 0 duplicate dates, all NAVs > 0).
- Full evidence: [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md).

### Task 5 – Five Key Mutual Fund NAV Datasets
- **Status:** **Completed with data-quality warning** (raw Axis anomaly preserved; cleaned copy passes)
- Original assignment codes for SBI (`119551`), ICICI (`120503`), Axis (`119092`), and Kotak (`120841`) pointed to unrelated schemes on MFAPI; verified Large Cap Direct–Growth codes are used below:

| Fund Name | Scheme Code | Fund House | Records | Date Range | Validation Status |
|---|---:|---|---:|---|---|
| SBI Large Cap Fund - Direct Plan - Growth | `119598` | SBI Mutual Fund | 3,446 | 2013-01-02 to 2026-12-18 | **Completed** (9/9 PASS) |
| ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | `120586` | ICICI Prudential Mutual Fund | 3,436 | 2013-01-02 to 2026-12-18 | **Completed** (9/9 PASS) |
| Nippon India Large Cap Fund - Direct Plan - Growth Option | `118632` | Nippon India Mutual Fund | 3,436 | 2013-01-02 to 2026-12-18 | **Completed** (9/9 PASS) |
| Axis Large Cap Fund - Direct Plan - Growth Option | `120465` | Axis Mutual Fund | 3,445 raw / 3,444 clean | 2013-01-02 to 2026-12-18 | **Completed with data-quality warning** (`raw`: 8/9 PASS, `Positive NAV: FAIL` due to upstream Sunday `2013-04-07` `nav=0.0`; `clean`: PASS) |
| Kotak Large Cap Fund - Direct Plan - Growth | `120152` | Kotak Mahindra Mutual Fund | 3,435 | 2013-01-02 to 2026-12-18 | **Completed** (9/9 PASS) |

### Axis Large Cap Raw vs. Cleaned Audit (`120465`)
- **Raw CSV:** `data/raw/axis_large_cap_nav.csv` (`3,445` rows, **preserved verbatim** from MFAPI). Contains `1` non-positive record: `2013-04-07` (**Sunday**), `nav = 0.0`.
- **Cleaned CSV:** `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows, `0` missing, `0` duplicates, `0` non-positive NAVs). Differs from raw **strictly** by removing `2013-04-07`.
- **Validation script:** `final_nav_verification.py` reports raw and cleaned checks separately without modifying raw data or weakening validation rules.

---

## Remaining Notes
- **For submission:** Attach [`reports/final_verification_report.md`](final_verification_report.md) and [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md) to explain the 5 upstream assignment scheme-code mismatches and the 1 Axis Sunday zero-NAV upstream record.
- **GitHub privacy:** Confirm repository visibility remains **PRIVATE** in GitHub repository settings.
