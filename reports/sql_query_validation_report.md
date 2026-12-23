# SQL Query Validation Report

**Generated:** `2026-12-23 20:31:21`  
**SQL File:** `queries.sql` *(backup retained at `sql/analytical_queries.sql`)*  
**Database:** `data/bluestock_mf.db` (`SQLite 3.50.4`, read-only execution)  
**Overall Result:** **`10 / 10 PASS`**  

---

## 1. Database Load State at Execution Time
| Table | Rows | Status |
|---|---:|---|
| `dim_fund` | `40` | **LOADED** |
| `dim_date` | `1,608` | **LOADED** |
| `fact_nav` | `64,320` | **LOADED** |
| `fact_transactions` | `32,778` | **LOADED** |
| `fact_performance` | `40` | **LOADED** |
| `fact_aum` | `40` | **LOADED** |

- **Note on `fact_performance` and `fact_aum`:** Both tables **are loaded** (`40` rows each using the explicitly approved snapshot date **`2026-05-29`**, `date_key = 20260529`). Therefore, **Queries 1, 9, and 10 all return meaningful live results**.

## 2. 10-Query Execution Summary
| # | Query | Status | Rows Returned | Result Quality |
|---:|---|---|---:|---|
| 1 | Top 5 Funds by AUM | **PASS** | `5` | Meaningful live result |
| 2 | Average NAV per Month | **PASS** | `53` | Meaningful live result |
| 3 | SIP Year-over-Year Growth | **PASS** | `2` | Meaningful live result |
| 4 | Transactions by State | **PASS** | `12` | Meaningful live result |
| 5 | Funds with Expense Ratio Below 1% | **PASS** | `14` | Meaningful live result |
| 6 | Transaction Distribution by Type | **PASS** | `3` | Meaningful live result |
| 7 | Top 10 Funds by Total SIP Investment | **PASS** | `10` | Meaningful live result |
| 8 | Monthly Transaction Amount | **PASS** | `17` | Meaningful live result |
| 9 | Fund Performance vs. Benchmark | **PASS** | `40` | Meaningful live result |
| 10 | Fund Risk and Return Analysis | **PASS** | `40` | Meaningful live result |

## 3. Analytical Limitations & Caveats
1. **Query 2 (`avg_nav`):** `fact_nav` includes forward-filled weekend/holiday rows (`64,320` rows vs. `46,000` trading rows). Filter `d.is_weekend = 0` for weekday-only averages.
2. **Query 3 (`yoy_growth_pct`):** `2025` is a **partial year (`5` months: Jan–May 2025)** vs. full-year **`2024` (`12` months)**. The query exposes `months_covered` explicitly so the negative raw YoY is not mistaken for a genuine full-year contraction.
3. **Query 4 (`Transactions by State`):** Raw `state` labels retain `Noida → Delhi` (`838` rows), `Gurugram → Delhi` (`873` rows), and `Chandigarh → Punjab` (`1,437` rows, UT).
4. **Queries 9 & 10 (`fact_performance`):** Snapshot date `2026-05-29` is user-approved (source CSV has no native date column). Upstream Liquid-fund `sharpe_ratio` (`5.14–7.68`) and `sortino_ratio` (`8.76–10.37`) are inflated by an `Rf = 0%` synthetic formula artifact, and all `40/40` schemes show positive `alpha`.
5. **Query 1 (`fact_aum`):** Reflects scheme-level `aum_crore` (`scheme_performance_cleaned.csv`, approved snapshot `2026-05-29`), not fund-house-level `aum_by_fund_house_cleaned.csv`.

## 4. Live Query Outputs (Read-Only from `data/bluestock_mf.db`)

### Query 1: Top 5 Funds by AUM
- **Status:** **PASS** · **Rows returned:** `5`

