"""Load cleaned Mutual Fund Analytics CSVs into the SQLite Star Schema.

Target database: ``data/bluestock_mf.db`` (initialized from ``schema.sql`` using
``CREATE TABLE IF NOT EXISTS`` — never uses ``if_exists='replace'``).

Uses SQLAlchemy ``create_engine()``, Pandas ``read_csv()``, and
``DataFrame.to_sql(..., if_exists='append', index=False)`` inside atomic
transactions with ``PRAGMA foreign_keys = ON``.

Safe Partial-Loading Mode:
    Because ``data/processed/scheme_performance_cleaned.csv`` (which supplies
    both ``fact_performance`` metrics and scheme-level ``aum_crore`` for
    ``fact_aum``) has **no reporting date column** and no actual date is
    recorded in source documentation, running without ``--snapshot-date``:
      - Loads ``dim_fund``, ``dim_date``, ``fact_nav``, and ``fact_transactions``
      - Leaves ``fact_performance`` and ``fact_aum`` unloaded (``0`` rows)
      - Records both as ``PENDING`` in ``reports/final_database_loading_report.md``

Idempotent Re-run Protection:
    Every table is checked before insertion. Already-loaded tables are skipped
    cleanly so repeated runs never insert duplicate records.

Completion Mode (after snapshot date approval):
    python scripts/load_star_schema.py --snapshot-date YYYY-MM-DD

Usage (from project root):
    python scripts/load_star_schema.py
    python scripts/load_star_schema.py --snapshot-date 2025-12-31
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

# =============================================================================
# CONFIGURATION
# =============================================================================

DB_PATH = Path("data/bluestock_mf.db")
DB_URL = f"sqlite:///{DB_PATH.as_posix()}"
SCHEMA_PATH = Path("schema.sql")
FALLBACK_SCHEMA_PATH = Path("sql/star_schema.sql")

NAV_CSV = Path("data/processed/nav_history_cleaned.csv")
TX_CSV = Path("data/processed/investor_transactions_cleaned.csv")
PERF_CSV = Path("data/processed/scheme_performance_cleaned.csv")
AUM_FUND_HOUSE_CSV = Path("data/processed/aum_by_fund_house_cleaned.csv")
REPORT_PATH = Path("reports/final_database_loading_report.md")

EXPECTED_TABLES = (
    "dim_fund",
    "dim_date",
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum",
)

DIM_FUND_COLS = [
    "amfi_code",
    "scheme_name",
    "fund_house",
    "category",
    "plan",
    "risk_grade",
    "expense_ratio_pct",
    "morningstar_rating",
]

DATE_COL_CANDIDATES = (
    "report_date",
    "reporting_date",
    "as_of_date",
    "snapshot_date",
    "date",
    "month",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("load_star_schema")


# =============================================================================
# HELPERS
# =============================================================================


def make_engine(db_url: str) -> Engine:
    """Create SQLAlchemy SQLite engine enforcing PRAGMA foreign_keys = ON."""
    engine = create_engine(db_url, future=True)

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_conn, _connection_record) -> None:
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        cursor.close()

    return engine


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def parse_snapshot_date(raw_value: str | None) -> pd.Timestamp | None:
    if raw_value is None:
        return None
    try:
        return pd.to_datetime(raw_value, format="%Y-%m-%d", errors="raise")
    except ValueError as exc:
        raise ValueError(
            f"Invalid --snapshot-date '{raw_value}'. Expected strict YYYY-MM-DD."
        ) from exc


def ensure_schema(engine: Engine) -> Path:
    """Ensure DB exists and all tables/indexes exist via CREATE TABLE IF NOT EXISTS."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema_file = SCHEMA_PATH if SCHEMA_PATH.exists() else FALLBACK_SCHEMA_PATH
    if not schema_file.exists():
        raise FileNotFoundError(
            f"Schema DDL not found at {SCHEMA_PATH} or {FALLBACK_SCHEMA_PATH}"
        )
    ddl = schema_file.read_text(encoding="utf-8")
    raw_conn = engine.raw_connection()
    try:
        raw_conn.executescript(ddl)
        raw_conn.commit()
    finally:
        raw_conn.close()
    return schema_file


