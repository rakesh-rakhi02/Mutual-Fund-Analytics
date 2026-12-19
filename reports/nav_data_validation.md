# Mutual Fund Analytics – NAV Validation Report

## Summary
Total NAV datasets: 6

## Mutual Funds

| Fund | Scheme Code | Status |
|---|---:|---|
| HDFC Large Cap | 119018 | Verified |
| SBI Large Cap | 119598 | Verified |
| ICICI Prudential Large Cap | 120586 | Verified |
| Nippon India Large Cap | 118632 | Verified |
| Axis Large Cap | 120465 | Verified |
| Kotak Large Cap | 120152 | Verified |

## Data Quality Checks
- CSV files exist
- Scheme identities verified
- Missing values checked
- Duplicate rows checked
- Duplicate dates checked
- NAV values checked
- Date ranges checked

## Known Assignment Discrepancy
The assignment specifies HDFC scheme code 125497.
MFAPI returned SBI Small Cap Fund for this code.
HDFC Large Cap data was fetched using code 119018.
The discrepancy requires confirmation from the assignment provider.

## Conclusion
NAV fetching and structural data validation completed.