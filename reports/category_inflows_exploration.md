# Mutual Fund Analytics – Category Inflows Exploration Report

**Dataset:** `data/raw/1788499984721-4b860901-05_category_inflows.csv` *(read-only; unmodified)*  
**Script:** `notebooks/09_category_inflows_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `144 rows × 3 columns` (`12` categories × `12` months)
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Notes |
|---|---|---|
| `month` | `str` | `YYYY-MM`, parsed to `datetime` on working copy |
| `category` | `str` | `12` unique mutual fund categories |
| `net_inflow_crore` | `float64` | Monthly net inflow (INR Crore) |

- **Date coverage:** **`2024-04` to `2025-03`** (FY 2024–25, `12` consecutive months, `0` missing months).
- **Missing values:** `0` | **Exact duplicates:** `0` | **Duplicate `(category, month)`:** `0`.

## 2. Category-Wise Inflow Analysis (FY 2024–25)
- **Grand Total Net Inflows:** **`₹932,239.00 Cr` (`₹9.32 Lakh Cr`)**

| Rank | Category | Total (INR Cr) | Share (%) | Mean (Cr) | Median (Cr) | Min (Cr) | Max (Cr) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | **`Liquid`** | **451,275.0** | **48.41%** | 37,606.25 | 38,109.0 | 32,374.0 | 41,952.0 |
| 2 | `Sectoral/Thematic` | 103,829.0 | 11.14% | 8,652.42 | 8,439.0 | 7,397.0 | 10,030.0 |
| 3 | `Flexi Cap` | 63,989.0 | 6.86% | 5,332.42 | 5,463.0 | 4,478.0 | 6,111.0 |
| 4 | `Large & Mid Cap` | 57,752.0 | 6.19% | 4,812.67 | 4,713.0 | 4,214.0 | 5,556.0 |
| 5 | `Short Duration` | 55,530.0 | 5.96% | 4,627.50 | 4,666.5 | 4,033.0 | 5,327.0 |
| 6 | `Mid Cap` | 55,312.0 | 5.93% | 4,609.33 | 4,683.5 | 3,897.0 | 5,300.0 |
| 7 | `Small Cap` | 46,596.0 | 5.00% | 3,883.00 | 3,837.0 | 3,256.0 | 4,554.0 |
| 8 | `Hybrid` | 38,868.0 | 4.17% | 3,239.00 | 3,277.5 | 2,830.0 | 3,684.0 |
| 9 | `Large Cap` | 25,633.0 | 2.75% | 2,136.08 | 2,050.5 | 1,870.0 | 2,574.0 |
| 10 | `Value/Contra` | 16,980.0 | 1.82% | 1,415.00 | 1,393.0 | 1,308.0 | 1,595.0 |
| 11 | `Gilt` | 10,395.0 | 1.12% | 866.25 | 881.0 | 704.0 | 959.0 |
| 12 | **`ELSS`** | **6,080.0** | **0.65%** | 506.67 | 508.0 | 437.0 | 571.0 |

## 3. Time-Series Analysis
- **Highest Total Month:** `2024-05` (`₹82,661.0 Cr`) | **Lowest Total Month:** `2025-01` (`₹73,417.0 Cr`).
- **Rising trends (`2024-04` → `2025-03`):** `Mid Cap` (`+29.87%`, `+₹21.64 Cr/mo`), `Gilt` (`+21.94%`), `Small Cap` (`+21.82%`, steepest equity slope **`+₹48.51 Cr/mo`**), `Value/Contra` (`+12.73%`), `Short Duration` (`+11.05%`).
- **Softening trends:** `Large Cap` (`-7.42%`, `-₹34.53 Cr/mo`), `Hybrid` (`-4.23%`, `-₹12.64 Cr/mo`), `Flexi Cap` (`-3.64%` first-to-last, though linear slope `+₹41.70 Cr/mo`), `Liquid` (`+3.05%` first-to-last, linear slope **`-₹413.15 Cr/mo`**).

## 4. Growth Analysis (MoM per Category; YoY Unavailable)
- **YoY growth valid rows:** **`0 / 144`** — dataset spans exactly **12 months** (`2024-04`..`2025-03`), so no prior-year baseline exists. Not fabricated or filled.
- **Highest avg MoM growth:** `Mid Cap` (`+3.74%`), `Small Cap` (`+3.46%`), `Gilt` (`+2.60%`).
- **Lowest avg MoM growth:** `Large Cap` (`+0.36%`), `Hybrid` (`+0.43%`), `Flexi Cap` (`+0.84%`).
- **Largest MoM swings (`|MoM| > 25%`, `6` rows):**
  - Increases: `Mid Cap` `2024-05` (`+36.00%`), `Sectoral/Thematic` `2024-12` (`+32.76%`), `Small Cap` `2024-12` (`+30.50%`), `Mid Cap` `2024-09` (`+27.21%`), `Gilt` `2025-02` (`+26.61%`).
  - Decrease: `Small Cap` `2024-11` (`-26.73%`).

## 5. Market Composition (Explicit SEBI Grouping Assumption)
The CSV does **not** include a broad asset-class column. Using standard SEBI definitions purely for analytical context (`Debt`: Liquid, Short Duration, Gilt; `Equity`: 8 equity categories; `Hybrid`: Hybrid):

| Derived Broad Group | Categories | Total (INR Cr) | Share (%) |
|---|---:|---:|---:|
| `Debt` *(driven by Liquid)* | 3 | 517,200.0 | **55.48%** |
| `Equity` | 8 | 376,171.0 | 40.35% |
| `Hybrid` | 1 | 38,868.0 | 4.17% |

*(Excluding `Liquid`, Equity accounts for **`78.2%`** of the remaining `₹480,964 Cr`.)*

## 6. Data-Quality Checks (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact / `(category, month)` duplicates | `0` |
| Negative net inflows (outflows) / zero rows | `0` / `0` |
| Invalid dates | `0` |
| Large MoM swings (`|MoM| > 25%`) | `6` (listed above — valid volatility, preserved) |

## 7. Visualizations (`reports/figures/`)
1. `category_inflow_trends.png` – Separate Liquid vs. 11 non-Liquid monthly inflow trends (INR Cr).
2. `category_inflow_comparison.png` – Total net inflows ranking (FY 2024–25).
3. `category_market_share.png` – Category share (%) alongside explicitly labeled derived SEBI broad-group share (%).
4. `category_growth_comparison.png` – First-to-last (`2024-04` vs `2025-03`) `%` inflow change per category.
5. `category_inflow_heatmap.png` – Annotated month-by-category net inflow heatmap (INR Cr).
