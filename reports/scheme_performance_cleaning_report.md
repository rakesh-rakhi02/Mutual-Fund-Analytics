# Scheme Performance Cleaning & Validation Report

**Generated:** `2026-12-23 18:21:39`  
**Script:** `scripts/clean_scheme_performance.py`  
**Input (Read-Only):** `data/raw/1788499985420-bb134abf-07_scheme_performance.csv`  
**Output (Cleaned):** `data/processed/scheme_performance_cleaned.csv`  
**Raw SHA-256 (unchanged verified):** `87088B49BF49587F729673ED9BDA0CFEE1DD72194160F609F0D133A74C54A702` (`6,592` bytes)  

---

## 1. Row Count & Deduplication Summary

| Metric | Value |
|---|---:|
| Original row count | `40` |
| Cleaned row count | `40` |
| Columns preserved | `19` |
| Unique `amfi_code` | `40` |
| Exact duplicate rows removed | `0` |
| Records removed total | `0` *(no valid or suspicious rows deleted)* |
| Mathematically invalid records | `0` (`0` field issue(s)) |
| Suspicious records flagged for manual review | `3` unique scheme(s) (`6` issue(s)) |
| Cross-category return `1.5×IQR` flags | `15` cell(s) (expected Equity vs. Debt spread) |

## 2. Missing & Non-Numeric Values per Column

| Column | Missing (`NaN`) | Non-Numeric Detected |
|---|---:|---:|
| `amfi_code` | `0` | `0` |
| `scheme_name` | `0` | `0` |
| `fund_house` | `0` | `0` |
| `category` | `0` | `0` |
| `plan` | `0` | `0` |
| `return_1yr_pct` | `0` | `0` |
| `return_3yr_pct` | `0` | `0` |
| `return_5yr_pct` | `0` | `0` |
| `benchmark_3yr_pct` | `0` | `0` |
| `alpha` | `0` | `0` |
| `beta` | `0` | `0` |
| `sharpe_ratio` | `0` | `0` |
| `sortino_ratio` | `0` | `0` |
| `std_dev_ann_pct` | `0` | `0` |
| `max_drawdown_pct` | `0` | `0` |
| `aum_crore` | `0` | `0` |
| `expense_ratio_pct` | `0` | `0` |
| `morningstar_rating` | `0` | `0` |
| `risk_grade` | `0` | `0` |

## 3. Expense Ratio Validation (`[0.1%, 2.5%]`)

| Metric | Value |
|---|---:|
| Minimum `expense_ratio_pct` | `0.55%` |
| Maximum `expense_ratio_pct` | `1.64%` |
| Negative values (`< 0%`) | `0` |
| Below `0.1%` | `0` |
| Above `2.5%` | `0` |
| **Total violations** | **`0`** |

## 4. Return & Risk Metric Ranges

### Return Metrics
| Column | Min | Median | Max |
|---|---:|---:|---:|
| `return_1yr_pct` | `4.26%` | `14.62%` | `24.93%` |
| `return_3yr_pct` | `5.14%` | `14.21%` | `23.39%` |
| `return_5yr_pct` | `5.43%` | `14.19%` | `23.80%` |
| `benchmark_3yr_pct` | `3.96%` | `13.09%` | `22.16%` |

### Risk Metrics
| Column | Min | Median | Max |
|---|---:|---:|---:|
| `alpha` | `0.51` | `1.21` | `1.98` |
| `beta` | `0.22` | `0.96` | `1.04` |
| `sharpe_ratio` | `0.80` | `0.93` | `7.68` |
| `sortino_ratio` | `1.03` | `1.44` | `10.37` |
| `std_dev_ann_pct` | `0.50` | `14.00` | `25.00` |
| `max_drawdown_pct` | `-33.50` | `-20.60` | `-2.23` |

### Scheme AUM (`aum_crore`)
- Min: `979` Cr · Median: `26,713` Cr · Max: `49,046` Cr
- **Reporting Date Policy:** No reporting date column exists in the source CSV, and none was invented or added.

## 5. Records Flagged (Invalid vs. Suspicious Manual Review)

