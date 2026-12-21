# Mutual Fund Analytics – Project Dependency Map

**Audit Date:** `2026-12-21`  
**Execution Root:** `C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`  
**Python Environment:** `.\venv\Scripts\python.exe` (Python `3.14.5`)

---

## 1. High-Level Architecture Diagram

```mermaid
flowchart LR
    MFAPI["MFAPI (api.mfapi.in)"] --> LNF["live_nav_fetch.py"]
    MFAPI --> FMN["fetch_multiple_nav.py"]
    MFAPI --> CSC["check_scheme_codes.py"]
    MFAPI --> SCC["search_correct_codes.py"]

    LNF --> HDFC["data/raw/hdfc_top100_nav.csv"]
    FMN --> PEERS["data/raw/*_nav.csv (6 files)"]
    FMN --> CLEAN["data/processed/axis_large_cap_nav_clean.csv"]

    ORIG["10 Original CSVs (data/raw/)"] --> DI["data_ingestion.py"]
    ORIG --> EDA["notebooks/01..10_*.py"]
    EDA --> MD["reports/*_exploration.md (10)"]
    EDA --> PNG["reports/figures/*.png (52)"]

    PEERS --> FNV["final_nav_verification.py"]
    CLEAN --> FNV
    PEERS --> VND["validate_nav_data.py"]
    PEERS --> CAI["check_axis_issue.py"]

    ORIG --> FPA["final_project_audit.py"]
    PEERS --> FPA
    CLEAN --> FPA
    MFAPI --> FPA
    FPA --> FVR["reports/final_verification_report.md"]
```

---

## 2. Verification of the 10 Required Interconnections

| # | Relationship | Key / Mechanism | Verified Status | Exact Evidence |
|---:|---|---|---|---|
| **1** | `data_ingestion.py` → 10 original CSV files | Explicit `ORIGINAL_DATASETS` allowlist | **PASS** | Loads strictly `10/10` original CSVs (`87,533` rows, `81` cols); explicitly excludes all `6` live MFAPI `*_nav.csv` files (`16` total CSVs in `data/raw/`). |
| **2** | `live_nav_fetch.py` → MFAPI → raw NAV CSVs | `GET /mf/125497` check + `GET /mf/119018` fetch | **PASS** | Refuses to label `125497` (SBI Small Cap) as HDFC; verifies AMC/category/Direct/Growth/ISIN `INF179K01YV8` and writes `data/raw/hdfc_top100_nav.csv` (`3,437` rows). `fetch_multiple_nav.py` handles all 6 verified Large Cap CSVs. |
| **3** | `fund_master` → `nav_history` | Join key: `amfi_code` | **PASS** | **`40/40`** matched (`46,000` rows, `1,150` rows/scheme, `0` unmatched, `0` extra, `2022-01-03` to `2026-05-29`). |
| **4** | `fund_master` → `scheme_performance` | Join key: `amfi_code` | **PASS** | **`40/40`** matched (`0` unmatched, `0` extra). |
| **5** | `fund_master` → `portfolio_holdings` | Join key: `amfi_code` | **PASS (Expected Subset)** | **`34/34`** `portfolio_holdings` codes exist in `fund_master` (`0` orphan codes). The `6` absent schemes (`100025`, `101208`, `118636`, `119120`, `120507`, `120844`) are the `6` **Debt** funds (expected no equity stock holdings). |
| **6** | `fund_master` → `aum_by_fund_house` | Join key: `fund_house` | **PASS** | **`10/10`** exact string matches (`0` unmatched). |
| **7** | `benchmark_indices` → benchmark mapping | `fund_master.benchmark` (10 labels) vs `benchmark_indices.index_name` (7 keys) | **PENDING (Planned Phase 1)** | No `benchmark_mapping.csv` file exists yet. `fund_master` uses `'NIFTY 50 TRI'`, `'NIFTY 100 TRI'`, etc. (10 distinct labels), while `benchmark_indices` uses `'NIFTY50'`, `'NIFTY100'`, `'NIFTY500'`, `'NIFTY_MIDCAP150'`, `'BSE_SMALLCAP'`, `'CRISIL_GILT'`, `'CRISIL_LIQUID'` (7 keys). Planned in `reports/preprocessing_plan.md`. |
| **8** | `scheme_code_crosswalk` → live MFAPI NAV datasets | `verified_code` / `raw_csv_file` | **PASS (Local / Git-Ignored)** | `data/processed/scheme_code_crosswalk.csv` (`6 × 24`) links all 6 original assignment codes, live MFAPI metadata/ISINs, and all 6 raw NAV CSVs (`100%` row-count parity). Tracked Markdown counterpart: `reports/mfapi_code_verification_report.md`. |
| **9** | EDA scripts (`notebooks/01..10_*.py`) → original CSV files | Relative `data/raw/*<name>*.csv` glob/path from project root | **PASS** | All 10 scripts resolve their target raw CSVs cleanly (`02`, `03`, `04`, `06` also join `fund_master.csv`). |
| **10** | Reports and charts → corresponding EDA scripts | Generated to `reports/*.md` and `reports/figures/*.png` | **PASS** | `10/10` EDA Markdown reports and **`52/52`** PNG charts accounted for (**`0` orphan PNGs**). |