| reporting_date | amfi_code | scheme_name | fund_house | category | aum_crore |
| --- | --- | --- | --- | --- | --- |
| 2026-05-29 | 148568 | Mirae Asset Emerging Bluechip Fund - Regular - Growth | Mirae Asset MF | Large & Mid Cap | 49046.0 |
| 2026-05-29 | 120842 | Kotak Emerging Equity Fund - Regular - Growth | Kotak Mahindra MF | Mid Cap | 47469.0 |
| 2026-05-29 | 118634 | Nippon India Small Cap Fund - Regular - Growth | Nippon India MF | Small Cap | 43630.0 |
| 2026-05-29 | 149322 | DSP Top 100 Equity Fund - Regular - Growth | DSP Mutual Fund | Large Cap | 41828.0 |
| 2026-05-29 | 102886 | UTI Mid Cap Fund - Regular - Growth | UTI Mutual Fund | Mid Cap | 41728.0 |

### Query 2: Average NAV per Month
- **Status:** **PASS** · **Rows returned:** `53` *(showing first 10 of 53 rows)*

| year | month | month_name | nav_observation_count | avg_nav |
| --- | --- | --- | --- | --- |
| 2022 | 1 | January | 1160 | 207.0465 |
| 2022 | 2 | February | 1120 | 207.7225 |
| 2022 | 3 | March | 1240 | 209.6916 |
| 2022 | 4 | April | 1200 | 211.7939 |
| 2022 | 5 | May | 1240 | 212.7343 |
| 2022 | 6 | June | 1200 | 213.8567 |
| 2022 | 7 | July | 1240 | 213.9494 |
| 2022 | 8 | August | 1240 | 215.6953 |
| 2022 | 9 | September | 1200 | 218.4737 |
| 2022 | 10 | October | 1240 | 219.5285 |

### Query 3: SIP Year-over-Year Growth
- **Status:** **PASS** · **Rows returned:** `2`

| year | months_covered | sip_transaction_count | total_sip_amount_inr | prev_year_sip_amount_inr | yoy_growth_pct |
| --- | --- | --- | --- | --- | --- |
| 2024 | 12 | 13958 | 153233052.0 | NULL | NULL |
| 2025 | 5 | 5758 | 64000439.0 | 153233052.0 | -58.23 |

### Query 4: Transactions by State
- **Status:** **PASS** · **Rows returned:** `12`

| state | transaction_count | total_amount_inr | avg_amount_inr |
| --- | --- | --- | --- |
| Punjab | 2965 | 315780459.0 | 106502.68 |
| Tamil Nadu | 2806 | 315177237.0 | 112322.61 |
| Madhya Pradesh | 2931 | 308312493.0 | 105190.21 |
| Rajasthan | 2577 | 298645822.0 | 115888.95 |
| Gujarat | 2780 | 298358940.0 | 107323.36 |
| West Bengal | 2748 | 297182514.0 | 108145.02 |
| Telangana | 2718 | 290219284.0 | 106776.78 |
| Delhi | 2677 | 289633404.0 | 108193.28 |
| Uttar Pradesh | 2695 | 285368873.0 | 105888.26 |
| Haryana | 2736 | 279634354.0 | 102205.54 |
| Karnataka | 2621 | 273753570.0 | 104446.23 |
| Maharashtra | 2524 | 269513480.0 | 106780.3 |

### Query 5: Funds with Expense Ratio Below 1%
- **Status:** **PASS** · **Rows returned:** `14`

