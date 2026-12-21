# Mutual Fund Analytics

End-to-end Indian mutual fund data ingestion, live MFAPI verification, exploratory data analysis (EDA), and data-quality auditing built in Python.

> **Repository Status:** Day 1 ingestion, live MFAPI verification, all 10 dataset EDAs (`52` charts), project audit, and Phase 1 preprocessing validation are complete. Raw and processed CSV datasets remain excluded from Git via `.gitignore`; **keep this repository private**.

---

## 1. Project Overview
This project ingests **10 core mutual fund industry CSV datasets** (`87,533` rows, `81` columns), integrates live daily Net Asset Value (NAV) histories for **6 major Indian Large Cap (Direct Plan – Growth) mutual funds** via [MFAPI](https://api.mfapi.in/), performs complete EDA across all 10 datasets with visualizations, and audits scheme-code accuracy and data quality without altering raw source data.

## 2. Objectives
- Load, inspect, and audit all 10 original industry CSV datasets using Pandas without altering raw records.
- Fetch and identity-validate live historical NAV series for HDFC, SBI, ICICI Prudential, Nippon India, Axis, and Kotak Large Cap (Direct Plan – Growth) schemes from `api.mfapi.in`.
- Guard against incorrect scheme codes through strict automated checks on fund house, scheme name, category, plan/option, and ISIN.
- Document genuine upstream data errors separately from synthetic-data characteristics and preserve raw data verbatim.
- Complete exploratory analysis and chart generation across all 10 datasets ahead of Phase 1 data cleaning and preprocessing.

## 3. Technology Stack
- **Language:** Python `3.14` (virtual environment: `venv/`)
- **Data Analysis:** `pandas`, `numpy`, `scipy`
- **API Integration:** `requests` (MFAPI REST API)
- **Visualization:** `matplotlib`, `seaborn`, `plotly`
- **Notebooks & Database (ready for downstream phases):** `jupyter`, `SQLAlchemy`
- **Version Control:** Git & GitHub (`main` branch)

Exact pinned versions are listed in [`requirements.txt`](requirements.txt) *(all 9 required packages verified installed and importable; `requirements.txt` is currently UTF-16LE encoded)*.

## 4. Dataset Descriptions

### A. Core Industry Datasets (10 CSVs in `data/raw/`, git-ignored)
Loaded exclusively by [`data_ingestion.py`](data_ingestion.py) (`87,533` rows, `81` columns, `0` duplicate rows, `0` empty columns).

| # | Dataset | Rows | Columns | Key Notes |
|---:|---|---:|---:|---|
| 1 | Fund Master | 40 | 15 | `10` AMCs, `2` categories (`34` Equity, `6` Debt), `12` sub-categories; `40/40` `amfi_code` match NAV History |
| 2 | NAV History | 46,000 | 3 | `40` schemes × `1,150` dates (`2022-01-03` to `2026-05-29`) |
| 3 | AUM by Fund House | 90 | 5 | `10` AMCs × `9` irregular snapshots (`3m/6m/9m`, `2022-03-31` to `2025-12-31`) |
| 4 | Monthly SIP Inflows | 48 | 6 | `2022-01` to `2025-12`; `12` expected `NaN`s in `yoy_growth_pct` (`2022`); `2025-04` outlier (`46.0` L) |
| 5 | Category Inflows | 144 | 3 | `12` categories × `12` months (`2024-04` to `2025-03`, FY 2024–25) |
| 6 | Industry Folio Count | 21 | 6 | Irregular `1m/2m/3m` snapshots (`2022-01` to `2025-12`); `13/21` exact 12-month YoY available |
| 7 | Scheme Performance | 40 | 19 | Synthetic return/risk metrics (`Rf=0%` Sharpe, `40/40` positive alpha, ratings `{3,4,5}`) |
| 8 | Investor Transactions | 32,778 | 13 | `2024-01-01` to `2025-05-30`; `2,632` Pending-KYC rows; Noida/Gurugram/Chandigarh state anomalies |
| 9 | Portfolio Holdings | 322 | 8 | `34` Equity schemes (`2025-12-31`); no `investor_id`; `149` rows `>10%` concentration flag |
| 10 | Benchmark Indices | 8,050 | 3 | `7` indices × `1,150` dates (`2022-01-03` to `2026-05-29`); synthetic near-zero correlations |

### B. Live MFAPI NAV Datasets (6 CSVs in `data/raw/`, git-ignored)
Schema: `date,nav,scheme_code,scheme_name,fund_house`. Every file matches live MFAPI row counts **100%**.

| Raw File | Verified Code | AMC & Scheme Name | ISIN (Growth) | Rows | Date Range | Raw Status |
|---|---:|---|---|---:|---|---|
| `hdfc_top100_nav.csv` | `119018` | HDFC MF · HDFC Large Cap Fund - Direct Plan - Growth Option | `INF179K01YV8` | 3,437 | 2013-01-01 to 2026-12-18 | **PASS** |
| `sbi_large_cap_nav.csv` | `119598` | SBI MF · SBI Large Cap Fund - Direct Plan - Growth | `INF200K01QX4` | 3,446 | 2013-01-02 to 2026-12-18 | **PASS** |
| `icici_large_cap_nav.csv` | `120586` | ICICI Prudential MF · ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | `INF109K016L0` | 3,436 | 2013-01-02 to 2026-12-18 | **PASS** |
| `nippon_large_cap_nav.csv` | `118632` | Nippon India MF · Nippon India Large Cap Fund - Direct Plan - Growth Option | `INF204K01XI3` | 3,436 | 2013-01-02 to 2026-12-18 | **PASS** |
| `axis_large_cap_nav.csv` | `120465` | Axis MF · Axis Large Cap Fund - Direct Plan - Growth Option | `INF846K01DP8` | **3,445** | 2013-01-02 to 2026-12-18 | **RAW FAIL** *(1 upstream Sunday zero)* |
| `kotak_large_cap_nav.csv` | `120152` | Kotak Mahindra MF · Kotak Large Cap Fund - Direct Plan - Growth | `INF174K01KW6` | 3,435 | 2013-01-02 to 2026-12-18 | **PASS** |

- **Axis `120465` upstream anomaly:** `data/raw/axis_large_cap_nav.csv` (`3,445` rows) preserves the live MFAPI Sunday record `2013-04-07`, `nav = 0.0` verbatim. The cleaned analysis copy at `data/processed/axis_large_cap_nav_clean.csv` (**`3,444` rows**) excludes only that record and passes all checks.

## 5. MFAPI Scheme-Code Discrepancies
Live verification against `https://api.mfapi.in/mf/{code}` confirmed that **5 of the 6** originally supplied assignment codes point to unrelated schemes (`1 / 6 = 16.7%` literal match rate). Incorrect codes are **never** silently substituted or mislabeled.

| Expected Fund | Original Code | Actual Scheme Returned by Original Code | Verified Alternative | Match Type |
|---|---:|---|---:|---|
| HDFC Top 100 Direct *(renamed HDFC Large Cap Jan 1, 2025)* | `125497` | SBI Small Cap Fund - Direct Plan - Growth (`INF200K01T51`) | `119018` | Verified alternative |
| SBI Bluechip | `119551` | ABSL Banking & PSU Debt Fund - Direct Plan - IDCW-R (`INF209KA12Z1`) | `119598` | Verified alternative |
| ICICI Bluechip | `120503` | Axis ELSS - Tax Saver Fund - Direct Plan - Growth (`INF846K01EW2`) | `120586` | Verified alternative |
| Nippon Large Cap | `118632` | Nippon India Large Cap Fund - Direct Plan - Growth (`INF204K01XI3`) | `118632` | **Exact original match** *(note: `fund_master.csv` labels `Regular`)* |
| Axis Bluechip | `119092` | HDFC Money Market Fund - Direct Plan - Growth (`INF179KB1HU9`) | `120465` | Verified alternative |
| Kotak Bluechip | `120841` | Quant Mid Cap Fund - Direct Plan - Growth (`INF966L01887`) | `120152` | Verified alternative |

See [`reports/mfapi_code_verification_report.md`](reports/mfapi_code_verification_report.md) and [`reports/nav_code_discrepancy.md`](reports/nav_code_discrepancy.md) for full metadata, ISINs, API row counts, and root-cause analysis (`+1` placeholder `amfi_code` clusters in `fund_master.csv`).

> **Honest Compliance Scoring:** Technical implementation completion is **100%**, while strict literal compliance is **75%** (6/8 tasks) / **60%** (3/5 core Day 1 tasks in `final_project_audit.py`) because upstream assignment codes differ from live MFAPI metadata.

## 6. Project Structure
```text
Mutual Fund Analytics/
├── data/
│   ├── raw/                                 # 10 original + 6 live MFAPI CSVs (git-ignored, read-only)
│   └── processed/                           # axis_large_cap_nav_clean.csv, scheme_code_crosswalk.csv (git-ignored)
├── notebooks/                               # EDA scripts (all 10 original datasets)
│   ├── 01_fund_master_exploration.py
│   ├── 02_nav_history_exploration.py
│   ├── 03_investor_transactions_exploration.py
│   ├── 04_portfolio_holdings_exploration.py
│   ├── 05_benchmark_indices_exploration.py
│   ├── 06_scheme_performance_exploration.py
│   ├── 07_aum_exploration.py
│   ├── 08_monthly_sip_exploration.py
│   ├── 09_category_inflows_exploration.py
│   └── 10_industry_folio_count_exploration.py
├── sql/                                     # Reserved for Phase 2 SQL schema & analytics queries
├── dashboard/                               # Reserved for BI / Plotly dashboard
├── reports/
│   ├── figures/                             # 52 PNG charts generated by EDA 2–10 (0 orphans)
│   ├── *_exploration.md                     # 10 dataset EDA reports
│   ├── data_quality_summary.md              # 10-dataset ingestion & anomaly summary
│   ├── nav_data_validation.md               # Raw vs. cleaned NAV validation results
│   ├── nav_code_discrepancy.md              # Original vs. verified code & rename analysis
│   ├── mfapi_code_verification_report.md    # Final independent live MFAPI verification report
│   ├── final_project_status.md              # Separated technical vs. compliance summary
│   ├── final_verification_report.md         # Live output generated by final_project_audit.py
│   ├── day1_final_completion_report.md      # 8-task Day 1 completion report
│   ├── day1_complete_project_audit.md       # Full 17-section project audit
│   ├── project_dependency_map.md            # Script/dataset dependency map & Mermaid diagram
│   ├── project_cleanup_plan.md              # File classification & cleanup plan
│   └── preprocessing_plan.md                # Validated Phase 1 cleaning plan (not yet executed)
├── scripts/
│   └── verification/                        # Standalone diagnostic & legacy verification scripts
│       ├── check_axis_issue.py              # Prints Axis non-positive NAV rows
│       ├── check_scheme_codes.py            # Checks 5 original peer codes on MFAPI
│       ├── search_correct_codes.py          # Searches MFAPI for SBI, Axis, Kotak names
│       └── validate_nav_data.py             # Earlier basic NAV inspection script
├── data_ingestion.py                        # Explicit 10-dataset loader & anomaly reporter
├── live_nav_fetch.py                        # Checks 125497; fetches verified HDFC 119018
├── fetch_multiple_nav.py                    # Fetches all 6 verified schemes; preserves raw & writes clean copy
├── final_nav_verification.py                # Strict raw + cleaned validation for all 6 NAV CSVs
├── final_project_audit.py                   # Live end-to-end audit generating final_verification_report.md
├── requirements.txt                         # Pinned dependencies (109 entries)
├── .gitignore                               # Excludes venvs, caches, .env, CSVs & temp files
└── README.md
```

## 7. Installation Instructions (Windows PowerShell)
```powershell
git clone https://github.com/rakesh-rakhi02/Mutual-Fund-Analytics.git
cd "Mutual Fund Analytics"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Place the 10 provided assignment CSV files inside `data/raw/` (raw datasets are excluded from Git).

## 8. Execution Instructions
Run all commands from the project root with the virtual environment activated:

```powershell
# 1. Inspect the 10 original assignment CSVs (excludes live *_nav.csv files)
python data_ingestion.py

# 2. Fetch live verified HDFC Large Cap NAV (119018; flags 125497 mismatch)
python live_nav_fetch.py

# 3. Fetch all 6 verified Large Cap Direct-Growth NAVs (preserves raw verbatim; emits Axis clean copy)
python fetch_multiple_nav.py

# 4. Validate raw and cleaned NAV CSVs
python final_nav_verification.py

# 5. Run live end-to-end project audit (updates reports/final_verification_report.md)
python final_project_audit.py

# 6. Run any EDA script (example: Fund Master)
python notebooks/01_fund_master_exploration.py

# 7. Run optional verification/diagnostic scripts from the project root
python scripts/verification/check_axis_issue.py
python scripts/verification/validate_nav_data.py
python scripts/verification/check_scheme_codes.py
python scripts/verification/search_correct_codes.py

# 8. Check Git synchronization
git status -sb
```

## 9. Key Documentation
- **Ingestion & Data Quality:** [`reports/data_quality_summary.md`](reports/data_quality_summary.md)
- **Live MFAPI Verification:** [`reports/mfapi_code_verification_report.md`](reports/mfapi_code_verification_report.md) · [`reports/nav_code_discrepancy.md`](reports/nav_code_discrepancy.md)
- **NAV Validation:** [`reports/nav_data_validation.md`](reports/nav_data_validation.md)
- **Complete Audit & Architecture:** [`reports/day1_complete_project_audit.md`](reports/day1_complete_project_audit.md) · [`reports/project_dependency_map.md`](reports/project_dependency_map.md) · [`reports/project_cleanup_plan.md`](reports/project_cleanup_plan.md)
- **Next Phase (Validated, Pending Approval):** [`reports/preprocessing_plan.md`](reports/preprocessing_plan.md)

## 10. Security & Repository Notes
- `.gitignore` excludes `venv/`, `.venv/`, `__pycache__/`, `.ipynb_checkpoints/`, `.env`, `data/raw/*.csv`, `data/processed/*.csv`, `reports/ingestion_output.txt`, `*.tmp`, `*.log`, `*.pyc`, `.DS_Store`, and `Thumbs.db`.
- **Zero CSV datasets** and **zero API secrets** are tracked in Git or present in Git history.
- Keep the repository **private** (an early commit `0bcda04` included `reports/ingestion_output.txt` containing sample rows before it was untracked in `eaead7b`).
