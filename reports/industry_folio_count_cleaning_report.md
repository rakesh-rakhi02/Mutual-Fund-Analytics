# Industry Folio Count Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:30`  
**Script:** `scripts/clean_industry_folio_count.py`  
**Input (Read-Only):** `data/raw/1788499985036-da4a0c4a-06_industry_folio_count.csv` (`SHA-256: B40E9D848716A99C40D0C843989526B7BDA92E72F0CE964B890993B93E57CB67`)  
**Output (Cleaned):** `data/processed/industry_folio_count_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `21 × 6` |
| Cleaned rows × columns | `21 × 6` |
| Exact duplicates removed | `0` |
| Missing / Non-numeric | `0` / `0` |
| Invalid months | `0` |
| Month range | `2022-01` to `2025-12` (`YYYY-MM`) |
| `total_folios_crore` range | `13.26` to `26.12` |
| Max `|sum(segments) - total|` | `0.0100` Cr (rounding) |

## 2. Exact Calendar-Matched YoY Availability & Flagged Observations
- **Irregular reporting gaps (months, NOT interpolated):** `[1, 2, 3]`.
- **Valid exact 12-month YoY (`13/21`):** `2023-01, 2023-04, 2023-07, 2023-10, 2024-01, 2024-04, 2024-07, 2024-10, 2025-01, 2025-04, 2025-07, 2025-10, 2025-12`.
- **Unavailable exact 12-month YoY (`8/21`):** `2022-01, 2022-04, 2022-07, 2022-10, 2024-12, 2025-03, 2025-08, 2025-09`.
- **Period-over-period declines:** 2022-07 (-0.43%)
- **Synthetic constant segment shares (std dev % pts):** `{'equity_folios_crore': 0.0198, 'debt_folios_crore': 0.0167, 'hybrid_folios_crore': 0.0173, 'others_folios_crore': 0.0161}` (~70% Equity, ~14% Debt, ~6% Hybrid, ~10% Others across all snapshots).

## 3. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid YYYY-MM month values | **PASS** |
| Unique month PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| All folio counts > 0 | **PASS** |
| Segment sum within ±0.02 Cr rounding | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with irregular-cadence & synthetic-share notes)** |