*Additional verified join:* `fund_master` → `investor_transactions` via `amfi_code`: **`40/40`** matched (`0` extra).

---

## 3. Script-by-Script Dependency Matrix

| Script | Third-Party Imports | Reads | Writes | Live Network? |
|---|---|---|---|---|
| `data_ingestion.py` | `pandas` | 10 original CSVs (`data/raw/`) | stdout | No |
| `live_nav_fetch.py` | `pandas`, `requests` | MFAPI (`125497`, `119018`) | `data/raw/hdfc_top100_nav.csv` | Yes |
| `fetch_multiple_nav.py` | `pandas`, `requests` | MFAPI (6 verified codes) | `data/raw/*_nav.csv` (6), `data/processed/axis_large_cap_nav_clean.csv` | Yes |
| `final_nav_verification.py` | `pandas` | 6 raw NAV CSVs + `axis_large_cap_nav_clean.csv` | stdout | No |
| `final_project_audit.py` | `pandas`, `requests` | 10 original CSVs, 6 raw + clean NAV CSVs, `requirements.txt`, `.gitignore`, Git CLI, MFAPI, companion reports | `reports/final_verification_report.md` | Yes |
| `validate_nav_data.py` | `pandas` | 6 raw NAV CSVs | stdout | No |
| `check_axis_issue.py` | `pandas` | `data/raw/axis_large_cap_nav.csv` | stdout | No |
| `check_scheme_codes.py` | `requests` | MFAPI (5 original peer codes) | stdout | Yes |
| `search_correct_codes.py` | `requests` | MFAPI `/mf/search` (SBI, Axis, Kotak) | stdout | Yes |
| `notebooks/01_fund_master_exploration.py` | `pandas` | `*_fund_master.csv` | stdout | No |
| `notebooks/02_nav_history_exploration.py` | `pandas`, `matplotlib`, `seaborn` | `*_nav_history.csv`, `*_fund_master.csv` | 4 PNGs | No |
| `notebooks/03_investor_transactions_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_investor_transactions (1).csv`, `*_fund_master.csv` | 7 PNGs | No |
| `notebooks/04_portfolio_holdings_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_portfolio_holdings.csv`, `*_fund_master.csv` | 7 PNGs | No |
| `notebooks/05_benchmark_indices_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_benchmark_indices.csv` | 6 PNGs | No |
| `notebooks/06_scheme_performance_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_scheme_performance.csv`, `*_fund_master.csv` | 7 PNGs | No |
| `notebooks/07_aum_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_aum_by_fund_house.csv` | 6 PNGs | No |
| `notebooks/08_monthly_sip_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_monthly_sip_inflows.csv` | 5 PNGs | No |
| `notebooks/09_category_inflows_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_category_inflows.csv` | 5 PNGs | No |
| `notebooks/10_industry_folio_count_exploration.py` | `pandas`, `numpy`, `matplotlib`, `seaborn` | `*_industry_folio_count.csv` | 5 PNGs | No |

---

## 4. Static Integrity Checks
- **Syntax (`py_compile`):** **`19 / 19`** Python files compile cleanly.
- **Broken imports / missing packages:** **`0`** (all 5 imported third-party libs — `pandas`, `numpy`, `matplotlib`, `seaborn`, `requests` — plus the 4 additional required Day 1 packages — `plotly`, `SQLAlchemy`, `scipy`, `jupyter` — are pinned in `requirements.txt` and import cleanly).
- **Circular dependencies:** **`0`** (no script imports another local `.py` module).
- **Broken paths / missing filenames:** **`0`** (all referenced CSVs and PNGs resolve from project root).
- **Root-execution assumption:** All scripts assume current working directory is the project root (`C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`).