| amfi_code | scheme_name | fund_house | category | plan | expense_ratio_pct |
| --- | --- | --- | --- | --- | --- |
| 118636 | Nippon India Gilt Securities Fund - Regular - Growth | Nippon India MF | Gilt | Regular | 0.55 |
| 100025 | HDFC Short Term Debt Fund - Regular - Growth | HDFC Mutual Fund | Short Duration | Regular | 0.56 |
| 120844 | Kotak Liquid Fund - Regular - Growth | Kotak Mahindra MF | Liquid | Regular | 0.6 |
| 119552 | SBI Bluechip Fund - Direct Plan - Growth | SBI Mutual Fund | Large Cap | Direct | 0.66 |
| 118633 | Nippon India Large Cap Fund - Direct - Growth | Nippon India MF | Large Cap | Direct | 0.72 |
| 119599 | SBI Small Cap Fund - Direct Plan - Growth | SBI Mutual Fund | Small Cap | Direct | 0.72 |
| 120507 | ICICI Pru Liquid Fund - Regular - Growth | ICICI Prudential MF | Liquid | Regular | 0.74 |
| 119093 | Axis Bluechip Fund - Direct - Growth | Axis Mutual Fund | Large Cap | Direct | 0.75 |
| 119120 | SBI Magnum Gilt Fund - Regular Plan - Growth | SBI Mutual Fund | Gilt | Regular | 0.77 |
| 125498 | HDFC Mid-Cap Opportunities Fund - Direct - Growth | HDFC Mutual Fund | Mid Cap | Direct | 0.78 |
| 101208 | ABSL Liquid Fund - Regular - Growth | Aditya Birla Sun Life MF | Liquid | Regular | 0.79 |
| 120504 | ICICI Pru Bluechip Fund - Direct - Growth | ICICI Prudential MF | Large Cap | Direct | 0.8 |
| 118635 | Nippon India ETF Nifty 50 BeES | Nippon India MF | Index/ETF | Direct | 0.89 |
| 125497 | HDFC Top 100 Fund - Direct Plan - Growth | HDFC Mutual Fund | Large Cap | Direct | 0.92 |

### Query 6: Transaction Distribution by Type
- **Status:** **PASS** · **Rows returned:** `3`

| transaction_type | transaction_count | total_amount_inr | share_of_amount_pct |
| --- | --- | --- | --- |
| Lumpsum | 8095 | 2059821448.0 | 58.49 |
| Redemption | 4967 | 1244525491.0 | 35.34 |
| SIP | 19716 | 217233491.0 | 6.17 |

### Query 7: Top 10 Funds by Total SIP Investment
- **Status:** **PASS** · **Rows returned:** `10`

| amfi_code | scheme_name | fund_house | category | sip_transaction_count | total_sip_amount_inr |
| --- | --- | --- | --- | --- | --- |
| 125498 | HDFC Mid-Cap Opportunities Fund - Direct - Growth | HDFC Mutual Fund | Mid Cap | 540 | 6318042.0 |
| 149322 | DSP Top 100 Equity Fund - Regular - Growth | DSP Mutual Fund | Large Cap | 519 | 6151721.0 |
| 119551 | SBI Bluechip Fund - Regular Plan - Growth | SBI Mutual Fund | Large Cap | 498 | 5995774.0 |
| 119095 | Axis Small Cap Fund - Regular - Growth | Axis Mutual Fund | Small Cap | 521 | 5984925.0 |
| 148567 | Mirae Asset Large Cap Fund - Regular - Growth | Mirae Asset MF | Large Cap | 492 | 5971028.0 |
| 120504 | ICICI Pru Bluechip Fund - Direct - Growth | ICICI Prudential MF | Large Cap | 540 | 5896337.0 |
| 125497 | HDFC Top 100 Fund - Direct Plan - Growth | HDFC Mutual Fund | Large Cap | 535 | 5884648.0 |
| 119092 | Axis Bluechip Fund - Regular - Growth | Axis Mutual Fund | Large Cap | 505 | 5785459.0 |
| 101207 | ABSL Small Cap Fund - Regular - Growth | Aditya Birla Sun Life MF | Small Cap | 536 | 5774101.0 |
| 118636 | Nippon India Gilt Securities Fund - Regular - Growth | Nippon India MF | Gilt | 507 | 5760782.0 |

### Query 8: Monthly Transaction Amount
- **Status:** **PASS** · **Rows returned:** `17` *(showing first 10 of 17 rows)*

