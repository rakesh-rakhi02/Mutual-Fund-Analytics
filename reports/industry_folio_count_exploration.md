# Mutual Fund Analytics – Industry Folio Count Exploration Report

**Dataset:** `data/raw/1788499985036-da4a0c4a-06_industry_folio_count.csv` *(read-only; unmodified)*  
**Script:** `notebooks/10_industry_folio_count_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview & Schema Note
- **Shape:** `21 rows × 6 columns`
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Notes |
|---|---|---|
| `month` | `str` | `YYYY-MM`, parsed to `datetime` / monthly `Period` |
| `total_folios_crore` | `float64` | Total industry folios (Crore) |
| `equity_folios_crore` | `float64` | Equity segment folios (Crore) |
| `debt_folios_crore` | `float64` | Debt segment folios (Crore) |
| `hybrid_folios_crore` | `float64` | Hybrid segment folios (Crore) |
| `others_folios_crore` | `float64` | Others segment folios (Crore) |

- **Schema Note:** This is a **wide-format** dataset with **4 segment columns (`Equity`, `Debt`, `Hybrid`, `Others`)** — there is **no separate `industry` column**.
- **Date coverage:** **`2022-01` to `2025-12`** (`21` snapshot months out of `48` calendar months; `27` intermediate months absent).
- **Irregular cadence:** `12` quarterly (`3m`) gaps, `3` bi-monthly (`2m`) gaps, and `5` monthly (`1m`) gaps.
- **Missing values:** `0` | **Exact duplicates:** `0`.

## 2. Segment-Wise Folio Summary (Point-in-Time Stocks, Crore)
*(Folio counts are cumulative point-in-time **stocks**, not additive flows over time.)*

| Segment | Start (`2022-01`) | Latest (`2025-12`) | Mean | Median | Min | Max | Abs. Growth | % Growth |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`TOTAL`** | **13.26** | **26.12** | 19.83 | 19.98 | 13.26 | 26.12 | **+12.86 Cr** | **+96.98%** |
| `Equity` | 9.28 | **18.28** | 13.88 | 13.99 | 9.28 | 18.28 | +9.00 Cr | +96.98% |
| `Debt` | 1.86 | 3.66 | 2.78 | 2.80 | 1.86 | 3.66 | +1.80 Cr | +96.77% |
| `Others` | 1.33 | 2.61 | 1.98 | 2.00 | 1.33 | 2.61 | +1.28 Cr | +96.24% |
| `Hybrid` | 0.80 | **1.57** | 1.19 | 1.20 | 0.80 | 1.57 | +0.77 Cr | +96.25% |

- **Highest segment:** `Equity` (`18.28 Cr` in `2025-12`).
- **Lowest segment:** `Hybrid` (`1.57 Cr` in `2025-12`).

## 3. Segment Share (Synthetic Proportional Split Detected)
Across **all 21 snapshots**, every segment stays within `±0.04%` of a fixed share of `total_folios_crore`:
- `Equity`: **`69.96%`–`70.03%`** (latest `69.98%`)
- `Debt`: **`13.98%`–`14.03%`** (latest `14.01%`)
- `Others`: **`9.96%`–`10.03%`** (latest `9.99%`)
- `Hybrid`: **`5.97%`–`6.03%`** (latest `6.01%`)

**Implication:** The four segment columns appear to be **proportionally derived (`70% / 14% / 6% / 10%`)** from `total_folios_crore`, so segment-level growth rates are nearly identical by construction (`+96.24%` to `+96.98%`).

## 4 & 5. Time-Series & Growth Analysis (Irregular Cadence Handled)
- **Overall Growth (`2022-01` → `2025-12`, `3.92` yrs):** **`+12.86 Cr` (`+96.98%`, CAGR `18.91%`)**.
- **Normalized Avg Monthly Growth Rate:** $(F_t / F_{t-1})^{1/\text{months\_gap}} - 1$
  - Fastest normalized rate: **`2024-12` (`+2.90%/mo` over `2m`)**
  - Largest raw period jump: **`2024-10` (`+8.21%` over `3m`)**
  - Only decline in series: **`2022-07` (`-0.43%` over `3m`, `-0.06 Cr`, `-0.14%/mo`)**
- **Exact Calendar-Matched YoY Growth (`t` vs. `t - 12m` only — `13/21` rows):**
  - Peak YoY: **`2025-01` (`+29.92%`)**
  - Lowest YoY: **`2023-01` (`+11.69%`)**
  - Recent trend: Cooled steadily from `+29.92%` (`2025-01`) to **`+14.11%` (`2025-12`)**.
  - Remaining `8` rows (`2022-01`..`2022-10`, `2024-12`, `2025-03`, `2025-08`, `2025-09`) lack exact prior-year snapshots and are preserved as `NaN` (**never fabricated**).

## 6. Data-Quality Checks & Limitations (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact / `month` duplicates | `0` |
| Invalid dates | `0` |
| Negative / zero values | `0` across all 5 numeric columns |
| Segment sum − `total_folios_crore` | `-0.01 Cr` to `+0.01 Cr` *(rounding only)* |
| Only decline snapshot | `2022-07` (`13.91` → `13.85 Cr`, `-0.43%`) |
| Irregular reporting frequency | **YES** (`1m`, `2m`, `3m` gaps; `27` intermediate months missing) |
| Constant segment shares | **YES** (`~70 / 14 / 6 / 10%` across all rows — synthetic split) |

## 7. Visualizations (`reports/figures/`)
1. `industry_folio_trends.png` – Total and segment folio trajectories (`2022–2025`, Crore).
2. `industry_folio_comparison.png` – Start (`2022-01`) vs. Latest (`2025-12`) folio counts by segment.
3. `industry_folio_market_share.png` – Latest share bar chart and stacked area share over time.
4. `industry_folio_growth.png` – Normalized avg monthly growth rate (interval shown) and exact calendar-matched YoY growth.
5. `industry_folio_heatmap.png` – Annotated segment × snapshot folio heatmap (Crore).
