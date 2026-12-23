# Fund Master Cleaning & Validation Report

**Generated:** `2026-12-23 18:23:26`  
**Script:** `scripts/clean_fund_master.py`  
**Input (Read-Only):** `data/raw/1788499983024-b042c300-01_fund_master.csv` (`SHA-256: 1CB91D57C3912C50E27B48B6D373F293F78BD2EDB12CAB9496D30BAB2C9DCA2F`)  
**Output (Cleaned):** `data/processed/fund_master_cleaned.csv`  

## 1. Row Count & Cleaning Summary
| Metric | Value |
|---|---:|
| Original rows × columns | `40 × 15` |
| Cleaned rows × columns | `40 × 15` |
| Exact duplicates removed | `0` |
| Duplicate `amfi_code` values | `0` |
| Whitespace-trimmed string cells | `0` |
| Missing values (total) | `0` |
| Non-numeric values (numeric cols) | `0` |
| Invalid `launch_date` values | `0` |
| `launch_date` range | `1996-09-11` to `2015-12-28` |
| Unique AMCs / Categories / Sub-Categories | `10` / `2` / `12` |
| Plan distribution | `{'Regular': 32, 'Direct': 8}` |

## 2. Range Checks
- `expense_ratio_pct`: `0.55%` to `1.64%` (outside `[0.1%, 2.5%]`: `0`)
- `exit_load_pct`: `0.00%` to `1.00%` (negative: `0`; zero exit-load schemes: `7`)
- `min_sip_amount`: `500` to `500` (non-positive: `0`)
- `min_lumpsum_amount`: `100` to `5000` (non-positive: `0`)

## 3. Flagged Observations (Preserved Untouched)
- **Consecutive (`+1`) placeholder `amfi_code` blocks (`8` AMCs):** Aditya Birla Sun Life MF (101206–101208), Axis Mutual Fund (119092–119095), DSP Mutual Fund (149322–149324), ICICI Prudential MF (120503–120507), Kotak Mahindra MF (120841–120844), Mirae Asset MF (148567–148569), Nippon India MF (118632–118636), UTI Mutual Fund (102885–102887)
- **Internal vs. live MFAPI codes:** Original `amfi_code` values are preserved verbatim for internal joins (`118632` is labeled `Regular` internally vs. `Direct` on live MFAPI). See `reports/mfapi_code_verification_report.md`.
- **Shared `sebi_category_code` values:** `DC02` (`Gilt`, `Short Duration`), `EC04` (`Flexi Cap`, `Large & Mid Cap`), `EI01` (`Index`, `Index/ETF`).

## 4. Validation Results
| Check | Status |
|---|---|
| Zero missing values | **PASS** |
| Zero non-numeric values | **PASS** |
| Valid launch_date values | **PASS** |
| Unique amfi_code PK | **PASS** |
| Zero exact duplicates remaining | **PASS** |
| Valid numeric ranges | **PASS** |
| Raw SHA-256 unchanged | **PASS** |
| **Final Status** | **PASS (with documented placeholder AMFI code observation)** |
