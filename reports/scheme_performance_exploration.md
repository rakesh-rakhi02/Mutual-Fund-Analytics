# Mutual Fund Analytics – Scheme Performance Exploration Report

**Dataset:** `data/raw/1788499985420-bb134abf-07_scheme_performance.csv` *(read-only; unmodified)*  
**Filename Difference Note:** The prompt referenced `1788499983024-b042c300-01_scheme_performance.csv`; the actual file present in `data/raw/` is `1788499985420-bb134abf-07_scheme_performance.csv`.  
**Joined Reference:** `data/raw/1788499983024-b042c300-01_fund_master.csv` *(used to attach `Equity`/`Debt` asset class and cross-check metadata)*  
**Script:** `notebooks/06_scheme_performance_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `40 rows × 19 columns`
- **Unique schemes (`amfi_code`):** `40` | **Unique fund houses:** `10`
- **Plans:** `Regular` (`32`), `Direct` (`8`)
- **Risk Grades (`risk_grade`):** `Moderate` (`16`), `High` (`8`), `Very High` (`6`), `Low` (`6`), `Moderately High` (`4`)
- **Note on `category` column:** Uses **sub-category** labels (`12` values: `Large Cap`, `Mid Cap`, `Small Cap`, `Flexi Cap`, `Value`, `Large & Mid Cap`, `ELSS`, `Index`, `Index/ETF`, `Liquid`, `Gilt`, `Short Duration`). Broad `Equity` / `Debt` classification was joined from `fund_master.csv`.
- **Missing values:** `0` | **Exact duplicates:** `0`.

## 2. Return Analysis (1Y, 3Y, 5Y %)
| Horizon | Mean | Median | Min | Max | Std Dev |
|---|---:|---:|---:|---:|---:|
| `return_1yr_pct` | 14.38% | 14.62% | 4.26% | 24.93% | 4.88% |
| `return_3yr_pct` | 14.09% | 14.20% | 5.14% | 23.39% | 4.62% |
| `return_5yr_pct` | 14.52% | 14.18% | 5.43% | 23.80% | 4.45% |

- **By Asset Class (joined from `fund_master`):**
  - `Equity` (`34` schemes): avg 1Y **`15.80%`** | 3Y **`15.46%`** | 5Y **`15.76%`**
  - `Debt` (`6` schemes): avg 1Y **`6.28%`** | 3Y **`6.29%`** | 5Y **`7.45%`**
- **By Plan:** `Direct` (`8` schemes) averages 3Y **`14.22%`** (expense `0.78%`); `Regular` (`32` schemes) averages 3Y **`14.06%`** (expense `1.35%`).

### Top 10 Schemes by 3-Year Return
| AMFI Code | Scheme Name | Category | Plan | 1Y | 3Y | 5Y |
|---:|---|---|---|---:|---:|---:|
| `119598` | SBI Small Cap Fund - Regular Plan - Growth | Small Cap | Regular | 24.56% | **23.39%** | 20.67% |
| `119599` | SBI Small Cap Fund - Direct Plan - Growth | Small Cap | Direct | 20.59% | 23.14% | 21.82% |
| `101207` | ABSL Small Cap Fund - Regular - Growth | Small Cap | Regular | 24.93% | 22.38% | 23.80% |
| `119095` | Axis Small Cap Fund - Regular - Growth | Small Cap | Regular | 21.97% | 20.98% | 22.62% |
| `118634` | Nippon India Small Cap Fund - Regular - Growth | Small Cap | Regular | 21.30% | 20.15% | 21.88% |
| `149324` | DSP Small Cap Fund - Regular - Growth | Small Cap | Regular | 20.20% | 20.08% | 20.61% |
| `120842` | Kotak Emerging Equity Fund - Regular - Growth | Mid Cap | Regular | 17.12% | 18.23% | 17.75% |
| `120505` | ICICI Pru Midcap Fund - Regular - Growth | Mid Cap | Regular | 14.02% | 18.08% | 17.55% |
| `149323` | DSP Midcap Fund - Regular - Growth | Mid Cap | Regular | 14.12% | 17.16% | 19.00% |
| `100033` | HDFC Mid-Cap Opportunities Fund - Regular - Growth | Mid Cap | Regular | 15.43% | 16.58% | 17.69% |

### Bottom 10 Schemes by 3-Year Return
| AMFI Code | Scheme Name | Category | Plan | 1Y | 3Y | 5Y |
|---:|---|---|---|---:|---:|---:|
| `101208` | ABSL Liquid Fund - Regular - Growth | Liquid | Regular | 6.18% | **5.14%** | 7.95% |
| `118636` | Nippon India Gilt Securities Fund - Regular - Growth | Gilt | Regular | 6.19% | 5.31% | 8.71% |
| `119120` | SBI Magnum Gilt Fund - Regular Plan - Growth | Gilt | Regular | 5.34% | 6.07% | 5.43% |
| `120844` | Kotak Liquid Fund - Regular - Growth | Liquid | Regular | 4.26% | 6.18% | 8.26% |
| `100025` | HDFC Short Term Debt Fund - Regular - Growth | Short Duration | Regular | 6.83% | 7.37% | 6.41% |
| `120507` | ICICI Pru Liquid Fund - Regular - Growth | Liquid | Regular | 8.89% | 7.68% | 7.94% |
| `119552` | SBI Bluechip Fund - Direct Plan - Growth | Large Cap | Direct | 15.25% | 11.30% | 14.23% |
| `120503` | ICICI Pru Bluechip Fund - Regular - Growth | Large Cap | Regular | 15.63% | 11.54% | 11.46% |
| `118635` | Nippon India ETF Nifty 50 BeES | Index/ETF | Direct | 10.14% | 11.77% | 12.31% |
| `119092` | Axis Bluechip Fund - Regular - Growth | Large Cap | Regular | 11.82% | 11.84% | 14.14% |

*(Every one of the Top 10 schemes is Small Cap or Mid Cap Equity; the bottom 6 are all Debt funds.)*

## 3. Risk & Risk-Adjusted Analysis
| Risk Grade | Schemes | Avg 1Y | Avg 3Y | Avg 5Y | Avg Std Dev | Avg Max DD | Avg Sharpe | Avg Sortino |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Very High | 6 | 22.26% | 21.69% | 21.90% | 25.00% | -20.68% | 0.87 | 1.38 |
| High | 8 | 15.38% | 16.21% | 17.11% | 18.75% | -23.13% | 0.86 | 1.31 |
| Moderately High | 4 | 16.19% | 15.08% | 14.39% | 15.75% | -21.67% | 0.96 | 1.50 |
| Moderate | 16 | 13.50% | 12.85% | 13.13% | 13.88% | -21.97% | 0.93 | 1.40 |
| Low | 6 | 6.28% | 6.29% | 7.45% | 2.25% | -3.44% | **3.95** | **6.02** |

## 4. Fund-House Analysis (Ranked by Avg 3Y Return)
| Fund House | Schemes | Avg 1Y | Avg 3Y | Avg 5Y | Avg Alpha | Avg Exp (%) | Total AUM (Cr) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **DSP Mutual Fund** | 3 | 15.43% | **16.69%** | 17.32% | 1.18% | 1.56% | 114,787 |
| SBI Mutual Fund | 5 | 15.63% | 15.25% | 15.32% | 1.32% | 1.02% | 94,940 |
| Axis Mutual Fund | 4 | 15.66% | 15.04% | 17.34% | 1.19% | 1.29% | 92,210 |
| UTI Mutual Fund | 3 | 15.83% | 14.35% | 14.32% | 1.28% | 1.57% | 66,990 |
| Mirae Asset MF | 3 | 13.73% | 14.32% | 14.21% | 1.29% | 1.53% | 63,396 |
| Aditya Birla Sun Life MF | 3 | 15.31% | 13.77% | 14.87% | 1.45% | 1.31% | 104,108 |
| HDFC Mutual Fund | 5 | 12.93% | 13.49% | 12.95% | 1.15% | 1.04% | 86,975 |
| ICICI Prudential MF | 5 | 13.87% | 13.29% | 12.51% | 0.97% | 1.15% | 120,241 |
| Kotak Mahindra MF | 4 | 12.87% | 13.08% | 13.23% | 1.64% | 1.30% | 145,689 |
| **Nippon India MF** | 5 | 13.58% | **12.71%** | 14.46% | 1.21% | 1.04% | 154,328 |

*(Note: Fund-house averages are heavily influenced by scheme mix — e.g., DSP has 0 Debt funds while Nippon India has 1 Gilt + 1 ETF/Index + 2 Large Cap funds.)*

## 5. Benchmark Comparison
- **`benchmark_3yr_pct` exists for all `40` schemes.**
- **`40 / 40` schemes outperform their benchmark** (`alpha` = `return_3yr_pct - benchmark_3yr_pct` with max diff `0.00`), average excess return **`+1.25%`** (min `+0.51%`, max `+1.98%`).

## 6. Expense Ratio Analysis (Confounding / Simpson's Paradox Warning)
- **Stats:** Mean `1.24%` | Median `1.42%` | Std `0.39%` | Min `0.55%` | Max `1.64%` (`Q1=0.79%`, `Q3=1.54%`).
- **Correlation with Returns:**
  - **All 40 schemes:** `r(1Y) = +0.4582` | `r(3Y) = +0.5147` | `r(5Y) = +0.4562`
  - **Equity only (34 schemes):** `r(1Y) = +0.0268` | `r(3Y) = +0.1233` | `r(5Y) = +0.0651`
- **Interpretation:** The apparent positive correlation across all 40 schemes is **spurious confounding** — Debt funds have both lower expense ratios (`0.55%`–`0.79%`) and lower returns (`~6%`). Within Equity alone, correlation is near zero. **Correlation does not imply causation.**

## 7. Data-Quality Checks & Synthetic-Data Limitations (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact / `amfi_code` duplicates | `0` |
| Invalid expense ratios (`<=0`, `>5%`) | `0` |
| Invalid/extreme returns (`<-100%`, `>200%`) | `0` |
| Unmatched `amfi_code` vs. `fund_master` | `0` (`40/40` match) |
| Expense ratio / risk grade mismatches vs. `fund_master` | `0` / `0` |

### Documented Synthetic-Data Limitations
1. **Sharpe ratio formula artifact:** `sharpe_ratio` equals `return_3yr_pct / max(std_dev_ann_pct, 1.0)` (max diff `0.01`, rounding only) using **`0%` risk-free rate** — inflating Liquid funds' Sharpe ratios (`5.14`–`7.68`). Real-world Sharpe ratios subtract ~6–7% risk-free yield in India.
2. **100% positive alpha:** All `40/40` schemes beat `benchmark_3yr_pct` (`+0.51%` to `+1.98%`); zero underperformers.
3. **Hardcoded volatility per sub-category:** Every scheme inside a given sub-category shares the exact same `std_dev_ann_pct` (e.g., all 14 Large Cap = `14.0%`, all 7 Mid Cap = `19.0%`, all 6 Small Cap = `25.0%`, all 3 Liquid = `0.5%`).
4. **Placeholder AMFI codes:** Internally consistent with `fund_master.csv` (`40/40`), but do not match live MFAPI codes (documented in `reports/nav_code_discrepancy.md`).

## 8. Visualizations (`reports/figures/`)
1. `scheme_return_distribution.png` – 1Y, 3Y, and 5Y return histograms + KDE.
2. `top_10_scheme_returns.png` – Top 10 schemes by 3-year return.
3. `bottom_10_scheme_returns.png` – Bottom 10 schemes by 3-year return.
4. `category_performance_comparison.png` – Average 1Y, 3Y, 5Y returns across all 12 sub-categories.
5. `fund_house_performance.png` – Average 3-year return across all 10 fund houses.
6. `expense_ratio_vs_return.png` – Scatter colored by `Equity`/`Debt` and styled by `Direct`/`Regular` exposing the confounding effect.
7. `risk_category_performance.png` – 3Y return boxplot and synthetic average Sharpe ratio by risk grade.
