# Mutual Fund Analytics – AUM by Fund House Exploration Report

**Dataset:** `data/raw/1788499984134-b0cbf625-03_aum_by_fund_house.csv` *(read-only; unmodified)*  
**Script:** `notebooks/07_aum_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `90 rows × 5 columns` (`10` fund houses × `9` snapshot dates)
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Notes |
|---|---|---|
| `date` | `str` | Parsed to `datetime` on working copy (`2022-03-31` to `2025-12-31`) |
| `fund_house` | `str` | `10` tracked AMCs |
| `aum_lakh_crore` | `float64` | AUM in INR Lakh Crore |
| `aum_crore` | `int64` | AUM in INR Crore (`= aum_lakh_crore × 100,000` across all 90 rows) |
| `num_schemes` | `int64` | Scheme count (static across all 9 snapshots for every AMC) |

- **Missing values:** `0` | **Exact duplicates:** `0` | **Duplicate `(fund_house, date)` pairs:** `0`.
- **Important Cadence Note (NOT Monthly):** The dataset contains **9 irregular snapshot dates** with **3-, 6-, and 9-month gaps** (`2022-03-31`, `2022-09-30`, `2023-03-31`, `2023-09-30`, `2024-03-31`, `2024-09-30`, `2024-12-31`, `2025-03-31`, `2025-12-31`). Growth rates are therefore reported as **period-over-period growth** alongside **compounded average monthly rates** so different interval lengths are not mislabeled as MoM.

## 2. AUM Snapshot Summary (Top 10 Tracked AMCs)
- **Earliest Total (`2022-03-31`):** `₹30.18 Lakh Cr` (`₹3,018,000 Cr`)
- **Latest Total (`2025-12-31`):** **`₹62.74 Lakh Cr`** (`₹6,274,000 Cr`)
- **Latest Date Stats (`n=10` AMCs):** Mean `₹6.27 L Cr` | Median `₹5.20 L Cr` | Min `₹2.30 L Cr` (`DSP`) | Max `₹12.50 L Cr` (`SBI`).

## 3. Time-Series Analysis (Period-over-Period & Normalized Monthly Rate)
| Snapshot Date | Total AUM (L Cr) | Abs. Change (L Cr) | Period % Change | Interval (Months) | Avg Monthly Rate (%) |
|---|---:|---:|---:|---:|---:|
| `2022-03-31` | 30.18 | — | — | — | — |
| `2022-09-30` | 30.90 | +0.72 | +2.39% | ~6m | +0.39%/mo |
| `2023-03-31` | 32.35 | +1.45 | +4.69% | ~6m | +0.77%/mo |
| `2023-09-30` | 37.42 | +5.07 | +15.67% | ~6m | +2.46%/mo |
| `2024-03-31` | 43.75 | +6.33 | **+16.92%** | ~6m | +2.64%/mo |
| `2024-09-30` | 47.27 | +3.52 | +8.05% | ~6m | +1.30%/mo |
| `2024-12-31` | 52.68 | +5.41 | +11.44% | ~3m | **+3.68%/mo** |
| `2025-03-31` | 54.47 | +1.79 | +3.40% | ~3m | +1.12%/mo |
| `2025-12-31` | **62.74** | **+8.27** | +15.18% | ~9m | +1.58%/mo |

- **Highest / Lowest Snapshot:** `2025-12-31` (`₹62.74 L Cr`) / `2022-03-31` (`₹30.18 L Cr`).
- **Notable AMC Declines / Flat Periods:**
  - `Axis Mutual Fund` (`2022-09-30`): `2.50` → `2.40 L Cr` (**`-4.00%`**)
  - `Aditya Birla Sun Life MF` (`2023-03-31`): `2.85` → `2.75 L Cr` (**`-3.51%`**)
  - `Nippon India MF` (`2025-03-31`): `5.70` → `5.60 L Cr` (**`-1.75%`**)
  - `SBI Mutual Fund` (`2025-12-31`): `12.50` → `12.50 L Cr` (**`0.00%`** over 9 months while peers grew strongly)

## 4. Market Share & Concentration (`2025-12-31`, Within 10 Tracked AMCs)
| Rank | Fund House | AUM (L Cr) | Share (%) | `num_schemes` |
|---:|---|---:|---:|---:|
| 1 | SBI Mutual Fund | 12.50 | **19.92%** | 186 |
| 2 | ICICI Prudential MF | 10.74 | 17.12% | 216 |
| 3 | HDFC Mutual Fund | 9.30 | 14.82% | 195 |
| 4 | Nippon India MF | 7.00 | 11.16% | 177 |
| 5 | Kotak Mahindra MF | 5.80 | 9.24% | 168 |
| 6 | Aditya Birla Sun Life MF | 4.60 | 7.33% | 199 |
| 7 | UTI Mutual Fund | 4.10 | 6.53% | 142 |
| 8 | Axis Mutual Fund | 3.50 | 5.58% | 95 |
| 9 | Mirae Asset MF | 2.90 | 4.62% | 56 |
| 10 | DSP Mutual Fund | 2.30 | 3.67% | 88 |

### HHI Methodology & Concentration Trend
$$\text{HHI} = \sum_{i=1}^{10} s_i^2$$
where $s_i$ is fund house $i$'s percentage market share (`0`–`100`) on the same comparable snapshot date (range `0` to `10,000`). Standard DOJ/FTC reference thresholds: `<1,500` **unconcentrated**, `1,500–2,500` **moderately concentrated**, `>2,500` **highly concentrated**.

- **Latest (`2025-12-31`):** Top-3 share **`51.86%`** | Top-5 share **`72.26%`** | **HHI `1,282.03`** *(unconcentrated within these 10 AMCs)*.
- **Peak Concentration (`2025-03-31`):** Top-3 `53.70%` | Top-5 `73.01%` | HHI `1,342.64`.
- **Recent Dip (`2025-12-31`):** HHI fell `60.6` points largely because `SBI` stayed flat at `₹12.50 L Cr` while `ICICI`, `HDFC`, `Nippon`, and `Mirae` expanded.

## 5. Growth Analysis (`2022-03-31` to `2025-12-31`, `3.75` years)
- **Overall Growth:** **`+₹32.56 L Cr`**, **`+107.89%`**, **CAGR `21.53%`**.

| Fund House | Start (L Cr) | End (L Cr) | Abs. Growth (L Cr) | % Growth | CAGR (%) |
|---|---:|---:|---:|---:|---:|
| **Mirae Asset MF** | 1.05 | 2.90 | +1.85 | **+176.19%** | **31.08%** |
| Nippon India MF | 2.70 | 7.00 | +4.30 | +159.26% | 28.89% |
| ICICI Prudential MF | 4.65 | 10.74 | +6.09 | +130.97% | 24.98% |
| Kotak Mahindra MF | 2.70 | 5.80 | +3.10 | +114.81% | 22.59% |
| HDFC Mutual Fund | 4.35 | 9.30 | +4.95 | +113.79% | 22.44% |
| DSP Mutual Fund | 1.10 | 2.30 | +1.20 | +109.09% | 21.71% |
| **SBI Mutual Fund** | 6.05 | 12.50 | **+6.45** | +106.61% | 21.33% |
| UTI Mutual Fund | 2.30 | 4.10 | +1.80 | +78.26% | 16.65% |
| Aditya Birla Sun Life MF | 2.78 | 4.60 | +1.82 | +65.47% | 14.36% |
| **Axis Mutual Fund** | 2.50 | 3.50 | **+1.00** | **+40.00%** | **9.38%** |

- **Absolute vs. Percentage Growth:** **Mirae Asset MF** was the fastest *percentage* grower (`+176.19%`) off a small base (`₹1.05 L Cr`), whereas **SBI Mutual Fund** added the largest *absolute* AUM (`+₹6.45 L Cr`, `+106.61%`). **Axis Mutual Fund** lagged on both metrics (`+40.00%`, `+₹1.00 L Cr`).

## 6. Data-Quality Checks (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact / `(fund_house, date)` duplicates | `0` |
| Invalid / non-positive AUM | `0` |
| Invalid dates | `0` |
| Unit mismatch (`aum_lakh_crore × 100,000 ≠ aum_crore`) | `0` |
| Static `num_schemes` across all 9 snapshots | `10 / 10` AMCs *(likely placeholder/constant)* |
| Irregular snapshot cadence | **YES** (`3m`, `6m`, and `9m` gaps — not monthly) |

## 7. Visualizations (`reports/figures/`)
1. `total_aum_trend.png` – Total AUM trend across all 9 snapshots (INR Lakh Cr).
2. `top_10_fund_house_aum.png` – Latest (`2025-12-31`) AUM ranking for all 10 AMCs.
3. `fund_house_market_share.png` – Market share (%) on `2025-12-31`.
4. `monthly_aum_growth.png` – Period-over-period growth (%) alongside normalized avg monthly rate (%/month).
5. `fund_house_aum_comparison.png` – Trajectory of all 10 AMCs over time (clearly showing SBI's `2025` plateau).
6. `aum_market_concentration.png` – Top-3 / Top-5 share and HHI concentration across all 9 comparable dates.
