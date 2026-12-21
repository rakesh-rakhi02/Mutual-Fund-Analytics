# Mutual Fund Analytics – Investor Transactions Exploration Report

**Dataset:** `data/raw/1788499980509-304c1255-08_investor_transactions (1).csv` *(read-only; unmodified)*  
**Note on Filename:** The prompt referenced `1788499983024-b042c300-01_investor_transactions.csv`; the actual file present in `data/raw/` is `1788499980509-304c1255-08_investor_transactions (1).csv`.  
**Script:** `notebooks/03_investor_transactions_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `32,778 rows × 13 columns`
- **Columns & Raw Data Types:**

| Column | Data Type | Notes |
|---|---|---|
| `investor_id` | `str` | Unique investor ID (`INV000001`–`INV005000`) |
| `transaction_date` | `str` | Parsed to `datetime` on working copy (`2024-01-01` to `2025-05-30`) |
| `amfi_code` | `int64` | Join key to `fund_master.csv` (`40/40` match) |
| `transaction_type` | `str` | Actual categories: `SIP`, `Lumpsum`, `Redemption` |
| `amount_inr` | `int64` | Transaction value in INR |
| `state` | `str` | Investor state |
| `city` | `str` | Investor city |
| `city_tier` | `str` | `T30` / `B30` |
| `age_group` | `str` | Age bucket |
| `gender` | `str` | Investor gender |
| `annual_income_lakh` | `float64` | Annual income (INR lakh) |
| `payment_mode` | `str` | `Net Banking` (`8,250`), `Cheque` (`8,228`), `UPI` (`8,154`), `Mandate` (`8,146`) |
| `kyc_status` | `str` | `Verified` (`30,146`), `Pending` (`2,632`) |

- **Missing values:** `0` across all 13 columns.
- **Exact duplicate rows:** `0`.

## 2. Investor Analysis
- **Total unique investors:** `5,000`
- **Average total value per investor:** `₹704,316.09`
- **Median total value per investor:** `₹606,564.00`
- **Transactions per investor:** mean `6.56`, median `7.00`, std `3.45`, min `1`, Q1 `4`, Q3 `10`, max `12`.

### Top 10 Investors by Total Transaction Value
| Investor ID | Transactions | Total Value (INR) | Avg Transaction (INR) |
|---|---:|---:|---:|
| `INV003288` | 12 | 3,480,685 | 290,057.08 |
| `INV001999` | 12 | 3,179,916 | 264,993.00 |
| `INV004605` | 11 | 2,882,975 | 262,088.64 |
| `INV000477` | 10 | 2,846,388 | 284,638.80 |
| `INV001692` | 11 | 2,751,086 | 250,098.73 |
| `INV002039` | 11 | 2,713,616 | 246,692.36 |
| `INV001771` | 8 | 2,695,710 | 336,963.75 |
| `INV002553` | 12 | 2,668,557 | 222,379.75 |
| `INV002707` | 11 | 2,651,584 | 241,053.09 |
| `INV002245` | 12 | 2,623,784 | 218,648.67 |

## 3. Transaction Analysis
Actual `transaction_type` categories contain **no literal `"Purchase"` label**; purchases/inflows are defined explicitly as **`SIP + Lumpsum`**.

| Transaction Type | Count | Share (%) | Total (INR) | Mean (INR) | Median (INR) | Min (INR) | Max (INR) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `SIP` | 19,716 | 60.15% | 217,233,491 | 11,018.13 | 5,139 | 400 | 59,998 |
| `Lumpsum` | 8,095 | 24.70% | 2,059,821,448 | 254,456.02 | 251,770 | 4,541 | 594,649 |
| `Redemption` | 4,967 | 15.15% | 1,244,525,491 | 250,558.79 | 247,511 | 4,550 | 597,498 |

- **Total Purchase Amount (`SIP + Lumpsum`):** `₹2,277,054,939` (`₹227.71 Cr`)
- **Total Redemption Amount:** `₹1,244,525,491` (`₹124.45 Cr`)
- **Net Flow (`Purchase − Redemption`):** **`+₹1,032,529,448` (`+₹103.25 Cr`)**
- **Overall Mean / Median / Min / Max:** `₹107,437.32` / `₹17,782.50` / `₹400` / `₹597,498`
- **Key Insight:** While `SIP` accounts for **60.2%** of transaction *count*, `Lumpsum` drives **58.5%** of total transaction *value* (nearly 10× higher total value than SIP).

## 4. Time-Based Analysis (`2024-01-01` to `2025-05-30`)
| Period | Months | Txn Count | Total Value (INR Cr) | Avg Txn (INR) |
|---|---:|---:|---:|---:|
| `2024` (full year) | 12 | 23,210 | 250.06 | 107,739.48 |
| `2025` (partial: Jan–May) | 5 | 9,568 | 102.09 | 106,704.35 |

- **Highest transaction count month:** `2025-01` (`2,020` txns)
- **Lowest transaction count month:** `2025-02` (`1,754` txns — February has 28 days)
- **Highest transaction amount month:** `2024-08` (`₹227,805,125` / `₹22.78 Cr`)
- **Lowest transaction amount month:** `2025-02` (`₹182,923,366` / `₹18.29 Cr`)

## 5. Fund Analysis
- **Unique schemes transacted:** `40 / 40` (zero unmatched `amfi_code` values against `fund_master.csv` internally; *live MFAPI code discrepancies remain as documented in `reports/nav_code_discrepancy.md`*).
- **Most frequently transacted scheme:** `148568` (*Mirae Asset Emerging Bluechip Fund - Regular - Growth*, `883` txns, `₹9.95 Cr`).
- **Highest value scheme:** `102885` (*UTI Nifty 50 Index Fund - Regular - Growth*, `₹10.04 Cr`, `833` txns).

### Top 10 Schemes by Total Transaction Value
| AMFI Code | Scheme Name (`fund_master`) | Txns | Total (Cr) | Purchase (INR) | Redemption (INR) | Net Flow (INR) |
|---:|---|---:|---:|---:|---:|---:|
| `102885` | UTI Nifty 50 Index Fund - Regular - Growth | 833 | 10.04 | 65,119,944 | 35,254,974 | +29,864,970 |
| `148568` | Mirae Asset Emerging Bluechip Fund - Regular - Growth | 883 | 9.95 | 65,300,726 | 34,181,859 | +31,118,867 |
| `119094` | Axis Midcap Fund - Regular - Growth | 846 | 9.74 | 58,606,952 | 38,777,522 | +19,829,430 |
| `119095` | Axis Small Cap Fund - Regular - Growth | 863 | 9.70 | 65,377,690 | 31,592,970 | +33,784,720 |
| `119551` | SBI Bluechip Fund - Regular Plan - Growth | 855 | 9.50 | 62,470,966 | 32,570,247 | +29,900,719 |
| `120506` | ICICI Pru Value Discovery Fund - Regular - Growth | 828 | 9.35 | 59,643,310 | 33,832,456 | +25,810,854 |
| `101208` | ABSL Liquid Fund - Regular - Growth | 840 | 9.29 | 58,254,744 | 34,676,784 | +23,577,960 |
| `118636` | Nippon India Gilt Securities Fund - Regular - Growth | 856 | 9.29 | 60,994,530 | 31,909,389 | +29,085,141 |
| `102886` | UTI Mid Cap Fund - Regular - Growth | 815 | 9.24 | 61,722,145 | 30,708,835 | +31,013,310 |
| `100025` | HDFC Short Term Debt Fund - Regular - Growth | 794 | 9.22 | 59,779,797 | 32,432,245 | +27,347,552 |

## 6. Data-Quality Checks & Anomalies (All Original Records Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact duplicate rows | `0` |
| Near-duplicate rows `(investor_id, date, amfi_code, type, amount)` | `0` |
| Invalid / non-positive amounts (`<= 0` or `NaN`) | `0` |
| Invalid / unparseable dates | `0` |
| Unexpected transaction types | `0` |
| Investor demographic inconsistency across rows | `0` across `state`, `city`, `city_tier`, `age_group`, `gender` |

### Notable Domain Anomalies Flagged
1. **Pending KYC transactions (`2,632` rows, `8.03%`, `₹28.74 Cr`):** `1,585` SIP, `669` Lumpsum, and `378` **Redemption** transactions occurred while `kyc_status = 'Pending'` — including 2 of the top 5 largest single transactions (`₹593,268` and `₹591,658`).
2. **Geographic mismatch (`Noida` → `Delhi`):** All `838` rows for city **`Noida`** are mapped to state **`Delhi`** instead of Uttar Pradesh.
3. **Per-type SIP upper outliers (`1,063` rows):** Using overall `3×IQR` (`₹747,838`) flags `0` rows because `Lumpsum`/`Redemption` pull `Q3` high; computed per type, **`SIP`** has `1,063` rows above its `3×IQR` fence (`₹47,866.75`, max `₹59,998`). `Lumpsum` and `Redemption` have `0` outliers against their own `3×IQR` fences (`₹1.10M` / `₹1.08M`).
4. **Right-tail concentration:** 99th percentile transaction amount is `₹524,119.43` (`328` rows `>= P99`, max `₹597,498`).

## 7. Visualizations (`reports/figures/`)
1. `transaction_type_distribution.png` – Count and total value (INR Cr) by transaction type.
2. `monthly_transaction_trend.png` – Monthly transaction count trend (Jan 2024 – May 2025).
3. `monthly_transaction_amount.png` – Monthly total transaction value (INR Cr).
4. `top_10_investors.png` – Top 10 investors by total transaction value (INR Lakh).
5. `top_10_schemes.png` – Top 10 schemes by total transaction value (INR Cr).
6. `purchase_vs_redemption.png` – Monthly and top-10-scheme comparison of Purchase (`SIP + Lumpsum`) vs. `Redemption`.
7. `transaction_amount_distribution.png` – Log-scale histogram and per-type boxplot showing bimodal SIP vs. Lumpsum/Redemption scales.
