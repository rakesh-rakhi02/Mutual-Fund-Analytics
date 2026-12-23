# NAV History Cleaning & Quality Report

**Generated:** `2026-12-23 17:24:27`  
**Script:** `scripts/clean_nav.py`  
**Input (Read-Only):** `data/raw/1788499983331-4389156d-02_nav_history.csv`  
**Output (Cleaned):** `data/processed/nav_history_cleaned.csv`  
**Raw SHA-256 (unchanged verified):** `D0E6CAF7149788015B719DDA1F84D95E79FC72381F9B7702B8F7BDE85D93B91B` (`1,219,569` bytes)  

---

## 1. Cleaning Summary Metrics

| Metric | Value |
|---|---:|
| Original row count | `46,000` |
| Final row count | `64,320` |
| Unique AMFI schemes | `40` |
| Date range | `2022-01-03` to `2026-05-29` |
| Original missing NAV count (`NaN`) | `0` |
| Non-numeric / invalid NAV count | `0` |
| Zero NAV count (treated as missing before ffill) | `0` |
| Negative NAV count (treated as missing before ffill) | `0` |
| Unparseable date rows | `0` |
| Duplicates removed (`amfi_code`, `date`, keep `last`) | `0` |
| Calendar dates added (weekends & holidays) | `18,320` |
| NAV values forward-filled (within `amfi_code` only) | `18,320` |
| Remaining missing values (`nav`) | `0` |
| Remaining missing values (`date` / `amfi_code`) | `0` / `0` |
| Remaining non-positive NAV values (`<= 0`) | `0` |
| Minimum NAV | `26.1366` |
| Maximum NAV | `4268.5497` |

## 2. Validation Checks

| Check | Status | Details |
|---|---|---|
| Duplicate `(amfi_code, date)` validation | **PASS** | `0` duplicate pairs remaining |
| `NAV > 0` validation | **PASS** | `0` non-positive NAVs; `0` missing NAVs |
| Raw file immutability (SHA-256) | **PASS** | Pre- and post-run digests match identically |
| **Final cleaning status** | **PASS** | Row arithmetic: `46,000 - 0 + 18,320 = 64,320` |

## 3. Analytical Caveats & Notes

1. **Forward-filled calendar dates:** Reindexing every scheme to a continuous daily calendar grid adds weekends and holidays carrying the prior valid trading-day NAV (no fill ever crosses `amfi_code` boundaries, and no backfill is applied before a scheme's first valid NAV). Downstream daily-return volatility or Sharpe-ratio calculations should filter back to trading days (or explicitly account for zero-return non-trading days) to avoid downward-biasing volatility.
2. **High NAV check:** The maximum NAV corresponds to a cumulative Liquid fund series (`120844`), which is mathematically expected and not an error.
3. **Internal vs. live MFAPI scheme codes:** Original assignment `amfi_code` values are preserved untouched for internal joins (see `reports/mfapi_code_verification_report.md` for live MFAPI crosswalk details).
4. **CSV date serialization:** Dates are converted and validated as `datetime64` in memory and written in ISO-8601 (`YYYY-MM-DD`) format; reload downstream with `pd.read_csv(..., parse_dates=['date'])`.

## 4. Per-Scheme Summary (40 Schemes)

| `amfi_code` | Raw Rows | Calendar Dates Added | NAVs Filled | Final Rows | Remaining Missing | First Date | Last Date | Min NAV | Max NAV |
|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| `100016` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 411.1759 | 669.7236 |
| `100025` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 26.1366 | 32.6726 |
| `100033` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 93.5553 | 367.6979 |
| `101206` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 297.0795 | 808.0982 |
| `101207` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 36.9015 | 80.3517 |
| `101208` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 310.6977 | 410.1021 |
| `102885` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 83.5999 | 187.9295 |
| `102886` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 114.1285 | 169.8164 |
| `102887` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 149.9155 | 419.3008 |
| `118632` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 42.8033 | 114.4385 |
| `118633` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 45.1271 | 92.6175 |
| `118634` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 58.3669 | 138.9727 |
| `118635` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 150.4968 | 333.8906 |
| `118636` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 30.1152 | 37.8243 |
| `119092` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 35.1288 | 56.6987 |
| `119093` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 33.0339 | 59.9798 |
| `119094` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 61.5099 | 211.7678 |
| `119095` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 48.0021 | 106.8214 |
| `119120` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 41.7962 | 55.2211 |
| `119551` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 50.0295 | 151.4373 |
| `119552` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 56.4224 | 139.4982 |
| `119598` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 88.0925 | 322.0353 |
| `119599` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 78.6152 | 165.7647 |
| `120503` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 55.3983 | 118.8713 |
| `120504` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 59.4577 | 164.2321 |
| `120505` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 133.1682 | 476.3696 |
| `120506` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 202.0343 | 410.2909 |
| `120507` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 285.7447 | 388.5939 |
| `120841` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 246.6585 | 484.6292 |
| `120842` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 58.0567 | 83.2980 |
| `120843` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 44.8104 | 180.7074 |
| `120844` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 3180.6318 | 4268.5497 |
| `125497` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 529.6352 | 1286.0621 |
| `125498` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 99.5501 | 193.5136 |
| `148567` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 70.2514 | 251.6557 |
| `148568` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 79.3949 | 209.3612 |
| `148569` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 28.3110 | 97.7435 |
| `149322` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 296.9505 | 658.5042 |
| `149323` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 72.9664 | 257.6666 |
| `149324` | 1,150 | 458 | 458 | 1,608 | 0 | 2022-01-03 | 2026-05-29 | 73.6757 | 336.6937 |
