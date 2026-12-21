# Mutual Fund Analytics – Monthly SIP Inflows Exploration Report

**Dataset:** `data/raw/1788499984405-d702a6c6-04_monthly_sip_inflows.csv` *(read-only; unmodified)*  
**Script:** `notebooks/08_monthly_sip_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `48 rows × 6 columns`
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Missing | Notes |
|---|---|---:|---|
| `month` | `str` | 0 | `YYYY-MM`, parsed to `datetime` on working copy |
| `sip_inflow_crore` | `int64` | 0 | Monthly SIP inflow (INR Crore) |
| `active_sip_accounts_crore` | `float64` | 0 | Active SIP accounts (Crore) |
| `new_sip_accounts_lakh` | `float64` | 0 | New SIP registrations (Lakh) |
| `sip_aum_lakh_crore` | `float64` | 0 | Total SIP AUM (INR Lakh Crore) |
| `yoy_growth_pct` | `float64` | **12** | Expected `NaN` in `2022-01`..`2022-12` (NOT filled) |

- **Date coverage:** **`2022-01` to `2025-12`** (`48` unique consecutive months, `0` missing calendar months, `0` duplicate rows/months).

## 2. SIP Inflow Analysis (`sip_inflow_crore`)
- **Total SIP Inflows (48 months):** **`₹939,721 Cr` (`₹9.40 Lakh Cr`)**
- **Average / Median / Std Dev:** `₹19,577.52 Cr` / `₹18,224.00 Cr` / `₹6,354.33 Cr`
- **Minimum Month:** `2022-02` (`₹11,438 Cr`)
- **Maximum Month:** `2025-12` (**`₹31,002 Cr`**)

### Yearly Summary
| Year | Months | Total Inflow (Cr) | Avg Monthly (Cr) | Year-End Active Accts (Cr) | Year-End SIP AUM (L Cr) |
|---|---:|---:|---:|---:|---:|
| `2022` | 12 | 149,437 | 12,453.08 | 6.05 | 5.70 |
| `2023` | 12 | 184,763 | 15,396.92 | 7.10 | 7.18 |
| `2024` | 12 | 269,781 | 22,481.75 | 8.50 | 9.70 |
| `2025` | 12 | 335,740 | 27,978.33 | 9.35 | 15.90 |

## 3. Growth Analysis (MoM & YoY)
- **MoM Growth Formula:** $(\text{Inflow}_t / \text{Inflow}_{t-1} - 1) \times 100$
- **YoY Growth Formula:** $(\text{Inflow}_t / \text{Inflow}_{t-12} - 1) \times 100$ *(exact match with reported `yoy_growth_pct`; max rounding diff `0.0049%`)*
- **Missing YoY baseline (`12` rows):** **`2022-01` through `2022-12`** — preserved as `NaN` (**never filled with `0`**).
- **Overall Growth (`2022-01` → `2025-12`):** **`+169.18%`** (`₹11,517 Cr` → `₹31,002 Cr`).
- **Strongest MoM Growth:** `2024-07` (`+9.74%`), `2022-03` (`+7.78%`), `2024-01` (`+6.97%`), `2024-03` (`+6.17%`), `2023-10` (`+5.52%`).
- **Weakest / Negative MoM Growth:** `2022-04` (`-3.77%`), `2025-02` (`-1.52%`), `2023-02` (`-1.22%`), `2022-07` (`-1.11%`), `2025-08` (`-0.70%`).
- **Peak / Trough YoY Growth (`2023–2025`):** High **`2024-07` (`+53.05%`)** | Low **`2023-03` (`+15.80%`)**.

## 4. SIP Account Analysis
- **Active SIP Accounts:** `4.91 Cr` (`2022-01`) → `9.35 Cr` (`2025-12`) (**`+90.43%`**).
- **Inflows vs. Accounts:** Inflows grew **`+169.18%`** vs. accounts **`+90.43%`**, indicating **rising average ticket size per active SIP**: **`₹2,346`** (`2022-01`) → **`₹3,316`** (`2025-12`).
- **New SIP Accounts (`lakh`):** Mean `9.89` | Median `9.20` | Min `7.50` | Max **`46.00`** (`2025-04`, extreme outlier).
- **Note on "inflow per new account":** `sip_inflow_crore` aggregates contributions from **both existing and new** SIP accounts, so dividing total inflow by `new_sip_accounts_lakh` is strictly a ratio (median `₹195,120`, dipped to `₹57,896` in `2025-04` due to the `46.0 L` spike), **not** the average contribution of a newly registered account.

## 5. Trend, Spikes & Seasonality (`2022–2025`)
- Strong secular upward trend across all 4 years.
- **Seasonality (small sample: `n=3–4` per month):** March (`+4.49%` avg MoM), July (`+4.11%`), and December (`+3.08%`) show stronger average lifts; February (`-0.39%` avg MoM) is the only net-negative month on average (shorter 28-day month).
- **Large Step-Change in `sip_aum_lakh_crore`:** **`2025-01`** jumped **`+34.02%` MoM** (`₹9.70` → `₹13.00 L Cr`).

## 6. Data-Quality Checks & Anomalies (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `12` (`yoy_growth_pct`, `2022-01`..`2022-12` — expected, preserved as `NaN`) |
| Duplicate rows / months | `0` |
| Non-positive SIP inflows | `0` |
| Invalid dates | `0` |
| `3×IQR` outliers – `sip_inflow_crore` | `0` |
| `3×IQR` outliers – `active_sip_accounts_crore` | `0` |
| `3×IQR` outliers – `new_sip_accounts_lakh` | **`1`**: **`2025-04 = 46.00` lakh** (fence: `6.41`–`11.92`) |
| Step-change – `sip_aum_lakh_crore` | **`1`**: **`2025-01 = +34.02%` MoM** (`9.70` → `13.00 L Cr`) |

## 7. Visualizations (`reports/figures/`)
1. `monthly_sip_inflow_trend.png` – Monthly SIP inflow trajectory with linear trendline.
2. `sip_inflow_growth.png` – MoM bar chart and YoY line chart (2022 omitted due to missing baseline).
3. `new_sip_accounts_trend.png` – New SIP registrations (highlighting `2025-04` outlier) and active accounts.
4. `sip_inflow_distribution.png` – Overall inflow histogram/KDE and year-by-year boxplot.
5. `sip_inflow_vs_accounts.png` – Scatter of monthly SIP inflow vs. active SIP accounts colored by year.