def get_table_counts(conn) -> dict[str, int]:
    return {
        t: int(conn.execute(text(f"SELECT COUNT(*) FROM {t};")).scalar() or 0)
        for t in EXPECTED_TABLES
    }


def build_dim_date(dates: pd.Series) -> pd.DataFrame:
    """Build dim_date records from unique valid timestamps."""
    unique_dates = (
        pd.Series(pd.to_datetime(dates).dropna().dt.normalize().unique())
        .sort_values()
        .reset_index(drop=True)
    )
    df = pd.DataFrame({"full_date_dt": unique_dates})
    df["date_key"] = df["full_date_dt"].dt.strftime("%Y%m%d").astype("int64")
    df["full_date"] = df["full_date_dt"].dt.strftime("%Y-%m-%d")
    df["day"] = df["full_date_dt"].dt.day.astype("int64")
    df["month"] = df["full_date_dt"].dt.month.astype("int64")
    df["month_name"] = df["full_date_dt"].dt.strftime("%B")
    df["quarter"] = df["full_date_dt"].dt.quarter.astype("int64")
    df["year"] = df["full_date_dt"].dt.year.astype("int64")
    df["day_of_week"] = df["full_date_dt"].dt.strftime("%A")
    df["is_weekend"] = (df["full_date_dt"].dt.day_of_week >= 5).astype("int64")
    return df[
        [
            "date_key",
            "full_date",
            "day",
            "month",
            "month_name",
            "quarter",
            "year",
            "day_of_week",
            "is_weekend",
        ]
    ]


def verify_database(conn, expected_counts: dict[str, int | None]) -> dict[str, object]:
    """Run PK, FK, uniqueness, duplicate, and integrity verification queries."""
    fk_pragma = conn.execute(text("PRAGMA foreign_keys;")).scalar()
    fk_violations = conn.execute(text("PRAGMA foreign_key_check;")).fetchall()
    integrity = conn.execute(text("PRAGMA integrity_check;")).fetchall()

    counts = get_table_counts(conn)
    dup_checks = {
        "dim_fund.amfi_code": int(
            conn.execute(
                text("SELECT COUNT(*) FROM (SELECT amfi_code FROM dim_fund GROUP BY amfi_code HAVING COUNT(*) > 1);")
            ).scalar() or 0
        ),
        "dim_date.full_date": int(
            conn.execute(
                text("SELECT COUNT(*) FROM (SELECT full_date FROM dim_date GROUP BY full_date HAVING COUNT(*) > 1);")
            ).scalar() or 0
        ),
        "fact_nav.(fund_key,date_key)": int(
            conn.execute(
                text("SELECT COUNT(*) FROM (SELECT fund_key, date_key FROM fact_nav GROUP BY fund_key, date_key HAVING COUNT(*) > 1);")
            ).scalar() or 0
        ),
        "fact_performance.(fund_key,date_key)": int(
            conn.execute(
                text("SELECT COUNT(*) FROM (SELECT fund_key, date_key FROM fact_performance GROUP BY fund_key, date_key HAVING COUNT(*) > 1);")
            ).scalar() or 0
        ),
        "fact_aum.(fund_key,date_key)": int(
            conn.execute(
                text("SELECT COUNT(*) FROM (SELECT fund_key, date_key FROM fact_aum GROUP BY fund_key, date_key HAVING COUNT(*) > 1);")
            ).scalar() or 0
        ),
    }

    # Check exact transaction duplicates inside DB (excluding surrogate PK)
    tx_exact_dups = int(
        conn.execute(
            text(
                """
                SELECT COUNT(*) FROM (
                    SELECT investor_id, fund_key, date_key, transaction_type, amount_inr,
                           state, city, city_tier, age_group, gender, annual_income_lakh,
                           payment_mode, kyc_status
                    FROM fact_transactions
                    GROUP BY investor_id, fund_key, date_key, transaction_type, amount_inr,
                             state, city, city_tier, age_group, gender, annual_income_lakh,
                             payment_mode, kyc_status
                    HAVING COUNT(*) > 1
                );
                """
            )
        ).scalar() or 0
    )
    dup_checks["fact_transactions.exact_rows"] = tx_exact_dups

    pk_checks = {
        "dim_fund": dup_checks["dim_fund.amfi_code"] == 0,
        "dim_date": dup_checks["dim_date.full_date"] == 0,
        "fact_nav": dup_checks["fact_nav.(fund_key,date_key)"] == 0,
        "fact_transactions": dup_checks["fact_transactions.exact_rows"] == 0,
        "fact_performance": dup_checks["fact_performance.(fund_key,date_key)"] == 0,
        "fact_aum": dup_checks["fact_aum.(fund_key,date_key)"] == 0,
    }

    return {
        "counts": counts,
        "expected_counts": expected_counts,
        "fk_pragma": fk_pragma,
        "fk_violations": fk_violations,
        "integrity": integrity,
        "dup_checks": dup_checks,
        "pk_checks": pk_checks,
    }


