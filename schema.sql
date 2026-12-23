-- ============================================================================
-- Mutual Fund Analytics - SQLite Star Schema
-- ============================================================================
-- File:    schema.sql (authoritative root copy; backup retained at sql/star_schema.sql)
-- Purpose: Defines the 6-table dimensional Star Schema (2 dimensions + 4 facts)
--          for downstream analytics, SQL reporting, and BI dashboards.
-- Notes:   - Schema DDL only (no data inserted yet).
--          - Enforce foreign keys per connection with PRAGMA foreign_keys = ON.
--          - Date keys are intended to use YYYYMMDD integer format (e.g. 20260529)
--            with full_date stored in ISO-8601 format (YYYY-MM-DD).
--          - Notice UNIQUE(fund_key, date_key) enforces at most one snapshot per
--            fund and date for fact_nav, fact_performance, and fact_aum.
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ============================================================================
-- DIMENSION TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Table: dim_fund
-- Grain: One row per mutual fund scheme (keyed internally by amfi_code).
-- Notes: Holds descriptive scheme attributes and static fee/rating metadata.
--        Original assignment amfi_code values are preserved; consult the
--        MFAPI crosswalk report when mapping to live external scheme codes.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_fund (
    fund_key            INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code           INTEGER UNIQUE NOT NULL,
    scheme_name         TEXT NOT NULL,
    fund_house          TEXT,
    category            TEXT,
    plan                TEXT,
    risk_grade          TEXT,
    expense_ratio_pct   REAL,
    morningstar_rating  INTEGER
);

-- ----------------------------------------------------------------------------
-- Table: dim_date
-- Grain: One row per calendar date (date_key in YYYYMMDD integer format).
-- Notes: Supports calendar slicing by day, month, quarter, year, weekday,
--        and weekend flag (0 = weekday, 1 = weekend).
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dim_date (
    date_key            INTEGER PRIMARY KEY,
    full_date           TEXT UNIQUE NOT NULL,
    day                 INTEGER,
    month               INTEGER,
    month_name          TEXT,
    quarter             INTEGER,
    year                INTEGER,
    day_of_week         TEXT,
    is_weekend          INTEGER
);

-- ============================================================================
-- FACT TABLES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Table: fact_nav
-- Grain: One row per mutual fund scheme per calendar date (fund_key, date_key).
-- Notes: Stores cleaned daily Net Asset Values (strictly > 0). Calendar gaps
--        (weekends/holidays) may carry forward-filled prior trading-day NAVs
--        from data/processed/nav_history_cleaned.csv.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_nav (
    nav_key             INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    nav                 REAL NOT NULL CHECK (nav > 0),
    FOREIGN KEY (fund_key) REFERENCES dim_fund (fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    UNIQUE (fund_key, date_key)
);

-- ----------------------------------------------------------------------------
-- Table: fact_transactions
-- Grain: One row per individual investor transaction event.
-- Notes: Multiple transactions by the same investor on the same date are
--        valid and preserved (no UNIQUE constraint on investor/date/fund).
--        Investor demographic attributes are kept inline for simplified
--        Star Schema reporting.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_key     INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id         TEXT NOT NULL,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    transaction_type    TEXT CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr          REAL CHECK (amount_inr > 0),
    state               TEXT,
    city                TEXT,
    city_tier           TEXT,
    age_group           TEXT,
    gender              TEXT,
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT CHECK (kyc_status IN ('Verified', 'Pending')),
    FOREIGN KEY (fund_key) REFERENCES dim_fund (fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date (date_key)
);

-- ----------------------------------------------------------------------------
-- Table: fact_performance
-- Grain: One row per mutual fund scheme per snapshot date (fund_key, date_key).
-- Notes: Stores trailing returns (1Y/3Y/5Y), benchmark comparison, and risk
--        metrics. Upstream synthetic-data caveats (e.g. Rf=0% Sharpe formula
--        inflating Liquid funds) are documented in
--        reports/scheme_performance_cleaning_report.md.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_performance (
    performance_key     INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    return_1yr_pct      REAL,
    return_3yr_pct      REAL,
    return_5yr_pct      REAL,
    benchmark_3yr_pct   REAL,
    alpha               REAL,
    beta                REAL,
    sharpe_ratio        REAL,
    sortino_ratio       REAL,
    std_dev_ann_pct     REAL,
    max_drawdown_pct    REAL,
    FOREIGN KEY (fund_key) REFERENCES dim_fund (fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    UNIQUE (fund_key, date_key)
);

-- ----------------------------------------------------------------------------
-- Table: fact_aum
-- Grain: One row per mutual fund scheme per snapshot date (fund_key, date_key).
-- Notes: Stores Assets Under Management in INR crores (>= 0).
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS fact_aum (
    aum_key             INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_key            INTEGER NOT NULL,
    date_key            INTEGER NOT NULL,
    aum_crore           REAL NOT NULL CHECK (aum_crore >= 0),
    FOREIGN KEY (fund_key) REFERENCES dim_fund (fund_key),
    FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    UNIQUE (fund_key, date_key)
);

-- ============================================================================
-- FOREIGN KEY INDEXES
-- ============================================================================

-- fact_nav
CREATE INDEX IF NOT EXISTS idx_fact_nav_fund_key
    ON fact_nav (fund_key);
CREATE INDEX IF NOT EXISTS idx_fact_nav_date_key
    ON fact_nav (date_key);

-- fact_transactions
CREATE INDEX IF NOT EXISTS idx_fact_transactions_fund_key
    ON fact_transactions (fund_key);
CREATE INDEX IF NOT EXISTS idx_fact_transactions_date_key
    ON fact_transactions (date_key);

-- fact_performance
CREATE INDEX IF NOT EXISTS idx_fact_performance_fund_key
    ON fact_performance (fund_key);
CREATE INDEX IF NOT EXISTS idx_fact_performance_date_key
    ON fact_performance (date_key);

-- fact_aum
CREATE INDEX IF NOT EXISTS idx_fact_aum_fund_key
    ON fact_aum (fund_key);
CREATE INDEX IF NOT EXISTS idx_fact_aum_date_key
    ON fact_aum (date_key);
