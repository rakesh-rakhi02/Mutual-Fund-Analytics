# Mutual Fund Analytics – Data Quality Summary

## 1. Project Overview

This report summarizes the initial data ingestion and quality inspection of 10 CSV datasets used in the Mutual Fund Analytics project.

- Total datasets: 10
- Total records: 87,533
- Total columns: 81
- Data loading: Successful

## 2. Dataset Summary

| Dataset | Rows | Columns |
|---|---:|---:|
| Investor Transactions | 32,778 | 13 |
| Portfolio Holdings | 322 | 8 |
| Benchmark Indices | 8,050 | 3 |
| Fund Master | 40 | 15 |
| NAV History | 46,000 | 3 |
| AUM by Fund House | 90 | 5 |
| Monthly SIP Inflows | 48 | 6 |
| Category Inflows | 144 | 3 |
| Industry Folio Count | 21 | 6 |
| Scheme Performance | 40 | 19 |

## 3. Data Quality Findings

### Missing Values
- Monthly SIP Inflows contains 12 missing values in `yoy_growth_pct`.
- All other datasets have zero missing values.
- These missing values may be expected for the initial 12 months.

### Duplicate Records
- Zero duplicate rows detected across all datasets.
- An additional investor transaction CSV file was found to be an exact duplicate of the original.

### Empty Columns
- No completely empty columns were detected.

### Data Type Observations
- Date columns are currently stored as strings.
- Date columns should be converted to datetime format during preprocessing.
- Numerical columns have been loaded with appropriate numeric types in the initial inspection.

## 4. Recommended Actions

1. Remove the redundant investor transaction CSV copy after verification.
2. Convert date and month columns into appropriate datetime formats.
3. Investigate the 12 missing SIP year-over-year growth values.
4. Validate numerical ranges and business rules.
5. Preserve original datasets in the raw data folder.

## 5. Conclusion

The initial ingestion of all 10 datasets was successful.

The datasets contain 87,533 records and 81 columns. No duplicate rows or completely empty columns were detected.

The main observations are the 12 missing values in the SIP dataset, the redundant investor transaction file, and date columns requiring type conversion.

The datasets are ready for further validation and preprocessing.

**Project:** Mutual Fund Analytics  
**Stage:** Day 1 – Data Ingestion and Initial Quality Inspection