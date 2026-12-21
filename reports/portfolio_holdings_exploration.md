# Mutual Fund Analytics – Portfolio Holdings Exploration Report

**Dataset:** `data/raw/1788499982117-e3d6ab98-09_portfolio_holdings.csv` *(read-only; unmodified)*  
**Filename Difference Note:** The prompt referenced `1788499983024-b042c300-01_portfolio_holdings.csv`; the actual file present in `data/raw/` is `1788499982117-e3d6ab98-09_portfolio_holdings.csv`.  
**Joined Reference:** `data/raw/1788499983024-b042c300-01_fund_master.csv` *(left join on `amfi_code`)*  
**Script:** `notebooks/04_portfolio_holdings_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview & Schema Reality Check
- **Shape:** `322 rows × 8 columns`
- **Columns & Data Types:**

| Column | Data Type | Notes |
|---|---|---|
| `amfi_code` | `int64` | Mutual fund scheme join key (`34` unique Equity schemes) |
| `stock_symbol` | `str` | Underlying stock ticker (`30` unique stocks) |
| `stock_name` | `str` | Company name |
| `sector` | `str` | Sector (`14` unique sectors) |
| `weight_pct` | `float64` | Reported holding weight (%) within scheme |
| `market_value_cr` | `float64` | Reported holding market value (INR Crore) |
| `current_price_inr` | `float64` | Stock price (INR) |
| `portfolio_date` | `str` | Single snapshot date: `2025-12-31` |

- **Missing values:** `0` across all 8 columns.
- **Exact duplicate rows:** `0`.
- **Important Schema Difference (No `investor_id`):** This dataset contains **scheme-level equity stock holdings**, **not** investor-level mutual fund holdings. Therefore, *unique investors*, *highest-value investors*, and *investor-level concentration* cannot be computed from this CSV and are **not fabricated**. Instead, holding-level and **scheme-level** concentration (HHI, top-3 weight, max single-stock weight) are analyzed.

## 2. Portfolio Value Analysis
- **Total Market Value (all 322 holdings):** **`₹324,848.62 Cr`**
- **Holding-level (`n=322`):** Mean `₹1,008.85 Cr` | Median `₹1,045.67 Cr` | Std `₹543.83 Cr` | Min `₹55.74 Cr` (`CIPLA` in `120505`) | Max `₹1,999.50 Cr` (`HCLTECH` in `118633`).
- **Scheme-level (`n=34`):** Mean `₹9,554.37 Cr` | Median `₹9,654.78 Cr` | Min `₹4,869.31 Cr` | Max `₹14,581.81 Cr`.
- **Holdings count per scheme:** Mean `9.47`, median `9.50`, min `8`, max `12` (`IQR: 8–10`).

## 3. Fund, Fund House & Category Analysis

### Top 10 Schemes by Total Portfolio Value
| AMFI Code | Scheme Name (`fund_master`) | Fund House | Sub-Category | Stocks | Total MV (INR Cr) |
|---:|---|---|---|---:|---:|
| `149324` | DSP Small Cap Fund - Regular - Growth | DSP Mutual Fund | Small Cap | 12 | 14,581.81 |
| `120841` | Kotak Bluechip Fund - Regular - Growth | Kotak Mahindra MF | Large Cap | 10 | 13,663.82 |
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | SBI Mutual Fund | Small Cap | 12 | 13,184.81 |
| `120504` | ICICI Pru Bluechip Fund - Direct - Growth | ICICI Prudential MF | Large Cap | 11 | 12,844.50 |
| `118633` | Nippon India Large Cap Fund - Direct - Growth | Nippon India MF | Large Cap | 11 | 11,787.88 |
| `102887` | UTI Flexi Cap Fund - Regular - Growth | UTI Mutual Fund | Flexi Cap | 10 | 11,535.15 |
| `102886` | UTI Mid Cap Fund - Regular - Growth | UTI Mutual Fund | Mid Cap | 11 | 11,520.60 |
| `148567` | Mirae Asset Large Cap Fund - Regular - Growth | Mirae Asset MF | Large Cap | 8 | 11,502.67 |
| `120842` | Kotak Emerging Equity Fund - Regular - Growth | Kotak Mahindra MF | Mid Cap | 10 | 11,311.93 |
| `120843` | Kotak Flexicap Fund - Regular - Growth | Kotak Mahindra MF | Flexi Cap | 10 | 11,130.85 |

### Fund-House-Wise Portfolio Distribution
| Fund House | Schemes | Holdings | Total MV (INR Cr) | Share (%) |
|---|---:|---:|---:|---:|
| Axis Mutual Fund | 4 | 40 | 39,777.99 | 12.25% |
| Nippon India MF | 4 | 37 | 39,335.23 | 12.11% |
| SBI Mutual Fund | 4 | 41 | 37,524.92 | 11.55% |
| ICICI Prudential MF | 4 | 36 | 37,203.97 | 11.45% |
| Kotak Mahindra MF | 3 | 30 | 36,106.60 | 11.11% |
| DSP Mutual Fund | 3 | 30 | 31,912.10 | 9.82% |
| UTI Mutual Fund | 3 | 30 | 30,364.76 | 9.35% |
| HDFC Mutual Fund | 4 | 35 | 30,047.22 | 9.25% |
| Mirae Asset MF | 3 | 25 | 26,443.84 | 8.14% |
| Aditya Birla Sun Life MF | 2 | 18 | 16,131.99 | 4.97% |

### Equity vs. Debt Allocation
- **Equity:** **`34 / 34`** schemes present (`322` holdings, **`₹324,848.62 Cr` = `100.0%`**).
- **Debt:** **`0 / 6`** schemes present (`₹0` = `0.0%`) — all 6 absent `fund_master.csv` schemes are Debt funds (`119120`, `100025`, `120507`, `118636`, `120844`, `101208`), consistent with this file containing equity stock holdings only.

## 4. Allocation & Scheme-Level Concentration Analysis

### Sub-Category Allocation
| Sub-Category | Schemes | Holdings | Total MV (INR Cr) | Share (%) |
|---|---:|---:|---:|---:|
| Large Cap | 14 | 134 | 133,227.91 | 41.01% |
| Small Cap | 6 | 61 | 64,605.16 | 19.89% |
| Mid Cap | 7 | 64 | 63,050.59 | 19.41% |
| Flexi Cap | 2 | 20 | 22,666.00 | 6.98% |
| Value | 1 | 9 | 9,865.87 | 3.04% |
| Index/ETF | 1 | 8 | 9,182.91 | 2.83% |
| Large & Mid Cap | 1 | 8 | 7,787.69 | 2.40% |
| Index | 1 | 9 | 7,309.01 | 2.25% |
| ELSS | 1 | 9 | 7,153.48 | 2.20% |

### Top 5 Sectors
Banking (`19.34%`, `₹62,840.29 Cr`, `60` holdings), IT (`11.84%`, `₹38,477.11 Cr`), Pharma (`10.65%`, `₹34,606.10 Cr`), Automobile (`10.56%`, `₹34,296.97 Cr`), Utilities (`7.73%`, `₹25,108.63 Cr`).

### Most Concentrated Schemes (by Herfindahl–Hirschman Index on `weight_pct`)
- `119092` (*Axis Bluechip Fund - Regular - Growth*): **HHI `2,064.5`**, max stock **`38.18%`**, top-3 **`64.84%`** (`10` stocks).
- `101207` (*ABSL Small Cap Fund - Regular - Growth*): **HHI `2,007.0`**, max stock **`35.07%`**, top-3 **`66.34%`** (`8` stocks).
- `119599` (*SBI Small Cap Fund - Direct Plan - Growth*): **HHI `1,747.5`**, max stock **`28.25%`**, top-3 **`62.33%`** (`8` stocks).
- `102885` (*UTI Nifty 50 Index Fund - Regular - Growth*): **HHI `1,747.1`**, max stock **`28.95%`**, top-3 **`65.02%`** (`9` stocks).

*(Real Indian equity mutual funds are typically capped below 10% single-stock weight by SEBI diversification rules; `35%`–`38%` single-stock weights reflect the synthetic nature of this dataset.)*

## 5. Risk Analysis
| Risk Category | Schemes | Holdings | Total MV (INR Cr) | Share (%) |
|---|---:|---:|---:|---:|
| Moderate | 16 | 151 | 149,719.83 | 46.09% |
| High | 8 | 73 | 70,204.07 | 21.61% |
| Very High | 6 | 61 | 64,605.16 | 19.89% |
| Moderately High | 4 | 37 | 40,319.56 | 12.41% |
| Low | 0 | 0 | 0.00 | 0.00% *(Debt absent)* |

- **High + Very High Risk Exposure:** **`14 / 34` schemes**, **`₹134,809.23 Cr` (`41.50%` of total holdings value)** — led by `149324` (*DSP Small Cap*, `₹14,581.81 Cr`), `119598` (*SBI Small Cap*, `₹13,184.81 Cr`), and `102886` (*UTI Mid Cap*, `₹11,520.60 Cr`).

## 6. Data-Quality Checks & Critical Anomalies (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact duplicate rows | `0` |
| Duplicate `(amfi_code, stock_symbol, portfolio_date)` | `0` |
| Invalid / non-positive weight, MV, or price | `0` |
| Invalid `portfolio_date` | `0` |
| Unmatched `amfi_code` in holdings vs. `fund_master` | `0` |
| `fund_master` schemes absent from holdings | **`6`** (strictly all `6` Debt funds) |
| Weight sums outside `[99.5%, 100.5%]` | `0` (range: **`99.98%`–`100.02%`**) |
| `3×IQR` outliers on `market_value_cr` | `0` (upper fence `₹4,368.90 Cr`) |

### Major Analytical Anomaly Discovered
- **`weight_pct` and `market_value_cr` are NOT proportional within schemes:**
  - Average within-scheme Pearson correlation: **`0.0585`** *(expected `~1.00` in consistent holdings data)*.
  - Average CV of implied scheme AUM (`market_value_cr / (weight_pct / 100)`): **`0.7995`** *(expected `~0.00`)*.
  - Example: in `120505`, `CIPLA` has **`17.29%` weight** yet only **`₹55.74 Cr`** market value; in `119551`, `MARUTI` has **`7.20%` weight** yet **`₹1,982.33 Cr`** market value (while `HCLTECH` has `18.22%` weight and only `₹177.35 Cr`).
  - **Implication:** Do **not** mix `weight_pct` and `market_value_cr` interchangeably for implied AUM calculations; treat them as independent synthetic columns.

## 7. Visualizations (`reports/figures/`)
1. `portfolio_value_distribution.png` – Holding-level and scheme-level market value distributions (INR Cr).
2. `top_10_schemes_portfolio.png` – Top 10 schemes by total portfolio market value (INR Cr).
3. `fund_house_allocation.png` – Fund-house-wise portfolio value distribution (INR Cr).
4. `category_allocation.png` – Sub-category allocation across all 34 Equity schemes.
5. `equity_vs_debt_allocation.png` – Equity (`100%`) vs. Debt (`0%`) value and scheme coverage comparison against `fund_master.csv`.
6. `risk_category_distribution.png` – Portfolio value and holding count by risk category.
7. `investor_portfolio_concentration.png` – Scheme-level HHI concentration (clearly labeled that `investor_id` is absent from this dataset).
