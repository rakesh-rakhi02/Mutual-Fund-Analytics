# Mutual Fund Analytics – NAV Validation Report

## Summary
- Total live MFAPI NAV datasets in `data/raw/`: **6**
- Raw structural & data-quality checks: **5/6 passed all checks; 1 upstream anomaly preserved in raw Axis CSV**
- Processed cleaned dataset check (`data/processed/axis_large_cap_nav_clean.csv`): **PASS (3,444 rows)**

## Mutual Funds

| Fund | Scheme Code | Exact Scheme Name | Fund House | Raw Rows | Date Range | Raw Check |
|---|---:|---|---|---:|---|---|
| HDFC Large Cap | `119018` | HDFC Large Cap Fund - Direct Plan - Growth Option | HDFC Mutual Fund | 3,437 | 2013-01-01 to 2026-12-18 | PASS *(code discrepancy pending confirmation)* |
| SBI Large Cap | `119598` | SBI Large Cap Fund - Direct Plan - Growth | SBI Mutual Fund | 3,446 | 2013-01-02 to 2026-12-18 | PASS |
| ICICI Prudential Large Cap | `120586` | ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | ICICI Prudential Mutual Fund | 3,436 | 2013-01-02 to 2026-12-18 | PASS |
| Nippon India Large Cap | `118632` | Nippon India Large Cap Fund - Direct Plan - Growth Option | Nippon India Mutual Fund | 3,436 | 2013-01-02 to 2026-12-18 | PASS |
| Axis Large Cap | `120465` | Axis Large Cap Fund - Direct Plan - Growth Option | Axis Mutual Fund | 3,445 | 2013-01-02 to 2026-12-18 | **FAIL** (`Positive NAV` – 1 upstream Sunday zero) |
| Kotak Large Cap | `120152` | Kotak Large Cap Fund - Direct Plan - Growth | Kotak Mahindra Mutual Fund | 3,435 | 2013-01-02 to 2026-12-18 | PASS |

## Data Quality Checks (via `final_nav_verification.py`)
- CSV file existence and required columns (`date`, `nav`, `scheme_code`, `scheme_name`, `fund_house`): **6/6 PASS**
- Scheme code, fund house, and scheme name consistency: **6/6 PASS**
- Zero missing values, zero duplicate rows, zero duplicate dates, valid dates: **6/6 PASS**
- Strictly positive NAV (`nav > 0`): **5/6 raw PASS; Axis raw FAIL** (cleaned copy PASS)

## Axis Large Cap (`120465`) Zero-NAV Investigation
- **Exact record:** `date = 2013-04-07` (**Sunday**), `nav = 0.00000` (between Friday `2013-04-05` `11.98` and Monday `2013-04-08` `11.97`).
- **Source verified:** Confirmed present verbatim in the live MFAPI response (`https://api.mfapi.in/mf/120465`, 3,445 total rows). The root cause is **upstream MFAPI/AMFI data**, not CSV parsing or validation logic.
- **Handling:** Raw CSV `data/raw/axis_large_cap_nav.csv` is preserved **verbatim** (3,445 rows) and `final_nav_verification.py` keeps strict `Positive NAV` validation without hiding the failure. A cleaned copy excluding the invalid Sunday zero row is written to `data/processed/axis_large_cap_nav_clean.csv` (**3,444 rows**, all checks PASS).

## Known Assignment Discrepancy
The assignment specifies HDFC scheme code **`125497`**, which MFAPI returns as **`SBI SMALL CAP FUND - Direct Plan - Growth`** (`SBI Mutual Fund`). HDFC Large Cap data was fetched using **`119018`** (`HDFC Large Cap Fund - Direct Plan - Growth Option`). See [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md) for full comparison and ISIN evidence.

## Conclusion
All raw datasets are preserved accurately, all genuine upstream anomalies are transparently reported, and the five peer Large Cap datasets are verified against live MFAPI metadata. Final confirmation of HDFC code `119018` vs. `125497` remains **pending assignment provider confirmation**.
