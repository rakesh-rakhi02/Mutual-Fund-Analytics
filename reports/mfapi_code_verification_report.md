# MFAPI Scheme Code Verification & Discrepancy Report

**Independent Live Verification:** `2026-12-21` via `https://api.mfapi.in/mf/{scheme_code}` & `/mf/search`  
**Crosswalk File:** `data/processed/scheme_code_crosswalk.csv` *(6 rows × 24 columns; generated read-only against raw CSVs — git-ignored under `data/processed/*.csv`)*

---

## 1. Original Assignment Endpoint Results (Literal Prompt Codes)

| Expected Fund | Original Code | Actual AMC Returned | Actual Scheme Name Returned | Plan / Option | Category Returned | ISIN | API NAV History (Rows / Dates) | Match Type |
|---|---:|---|---|---|---|---|---|---|
| HDFC Top 100 Direct | `125497` | SBI Mutual Fund | SBI SMALL CAP FUND - Direct Plan - Growth | Direct / Growth | Equity Scheme - Small Cap Fund | `INF200K01T51` | 3,230 (`18-11-2013`..`18-12-2026`) | **MISMATCH** *(wrong AMC & category)* |
| SBI Bluechip | `119551` | Aditya Birla Sun Life Mutual Fund | Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment | Direct / IDCW | Income/Debt Oriented Schemes - Banking and PSU Debt Fund | `INF209KA12Z1` | 3,373 (`02-01-2013`..`18-12-2026`) | **MISMATCH** *(wrong AMC, Debt IDCW)* |
| ICICI Bluechip | `120503` | Axis Mutual Fund | Axis ELSS- Tax Saver Fund - Direct Plan - Growth Option | Direct / Growth | Equity Schemes - ELSS- Tax Saver Fund | `INF846K01EW2` | 3,445 (`02-01-2013`..`18-12-2026`) | **MISMATCH** *(wrong AMC, ELSS)* |
| Nippon Large Cap | `118632` | Nippon India Mutual Fund | Nippon India Large Cap Fund - Direct Plan - Growth Option | Direct / Growth | Equity Scheme - Large Cap Fund | `INF204K01XI3` | 3,436 (`02-01-2013`..`18-12-2026`) | **EXACT ORIGINAL MATCH** |
| Axis Bluechip | `119092` | HDFC Mutual Fund | HDFC Money Market Fund - Direct Plan - Growth Option | Direct / Growth | Debt Scheme - Money Market Fund | `INF179KB1HU9` | 3,702 (`31-12-2012`..`18-12-2026`) | **MISMATCH** *(wrong AMC, Money Market Debt)* |
| Kotak Bluechip | `120841` | quant Mutual Fund | Quant Mid Cap Fund - Direct Plan - Growth Option | Direct / Growth | Equity Scheme - Mid Cap Fund | `INF966L01887` | 3,439 (`07-01-2013`..`18-12-2026`) | **MISMATCH** *(wrong AMC, Mid Cap)* |

**Exact Assignment Compliance (Literal Codes):** **`1 / 6 (16.7%)`** — only Nippon India Large Cap (`118632`) matched its literal prompt code.

### Why Incorrect Codes Must Never Be Silently Substituted
1. **Cross-AMC corruption:** Using `125497` as HDFC would store **SBI Small Cap Fund** NAVs under HDFC Top 100.
2. **Asset-class distortion:** Using `119551` (Debt Banking & PSU IDCW-R) or `119092` (Money Market Debt) inside a Large Cap Equity peer group would completely distort volatility, drawdown, and return comparisons.
3. **Root cause:** `fund_master.csv` contains consecutive (`+1`) placeholder `amfi_code` clusters across 8 of 10 AMCs (e.g., `120503`–`120507`, `118632`–`118636`, `120841`–`120844`, `119092`–`119095`).

---

## 2. Verified Alternative Scheme Results (Direct Plan – Growth)

Each expected scheme was searched independently on `https://api.mfapi.in/mf/search` and verified against live `/mf/{code}` metadata. All 6 raw CSVs in `data/raw/` match live MFAPI row counts **100%** (`api_rows == csv_rows`):