| year | month | month_name | transaction_count | total_transaction_amount_inr |
| --- | --- | --- | --- | --- |
| 2024 | 1 | January | 1949 | 217648305.0 |
| 2024 | 2 | February | 1861 | 193889416.0 |
| 2024 | 3 | March | 1974 | 213453498.0 |
| 2024 | 4 | April | 1952 | 208503874.0 |
| 2024 | 5 | May | 1901 | 205126352.0 |
| 2024 | 6 | June | 1989 | 222265329.0 |
| 2024 | 7 | July | 1968 | 197732026.0 |
| 2024 | 8 | August | 1985 | 227805125.0 |
| 2024 | 9 | September | 1833 | 188561816.0 |
| 2024 | 10 | October | 1957 | 213651354.0 |

### Query 9: Fund Performance vs. Benchmark
- **Status:** **PASS** · **Rows returned:** `40` *(showing first 10 of 40 rows)*

| amfi_code | scheme_name | category | fund_3yr_return_pct | benchmark_3yr_return_pct | alpha |
| --- | --- | --- | --- | --- | --- |
| 119598 | SBI Small Cap Fund - Regular Plan - Growth | Small Cap | 23.39 | 22.16 | 1.23 |
| 119599 | SBI Small Cap Fund - Direct Plan - Growth | Small Cap | 23.14 | 22.01 | 1.13 |
| 101207 | ABSL Small Cap Fund - Regular - Growth | Small Cap | 22.38 | 20.54 | 1.84 |
| 119095 | Axis Small Cap Fund - Regular - Growth | Small Cap | 20.98 | 20.47 | 0.51 |
| 118634 | Nippon India Small Cap Fund - Regular - Growth | Small Cap | 20.15 | 19.35 | 0.8 |
| 149324 | DSP Small Cap Fund - Regular - Growth | Small Cap | 20.08 | 19.39 | 0.69 |
| 120842 | Kotak Emerging Equity Fund - Regular - Growth | Mid Cap | 18.23 | 16.32 | 1.91 |
| 120505 | ICICI Pru Midcap Fund - Regular - Growth | Mid Cap | 18.08 | 17.19 | 0.89 |
| 149323 | DSP Midcap Fund - Regular - Growth | Mid Cap | 17.16 | 16.14 | 1.02 |
| 100033 | HDFC Mid-Cap Opportunities Fund - Regular - Growth | Mid Cap | 16.58 | 15.63 | 0.95 |

### Query 10: Fund Risk and Return Analysis
- **Status:** **PASS** · **Rows returned:** `40` *(showing first 10 of 40 rows)*

| amfi_code | scheme_name | category | beta | sharpe_ratio | sortino_ratio | volatility_ann_pct | max_drawdown_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 120507 | ICICI Pru Liquid Fund - Regular - Growth | Liquid | 0.26 | 7.68 | 10.37 | 0.5 | -2.62 |
| 120844 | Kotak Liquid Fund - Regular - Growth | Liquid | 0.47 | 6.18 | 9.7 | 0.5 | -3.81 |
| 101208 | ABSL Liquid Fund - Regular - Growth | Liquid | 0.43 | 5.14 | 8.76 | 0.5 | -3.66 |
| 100025 | HDFC Short Term Debt Fund - Regular - Growth | Short Duration | 0.44 | 1.84 | 2.79 | 4.0 | -6.01 |
| 119120 | SBI Magnum Gilt Fund - Regular Plan - Growth | Gilt | 0.22 | 1.52 | 2.11 | 4.0 | -2.3 |
| 118636 | Nippon India Gilt Securities Fund - Regular - Growth | Gilt | 0.37 | 1.33 | 2.38 | 4.0 | -2.23 |
| 100016 | HDFC Top 100 Fund - Regular Plan - Growth | Large Cap | 0.97 | 1.06 | 1.7 | 14.0 | -17.41 |
| 148567 | Mirae Asset Large Cap Fund - Regular - Growth | Large Cap | 0.96 | 1.06 | 1.66 | 14.0 | -17.07 |
| 120504 | ICICI Pru Bluechip Fund - Direct - Growth | Large Cap | 1.03 | 1.03 | 1.27 | 14.0 | -26.59 |
| 118632 | Nippon India Large Cap Fund - Regular - Growth | Large Cap | 0.88 | 1.0 | 1.68 | 14.0 | -16.07 |
