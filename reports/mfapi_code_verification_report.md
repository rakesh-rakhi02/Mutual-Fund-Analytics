# MFAPI Scheme Code Verification & Discrepancy Report

**Verified Live:** `2026-12-21` via `https://api.mfapi.in/mf/{scheme_code}`  
**Crosswalk File:** `data/processed/scheme_code_crosswalk.csv` *(6 rows × 20 columns; generated read-only against raw CSVs — git-ignored under `data/processed/*.csv`)*

---

## 1. Original Assignment Endpoint Results (Literal Prompt Codes)

| Expected Fund | Original Code | Actual Fund House Returned | Actual Scheme Name Returned | ISIN | Exact Match? |
|---|---:|---|---|---|---|
| HDFC Top 100 Direct | `125497` | SBI Mutual Fund | SBI SMALL CAP FUND - Direct Plan - Growth | `INF200K01T51` | **NO** *(wrong AMC & category)* |
| SBI Bluechip | `119551` | Aditya Birla Sun Life Mutual Fund | Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment | `INF209KA12Z1` | **NO** *(wrong AMC, Debt IDCW)* |
| ICICI Bluechip | `120503` | Axis Mutual Fund | Axis ELSS- Tax Saver Fund - Direct Plan - Growth Option | `INF846K01EW2` | **NO** *(wrong AMC, ELSS)* |
| Nippon Large Cap | `118632` | Nippon India Mutual Fund | Nippon India Large Cap Fund - Direct Plan - Growth Option | `INF204K01XI3` | **YES** *(note: `fund_master.csv` says `Regular`, live MFAPI is `Direct`)* |
| Axis Bluechip | `119092` | HDFC Mutual Fund | HDFC Money Market Fund - Direct Plan - Growth Option | `INF179KB1HU9` | **NO** *(wrong AMC, Money Market Debt)* |
| Kotak Bluechip | `120841` | quant Mutual Fund | Quant Mid Cap Fund - Direct Plan - Growth Option | `INF966L01887` | **NO** *(wrong AMC, Mid Cap)* |

**Literal Assignment Code Match Rate:** **`1 / 6 (16.7%)`** — original API-code requirements did **NOT** pass for 5 of the 6 codes.

### Why Incorrect Codes Must Never Be Silently Substituted
1. **Cross-AMC corruption:** Using `125497` under `hdfc_top100_nav.csv` would silently store **SBI Small Cap Fund** NAVs as HDFC Large Cap, invalidating every downstream return, risk, and peer comparison.
2. **Asset-class distortion:** Using `119551` (Debt Banking & PSU IDCW-R) or `119092` (Money Market Debt) in a Large Cap Equity cohort would distort portfolio volatility, drawdown, and alpha.
3. **Root cause identified in `fund_master.csv`:** 8 of 10 fund houses in the assignment's `fund_master.csv` use strictly consecutive (`+1`) placeholder `amfi_code` clusters (e.g., `120503`–`120507`, `118632`–`118636`, `120841`–`120844`, `119092`–`119095`).
4. **Auditability:** Keeping the crosswalk explicit preserves traceability between the assignment prompt, `fund_master.csv`, and real AMFI/MFAPI data.

---

## 2. Verified Alternative Scheme Results (Direct Plan – Growth)

All 6 verified raw CSVs in `data/raw/` match live MFAPI row counts **100%** (`api_rows == csv_rows`):

