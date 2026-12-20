# HDFC Mutual Fund Scheme Code Discrepancy Report

## Summary
The assignment specifies scheme code **`125497`** for **HDFC Top 100 Fund – Direct Plan – Growth**, but live verification against MFAPI (`https://api.mfapi.in/mf/`) proves that **`125497`** is an **incorrect assignment code** belonging to **SBI Small Cap Fund - Direct Plan - Growth** (`SBI Mutual Fund`).

After verifying both MFAPI metadata and official HDFC Mutual Fund renaming documentation, **scheme code `119018`** (**`HDFC Large Cap Fund - Direct Plan - Growth Option`**, ISIN **`INF179K01YV8`**) is confirmed as the **exact renamed HDFC Top 100 Direct–Growth scheme** and is used as the verified HDFC alternative in this project.

## Official Renaming Confirmation (HDFC Top 100 → HDFC Large Cap)
- **Effective date:** **January 1, 2025** (official HDFC Mutual Fund notice).
- **Name change:** *HDFC Top 100 Fund* was renamed ***HDFC Large Cap Fund*** to reflect its SEBI Large-Cap category clearly.
- **Unchanged identity:** ISIN **`INF179K01YV8`** (Direct Plan – Growth Option), investment strategy (predominantly top 100 large-cap stocks), fund managers, risk profile, and scheme terms all remained unchanged.
- Sources:
  - [HDFC Mutual Fund Notice](https://www.hdfcfund.com/)
  - [Morningstar India – INF179K01YV8](https://www.morningstar.in/)

## Live MFAPI Verification Comparison

| Field | Assignment-Provided Code: `125497` *(Incorrect)* | Verified HDFC Alternative: `119018` *(Renamed Scheme)* |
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
| **Matches "HDFC Top 100 Direct"?** | **NO** (wrong AMC and wrong category) | **YES** (official rename effective Jan 1, 2025) |

## Live MFAPI Search Evidence (Verified 2026-12-20)
- `GET https://api.mfapi.in/mf/search?q=HDFC+Top+100` → **`0` results** (old name removed from active AMFI/MFAPI feed).
- `GET https://api.mfapi.in/mf/search?q=Top+100+Direct` → `15` results (IDBI, LIC Nomura, Sundaram, JPMorgan) — **`0` HDFC schemes**.
- `GET https://api.mfapi.in/mf/search?q=HDFC+Large+Cap` → `12` results, including **`119018 | HDFC Large Cap Fund - Direct Plan - Growth Option`** (the only pure Large Cap Direct–Growth entry; others are Focused Large-Cap `118927` and Large & Mid Cap `130498`).

## Why Code `125497` Cannot Be Treated as HDFC
1. **Fund house mismatch:** `meta.fund_house` is `SBI Mutual Fund`, not `HDFC Mutual Fund`.
2. **Category mismatch:** `meta.scheme_category` is `Equity Scheme - Small Cap Fund`, not `Large Cap Fund`.
3. **Validation safeguard:** `live_nav_fetch.py` enforces strict checks on `scheme_code`, `fund_house`, `scheme_category`, `scheme_name`, and `isin_growth` (`INF179K01YV8`), raising `ValueError` for mismatched funds.
4. **No mislabeling:** SBI data was never saved or labeled as HDFC data.

## Related Assignment Code Discrepancies (All 5 Peer Funds)
| Requested Fund | Original Code | Actual Scheme Returned by MFAPI | Verified Large Cap Direct–Growth Code |
|---|---:|---|---:|
| SBI Bluechip / Large Cap | `119551` | Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment | `119598` |
| ICICI Prudential Bluechip / Large Cap | `120503` | Axis ELSS- Tax Saver Fund - Direct Plan - Growth Option | `120586` |
| Nippon India Large Cap | `118632` | Nippon India Large Cap Fund - Direct Plan - Growth Option *(match)* | `118632` |
| Axis Bluechip / Large Cap | `119092` | HDFC Money Market Fund - Direct Plan - Growth Option | `120465` |
| Kotak Bluechip / Large Cap | `120841` | Quant Mid Cap Fund - Direct Plan - Growth Option | `120152` |

## Resolution & Status
- **Assignment-provided code (`125497`):** Incorrect (SBI Small Cap Fund). **Do not use.**
- **Verified HDFC alternative (`119018`):** Confirmed via live MFAPI metadata, ISIN (`INF179K01YV8`), and official HDFC Mutual Fund renaming effective **January 1, 2025**.
- **`live_nav_fetch.py`:** Fetches `119018` with strict `scheme_code`, `fund_house`, `scheme_category`, `scheme_name`, and `isin_growth` validation and saves to `data/raw/hdfc_top100_nav.csv` (`3,437` rows, `2013-01-01` to `2026-12-18`, 0 missing, 0 duplicates, all NAVs > 0).
- **Task 4 Status:** **Completed using verified alternative (`119018`)** — clearly documented as distinct from the erroneous assignment-provided code (`125497`). Mention this discrepancy when submitting to the assignment provider.