| `amfi_code` | Scheme Name | Category | Classification | Field | Value | Reason |
|---:|---|---|---|---|---:|---|
| `120507` | ICICI Pru Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sharpe_ratio` | `7.68` | Unusually high (> 3.0); verify risk-free rate & volatility floor |
| `120507` | ICICI Pru Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sortino_ratio` | `10.37` | Unusually high (> 5.0); likely low-volatility Debt artifact |
| `120844` | Kotak Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sharpe_ratio` | `6.18` | Unusually high (> 3.0); verify risk-free rate & volatility floor |
| `120844` | Kotak Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sortino_ratio` | `9.7` | Unusually high (> 5.0); likely low-volatility Debt artifact |
| `101208` | ABSL Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sharpe_ratio` | `5.14` | Unusually high (> 3.0); verify risk-free rate & volatility floor |
| `101208` | ABSL Liquid Fund - Regular - Growth | Liquid | **SUSPICIOUS_REVIEW** | `sortino_ratio` | `8.76` | Unusually high (> 5.0); likely low-volatility Debt artifact |

## 6. Return-Value Anomalies (Pooled `1.5×IQR` Statistical Check)

Note: Because `34` Equity schemes and `6` Debt schemes share one pool, pooled IQR fences flag Liquid/Gilt (low return) and Small Cap (high return) funds as **legitimate asset-class dispersion**, not data errors.

| `amfi_code` | Scheme Name | Category | Column | Value | Pooled `1.5×IQR` Fence | Interpretation |
|---:|---|---|---|---:|---|---|
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | Small Cap | `return_1yr_pct` | `24.56%` | `[4.75%, 23.38%]` | Legitimate Small Cap higher-return profile vs. pool |
| `120844` | Kotak Liquid Fund - Regular - Growth | Liquid | `return_1yr_pct` | `4.26%` | `[4.75%, 23.38%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `101207` | ABSL Small Cap Fund - Regular - Growth | Small Cap | `return_1yr_pct` | `24.93%` | `[4.75%, 23.38%]` | Legitimate Small Cap higher-return profile vs. pool |
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | Small Cap | `return_3yr_pct` | `23.39%` | `[6.26%, 21.65%]` | Legitimate Small Cap higher-return profile vs. pool |
| `119599` | SBI Small Cap Fund - Direct Plan - Growth | Small Cap | `return_3yr_pct` | `23.14%` | `[6.26%, 21.65%]` | Legitimate Small Cap higher-return profile vs. pool |
| `119120` | SBI Magnum Gilt Fund - Regular Plan - Growth | Gilt | `return_3yr_pct` | `6.07%` | `[6.26%, 21.65%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `118636` | Nippon India Gilt Securities Fund - Regular - Growth | Gilt | `return_3yr_pct` | `5.31%` | `[6.26%, 21.65%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `120844` | Kotak Liquid Fund - Regular - Growth | Liquid | `return_3yr_pct` | `6.18%` | `[6.26%, 21.65%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `101207` | ABSL Small Cap Fund - Regular - Growth | Small Cap | `return_3yr_pct` | `22.38%` | `[6.26%, 21.65%]` | Legitimate Small Cap higher-return profile vs. pool |
| `101208` | ABSL Liquid Fund - Regular - Growth | Liquid | `return_3yr_pct` | `5.14%` | `[6.26%, 21.65%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | Small Cap | `benchmark_3yr_pct` | `22.16%` | `[4.56%, 20.90%]` | Legitimate Small Cap higher-return profile vs. pool |
| `119599` | SBI Small Cap Fund - Direct Plan - Growth | Small Cap | `benchmark_3yr_pct` | `22.01%` | `[4.56%, 20.90%]` | Legitimate Small Cap higher-return profile vs. pool |
| `119120` | SBI Magnum Gilt Fund - Regular Plan - Growth | Gilt | `benchmark_3yr_pct` | `4.47%` | `[4.56%, 20.90%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `118636` | Nippon India Gilt Securities Fund - Regular - Growth | Gilt | `benchmark_3yr_pct` | `4.42%` | `[4.56%, 20.90%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |
| `101208` | ABSL Liquid Fund - Regular - Growth | Liquid | `benchmark_3yr_pct` | `3.96%` | `[4.56%, 20.90%]` | Legitimate Debt/Liquid lower-return profile vs. Equity-heavy pool |

## 7. Dataset-Level Synthetic-Data Diagnostics (Preserved Unchanged)

1. **Sharpe ratio formula artifact:** `max |sharpe_ratio - return_3yr_pct / max(std_dev_ann_pct, 1.0)| = 0.0050` (`Rf = 0%`, volatility floored at `1.0`). This artificially inflates the `3` Liquid funds (`120507`, `120844`, `101208`) to Sharpe `5.14–7.68` and Sortino `8.76–10.37`.
2. **All-positive alpha:** `40 / 40` schemes beat their 3-year benchmark (`max |alpha - (return_3yr_pct - benchmark_3yr_pct)| = 0.0000`).
3. **Fixed volatility per category:** `all categories have 1 unique std_dev_ann_pct = True`.
4. **Liquid fund beta & drawdown:** Liquid funds carry beta `0.26–0.47` and max drawdown `-3.81%` to `-2.62%` (unusually high for real-world Liquid funds).
5. **Rating distribution:** `morningstar_rating` values present are strictly `[3, 4, 5]` (no `1`- or `2`-star funds).

## 8. Final Validation Results

| Check | Status |
|---|---|
| Numeric columns clean (0 non-numeric) | **PASS** |
| Zero missing values | **PASS** |
| Zero exact duplicate rows remaining | **PASS** |
| Unique amfi_code primary key | **PASS** |
| Expense ratio within [0.1%, 2.5%] | **PASS** |
| No mathematically invalid values | **PASS** |
| No reporting date column added | **PASS** |
| Raw file immutability (SHA-256) | **PASS** |
| **Final Cleaning Status** | **PASS (with synthetic-data review flags documented)** |
