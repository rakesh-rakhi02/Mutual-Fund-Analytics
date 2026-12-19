# Mutual Fund Analytics – Final Project Status Report

**Updated:** 2026-12-19

## Overall Status Summary

| Category | Task | Status | Notes |
|---|---|---|---|
| **Task 1–3** | Ingest & inspect 10 original assignment CSVs (`data_ingestion.py`) | **Completed** | Processes strictly the 10 original CSVs (87,533 rows, 81 cols); excludes 6 live `*_nav.csv` files; flags anomalies and explains 12 expected `NaN`s in `monthly_sip_inflows.yoy_growth_pct` (`2022-01`..`2022-12`). |
| **Task 4** | Fetch HDFC Top 100 / Large Cap Direct live NAV (`live_nav_fetch.py`) | **Blocked (External Confirmation)** | Existing dataset uses verified code **`119018`** (`HDFC Large Cap Fund - Direct Plan - Growth Option`). Assignment code **`125497`** resolves to **SBI Small Cap Fund** on MFAPI. See [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md). |
| **Task 5** | Fetch & verify 5 peer Large Cap Direct–Growth NAVs (`fetch_multiple_nav.py`) | **Completed** | All 5 verified against live MFAPI metadata (`119598`, `120586`, `118632`, `120465`, `120152`). Raw data preserved verbatim; cleaned Axis copy exported to `data/processed/axis_large_cap_nav_clean.csv`. |
| **Validation** | Axis `120465` zero-NAV root-cause investigation | **Completed** | Proven to be an upstream MFAPI record: `2013-04-07` (**Sunday**), `nav = 0.00000`. Preserved in raw CSV (`3,445` rows), flagged honestly by `final_nav_verification.py`, cleaned in `data/processed/` (`3,444` rows, PASS). |
| **Environment** | Verify `requirements.txt` & package imports in `venv` | **Completed** | All 9 required packages (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `sqlalchemy`, `requests`, `scipy`, `jupyter`) present and import cleanly. |
| **Git / GitHub** | `.gitignore`, tracking audit, and staging readiness | **Pending User Confirmation** | No raw/processed CSVs, `.env`, `venv/`, or `reports/ingestion_output.txt` are tracked. Nothing committed or pushed yet. |

## Detailed Breakdown

### Completed
1. **Axis NAV investigation & non-destructive fix:** Verified `2013-04-07` (`nav = 0.00000`, Sunday) directly in MFAPI response for `120465`. Updated `fetch_multiple_nav.py` to preserve raw data verbatim and emit `data/processed/axis_large_cap_nav_clean.csv`. Updated `final_nav_verification.py` to keep strict `Positive NAV` validation while printing exact anomaly details and verifying the cleaned copy.
2. **HDFC code discrepancy documented:** Verified both `125497` and `119018` against live MFAPI endpoints (including ISINs, categories, record counts, and latest NAVs) in [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md). Preserved `data/raw/hdfc_top100_nav.csv` (`119018`) and kept `live_nav_fetch.py` pointed to `119018` with strict identity validation.
3. **`data_ingestion.py` scoped to original 10 datasets:** Excluded the 6 live `*_nav.csv` files, added anomaly checks, confirmed all 12 missing values in `monthly_sip_inflows.yoy_growth_pct` are `2022-01`..`2022-12` (unfilled), and flagged the `2025-04` outlier in `new_sip_accounts_lakh` (`46.0`).
4. **Dependencies verified:** All 9 required packages exist in `requirements.txt` and import cleanly in `venv`.
5. **All 5 peer NAV datasets verified:** Live metadata, ISINs, row counts, dates, duplicates, and missing values checked for `119598`, `120586`, `118632`, `120465`, and `120152`.
6. **Reports updated:** `reports/data_quality_summary.md`, `reports/nav_code_discrepancy.md`, `reports/nav_data_validation.md`, and this report.

### Pending
- **Git commit & push:** Awaiting user review and confirmation before staging/committing/pushing.
- **Optional cleanup review:** Decide whether to include helper files (`check_axis_issue.py`, `check_scheme_codes.py`, `search_correct_codes.py`, `validate_nav_data.py`, `scheme_check.txt`, `scheme_search_results.txt`) in the commit.
- **Optional downstream analytics:** Investigating the `2025-04` `new_sip_accounts_lakh = 46.0` outlier in `monthly_sip_inflows.csv` during EDA/modeling, and parsing string date columns to `datetime` in preprocessing notebooks.

### Blocked
- **HDFC assignment code confirmation (`125497` vs. `119018`):** Cannot declare the HDFC task 100% signed off against the original prompt until the assignment provider confirms that `119018` replaces the erroneous code `125497`.
