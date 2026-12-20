# Mutual Fund Analytics – Data Quality Summary

## 1. Project Overview

This report summarizes data ingestion and quality inspection of the **10 original assignment CSV datasets** (via `data_ingestion.py`, which explicitly excludes the 6 downloaded live MFAPI `*_nav.csv` files so all counts stay exact).

- Original datasets loaded: **10 / 10**
- Total records: **87,533**
- Total columns: **81**
- Non-original CSVs excluded in `data/raw/`: **6** (`*_nav.csv` live MFAPI datasets)
- Data loading: **Successful**

## 2. Dataset Summary

| Dataset | Rows | Columns | Missing Values | Duplicates |
|---|---:|---:|---:|---:|
| Fund Master | 40 | 15 | 0 | 0 |
| NAV History | 46,000 | 3 | 0 | 0 |
| AUM by Fund House | 90 | 5 | 0 | 0 |
| Monthly SIP Inflows | 48 | 6 | 12 (`yoy_growth_pct`) | 0 |
| Category Inflows | 144 | 3 | 0 | 0 |
| Industry Folio Count | 21 | 6 | 0 | 0 |
| Scheme Performance | 40 | 19 | 0 | 0 |
| Investor Transactions | 32,778 | 13 | 0 | 0 |
| Portfolio Holdings | 322 | 8 | 0 | 0 |
| Benchmark Indices | 8,050 | 3 | 0 | 0 |

## 3. Data Quality Findings

### Missing Values – `monthly_sip_inflows.yoy_growth_pct` (Investigated, NOT Filled)
- Contains **12 missing values**, strictly covering **`2022-01` through `2022-12`** (the first 12 months of the 48-month series).
- Starting `2023-01` (`20.31%`), every remaining month (`2023-01` through `2025-12`, 36 rows) is populated because prior-year baselines exist.
- **Root cause:** Expected mathematical boundary condition — no 2021 baseline is present in the dataset.
- **Action taken:** Preserved as `NaN` (not imputed or filled).
- All other 9 original datasets have **zero missing values**.

### Extreme Outlier Flag – `monthly_sip_inflows.new_sip_accounts_lakh`
- `2025-04` reports **`46.0` lakh** new SIP accounts vs. typical IQR **`8.78`–`9.56` lakh** (detected by `3 × IQR` rule in `data_ingestion.py`).
- **Action taken:** Flagged for domain review; raw value preserved unchanged.

### Duplicate Records & Empty Columns
- **0 duplicate rows** across all 10 original datasets.
- **0 completely empty columns** across all 10 original datasets.

### Data Type Observations
- Date/month columns (`launch_date`, `date`, `month`, `transaction_date`, `portfolio_date`) are stored as string/object and should be parsed to `datetime` during downstream preprocessing.
- Numerical columns loaded cleanly as numeric types (`int64` / `float64`).

### Live MFAPI NAV Data Note
- In `data/raw/axis_large_cap_nav.csv` (`120465`), the original MFAPI response contains **1 upstream non-positive NAV record**: `2013-04-07` (**Sunday**), `nav = 0.00`.
- Raw CSV is preserved **verbatim** (`3,445` rows); a cleaned copy with `nav > 0` (`3,444` rows, verified exact diff removing only `2013-04-07`) is stored at `data/processed/axis_large_cap_nav_clean.csv`.
- See `reports/nav_data_validation.md`, `reports/nav_code_discrepancy.md`, and `reports/final_verification_report.md` for full live-API audit details.

## 4. Conclusion

All 10 original assignment datasets (87,533 records, 81 columns) ingested cleanly via `python data_ingestion.py`. No data was fabricated or silently altered; expected missing values and real anomalies are documented transparently for downstream analysis.