def write_report(data: dict[str, object], report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    table_rows = "\n".join(
        f"| `{r['table']}` | `{r['source']}` | `{r['source_rows']:,}` | "
        f"`{r['inserted_now']:,}` | `{r['skipped_existing']:,}` | `{r['db_rows']:,}` | **{r['status']}** |"
        for r in data["table_summary"]  # type: ignore[index]
    )

    dup_rows = "\n".join(
        f"| `{k}` | `{v}` | **{'PASS' if v == 0 else 'FAIL'}** |"
        for k, v in data["verification"]["dup_checks"].items()  # type: ignore[index]
    )

    pending_section: list[str] = []
    if data["pending_tables"]:
        pending_section = [
            "## Pending Tables (Intentionally Left Unloaded)",
            "",
            f"- **Tables pending:** {', '.join(f'`{t}`' for t in data['pending_tables'])}",  # type: ignore[union-attr]
            "- **Reason:** `data/processed/scheme_performance_cleaned.csv` contains both performance metrics and scheme-level `aum_crore`, **but has no reporting date column**. Source documentation (`reports/scheme_performance_exploration.md`, `reports/scheme_performance_cleaning_report.md`, `reports/data_dictionary.md`) confirms no actual reporting date is specified, and `data/processed/aum_by_fund_house_cleaned.csv` is fund-house-level (no `amfi_code`).",
            "- **Policy:** No reporting date was invented. These tables are **NOT** marked loaded/passed.",
            "- **How to load later once an approved date is chosen:**",
            "  ```powershell",
            "  python scripts/load_star_schema.py --snapshot-date <YYYY-MM-DD>",
            "  ```",
            "  *(Idempotent: already-loaded tables `dim_fund`, `fact_nav`, and `fact_transactions` will be skipped safely; only the snapshot date [if missing] plus `fact_performance` and `fact_aum` will be inserted.)*",
            "",
        ]

    lines = [
        "# Final Database Loading Report (`data/bluestock_mf.db`)",
        "",
        f"**Generated:** `{generated_at}`  ",
        "**Script:** `scripts/load_star_schema.py`  ",
        f"**Schema DDL Used:** `{data['schema_file']}` (`CREATE TABLE IF NOT EXISTS`; never `if_exists='replace'`)  ",
        f"**Database:** `{DB_PATH.as_posix()}` (`{data['db_size_bytes']:,}` bytes)  ",
        f"**Loading Mode:** **{data['mode']}**  ",
        f"**Approved Snapshot Date:** `{data['snapshot_date_label']}`  ",
        f"**Overall Status:** **{data['overall_status']}**  ",
        "",
        "---",
        "",
        *pending_section,
        "## 1. Table-by-Table Loading Summary",
        "",
        "| Table | Source File | Source Rows | Inserted This Run | Skipped (Already Loaded) | Final DB Rows | Status |",
        "|---|---|---:|---:|---:|---:|---|",
        table_rows,
        "",
        "## 2. Mapping, Constraint & Integrity Verification",
        "",
        "| Check | Result | Status |",
        "|---|---|---|",
        f"| Missing `fund_key` mappings (`nav` / `tx` / `perf` / `aum`) | `{data['missing_fund_mappings']}` | **{'PASS' if data['missing_fund_ok'] else 'FAIL'}** |",
        f"| Missing `date_key` mappings (`nav` / `tx` / `perf` / `aum`) | `{data['missing_date_mappings']}` | **{'PASS' if data['missing_date_ok'] else 'FAIL'}** |",
        f"| SQLite `PRAGMA foreign_keys` | `{data['verification']['fk_pragma']}` | **{'PASS' if data['verification']['fk_pragma'] == 1 else 'FAIL'}** |",  # type: ignore[index]
        f"| SQLite `PRAGMA foreign_key_check` violations | `{len(data['verification']['fk_violations'])}` | **{'PASS' if len(data['verification']['fk_violations']) == 0 else 'FAIL'}** |",  # type: ignore[index]
        f"| SQLite `PRAGMA integrity_check` | `{data['verification']['integrity']}` | **{'PASS' if data['verification']['integrity'] == [('ok',)] else 'FAIL'}** |",  # type: ignore[index]
        f"| Source CSVs preserved unchanged (SHA-256) | `{data['sources_unchanged']}` | **{'PASS' if data['sources_unchanged_ok'] else 'FAIL'}** |",
        "",
        "## 3. Primary Key / Unique / Duplicate Record Checks",
        "",
        "| Constraint / Scope | Duplicate Groups Found | Status |",
        "|---|---:|---|",
        dup_rows,
        "",
        "## 4. Notes",
        "",
        "- `dim_fund` uses `scheme_performance_cleaned.csv` (`40` unique `amfi_code` schemes, preserving internal assignment codes; see `reports/mfapi_code_verification_report.md` for live MFAPI crosswalk).",
        "- `dim_date` is built from unique dates across `nav_history_cleaned.csv` (`1,608` calendar dates, `2022-01-03` to `2026-05-29`) and `investor_transactions_cleaned.csv` (`516` dates, all contained within the NAV range), plus the approved snapshot date when provided.",
        "- `fact_nav` (`64,320` rows) includes forward-filled weekend/holiday rows; filter `dim_date.is_weekend = 0` for weekday-only analytics.",
        "- Re-running `python scripts/load_star_schema.py` skips already-loaded tables without inserting duplicate records.",
        "",
    ]

    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Final loading report saved: %s", report_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Load cleaned datasets into data/bluestock_mf.db (safe partial mode by default)."
    )
    parser.add_argument(
        "--snapshot-date",
        default=None,
        help="Explicitly approved reporting snapshot date (YYYY-MM-DD) to load fact_performance and fact_aum.",
    )
    args = parser.parse_args()

    try:
        approved_snapshot = parse_snapshot_date(args.snapshot_date)
        for p in (NAV_CSV, TX_CSV, PERF_CSV):
            if not p.exists():
                raise FileNotFoundError(f"Required cleaned dataset missing: {p}")

        src_sha_before = {p: sha256_file(p) for p in (NAV_CSV, TX_CSV, PERF_CSV)}

        engine = make_engine(DB_URL)
        schema_file = ensure_schema(engine)
        logger.info("Initialized/verified schema on %s from %s", DB_URL, schema_file)

        # Load source CSVs using Pandas read_csv()
        nav_df = pd.read_csv(NAV_CSV)
        tx_df = pd.read_csv(TX_CSV)
        perf_df = pd.read_csv(PERF_CSV)

        nav_df["date"] = pd.to_datetime(nav_df["date"], format="%Y-%m-%d", errors="coerce")
        tx_df["transaction_date"] = pd.to_datetime(
            tx_df["transaction_date"], format="%Y-%m-%d", errors="coerce"
        )
        if nav_df["date"].isna().any() or tx_df["transaction_date"].isna().any():
            raise ValueError("Invalid date(s) detected in nav_history_cleaned or investor_transactions_cleaned.")

        # Detect any actual reporting date column in scheme_performance_cleaned.csv
        perf_date_col = next(
            (c for c in perf_df.columns if c.lower() in DATE_COL_CANDIDATES), None
        )
        if perf_date_col is not None:
            perf_dates: pd.Series | None = pd.to_datetime(perf_df[perf_date_col], errors="coerce")
            if perf_dates.isna().any():
                raise ValueError(f"Invalid reporting dates in column '{perf_date_col}'.")
            snapshot_label = f"column:{perf_date_col}"
            mode = "FULL LOAD (SOURCE REPORTING DATE)"
        elif approved_snapshot is not None:
            perf_dates = pd.Series([approved_snapshot] * len(perf_df), index=perf_df.index)
            snapshot_label = f"{approved_snapshot.strftime('%Y-%m-%d')} (explicitly approved)"
            mode = "FULL LOAD (APPROVED SNAPSHOT DATE)"
        else:
            perf_dates = None
            snapshot_label = "NONE (not invented — pending approval)"
            mode = "SAFE PARTIAL LOAD"

        # Pre-load validation on source funds & keys
        unique_funds_df = (
            perf_df[DIM_FUND_COLS]
            .drop_duplicates(subset=["amfi_code"])
            .sort_values("amfi_code")
            .reset_index(drop=True)
        )
        if perf_df["amfi_code"].duplicated().any():
            raise ValueError("Duplicate amfi_code found in scheme_performance_cleaned.csv.")

        fund_codes_set = set(unique_funds_df["amfi_code"].astype("int64"))
        miss_nav_f_src = int((~nav_df["amfi_code"].isin(fund_codes_set)).sum())
        miss_tx_f_src = int((~tx_df["amfi_code"].isin(fund_codes_set)).sum())
        if miss_nav_f_src or miss_tx_f_src:
            raise ValueError(f"Source AMFI codes missing from dim_fund: nav={miss_nav_f_src}, tx={miss_tx_f_src}")

        # Build candidate dim_date frame
        date_parts = [nav_df["date"], tx_df["transaction_date"]]
        if perf_dates is not None:
            date_parts.append(perf_dates)
        all_dates_df = build_dim_date(pd.concat(date_parts, ignore_index=True))

        inserted: dict[str, int] = {t: 0 for t in EXPECTED_TABLES}
        skipped_existing: dict[str, int] = {t: 0 for t in EXPECTED_TABLES}
        miss_fund_map = {"nav": 0, "tx": 0, "perf": 0, "aum": 0}
        miss_date_map = {"nav": 0, "tx": 0, "perf": 0, "aum": 0}

        with engine.begin() as conn:
            before_counts = get_table_counts(conn)
            logger.info("Existing table counts before load: %s", before_counts)

            # 1. dim_fund
            if before_counts["dim_fund"] == 0:
                unique_funds_df.to_sql("dim_fund", con=conn, if_exists="append", index=False)
                inserted["dim_fund"] = len(unique_funds_df)
                logger.info("Loaded dim_fund: %d row(s)", len(unique_funds_df))
            else:
                skipped_existing["dim_fund"] = len(unique_funds_df)
                logger.info("Skipped dim_fund (already has %d rows; no duplicates inserted).", before_counts["dim_fund"])

            fund_map = {
                int(code): int(key)
                for key, code in conn.execute(text("SELECT fund_key, amfi_code FROM dim_fund;")).fetchall()
            }

            # 2. dim_date (append only missing dates — safe for later snapshot completion!)
            existing_dates = {
                r[0] for r in conn.execute(text("SELECT full_date FROM dim_date;")).fetchall()
            }
            new_dates_df = all_dates_df[~all_dates_df["full_date"].isin(existing_dates)].reset_index(drop=True)
            if not new_dates_df.empty:
                new_dates_df.to_sql("dim_date", con=conn, if_exists="append", index=False)
                inserted["dim_date"] = len(new_dates_df)
                logger.info("Loaded dim_date: %d new row(s)", len(new_dates_df))
            if existing_dates:
                skipped_existing["dim_date"] = len(all_dates_df) - len(new_dates_df)
                logger.info("Skipped %d already-present date(s) in dim_date.", skipped_existing["dim_date"])

            date_map = {
                str(full_dt): int(key)
                for key, full_dt in conn.execute(text("SELECT date_key, full_date FROM dim_date;")).fetchall()
            }

            # 3. fact_nav
            if before_counts["fact_nav"] == 0:
                fnav = pd.DataFrame(
                    {
                        "fund_key": nav_df["amfi_code"].map(fund_map),
                        "date_key": nav_df["date"].dt.strftime("%Y-%m-%d").map(date_map),
                        "nav": nav_df["nav"],
                    }
                )
                miss_fund_map["nav"] = int(fnav["fund_key"].isna().sum())
                miss_date_map["nav"] = int(fnav["date_key"].isna().sum())
                if miss_fund_map["nav"] or miss_date_map["nav"]:
                    raise ValueError(f"fact_nav unmapped keys: fund={miss_fund_map['nav']}, date={miss_date_map['nav']}")
                fnav["fund_key"] = fnav["fund_key"].astype("int64")
                fnav["date_key"] = fnav["date_key"].astype("int64")
                fnav.to_sql("fact_nav", con=conn, if_exists="append", index=False)
                inserted["fact_nav"] = len(fnav)
                logger.info("Loaded fact_nav: %d row(s)", len(fnav))
            else:
                skipped_existing["fact_nav"] = len(nav_df)
                logger.info("Skipped fact_nav (already has %d rows).", before_counts["fact_nav"])

            # 4. fact_transactions
            if before_counts["fact_transactions"] == 0:
                ftx = pd.DataFrame(
                    {
                        "investor_id": tx_df["investor_id"],
                        "fund_key": tx_df["amfi_code"].map(fund_map),
                        "date_key": tx_df["transaction_date"].dt.strftime("%Y-%m-%d").map(date_map),
                        "transaction_type": tx_df["transaction_type"],
                        "amount_inr": tx_df["amount_inr"],
                        "state": tx_df["state"],
                        "city": tx_df["city"],
                        "city_tier": tx_df["city_tier"],
                        "age_group": tx_df["age_group"],
                        "gender": tx_df["gender"],
                        "annual_income_lakh": tx_df["annual_income_lakh"],
                        "payment_mode": tx_df["payment_mode"],
                        "kyc_status": tx_df["kyc_status"],
                    }
                )
                miss_fund_map["tx"] = int(ftx["fund_key"].isna().sum())
                miss_date_map["tx"] = int(ftx["date_key"].isna().sum())
                if miss_fund_map["tx"] or miss_date_map["tx"]:
                    raise ValueError(f"fact_transactions unmapped keys: fund={miss_fund_map['tx']}, date={miss_date_map['tx']}")
                ftx["fund_key"] = ftx["fund_key"].astype("int64")
                ftx["date_key"] = ftx["date_key"].astype("int64")
                ftx.to_sql("fact_transactions", con=conn, if_exists="append", index=False)
                inserted["fact_transactions"] = len(ftx)
                logger.info("Loaded fact_transactions: %d row(s)", len(ftx))
            else:
                skipped_existing["fact_transactions"] = len(tx_df)
                logger.info("Skipped fact_transactions (already has %d rows).", before_counts["fact_transactions"])

            # 5. fact_performance & 6. fact_aum (ONLY when valid / approved date exists)
            pending_tables: list[str] = []
            if perf_dates is not None:
                perf_date_strs = perf_dates.dt.strftime("%Y-%m-%d")

                if before_counts["fact_performance"] == 0:
                    fperf = pd.DataFrame(
                        {
                            "fund_key": perf_df["amfi_code"].map(fund_map),
                            "date_key": perf_date_strs.map(date_map),
                            "return_1yr_pct": perf_df["return_1yr_pct"],
                            "return_3yr_pct": perf_df["return_3yr_pct"],
                            "return_5yr_pct": perf_df["return_5yr_pct"],
                            "benchmark_3yr_pct": perf_df["benchmark_3yr_pct"],
                            "alpha": perf_df["alpha"],
                            "beta": perf_df["beta"],
                            "sharpe_ratio": perf_df["sharpe_ratio"],
                            "sortino_ratio": perf_df["sortino_ratio"],
                            "std_dev_ann_pct": perf_df["std_dev_ann_pct"],
                            "max_drawdown_pct": perf_df["max_drawdown_pct"],
                        }
                    )
                    miss_fund_map["perf"] = int(fperf["fund_key"].isna().sum())
                    miss_date_map["perf"] = int(fperf["date_key"].isna().sum())
                    if miss_fund_map["perf"] or miss_date_map["perf"]:
                        raise ValueError(f"fact_performance unmapped keys: fund={miss_fund_map['perf']}, date={miss_date_map['perf']}")
                    fperf["fund_key"] = fperf["fund_key"].astype("int64")
                    fperf["date_key"] = fperf["date_key"].astype("int64")
                    fperf.to_sql("fact_performance", con=conn, if_exists="append", index=False)
                    inserted["fact_performance"] = len(fperf)
                    logger.info("Loaded fact_performance: %d row(s)", len(fperf))
                else:
                    skipped_existing["fact_performance"] = len(perf_df)
                    logger.info("Skipped fact_performance (already has %d rows).", before_counts["fact_performance"])

                if before_counts["fact_aum"] == 0:
                    faum = pd.DataFrame(
                        {
                            "fund_key": perf_df["amfi_code"].map(fund_map),
                            "date_key": perf_date_strs.map(date_map),
                            "aum_crore": perf_df["aum_crore"],
                        }
                    )
                    miss_fund_map["aum"] = int(faum["fund_key"].isna().sum())
                    miss_date_map["aum"] = int(faum["date_key"].isna().sum())
                    if miss_fund_map["aum"] or miss_date_map["aum"]:
                        raise ValueError(f"fact_aum unmapped keys: fund={miss_fund_map['aum']}, date={miss_date_map['aum']}")
                    faum["fund_key"] = faum["fund_key"].astype("int64")
                    faum["date_key"] = faum["date_key"].astype("int64")
                    faum.to_sql("fact_aum", con=conn, if_exists="append", index=False)
                    inserted["fact_aum"] = len(faum)
                    logger.info("Loaded fact_aum: %d row(s)", len(faum))
                else:
                    skipped_existing["fact_aum"] = len(perf_df)
                    logger.info("Skipped fact_aum (already has %d rows).", before_counts["fact_aum"])
            else:
                if before_counts["fact_performance"] == 0:
                    pending_tables.append("fact_performance")
                    logger.warning("PENDING: fact_performance left unloaded (no reporting date in %s).", PERF_CSV)
                else:
                    skipped_existing["fact_performance"] = before_counts["fact_performance"]
                    logger.info("fact_performance already contains %d rows (retained).", before_counts["fact_performance"])
                if before_counts["fact_aum"] == 0:
                    pending_tables.append("fact_aum")
                    logger.warning("PENDING: fact_aum left unloaded (no reporting date in %s).", PERF_CSV)
                else:
                    skipped_existing["fact_aum"] = before_counts["fact_aum"]
                    logger.info("fact_aum already contains %d rows (retained).", before_counts["fact_aum"])

            # Verify constraints inside transaction
            expected_counts = {
                "dim_fund": len(unique_funds_df),
                "dim_date": len(all_dates_df) if not pending_tables else None,
                "fact_nav": len(nav_df),
                "fact_transactions": len(tx_df),
                "fact_performance": len(perf_df) if "fact_performance" not in pending_tables else 0,
                "fact_aum": len(perf_df) if "fact_aum" not in pending_tables else 0,
            }
            verification = verify_database(conn, expected_counts)
            if verification["fk_violations"]:
                raise RuntimeError(f"FK violations found: {verification['fk_violations']}")

        sources_unchanged_ok = all(sha256_file(p) == h for p, h in src_sha_before.items())
        final_counts = verification["counts"]

        def row_status(t: str, src_n: int) -> str:
            if t in pending_tables:
                return "PENDING (missing reporting date)"
            if final_counts[t] == src_n:
                return "LOADED (PASS)" if inserted[t] > 0 else "ALREADY LOADED (SKIPPED)"
            return "FAIL"

        table_summary = [
            {"table": "dim_fund", "source": PERF_CSV.as_posix(), "source_rows": len(unique_funds_df), "inserted_now": inserted["dim_fund"], "skipped_existing": skipped_existing["dim_fund"], "db_rows": final_counts["dim_fund"], "status": row_status("dim_fund", len(unique_funds_df))},
            {"table": "dim_date", "source": f"{NAV_CSV.name} + {TX_CSV.name}" + (" + snapshot" if perf_dates is not None else ""), "source_rows": len(all_dates_df), "inserted_now": inserted["dim_date"], "skipped_existing": skipped_existing["dim_date"], "db_rows": final_counts["dim_date"], "status": "LOADED (PASS)" if inserted["dim_date"] > 0 and final_counts["dim_date"] >= len(all_dates_df) else ("ALREADY LOADED (SKIPPED)" if final_counts["dim_date"] >= len(all_dates_df) else "FAIL")},
            {"table": "fact_nav", "source": NAV_CSV.as_posix(), "source_rows": len(nav_df), "inserted_now": inserted["fact_nav"], "skipped_existing": skipped_existing["fact_nav"], "db_rows": final_counts["fact_nav"], "status": row_status("fact_nav", len(nav_df))},
            {"table": "fact_transactions", "source": TX_CSV.as_posix(), "source_rows": len(tx_df), "inserted_now": inserted["fact_transactions"], "skipped_existing": skipped_existing["fact_transactions"], "db_rows": final_counts["fact_transactions"], "status": row_status("fact_transactions", len(tx_df))},
            {"table": "fact_performance", "source": PERF_CSV.as_posix(), "source_rows": len(perf_df), "inserted_now": inserted["fact_performance"], "skipped_existing": skipped_existing["fact_performance"], "db_rows": final_counts["fact_performance"], "status": row_status("fact_performance", len(perf_df))},
            {"table": "fact_aum", "source": f"{PERF_CSV.as_posix()} (aum_crore)", "source_rows": len(perf_df), "inserted_now": inserted["fact_aum"], "skipped_existing": skipped_existing["fact_aum"], "db_rows": final_counts["fact_aum"], "status": row_status("fact_aum", len(perf_df))},
        ]

        missing_fund_ok = all(v == 0 for v in miss_fund_map.values())
        missing_date_ok = all(v == 0 for v in miss_date_map.values())
        no_dups = all(v == 0 for v in verification["dup_checks"].values())
        loaded_ok = (
            missing_fund_ok
            and missing_date_ok
            and no_dups
            and verification["fk_pragma"] == 1
            and len(verification["fk_violations"]) == 0
            and verification["integrity"] == [("ok",)]
            and sources_unchanged_ok
            and all("FAIL" not in r["status"] for r in table_summary)
        )

        if not loaded_ok:
            overall_status = "FAIL"
        elif pending_tables:
            overall_status = "PARTIAL LOAD PASS (4/6 loaded; fact_performance & fact_aum PENDING)"
        else:
            overall_status = "FULL LOAD PASS (6/6 loaded)"

        report_data = {
            "schema_file": schema_file.as_posix(),
            "db_size_bytes": DB_PATH.stat().st_size,
            "mode": mode,
            "snapshot_date_label": snapshot_label,
            "overall_status": overall_status,
            "pending_tables": pending_tables,
            "table_summary": table_summary,
            "missing_fund_mappings": f"{miss_fund_map['nav']} / {miss_fund_map['tx']} / {miss_fund_map['perf']} / {miss_fund_map['aum']}",
            "missing_date_mappings": f"{miss_date_map['nav']} / {miss_date_map['tx']} / {miss_date_map['perf']} / {miss_date_map['aum']}",
            "missing_fund_ok": missing_fund_ok,
            "missing_date_ok": missing_date_ok,
            "verification": verification,
            "sources_unchanged": f"PASS ({len(src_sha_before)}/{len(src_sha_before)})" if sources_unchanged_ok else "FAIL",
            "sources_unchanged_ok": sources_unchanged_ok,
        }
        write_report(report_data, REPORT_PATH)
        logger.info("STATUS: %s | final_counts=%s", overall_status, final_counts)
        return 0 if loaded_ok else 1
    except Exception as exc:
        logger.error("ETL FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
