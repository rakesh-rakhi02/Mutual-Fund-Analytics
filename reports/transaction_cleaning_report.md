# Investor Transactions Cleaning & Quality Report

**Generated:** `2026-12-23 17:24:40`  
**Script:** `scripts/clean_transactions.py`  
**Input (Read-Only):** `data/raw/1788499980509-304c1255-08_investor_transactions (1).csv`  
**Output (Cleaned):** `data/processed/investor_transactions_cleaned.csv`  
**Raw SHA-256 (unchanged verified):** `BF7327D34056AC67DB3032C992A41EF1F9AF2D7423788CF67AD67B4D092E67BA` (`3,127,924` bytes)  

---

## 1. Row Count & Deduplication Summary

| Metric | Value |
|---|---:|
| Original row count | `32,778` |
| Final row count | `32,778` |
| Columns preserved | `13` |
| Exact duplicate records removed | `0` |
| Remaining exact duplicates | `0` |
| Rows sharing `(investor_id, transaction_date)` (retained intentionally) | `469` |
| Transaction date range | `2024-01-01` to `2025-05-30` |
| Transaction amount range (`INR`) | `400` to `597,498` |

## 2. Transaction Type Standardization

### Before Cleaning
| Raw `transaction_type` | Count |
|---|---:|
| `'SIP'` | `19,716` |
| `'Lumpsum'` | `8,095` |
| `'Redemption'` | `4,967` |

### Mapping Performed
| Raw Value | Standardized Value |
|---|---|
| `Lumpsum` | `Lumpsum` |
| `Redemption` | `Redemption` |
| `SIP` | `SIP` |

### After Cleaning
| Standardized `transaction_type` | Count |
|---|---:|
| `SIP` | `19,716` |
| `Lumpsum` | `8,095` |
| `Redemption` | `4,967` |

### Unknown / Missing Transaction Types
*None*

## 3. Transaction Amount & Date Validation

| Metric | Value |
|---|---:|
| Missing `amount_inr` (raw null) | `0` |
| Non-numeric `amount_inr` | `0` |
| Zero `amount_inr` | `0` |
| Negative `amount_inr` | `0` |
| **Total invalid `amount_inr`** | **`0`** |
| Missing `transaction_date` (raw null) | `0` |
| Unparseable `transaction_date` | `0` |
| **Total invalid `transaction_date`** | **`0`** |

## 4. KYC Status Standardization

### Before Cleaning
| Raw `kyc_status` | Count |
|---|---:|
| `'Verified'` | `30,146` |
| `'Pending'` | `2,632` |

### Mapping Performed
| Raw Value | Standardized Value |
|---|---|
| `Pending` | `Pending` |
| `Verified` | `Verified` |

### After Cleaning
| Standardized `kyc_status` | Count |
|---|---:|
| `Verified` | `30,146` |
| `Pending` | `2,632` |

### Unknown / Missing KYC Statuses
*None*

## 5. Final Validation Results

| Check | Status | Details |
|---|---|---|
| Only allowed `transaction_type` (`SIP`, `Lumpsum`, `Redemption`) | **PASS** | `0` unknown/missing values |
| All `amount_inr > 0` | **PASS** | `0` invalid amounts |
| All `transaction_date` valid | **PASS** | `0` invalid dates |
| Valid `kyc_status` values only | **PASS** | `0` unknown/missing values |
| Zero exact duplicate rows remaining | **PASS** | `0` removed |
| Unrelated columns preserved verbatim | **PASS** | Checked against raw snapshot |
| Raw file immutability (SHA-256) | **PASS** | Pre- and post-run digests match identically |
| **Final cleaning status** | **PASS** | Cleaned CSV ready for downstream analytics |

## 6. Unresolved Downstream Data-Quality Observations (Preserved Untouched)

Per Task 2 scope, unrelated columns were **not** modified here; these previously discovered issues remain flagged for downstream preprocessing:

1. **Pending-KYC transactions:** `2,632` valid rows carry `kyc_status = Pending` (retained intentionally; review regulatory rules before KYC-sensitive analysis).
2. **Geographic `state` mapping anomalies:** `Noida -> Delhi` (`838` rows), `Gurugram -> Delhi` (`873` rows), and `Chandigarh -> Punjab` (`1,437` rows, Union Territory). Handled via a separate `state_standardized` column in the broader preprocessing plan.
3. **High-value SIP observations:** Statistical `3×IQR` high-value SIP rows documented in `reports/investor_transactions_exploration.md` are retained intact.
4. **CSV date serialization:** `transaction_date` is parsed and validated as `datetime64` in memory and saved as ISO-8601 (`YYYY-MM-DD`); reload downstream with `pd.read_csv(..., parse_dates=['transaction_date'])`.
