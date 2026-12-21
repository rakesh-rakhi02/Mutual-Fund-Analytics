# Mutual Fund Analytics – Benchmark Indices Exploration Report

**Dataset:** `data/raw/1788499982615-f9647ab2-10_benchmark_indices.csv` *(read-only; unmodified)*  
**Filename Difference Note:** The prompt referenced `1788499983024-b042c300-01_benchmark_indices.csv`; the actual file present in `data/raw/` is `1788499982615-f9647ab2-10_benchmark_indices.csv`.  
**Annualization Assumption:** **`252` trading days/year**  
**Script:** `notebooks/05_benchmark_indices_exploration.py`  
**Figures:** `reports/figures/`  
**Generated:** 2026-12-20

---

## 1. Dataset Overview
- **Shape:** `8,050 rows × 3 columns`
- **Columns & Raw Data Types:**

| Column | Raw Dtype | Notes |
|---|---|---|
| `date` | `str` | Parsed to `datetime` on working copy |
| `index_name` | `str` | Benchmark identifier (`7` unique indices) |
| `close_value` | `float64` | Index closing level |

- **Missing values:** `0`
- **Exact duplicate rows:** `0`
- **Unique benchmarks (`7`):** `BSE_SMALLCAP`, `CRISIL_GILT`, `CRISIL_LIQUID`, `NIFTY100`, `NIFTY50`, `NIFTY500`, `NIFTY_MIDCAP150`

## 2. Benchmark Coverage & Missing Date Ranges
- **Records per benchmark:** Exactly **`1,150`** for all `7` indices (`7 × 1,150 = 8,050`).
- **Date range:** **`2022-01-03` to `2026-05-29`** (matches `nav_history.csv` dates).
- **Weekend records (Sat/Sun):** `0`.
- **Missing business days (Mon–Fri):** **`0`** (`1,150 / 1,150` calendar business days populated — no NSE/BSE holiday gaps are present, consistent with a synthetic weekday series).
- **Cross-benchmark missing dates:** `0` for every index.

## 3. Performance Analysis (`2022-01-03` to `2026-05-29`)
Annualized return formula: $(1 + r_{\text{cum}})^{252 / N_{\text{returns}}} - 1$ with $N_{\text{returns}} = 1{,}149$.

| Benchmark | Start Value | End Value | Abs. Change | Cumulative Return | Avg Daily Return | Annualized Return |
|---|---:|---:|---:|---:|---:|---:|
| `NIFTY_MIDCAP150` | 9,721.79 | 32,763.85 | +23,042.06 | **+237.01%** | +0.1121% | **+30.53%** |
| `BSE_SMALLCAP` | 26,554.60 | 78,367.62 | +51,813.02 | +195.12% | +0.1039% | +26.79% |
| `NIFTY500` | 14,837.07 | 37,680.76 | +22,843.69 | +153.96% | +0.0850% | +22.68% |
| `CRISIL_GILT` | 1,451.06 | 2,302.79 | +851.73 | +58.70% | +0.0405% | +10.66% |
| `CRISIL_LIQUID` | 2,281.51 | 3,046.00 | +764.49 | +33.51% | +0.0252% | +6.54% |
| `NIFTY100` | 17,778.24 | 19,696.29 | +1,918.05 | +10.79% | +0.0122% | +2.27% |
| `NIFTY50` | 17,492.79 | 18,517.65 | +1,024.86 | **+5.86%** | +0.0082% | **+1.26%** |

- **Highest performer:** `NIFTY_MIDCAP150` (`+237.01%` cumulative, `+30.53%` annualized).
- **Lowest performer:** `NIFTY50` (`+5.86%` cumulative, `+1.26%` annualized).

## 4. Volatility & Drawdown Analysis
Annualized volatility formula: $\sigma_{\text{daily}} \times \sqrt{252}$.

