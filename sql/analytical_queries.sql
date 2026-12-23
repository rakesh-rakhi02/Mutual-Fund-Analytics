-- ============================================================================
-- Mutual Fund Analytics - Analytical SQL Queries (SQLite)
-- ============================================================================
-- File:     sql/analytical_queries.sql
-- Database: data/mutual_fund_analytics.db (Star Schema from sql/star_schema.sql)
-- Dialect:  SQLite 3 (uses CTEs and window functions; NULL/div-by-zero safe)
-- Note:     Queries return empty result sets safely if tables are not yet
--           loaded. Never fabricate missing reporting dates.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: TOP 5 FUNDS BY AUM
-- Joins fact_aum, dim_fund, and dim_date, isolates the latest available AUM
-- reporting date, and returns the five schemes with the highest AUM (crore).
-- ----------------------------------------------------------------------------
WITH latest_aum_date AS (
    SELECT MAX(d.full_date) AS max_date
    FROM fact_aum AS fa
    INNER JOIN dim_date AS d
        ON fa.date_key = d.date_key
)
SELECT
    d.full_date AS reporting_date,
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    ROUND(fa.aum_crore, 2) AS aum_crore
FROM fact_aum AS fa
INNER JOIN dim_fund AS f
    ON fa.fund_key = f.fund_key
INNER JOIN dim_date AS d
    ON fa.date_key = d.date_key
INNER JOIN latest_aum_date AS lad
    ON d.full_date = lad.max_date
ORDER BY fa.aum_crore DESC, f.scheme_name ASC
LIMIT 5;


-- ----------------------------------------------------------------------------
-- QUERY 2: AVERAGE NAV PER MONTH
-- Joins fact_nav and dim_date to calculate the mean NAV grouped by calendar
-- year and month, ordered chronologically.
-- Note: fact_nav may include forward-filled weekend/holiday rows; filter
--       d.is_weekend = 0 if a weekday-only average is required.
-- ----------------------------------------------------------------------------
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(fn.nav) AS nav_observation_count,
    ROUND(AVG(fn.nav), 4) AS avg_nav
FROM fact_nav AS fn
INNER JOIN dim_date AS d
    ON fn.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year ASC, d.month ASC;


-- ----------------------------------------------------------------------------
-- QUERY 3: SIP YEAR-OVER-YEAR GROWTH
-- Aggregates annual SIP investment amount (amount_inr, not count) and computes
-- YoY percentage growth using LAG(). Safely returns NULL for the first year
-- or if the prior year's total is NULL / 0.
-- Note: Verify whether the latest year in fact_transactions is partial-year
--       (e.g., 2025-01-01 to 2025-05-30) before comparing raw annual totals.
-- ----------------------------------------------------------------------------
WITH annual_sip AS (
    SELECT
        d.year,
        COUNT(*) AS sip_transaction_count,
        SUM(COALESCE(ft.amount_inr, 0.0)) AS total_sip_amount_inr
    FROM fact_transactions AS ft
    INNER JOIN dim_date AS d
        ON ft.date_key = d.date_key
    WHERE ft.transaction_type = 'SIP'
    GROUP BY d.year
),
annual_sip_with_lag AS (
    SELECT
        year,
        sip_transaction_count,
        total_sip_amount_inr,
        LAG(total_sip_amount_inr) OVER (ORDER BY year ASC) AS prev_year_sip_amount_inr
    FROM annual_sip
)
SELECT
    year,
    sip_transaction_count,
    ROUND(total_sip_amount_inr, 2) AS total_sip_amount_inr,
    ROUND(prev_year_sip_amount_inr, 2) AS prev_year_sip_amount_inr,
    CASE
        WHEN prev_year_sip_amount_inr IS NULL OR prev_year_sip_amount_inr = 0 THEN NULL
        ELSE ROUND(
            ((total_sip_amount_inr - prev_year_sip_amount_inr) * 100.0)
            / prev_year_sip_amount_inr,
            2
        )
    END AS yoy_growth_pct
FROM annual_sip_with_lag
ORDER BY year ASC;


-- ----------------------------------------------------------------------------
-- QUERY 4: TRANSACTIONS BY STATE
-- Groups all transactions by state showing count and total amount (INR),
-- sorted by total investment amount descending.
-- Note: Source state values preserve raw labels (see data_dictionary.md for
--       Noida/Gurugram -> Delhi and Chandigarh -> Punjab mapping caveats).
-- ----------------------------------------------------------------------------
SELECT
    COALESCE(NULLIF(TRIM(ft.state), ''), 'Unknown') AS state,
    COUNT(*) AS transaction_count,
    ROUND(SUM(COALESCE(ft.amount_inr, 0.0)), 2) AS total_amount_inr,
    ROUND(AVG(ft.amount_inr), 2) AS avg_amount_inr
FROM fact_transactions AS ft
GROUP BY COALESCE(NULLIF(TRIM(ft.state), ''), 'Unknown')
ORDER BY total_amount_inr DESC, state ASC;


