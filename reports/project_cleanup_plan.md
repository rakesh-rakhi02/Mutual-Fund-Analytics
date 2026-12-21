# Mutual Fund Analytics – Project Cleanup Plan

**Audit Date:** `2026-12-21`  
**Policy:** Conservative audit — **zero** original datasets, working scripts, EDA reports, or figures are deleted. Only strictly disposable Python bytecode caches are removed immediately; all ambiguous/legacy items require explicit user confirmation before archival or deletion.

---

## 1. Safe Immediate Cleanup (Executed)

| Target | Class | Reason | Action Taken |
|---|---|---|---|
| `__pycache__/` | F. Temporary cache | Disposable `.pyc` bytecode cache (created during audit `py_compile`; ignored by `.gitignore`) | **Removed** |
| `notebooks/__pycache__/` | F. Temporary cache | Disposable `.pyc` bytecode cache (created during audit `py_compile`; ignored by `.gitignore`) | **Removed** |

*Check results before cleanup:*
- Empty non-`.gitkeep` files: **`0`**
- Exact byte-duplicate files: **`0`**
- Secrets / credentials in tracked files: **`0`**
- Tracked CSV files: **`0`**

---

## 2. Files to Keep (Essential Core)

- **Source code (A):** `data_ingestion.py`, `live_nav_fetch.py`, `fetch_multiple_nav.py`, `final_nav_verification.py`, `final_project_audit.py`, `notebooks/01_fund_master_exploration.py` through `notebooks/10_industry_folio_count_exploration.py` (all 15 core scripts).
- **Original datasets (B — git-ignored):** All 10 assignment CSVs (`1788499980509-...` through `1788499985420-...`, `87,533` rows, `81` cols) + 6 verified live MFAPI raw CSVs (`hdfc_top100_nav.csv`, `sbi_large_cap_nav.csv`, `icici_large_cap_nav.csv`, `nippon_large_cap_nav.csv`, `axis_large_cap_nav.csv`, `kotak_large_cap_nav.csv`).
- **Processed datasets (C — git-ignored):** `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows), `data/processed/scheme_code_crosswalk.csv` (`6 × 24`).
- **Reports & documentation (D):** `README.md`, `reports/data_quality_summary.md`, `reports/nav_data_validation.md`, `reports/nav_code_discrepancy.md`, `reports/mfapi_code_verification_report.md`, `reports/final_project_status.md`, `reports/final_verification_report.md`, `reports/day1_final_completion_report.md`, `reports/preprocessing_plan.md`, all 10 `reports/*_exploration.md`, plus the 3 new audit reports (`project_dependency_map.md`, `project_cleanup_plan.md`, `day1_complete_project_audit.md`).
- **Configuration (E):** `requirements.txt`, `.gitignore` *(updated to also exclude `.venv/`)*, and 6 `.gitkeep` folder placeholders (`dashboard/`, `data/processed/`, `data/raw/`, `notebooks/`, `reports/`, `sql/`).
- **Generated charts (J):** All 52 PNGs in `reports/figures/` (`0` orphans; every PNG matches an EDA script).

---

## 3. Ambiguous / Legacy / Diagnostic Files (DO NOT Delete — Confirm First)

These files are **tracked in Git** (except `reports/ingestion_output.txt`) and are referenced in `README.md` or earlier Day 1 troubleshooting history. None are broken, empty, or byte-duplicates, so they are **retained pending user decision**:

| File | Class | Purpose | Recommendation |
|---|---|---|---|
| `check_axis_issue.py` | I. Diagnostic script | One-off 10-line check printing `nav <= 0` rows in `data/raw/axis_large_cap_nav.csv` (superseded by `final_nav_verification.py`, still listed in `README.md`). | **Keep or Archive** to `scripts/diagnostics/` *(user confirmation required)* |
| `check_scheme_codes.py` | I. Diagnostic script | Queries MFAPI for the 5 original peer codes (evidence for scheme-code mismatches; listed in `README.md`). | **Keep or Archive** to `scripts/diagnostics/` *(user confirmation required)* |
| `search_correct_codes.py` | I. Diagnostic script | Searches MFAPI for SBI, Axis, and Kotak Large Cap names (listed in `README.md`). | **Keep or Archive** to `scripts/diagnostics/` *(user confirmation required)* |
| `validate_nav_data.py` | H. Overlapping/legacy | Earlier basic NAV check overlapping `final_nav_verification.py` (does not check scheme code, fund house, duplicate dates, or Axis clean copy). | **Archive or Remove** later once confirmed *(user confirmation required)* |
| `scheme_check.txt` | I. Diagnostic output | Saved stdout from `check_scheme_codes.py` (`2,636` B, Dec 19). | **Keep or Archive** to `reports/archive/` *(user confirmation required)* |
| `scheme_search_results.txt` | I. Diagnostic output | Saved stdout from `search_correct_codes.py` (`1,820` B, Dec 19). | **Keep or Archive** to `reports/archive/` *(user confirmation required)* |
| `reports/ingestion_output.txt` | F/I. Old ignored log | Ignored historical output from Dec 18 (`23,456` B, captured before `data_ingestion.py` filtered to the original 10 CSVs). | **Safe to Delete on confirmation** (superseded by live `python data_ingestion.py` output) |

---

## 4. Minor Documentation Drift Identified (No Code Broken)

1. **`README.md`:**
   - Line 48 lists `axis_large_cap_nav.csv` as `3,444` rows (actual **raw** file has `3,445` rows; **cleaned** copy in `data/processed/` has `3,444`).
   - Lines 59 & 72 describe old behavior of `data_ingestion.py` (warning on >10 CSVs) and `fetch_multiple_nav.py` (removing non-positive rows before saving raw); both scripts were hardened to preserve raw verbatim and exclude non-original CSVs.
   - Structure tree omits `notebooks/01..10_*.py`, `reports/*_exploration.md`, `reports/figures/`, `reports/preprocessing_plan.md`, `reports/mfapi_code_verification_report.md`, and `reports/day1_final_completion_report.md`.
2. **`reports/day1_final_completion_report.md`:**
   - Line 39 states `scheme_code_crosswalk.csv` is `6 rows × 20 columns`; it was expanded to **`6 rows × 24 columns`** during the final independent verification.
3. **`requirements.txt` encoding:**
   - Saved in **UTF-16LE** (BOM `FF FE`). Python `pip` handles it fine and `final_project_audit.py` decodes it BOM-safely, but Git treats it as binary (preventing line-by-line diffs). Optional future improvement: re-save as UTF-8.
4. **`.gitignore`:**
   - Added `.venv/` alongside `venv/` during this audit to satisfy Part 6 exclusion requirements.

---

## 5. Git Cleanup Recommendations

- **Do NOT rewrite Git history** (no `reset --hard`, `push --force`, `filter-branch`, or `rebase`).
- **Preserve required commit `ba3b8d2`** (`Day 1: Data ingestion complete`).
- If you later approve archiving diagnostic files (`check_*.py`, `search_correct_codes.py`, `validate_nav_data.py`, `scheme_*.txt`), perform it as a normal `git mv` / cleanup commit preserving full history.
- Keep GitHub repository visibility **PRIVATE**.
