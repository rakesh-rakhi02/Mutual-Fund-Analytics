# Category Inflows Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:29`  
**Script:** `scripts/clean_category_inflows.py`  
**Input (Read-Only):** `data/raw/1788499984721-4b860901-05_category_inflows.csv` (`SHA-256: 443DC96E072066CE6246ABBFAC27989792CAC17A784CF61697E83B01F8E18675`)  
**Output (Cleaned):** `data/processed/category_inflows_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `144 × 3` |
| Cleaned rows × columns | `144 × 3` |
| Exact duplicates removed | `0` |
| Missing / Non-numeric | `0` / `0` |
| Invalid months | `0` |
| Unique months / categories | `12` / `12` |
| Month range | `2024-04` to `2025-03` (`YYYY-MM`) |
| `net_inflow_crore` range | `437.00` to `41,952.00` (neg: `0`, zero: `0`) |

## 2. Flagged Observations (Preserved Untouched)
- **Large MoM swings (`|chg| > 25%`, `6`):** Gilt (2025-02: +26.6%), Mid Cap (2024-05: +36.0%), Mid Cap (2024-09: +27.2%), Sectoral/Thematic (2024-12: +32.8%), Small Cap (2024-11: -26.7%), Small Cap (2024-12: +30.5%)
- **Category labels only in `category_inflows`:** `['Hybrid', 'Sectoral/Thematic', 'Value/Contra']` *(vs. `fund_master.sub_category` only: `['Index', 'Index/ETF', 'Value']`)*.
- **YoY baseline unavailable:** Only 12 months (`2024-04`..`2025-03`, FY 2024–25) exist; no YoY growth invented.
- *Note:* Negative `net_inflow_crore` would represent valid net outflows; none occur in this dataset.

## 3. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid YYYY-MM month values | **PASS** |
| Unique (month, category) PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with label-difference & YoY-baseline notes)** |