| Benchmark | Daily Std Dev | Annualized Volatility | Max Drawdown | Max DD Date | Min Daily | Max Daily |
|---|---:|---:|---:|---|---:|---:|
| `BSE_SMALLCAP` | 1.3948% | **22.14%** | -20.26% | `2022-04-26` | -3.97% | +4.19% |
| `NIFTY_MIDCAP150` | 1.1229% | 17.83% | -16.85% | `2025-06-23` | -3.57% | +3.52% |
| `NIFTY500` | 0.8734% | 13.87% | -8.96% | `2025-09-11` | -2.86% | +3.10% |
| `NIFTY100` | 0.8119% | 12.89% | -33.00% | `2024-10-17` | -2.69% | +2.68% |
| `NIFTY50` | 0.8106% | 12.87% | **-34.61%** | `2025-12-24` | -2.38% | +2.31% |
| `CRISIL_GILT` | 0.2602% | 4.13% | -3.02% | `2023-04-12` | -0.74% | +0.82% |
| `CRISIL_LIQUID` | 0.0326% | **0.52%** | **-0.11%** | `2023-09-26` | -0.08% | +0.13% |

- **Most volatile benchmark:** `BSE_SMALLCAP` (`22.14%` annualized volatility).
- **Least volatile benchmark:** `CRISIL_LIQUID` (`0.52%` annualized volatility, max drawdown `-0.11%`).
- **Deepest drawdown:** `NIFTY50` (`-34.61%` on `2025-12-24`), followed by `NIFTY100` (`-33.00%` on `2024-10-17`).

## 5. Correlation Analysis (Daily Returns)
| | `BSE_SMALLCAP` | `CRISIL_GILT` | `CRISIL_LIQUID` | `NIFTY100` | `NIFTY50` | `NIFTY500` | `NIFTY_MIDCAP150` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BSE_SMALLCAP` | 1.0000 | +0.0275 | +0.0038 | -0.0009 | -0.0115 | +0.0306 | -0.0027 |
| `CRISIL_GILT` | +0.0275 | 1.0000 | +0.0345 | +0.0397 | +0.0031 | -0.0049 | -0.0485 |
| `CRISIL_LIQUID` | +0.0038 | +0.0345 | 1.0000 | -0.0212 | -0.0032 | -0.0091 | -0.0018 |
| `NIFTY100` | -0.0009 | +0.0397 | -0.0212 | 1.0000 | -0.0509 | +0.0322 | +0.0049 |
| `NIFTY50` | -0.0115 | +0.0031 | -0.0032 | -0.0509 | 1.0000 | -0.0009 | +0.0111 |
| `NIFTY500` | +0.0306 | -0.0049 | -0.0091 | +0.0322 | -0.0009 | 1.0000 | +0.0046 |
| `NIFTY_MIDCAP150` | -0.0027 | -0.0485 | -0.0018 | +0.0049 | +0.0111 | +0.0046 | 1.0000 |

- **Strongly correlated pairs (`|r| >= 0.70`):** **`0` pairs**.
- **Largest `|r|` across entire matrix:** `NIFTY100` vs. `NIFTY50` (`r = -0.0509`, weak/none).
- **Critical Financial Interpretation:** In real Indian markets, `NIFTY50` and `NIFTY100` (and `NIFTY500`) move together strongly (`r > 0.90`–`0.98`). Near-zero pairwise correlations across all 7 series — combined with zero NSE/BSE market holidays — indicate that these series behave like **independently simulated random walks**. Treat beta/correlation conclusions drawn solely from this synthetic CSV with caution; use live benchmark feeds for real-world portfolio beta analysis.

## 6. Data-Quality Checks (Original CSV Preserved)
| Check | Result |
|---|---|
| Missing values | `0` |
| Exact duplicate rows | `0` |
| Duplicate `(index_name, date)` rows | `0` |
| Invalid / non-positive `close_value` | `0` |
| Invalid / unparseable `date` | `0` |
| Extreme daily moves (`|return| > 10%`) | `0` |

## 7. Visualizations (`reports/figures/`)
1. `benchmark_index_trends.png` – Separate Equity and Debt benchmark index levels over time.
2. `benchmark_cumulative_returns.png` – Cumulative percentage return trajectories from `2022-01-03`.
3. `benchmark_daily_returns.png` – Daily return boxplots and KDE density distributions.
4. `benchmark_volatility_comparison.png` – Annualized volatility (`252` trading days) and maximum drawdown comparison.
5. `benchmark_correlation_heatmap.png` – Daily return correlation matrix heatmap.
6. `benchmark_drawdown.png` – Historical drawdown-from-peak trajectories across all 7 indices.
