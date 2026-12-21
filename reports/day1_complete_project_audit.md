# Mutual Fund Analytics – Day 1 Complete Project Audit

**Audit Date:** `2026-12-21`  
**Project Root:** `C:\Users\odela\OneDrive\Desktop\Mutual Fund Analytics`  
**GitHub Remote:** `https://github.com/rakesh-rakhi02/Mutual-Fund-Analytics.git` (`main`, **PRIVATE**)  
**Companion Audit Reports:** [project_dependency_map.md](project_dependency_map.md) · [project_cleanup_plan.md](project_cleanup_plan.md) · [mfapi_code_verification_report.md](mfapi_code_verification_report.md) · [final_verification_report.md](final_verification_report.md)

---

## 1 & 2. Eight-Task Completion Table

| # | Day 1 Assignment Task | Status | Verified Evidence |
|---:|---|---|---|
| **1** | Project folder structure, Git init & GitHub sync | **PASS** | All 6 folders exist (`data/raw`, `data/processed`, `notebooks/`, `sql/`, `dashboard/`, `reports/`). Branch `main` tracks `origin/main`; live `git ls-remote origin main` returned `8f1db9e222d7a317339466312cc7b467301dad7e` (exact match to local `HEAD` before this audit's uncommitted files). `0` tracked CSVs, `0` secrets. `.gitignore` updated to also exclude `.venv/`. |
| **2** | Dependencies & `requirements.txt` | **PASS** | All 9 required packages (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `SQLAlchemy`, `requests`, `scipy`, `jupyter`) pinned in `requirements.txt` (109 entries, UTF-16LE) and imported cleanly in `.\venv\Scripts\python.exe` (Python `3.14.5`). `0` missing third-party imports across all 19 `.py` files. |
| **3** | Data ingestion (`data_ingestion.py`) | **PASS** | Exit `0`. Loads strictly **`10 / 10`** original CSVs (`87,533` rows, `81` cols, `0` duplicates, `0` empty cols). Explicitly excludes all `6` live MFAPI `*_nav.csv` files (`16` total CSVs in `data/raw/`). Prints `.shape`, columns, `.dtypes`, `.head()`, and documents anomalies. |
| **4** | HDFC NAV fetch (`125497` → `119018`) | **PARTIALLY COMPLETED** | Live `GET /mf/125497` returns **SBI Small Cap Fund** (`INF200K01T51`, `3,230` rows), **not** HDFC. Verified alternative **`119018`** (`HDFC Large Cap Fund - Direct Plan - Growth Option`, `INF179K01YV8`, renamed from Top 100 on `2025-01-01`) fetched by `live_nav_fetch.py` (`3,437` rows, `2013-01-01`..`2026-12-18`, 9/9 checks PASS). |
| **5** | Five key schemes NAV fetch & validation | **PARTIALLY COMPLETED** | `4/5` original codes (`119551`, `120503`, `119092`, `120841`) return unrelated AMCs/categories on live MFAPI; only `118632` (Nippon) matches literally. All `5` verified Large Cap Direct–Growth raw CSVs match live API row counts 100%. Raw Axis (`120465`, `3,445` rows) preserves upstream Sunday `2013-04-07` `nav = 0.0`; cleaned copy (`3,444` rows) passes all checks. |
| **6** | Fund Master exploration | **PASS** | `notebooks/01_fund_master_exploration.py` (exit `0`) & `reports/fund_master_exploration.md` print `40 × 15`, `10` fund houses, `2` categories, `12` sub-categories, `5` risk categories, plan split (`Regular`: `32`, `Direct`: `8`), AMFI vs. SEBI codes, and consecutive `+1` placeholder `amfi_code` clusters. Correctly states AMFI digits do not encode AMC/category/plan. |
| **7** | AMFI code validation & data-quality summary | **PASS** | **`40 / 40`** `fund_master.amfi_code` exist in `nav_history.csv` (`46,000` rows, `1,150`/scheme, `0` unmatched, `0` extra, `0` duplicates, `0` non-positive NAVs, `2022-01-03`..`2026-05-29`). Live MFAPI mismatches are documented separately. `reports/data_quality_summary.md` matches actual CSV contents. |
| **8** | Exact Git commit (`Day 1: Data ingestion complete`) | **PASS** | Commit **`ba3b8d2`** (`2026-12-21`, `76` files, `+4,705/-1`) exists on `main` and `origin/main` with the exact required message. No duplicate commit created. |

---

## 3 & 4. Completion Percentages (Separated Honestly)

- **Technical Implementation Percentage:** **`100%`** (`8 / 8` tasks technically implemented, executed, validated, and documented)
- **Exact Assignment Compliance Percentage (8-Task Basis):** **`75%`** (`6 / 8` strict literal `PASS`; Tasks 4 & 5 honestly marked `PARTIALLY COMPLETED` due to upstream scheme-code mismatches)
- **Exact Assignment Compliance Percentage (5-Task `final_project_audit.py` Basis):** **`60%`** (`3 / 5` literal `PASS`; Tasks 4 & 5 = `PASS WITH DOCUMENTED EXCEPTION`)
- **Literal Original MFAPI Code Matches:** **`1 / 6 (16.7%)`** (Nippon `118632` only)
- **Raw Positive-NAV Clean Datasets:** **`5 / 6 (83.3%)`** (Axis raw `2013-04-07` Sunday `0.0` preserved; cleaned copy `3,444` rows = **PASS**)

---

## 5. Live API Discrepancy Summary (`2026-12-21`)

| Expected Scheme | Original Code | Live Original Response (AMC / Scheme / ISIN / Rows) | Verified Code | Live Verified Response (AMC / Scheme / ISIN / Rows) | Raw CSV Rows / Non-Pos |
|---|---:|---|---:|---|---:|
| HDFC Top 100 Direct | `125497` | SBI MF · SBI Small Cap Fund · `INF200K01T51` · `3,230` | `119018` | HDFC MF · HDFC Large Cap Fund Direct Growth · `INF179K01YV8` · `3,437` | `3,437` / `0` |
| SBI Bluechip | `119551` | ABSL MF · Banking & PSU Debt Direct IDCW-R · `INF209KA12Z1` · `3,373` | `119598` | SBI MF · SBI Large Cap Fund Direct Growth · `INF200K01QX4` · `3,446` | `3,446` / `0` |
| ICICI Bluechip | `120503` | Axis MF · ELSS Tax Saver Direct Growth · `INF846K01EW2` · `3,445` | `120586` | ICICI Pru MF · Large Cap (erstwhile Bluechip) Direct Growth · `INF109K016L0` · `3,436` | `3,436` / `0` |
| Nippon Large Cap | `118632` | **EXACT MATCH:** Nippon India Large Cap Direct Growth · `INF204K01XI3` · `3,436` | `118632` | Same (`fund_master.csv` labels `Regular`, live MFAPI is `Direct`) | `3,436` / `0` |
| Axis Bluechip | `119092` | HDFC MF · Money Market Fund Direct Growth · `INF179KB1HU9` · `3,702` | `120465` | Axis MF · Axis Large Cap Fund Direct Growth · `INF846K01DP8` · `3,445` | `3,445` / **`1`** |
| Kotak Bluechip | `120841` | quant MF · Quant Mid Cap Direct Growth · `INF966L01887` · `3,439` | `120152` | Kotak Mahindra MF · Kotak Large Cap Fund Direct Growth · `INF174K01KW6` · `3,435` | `3,435` / `0` |

*Axis cleaned copy:* `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows; only date removed: `2013-04-07`, Sunday, `nav = 0.0`).

---

## 6. Dependency Verification (`.\venv\Scripts\python.exe`)

- **Python:** `3.14.5`
- **All 9 required packages (installed, pinned in `requirements.txt`, imported cleanly):**
  `pandas 3.1.2`, `numpy 2.5.5`, `matplotlib 3.11.2`, `seaborn 0.13.2`, `plotly 7.2.0`, `SQLAlchemy 2.1.10`, `requests 2.34.2`, `scipy 1.18.1`, `jupyter 1.1.1`
- **AST scan across all 19 `.py` files:** unique third-party imports = `['matplotlib', 'numpy', 'pandas', 'requests', 'seaborn']` (`0` missing).

---

## 7. Dataset Verification

- **10 Original Assignment CSVs (`data/raw/`, git-ignored, untouched):** **`87,533` rows, `81` columns**, `0` duplicate rows, `0` empty columns.
  - Missing values: strictly `12` in `monthly_sip_inflows.yoy_growth_pct` (`2022-01`..`2022-12`, expected lack of 2021 baseline; not imputed).
  - Extreme outlier flagged: `monthly_sip_inflows.new_sip_accounts_lakh` (`2025-04 = 46.0`).
- **6 Live MFAPI Raw CSVs (`data/raw/`, git-ignored):** `100%` row-count parity with live MFAPI (`3,437 + 3,446 + 3,436 + 3,436 + 3,445 + 3,435 = 20,635` total rows).
- **2 Processed CSVs (`data/processed/`, git-ignored):** `axis_large_cap_nav_clean.csv` (`3,444` rows, PASS) and `scheme_code_crosswalk.csv` (`6 × 24`).
- **Internal joins:** `fund_master → nav_history` (`40/40`), `→ scheme_performance` (`40/40`), `→ investor_transactions` (`40/40`), `→ portfolio_holdings` (`34/34` holding codes in `fund_master`; `6` Debt schemes absent as expected), `→ aum_by_fund_house` (`10/10`).

---

## 8, 9 & 10. File Inventory, Retained & Removed

*Classification totals (excluding `venv/` and `.git/`):*

| Class | Count | Details / Status |
|---|---:|---|
| **A. Essential source code** | `15` | `data_ingestion.py`, `live_nav_fetch.py`, `fetch_multiple_nav.py`, `final_nav_verification.py`, `final_project_audit.py`, `notebooks/01..10_*.py` — **Retained** |
| **B. Original & raw datasets** | `16` | `10` original CSVs + `6` live MFAPI NAV CSVs in `data/raw/` (git-ignored) — **Retained** |
| **C. Processed datasets** | `2` | `axis_large_cap_nav_clean.csv`, `scheme_code_crosswalk.csv` in `data/processed/` (git-ignored) — **Retained** |
| **D. Reports & docs** | `19` | `README.md` + `18` Markdown reports in `reports/` (incl. 3 new audit reports) — **Retained** |
| **E. Configuration** | `8` | `requirements.txt`, `.gitignore` *(updated to add `.venv/`)*, `6` `.gitkeep` files — **Retained** |
| **F. Temporary cache dirs** | `2` | `__pycache__/`, `notebooks/__pycache__/` — **Removed** |
| **G. Duplicate files** | `0` | Exact MD5 byte-duplicate scan returned `{}` |
| **H. Overlapping / legacy** | `1` | `validate_nav_data.py` (overlaps `final_nav_verification.py`) — **Retained pending confirmation** |
| **I. Diagnostic scripts/logs** | `6` | `check_axis_issue.py`, `check_scheme_codes.py`, `search_correct_codes.py`, `scheme_check.txt`, `scheme_search_results.txt`, `reports/ingestion_output.txt` (ignored) — **Retained pending confirmation** |
| **J. Generated charts** | `52` | `reports/figures/*.png` (`0` orphans; all matched to `notebooks/02..10_*.py`) — **Retained** |

- **Empty non-`.gitkeep` files:** `0`.
- **Files removed:** `__pycache__/` and `notebooks/__pycache__/` only. Zero project files, CSVs, reports, or charts deleted.
- See [project_cleanup_plan.md](project_cleanup_plan.md) for per-file recommendations.

---

## 11. File Dependency Map

See full Mermaid diagram, 10-edge interconnection matrix, and script-by-script import/IO table in [project_dependency_map.md](project_dependency_map.md).  
Key highlight: `19/19` scripts compile cleanly, `0` circular dependencies, `0` broken paths, `0` missing packages. One planned gap remains for Phase 1: creating `benchmark_mapping.csv` to bridge `fund_master.benchmark` (10 labels) and `benchmark_indices.index_name` (7 keys).

---

## 12. Script Execution Results (`2026-12-21`)

| Script | Exit | Key Result |
|---|---:|---|
| `data_ingestion.py` | `0` | `10 / 10` original CSVs, `87,533` rows, `81` cols (`6` live NAV CSVs excluded) |
| `live_nav_fetch.py` | `0` | Flagged `125497` = SBI Small Cap; fetched/validated `119018` (`3,437` rows, ISIN `INF179K01YV8`) |
| `final_nav_verification.py` | `0` | `5/6` raw CSVs **9/9 PASS**; Axis raw **8/9 PASS (`Positive NAV: FAIL`)**; Axis clean (`3,444` rows) **PASS** |
| `notebooks/01_fund_master_exploration.py` | `0` | All 14 checks printed (`40×15`, AMFI vs. SEBI codes, consecutive `+1` clusters) |
| `check_axis_issue.py` | `0` | Confirmed `1` invalid record: `2013-04-07`, `nav = 0.0`, `120465` |
| `validate_nav_data.py` | `0` | All `6` raw NAV CSVs inspected cleanly |
| `final_project_audit.py` | `0` | Tech `100%`, Exact (5-task) `60%`; refreshed `reports/final_verification_report.md` |
| Live read-only MFAPI check | `0` | All `6` original + `6` verified codes match row counts 100% |

---

## 13, 14 & 15. Git Status, Commit History & GitHub Sync

- **Initial audit baseline:** `## main...origin/main`, clean working tree at **`8f1db9e222d7a317339466312cc7b467301dad7e`**.
- **Remote verification (`git ls-remote origin main`):** returned `8f1db9e222d7a317339466312cc7b467301dad7e` — **accessible & synchronized**.
- **Tracked files at baseline:** `100` files (`0` CSVs, `0` secrets; largest tracked file `reports/figures/benchmark_drawdown.png` at `412,257` B).
- **Local changes produced by THIS audit (uncommitted — awaiting your review):**
  - `M .gitignore` (added `.venv/`)
  - `M reports/final_verification_report.md` (timestamp + removed stale `??` untracked list)
  - `?? reports/project_dependency_map.md`
  - `?? reports/project_cleanup_plan.md`
  - `?? reports/day1_complete_project_audit.md`
- **Commit History Audit (14 commits, newest first — NO history rewritten):**
  `8f1db9e` (final MFAPI report) · **`ba3b8d2` (`Day 1: Data ingestion complete` — REQUIRED, PRESERVED)** · `a4c5d62` · `5aa68e3` · `2589327` · `fc0f659` · `82e2f0c` · `73ce097` · `eaead7b` · `37e6d49` · `0bcda04` · `ea01407` · `4684082` *(UTF-16LE `requirements.txt`, `4,278` B binary — not empty)* · `d95ba5a` (initial 6 `.gitkeep`s).
  - **Duplicate commits:** `0`
  - **Empty commits:** `0`
  - **Unrelated commits:** `0`
  - **History rewrite performed:** **None** (preserves full lineage and `ba3b8d2`).

---

## 16. Remaining Errors, Drift & Limitations

1. **External scheme-code discrepancies (unresolved without assignment-provider confirmation):** 5/6 literal codes (`125497`, `119551`, `120503`, `119092`, `120841`) map to unrelated funds on live MFAPI.
2. **Plan mismatch on `118632`:** `fund_master.csv` labels `118632` as `Regular`, whereas live MFAPI is `Direct Plan - Growth Option`.
3. **Axis (`120465`) upstream zero-NAV:** Raw CSV preserves Sunday `2013-04-07` `nav = 0.0` (cleaned copy `3,444` rows passes).
4. **Missing `benchmark_mapping.csv`:** Planned for Phase 1 preprocessing to join `fund_master.benchmark` (10 names) with `benchmark_indices.index_name` (7 keys).
5. **Minor doc drift (non-breaking):**
   - `README.md` line 48 lists Axis raw rows as `3,444` (actual raw is `3,445`; clean copy is `3,444`), describes pre-hardened `data_ingestion.py` / `fetch_multiple_nav.py` behavior, and omits EDA 1–10 files from its tree.
   - `reports/day1_final_completion_report.md` line 39 lists `scheme_code_crosswalk.csv` as `6 × 20` (actual is `6 × 24`).
   - `requirements.txt` is UTF-16LE (works with `pip`; prevents Git text diffs).
6. **Git-ignored crosswalk:** `data/processed/scheme_code_crosswalk.csv` stays local under `data/processed/*.csv`; `reports/mfapi_code_verification_report.md` is the tracked reference.

---

## 17. Final Recommended Project Structure (Ready for Phase 1 Preprocessing)

```text
Mutual Fund Analytics/
├── data/
│   ├── raw/                  # 10 original + 6 live MFAPI CSVs (git-ignored, read-only)
│   └── processed/            # axis_large_cap_nav_clean.csv, scheme_code_crosswalk.csv (git-ignored)
├── notebooks/                # 01..10_*_exploration.py (EDA complete)
├── sql/                      # Ready for Phase 2 SQL schema & queries
├── dashboard/                # Ready for BI/Plotly dashboard
├── reports/
│   ├── figures/              # 52 verified PNG charts (0 orphans)
│   ├── *_exploration.md      # 10 EDA reports
│   ├── data_quality_summary.md
│   ├── nav_data_validation.md
│   ├── nav_code_discrepancy.md
│   ├── mfapi_code_verification_report.md
│   ├── final_project_status.md
│   ├── final_verification_report.md
│   ├── day1_final_completion_report.md
│   ├── preprocessing_plan.md
│   ├── project_dependency_map.md
│   ├── project_cleanup_plan.md
│   └── day1_complete_project_audit.md
├── data_ingestion.py
├── live_nav_fetch.py
├── fetch_multiple_nav.py
├── final_nav_verification.py
├── final_project_audit.py
├── requirements.txt
├── .gitignore
└── README.md
```

*(Optional diagnostic files `check_axis_issue.py`, `check_scheme_codes.py`, `search_correct_codes.py`, `validate_nav_data.py`, `scheme_check.txt`, `scheme_search_results.txt` remain retained pending your confirmation.)*

**Readiness Verdict:** **READY FOR PHASE 1: DATA CLEANING AND PREPROCESSING.**