-- ----------------------------------------------------------------------------
-- QUERY 5: FUNDS WITH EXPENSE RATIO BELOW 1%
-- Lists mutual fund schemes in dim_fund with expense_ratio_pct strictly < 1.0,
-- ordered from lowest to highest expense ratio.
-- ----------------------------------------------------------------------------
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    ROUND(f.expense_ratio_pct, 2) AS expense_ratio_pct
FROM dim_fund AS f
WHERE f.expense_ratio_pct IS NOT NULL
  AND f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC, f.scheme_name ASC;


-- ----------------------------------------------------------------------------
-- QUERY 6: TRANSACTION DISTRIBUTION BY TYPE
-- Summarizes transaction count, total amount (INR), and share of total value
-- across SIP, Lumpsum, and Redemption using window sums with zero-safe division.
-- ----------------------------------------------------------------------------
WITH type_totals AS (
    SELECT
        COALESCE(ft.transaction_type, 'Unknown') AS transaction_type,
        COUNT(*) AS transaction_count,
        SUM(COALESCE(ft.amount_inr, 0.0)) AS total_amount_inr
    FROM fact_transactions AS ft
    GROUP BY COALESCE(ft.transaction_type, 'Unknown')
)
SELECT
    transaction_type,
    transaction_count,
    ROUND(total_amount_inr, 2) AS total_amount_inr,
    ROUND(
        CASE
            WHEN SUM(total_amount_inr) OVER () = 0 THEN NULL
            ELSE (total_amount_inr * 100.0) / SUM(total_amount_inr) OVER ()
        END,
        2
    ) AS share_of_amount_pct
FROM type_totals
ORDER BY total_amount_inr DESC;


-- ----------------------------------------------------------------------------
-- QUERY 7: TOP 10 FUNDS BY SIP INVESTMENT
-- Joins fact_transactions and dim_fund, filters transaction_type = 'SIP',
-- aggregates total SIP amount per fund, and displays the top 10 schemes.
-- ----------------------------------------------------------------------------
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    COUNT(*) AS sip_transaction_count,
    ROUND(SUM(COALESCE(ft.amount_inr, 0.0)), 2) AS total_sip_amount_inr
FROM fact_transactions AS ft
INNER JOIN dim_fund AS f
    ON ft.fund_key = f.fund_key
WHERE ft.transaction_type = 'SIP'
GROUP BY f.fund_key, f.amfi_code, f.scheme_name, f.fund_house, f.category
ORDER BY total_sip_amount_inr DESC, f.scheme_name ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- QUERY 8: MONTHLY TRANSACTION AMOUNT
-- Joins fact_transactions and dim_date to calculate monthly transaction counts
-- and total transaction amounts grouped by year and month chronologically.
-- ----------------------------------------------------------------------------
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(*) AS transaction_count,
    ROUND(SUM(COALESCE(ft.amount_inr, 0.0)), 2) AS total_transaction_amount_inr
FROM fact_transactions AS ft
INNER JOIN dim_date AS d
    ON ft.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year ASC, d.month ASC;


-- ----------------------------------------------------------------------------
-- QUERY 9: FUND PERFORMANCE VERSUS BENCHMARK
-- Joins fact_performance and dim_fund on the latest available performance
-- snapshot date to compare 3-year fund return, benchmark return, and alpha.
-- ----------------------------------------------------------------------------
SELECT
    f.amfi_code,
    f.scheme_name,
    f.category,
    ROUND(fp.return_3yr_pct, 2) AS fund_3yr_return_pct,
    ROUND(fp.benchmark_3yr_pct, 2) AS benchmark_3yr_return_pct,
    ROUND(fp.alpha, 2) AS alpha
FROM fact_performance AS fp
INNER JOIN dim_fund AS f
    ON fp.fund_key = f.fund_key
WHERE fp.date_key = (SELECT MAX(date_key) FROM fact_performance)
ORDER BY fp.return_3yr_pct DESC, f.scheme_name ASC;


-- ----------------------------------------------------------------------------
-- QUERY 10: FUND RISK AND RETURN ANALYSIS
-- Joins fact_performance and dim_fund on the latest available performance
-- snapshot date to display risk/return metrics ordered by Sharpe ratio desc.
-- Note: Upstream Liquid-fund Sharpe/Sortino values are inflated by an Rf=0%
--       formula artifact (see reports/scheme_performance_cleaning_report.md).
-- ----------------------------------------------------------------------------
SELECT
    f.amfi_code,
    f.scheme_name,
    f.category,
    ROUND(fp.beta, 2) AS beta,
    ROUND(fp.sharpe_ratio, 2) AS sharpe_ratio,
    ROUND(fp.sortino_ratio, 2) AS sortino_ratio,
    ROUND(fp.std_dev_ann_pct, 2) AS volatility_ann_pct,
    ROUND(fp.max_drawdown_pct, 2) AS max_drawdown_pct
FROM fact_performance AS fp
INNER JOIN dim_fund AS f
    ON fp.fund_key = f.fund_key
WHERE fp.date_key = (SELECT MAX(date_key) FROM fact_performance)
ORDER BY fp.sharpe_ratio DESC, f.scheme_name ASC;
