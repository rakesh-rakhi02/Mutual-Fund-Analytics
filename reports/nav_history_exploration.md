# Mutual Fund Analytics – NAV History Exploration Report

**Dataset:** `data/raw/1788499983331-4389156d-02_nav_history.csv` *(read-only; unmodified)*  
**Joined Reference:** `data/raw/1788499983024-b042c300-01_fund_master.csv` *(read-only; left join on `amfi_code`)*  
**Script:** `notebooks/02_nav_history_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Shape, Columns & Data Types
- **Shape:** `46,000 rows × 3 columns`
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Working-Copy Dtype | Notes |
|---|---|---|---|
| `amfi_code` | `int64` | `int64` | Scheme join key |
| `date` | `str` | `datetime64[us]` | `0` unparseable dates |
| `nav` | `float64` | `float64` | `0` non-numeric values |

## 2–4. Coverage & Date Range
- **Unique `amfi_code` values:** `40`
- **Records per scheme:** Exactly **`1,150`** for all `40` schemes (`40 × 1,150 = 46,000`)
- **Earliest NAV date:** `2022-01-03`
- **Latest NAV date:** `2026-05-29`
- **Unique calendar dates:** `1,150`
- **Weekend records (Sat/Sun):** `0`

## 5–7 & 12. Data Quality Checks
| Check | Result |
|---|---|
| Missing values (raw) | `0` |
| Exact duplicate rows | `0` |
| Duplicate `(amfi_code, date)` pairs | `0` |
| Invalid/unparseable dates | `0` |
| Invalid / non-positive NAV (`<= 0`) | `0` |

## 8. Overall NAV Summary Statistics
| Metric | Value (INR) |
|---|---:|
| Minimum NAV | `26.1366` |
| Maximum NAV | `4,268.5497` |
| Average NAV | `269.5703` |
| Median NAV | `122.7321` |
| Std Dev NAV | `577.1871` |

*(NAV distribution is heavily right-skewed because high-NAV liquid/large-cap schemes such as Kotak Liquid Fund `120844` pull the mean well above the median.)*

## 9. Highest & Lowest NAV Schemes
- **Highest single NAV:** **`4,268.5497`** (`120844` – *Kotak Liquid Fund - Regular - Growth*, `2026-05-29`)
- **Lowest single NAV:** **`26.1366`** (`100025` – *HDFC Short Term Debt Fund - Regular - Growth*, `2022-01-27`)

### Top 5 Schemes by Maximum NAV
| AMFI Code | Fund House | Scheme Name (from `fund_master`) | Max NAV | Min NAV | Mean NAV |
|---:|---|---|---:|---:|---:|
| `120844` | Kotak Mahindra MF | Kotak Liquid Fund - Regular - Growth | 4,268.5497 | 3,180.6318 | 3,705.8763 |
| `125497` | HDFC Mutual Fund | HDFC Top 100 Fund - Direct Plan - Growth | 1,286.0621 | 529.6352 | 797.4545 |
| `101206` | Aditya Birla Sun Life MF | ABSL Frontline Equity Fund - Regular - Growth | 808.0982 | 297.0795 | 435.9755 |
| `100016` | HDFC Mutual Fund | HDFC Top 100 Fund - Regular Plan - Growth | 669.7236 | 411.1759 | 566.1912 |
| `149322` | DSP Mutual Fund | DSP Top 100 Equity Fund - Regular - Growth | 658.5042 | 296.9505 | 439.1766 |

### Bottom 5 Schemes by Minimum NAV
| AMFI Code | Fund House | Scheme Name (from `fund_master`) | Min NAV | Max NAV | Mean NAV |
|---:|---|---|---:|---:|---:|
| `100025` | HDFC Mutual Fund | HDFC Short Term Debt Fund - Regular - Growth | 26.1366 | 32.6726 | 29.1004 |
| `148569` | Mirae Asset MF | Mirae Asset Tax Saver Fund - Regular - Growth | 28.3110 | 97.7435 | 54.5239 |
| `118636` | Nippon India MF | Nippon India Gilt Securities Fund - Regular - Growth | 30.1152 | 37.8243 | 33.6164 |
| `119093` | Axis Mutual Fund | Axis Bluechip Fund - Direct - Growth | 33.0339 | 59.9798 | 43.7718 |
| `119092` | Axis Mutual Fund | Axis Bluechip Fund - Regular - Growth | 35.1288 | 56.6987 | 48.0220 |

## 10. Incomplete Historical Records Check
- **Schemes with fewer than `1,150` records:** **`0`**
- Every one of the `40` schemes has the exact same profile: **`2022-01-03` to `2026-05-29` (`1,150` records)**.

## 13 & 14. Merge with Fund Master & Unmatched Codes
- **Left join result:** `46,000 / 46,000` rows matched (`both = 46,000`, `left_only = 0`, `right_only = 0`).
- **Matched unique `amfi_code` values:** `40 / 40`
- **Only in `nav_history`:** `0`
- **Only in `fund_master`:** `0`

### Critical Mapping Caveat (Internal vs. Live MFAPI Codes)
While `nav_history.csv` and `fund_master.csv` match **100% internally** on `amfi_code`, those assignment codes come from `fund_master.csv`'s synthetic/placeholder numbering (8 AMCs use consecutive `+1` blocks). Do **not** assume they match live `api.mfapi.in` scheme codes without metadata verification:
- Example: `125497` is labeled *HDFC Top 100 Fund - Direct Plan - Growth* in `fund_master.csv`, but resolves to **SBI Small Cap Fund** live on MFAPI (verified HDFC Large Cap Direct–Growth is `119018`).
- Example: `118632` is labeled *Regular* in `fund_master.csv`, but resolves to *Direct Plan - Growth Option* live on MFAPI.
- See [`reports/nav_code_discrepancy.md`](nav_code_discrepancy.md) and [`reports/fund_master_exploration.md`](fund_master_exploration.md) for the full cross-check.

## Selected Key Schemes – Indexed Return Comparison (`2022-01-03` to `2026-05-29`, Base = 100)
| AMFI Code | Scheme Name (`fund_master`) | Start NAV (`2022-01-03`) | End NAV (`2026-05-29`) | Indexed End | Cumulative Change |
|---:|---|---:|---:|---:|---:|
| `119551` | SBI Bluechip Fund - Regular Plan - Growth | 54.3856 | 149.3216 | 274.56 | +174.56% |
| `118632` | Nippon India Large Cap Fund - Regular - Growth | 42.8339 | 110.5554 | 258.10 | +158.10% |
| `125497` | HDFC Top 100 Fund - Direct Plan - Growth | 560.1443 | 1,204.9571 | 215.12 | +115.12% |
| `120503` | ICICI Pru Bluechip Fund - Regular - Growth | 55.3983 | 118.1496 | 213.27 | +113.27% |
| `120841` | Kotak Bluechip Fund - Regular - Growth | 275.8370 | 482.1270 | 174.79 | +74.79% |
| `119092` | Axis Bluechip Fund - Regular - Growth | 38.7466 | 50.8387 | 131.21 | +31.21% |

## Visualizations (`reports/figures/`)
1. `nav_history_over_time.png` – Raw NAV (INR) trajectories for 6 selected key schemes.
2. `nav_records_per_scheme.png` – Horizontal bar chart confirming uniform `1,150` records across all 40 schemes.
3. `nav_distribution.png` – Overall histogram/KDE and category boxplot (highlighting high-NAV Kotak Liquid Fund `120844` in Debt).
4. `selected_schemes_comparison.png` – Rebased indexed comparison (Base = 100 on `2022-01-03`) for fair cross-scheme growth comparison.