| Expected Fund | Verified Code | Verified AMC | Verified Scheme Name | Category | ISIN (Growth) | Raw CSV | API / CSV Rows | Date Range | Missing / Dup / Dup Dates | Non-Pos NAV | Raw Status |
|---|---:|---|---|---|---|---|---:|---|---|---|---|
| HDFC Top 100 Direct *(renamed Jan 1, 2025)* | `119018` | HDFC Mutual Fund | HDFC Large Cap Fund - Direct Plan - Growth Option | Equity Scheme - Large Cap Fund | `INF179K01YV8` | `hdfc_top100_nav.csv` | 3,437 / 3,437 | `2013-01-01`..`2026-12-18` | 0 / 0 / 0 | 0 | **PASS** |
| SBI Bluechip / Large Cap | `119598` | SBI Mutual Fund | SBI Large Cap Fund - Direct Plan - Growth | Equity Scheme - Large Cap Fund | `INF200K01QX4` | `sbi_large_cap_nav.csv` | 3,446 / 3,446 | `2013-01-02`..`2026-12-18` | 0 / 0 / 0 | 0 | **PASS** |
| ICICI Bluechip / Large Cap | `120586` | ICICI Prudential Mutual Fund | ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | Equity Scheme - Large Cap Fund | `INF109K016L0` | `icici_large_cap_nav.csv` | 3,436 / 3,436 | `2013-01-02`..`2026-12-18` | 0 / 0 / 0 | 0 | **PASS** |
| Nippon Large Cap | `118632` | Nippon India Mutual Fund | Nippon India Large Cap Fund - Direct Plan - Growth Option | Equity Scheme - Large Cap Fund | `INF204K01XI3` | `nippon_large_cap_nav.csv` | 3,436 / 3,436 | `2013-01-02`..`2026-12-18` | 0 / 0 / 0 | 0 | **PASS** |
| Axis Bluechip / Large Cap | `120465` | Axis Mutual Fund | Axis Large Cap Fund - Direct Plan - Growth Option | Equity Schemes - Large Cap Fund | `INF846K01DP8` | `axis_large_cap_nav.csv` | 3,445 / 3,445 | `2013-01-02`..`2026-12-18` | 0 / 0 / 0 | **1** | **RAW FAIL** *(clean: PASS, `3,444` rows)* |
| Kotak Bluechip / Large Cap | `120152` | Kotak Mahindra Mutual Fund | Kotak Large Cap Fund - Direct Plan - Growth | Equity Scheme - Large Cap Fund | `INF174K01KW6` | `kotak_large_cap_nav.csv` | 3,435 / 3,435 | `2013-01-02`..`2026-12-18` | 0 / 0 / 0 | 0 | **PASS** |

### Axis Large Cap (`120465`) Upstream Anomaly Details
- **Offending Record:** `date = 2013-04-07` (**Sunday**), `nav = 0.00000` (present verbatim in the live MFAPI feed between Friday `2013-04-05` `11.98` and Monday `2013-04-08` `11.97`).
- **Raw Data Policy:** `data/raw/axis_large_cap_nav.csv` (`3,445` rows) is preserved **unmodified**; `final_nav_verification.py` keeps strict `Positive NAV` validation without hiding the raw failure.
- **Cleaned Copy for Analysis:** `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows; verified exact diff removing only `2013-04-07`; all checks **PASS**).

### Exact Assignment Compliance vs. Verified Alternative
- **Exact Assignment Compliance (Literal Prompt Codes):** **`PARTIALLY COMPLETED`** (`1/6` codes matched literally; `5/6` failed literal identity).
- **Verified Alternative Coverage:** **`6/6`** true Large Cap Direct–Growth schemes verified by AMC, category, scheme name, and ISIN (`5/6` raw PASS, Axis clean copy PASS).

---

## 3. Remaining Limitations
1. **Assignment prompt mismatch:** Literal endpoints `125497`, `119551`, `120503`, `119092`, and `120841` cannot return the named Large Cap funds on MFAPI.
2. **Plan mismatch on `118632`:** `fund_master.csv` labels `118632` as `Regular`, whereas live MFAPI `118632` is `Direct Plan - Growth Option`.
3. **Upstream AMFI/MFAPI artifact:** `axis_large_cap_nav.csv` raw file retains Sunday `2013-04-07` `nav = 0.0`; downstream analytics must read `data/processed/axis_large_cap_nav_clean.csv`.
4. **Git tracking note:** `data/processed/scheme_code_crosswalk.csv` is generated inside `data/processed/`, which is git-ignored by `data/processed/*.csv` (keep this Markdown report tracked in `reports/` as the committed reference copy).