| Expected Fund | Verified Code | Match Type | Verified AMC | Verified Scheme Name | Plan / Option | Category | ISIN (Growth) | Raw CSV (Rows / Non-Pos NAV) | Date Range |
|---|---:|---|---|---|---|---|---|---|---|
| HDFC Top 100 Direct *(renamed Jan 1, 2025)* | `119018` | **VERIFIED ALTERNATIVE MATCH** | HDFC Mutual Fund | HDFC Large Cap Fund - Direct Plan - Growth Option | Direct / Growth | Equity Scheme - Large Cap Fund | `INF179K01YV8` | `hdfc_top100_nav.csv` (`3,437` / `0`) | `01-01-2013`..`18-12-2026` |
| SBI Bluechip | `119598` | **VERIFIED ALTERNATIVE MATCH** | SBI Mutual Fund | SBI Large Cap Fund - Direct Plan - Growth | Direct / Growth | Equity Scheme - Large Cap Fund | `INF200K01QX4` | `sbi_large_cap_nav.csv` (`3,446` / `0`) | `02-01-2013`..`18-12-2026` |
| ICICI Bluechip | `120586` | **VERIFIED ALTERNATIVE MATCH** | ICICI Prudential Mutual Fund | ICICI Prudential Large Cap Fund (erstwhile Bluechip Fund) - Direct Plan - Growth | Direct / Growth | Equity Scheme - Large Cap Fund | `INF109K016L0` | `icici_large_cap_nav.csv` (`3,436` / `0`) | `02-01-2013`..`18-12-2026` |
| Nippon Large Cap | `118632` | **EXACT ORIGINAL MATCH** | Nippon India Mutual Fund | Nippon India Large Cap Fund - Direct Plan - Growth Option | Direct / Growth | Equity Scheme - Large Cap Fund | `INF204K01XI3` | `nippon_large_cap_nav.csv` (`3,436` / `0`) | `02-01-2013`..`18-12-2026` |
| Axis Bluechip | `120465` | **VERIFIED ALTERNATIVE MATCH** | Axis Mutual Fund | Axis Large Cap Fund - Direct Plan - Growth Option | Direct / Growth | Equity Schemes - Large Cap Fund | `INF846K01DP8` | `axis_large_cap_nav.csv` (`3,445` / **`1`**) | `02-01-2013`..`18-12-2026` |
| Kotak Bluechip | `120152` | **VERIFIED ALTERNATIVE MATCH** | Kotak Mahindra Mutual Fund | Kotak Large Cap Fund - Direct Plan - Growth | Direct / Growth | Equity Scheme - Large Cap Fund | `INF174K01KW6` | `kotak_large_cap_nav.csv` (`3,435` / `0`) | `02-01-2013`..`18-12-2026` |

*(Independent search notes: searching `"HDFC Large Cap"` returns both `118927` Focused Large-Cap and `119018` pure Large Cap; all other 4 searches returned a single unambiguous Direct–Growth pure Large Cap scheme.)*

---

## 3. NAV Download Status & Remaining Unresolved Discrepancies
- **NAV Download Status:** **`6 / 6`** verified Large Cap Direct–Growth raw CSVs exist in `data/raw/`, untouched and matching live MFAPI row counts 100%.
- **Axis Large Cap (`120465`) Upstream Anomaly:** Raw CSV preserves **`1`** upstream non-positive NAV (`2013-04-07`, Sunday, `nav = 0.00000`). Cleaned copy for analysis: `data/processed/axis_large_cap_nav_clean.csv` (`3,444` rows, all checks **PASS**).
- **Exact Assignment Compliance:** **`1 / 6 (16.7%)`** literal code match (`118632` Nippon only); **`5 / 6`** require assignment-provider acknowledgement of verified alternatives (`119018`, `119598`, `120586`, `120465`, `120152`).
- **Remaining Unresolved Discrepancies:**
  1. Assignment prompt codes `125497`, `119551`, `120503`, `119092`, and `120841` do not map to the expected Large Cap schemes on MFAPI.
  2. Internal `fund_master.csv` labels `118632` as `Regular`, whereas live MFAPI `118632` is `Direct Plan - Growth Option`.
  3. Upstream MFAPI feed for Axis `120465` still carries the `2013-04-07` Sunday `0.0` row.
  4. `data/processed/scheme_code_crosswalk.csv` is local/git-ignored (`data/processed/*.csv`); this report serves as the version-controlled reference.
