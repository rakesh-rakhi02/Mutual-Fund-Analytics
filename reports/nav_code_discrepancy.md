# HDFC Mutual Fund Scheme Code Discrepancy Report

## Summary
The assignment specifies scheme code **`125497`** for **HDFC Top 100 Direct**, but live verification against the MFAPI endpoint (`https://api.mfapi.in/mf/`) proves that code **`125497`** belongs to **SBI Small Cap Fund - Direct Plan - Growth** (`SBI Mutual Fund`), **not** HDFC Mutual Fund.

Because of this mismatch, **code `125497` cannot be treated as HDFC Top 100 / HDFC Large Cap**, and the HDFC portion of the assignment **cannot be marked fully confirmed** until the assignment provider confirms whether `119018` should be used instead.

## Live MFAPI Verification Comparison

Verified directly against `https://api.mfapi.in/mf/{scheme_code}` on **2026-12-19**:

| Field | Assignment Code: `125497` | Existing HDFC Code: `119018` |
|---|---|---|
| **Endpoint** | `https://api.mfapi.in/mf/125497` | `https://api.mfapi.in/mf/119018` |
| **Fund House** | `SBI Mutual Fund` | `HDFC Mutual Fund` |
| **Scheme Name** | `SBI SMALL CAP FUND - Direct Plan - Growth` | `HDFC Large Cap Fund - Direct Plan - Growth Option` |
| **Scheme Type** | `Open Ended Schemes` | `Open Ended Schemes` |
| **Scheme Category** | `Equity Scheme - Small Cap Fund` | `Equity Scheme - Large Cap Fund` |
| **ISIN (Growth)** | `INF200K01T51` | `INF179K01YV8` |
| **Total API Records** | 3,230 | 3,437 |
| **Date Range** | `18-11-2013` to `18-12-2026` | `01-01-2013` to `18-12-2026` |
| **Latest NAV** | `214.39350` (`18-12-2026`) | `1298.81700` (`18-12-2026`) |
| **Matches "HDFC Top 100 Direct"?** | **NO** (wrong AMC and wrong category) | **YES** (HDFC Top 100 Fund was renamed HDFC Large Cap Fund) |

## Why Code `125497` Cannot Be Treated as HDFC
1. **Fund house mismatch:** `meta.fund_house` is `SBI Mutual Fund`, not `HDFC Mutual Fund`.
2. **Category mismatch:** `meta.scheme_category` is `Equity Scheme - Small Cap Fund`, not a Large Cap fund.
3. **Identity validation safeguard:** Running `live_nav_fetch.py` with `SCHEME_CODE = 125497` correctly raises `ValueError: Incorrect fund house returned!` and refuses to save the mismatched data.
4. **No silent substitution:** Using `125497` under the filename `hdfc_top100_nav.csv` would corrupt the dataset and invalidate every downstream performance comparison.

## Related Assignment Code Discrepancies (All 5 Peer Funds)
For completeness, live MFAPI checks also caught mismatches in four of the five originally supplied peer scheme codes:

| Requested Fund | Original Code | Actual Scheme Returned by MFAPI | Verified Large Cap Direct–Growth Code |
|---|---:|---|---:|
| SBI Bluechip / Large Cap | `119551` | Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment | `119598` |
| ICICI Prudential Bluechip / Large Cap | `120503` | Axis ELSS- Tax Saver Fund - Direct Plan - Growth Option | `120586` |
| Nippon India Large Cap | `118632` | Nippon India Large Cap Fund - Direct Plan - Growth Option *(match)* | `118632` |
| Axis Bluechip / Large Cap | `119092` | HDFC Money Market Fund - Direct Plan - Growth Option | `120465` |
| Kotak Bluechip / Large Cap | `120841` | Quant Mid Cap Fund - Direct Plan - Growth Option | `120152` |

## Current Project State & Recommendation
- `live_nav_fetch.py` uses **`119018`** (`HDFC Large Cap Fund - Direct Plan - Growth Option`) and keeps strict fund-house and scheme-name validation enabled.
- The existing dataset `data/raw/hdfc_top100_nav.csv` (**3,437 rows**, `2013-01-01` to `2026-12-18`, 0 missing values, 0 duplicates, all NAVs > 0) is preserved.
- **Action required (Blocked):** Confirm with the assignment provider whether HDFC Large Cap Direct–Growth (`119018`) is the intended replacement for the erroneous code `125497`.
