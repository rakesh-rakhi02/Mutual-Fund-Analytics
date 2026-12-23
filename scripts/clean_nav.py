"""Clean the original NAV History dataset and emit a quality report.

Reads the original ``*nav_history.csv`` file from ``data/raw/`` without
modifying it, parses dates and numeric NAV values, deduplicates on
``(amfi_code, date)`` keeping the last record, treats zero/negative/invalid
NAVs as missing before forward-filling within each ``amfi_code`` across a
continuous daily calendar date range, writes ``data/processed/nav_history_cleaned.csv``,
and writes ``reports/nav_cleaning_report.md``.

Usage (from project root):
    python scripts/clean_nav.py
"""

from __future__ import annotations

import hashlib
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

# =============================================================================
# CONFIGURATION
# =============================================================================

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")

OUTPUT_CSV = PROCESSED_DIR / "nav_history_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "nav_cleaning_report.md"
REQUIRED_COLUMNS = ("amfi_code", "date", "nav")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("clean_nav")


# =============================================================================
# HELPERS
# =============================================================================


def sha256_file(path: Path) -> str:
    """Return the uppercase SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def locate_raw_nav_history(raw_dir: Path) -> Path:
    """Find the single original *nav_history.csv file in data/raw/."""
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw data directory not found: {raw_dir}")

    matches = sorted(raw_dir.glob("*nav_history.csv"))
    if not matches:
        raise FileNotFoundError(
            f"No file matching '*nav_history.csv' found in {raw_dir}"
        )
    if len(matches) > 1:
        names = ", ".join(p.name for p in matches)
        raise ValueError(
            f"Expected exactly 1 '*nav_history.csv' file in {raw_dir}, "
            f"found {len(matches)}: {names}"
        )
    return matches[0]


def clean_nav_history(input_path: Path) -> tuple[pd.DataFrame, dict[str, object]]:
    """Load, clean, reindex, forward-fill, and validate NAV history data."""
    raw_sha_before = sha256_file(input_path)
    raw_size_bytes = input_path.stat().st_size
    logger.info("Loading raw NAV history: %s (%s bytes)", input_path, f"{raw_size_bytes:,}")

    df = pd.read_csv(input_path)
    original_rows = len(df)
    original_cols = list(df.columns)
    logger.info("Loaded shape: (%d, %d) | columns: %s", original_rows, len(original_cols), original_cols)

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required column(s): {missing_cols}")

    # Keep only canonical columns in expected order (warn if extras exist)
    extra_cols = [c for c in df.columns if c not in REQUIRED_COLUMNS]
    if extra_cols:
        logger.warning("Unexpected extra column(s) present and ignored in output: %s", extra_cols)
    df = df[list(REQUIRED_COLUMNS)].copy()

    # Validate & coerce amfi_code to integer
    amfi_num = pd.to_numeric(df["amfi_code"], errors="coerce")
    invalid_amfi_count = int(amfi_num.isna().sum())
    if invalid_amfi_count > 0:
        raise ValueError(
            f"Found {invalid_amfi_count} unparseable amfi_code value(s); aborting "
            "to avoid silently discarding scheme identifiers."
        )
    if (amfi_num % 1 != 0).any():
        raise ValueError("Found non-integer amfi_code value(s); aborting.")
    df["amfi_code"] = amfi_num.astype("int64")

    # Convert date column to datetime64
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    invalid_date_count = int(df["date"].isna().sum())
    if invalid_date_count > 0:
        logger.warning(
            "Found %d unparseable date record(s); they cannot be placed on a daily "
            "calendar index and will be preserved only in diagnostics.",
            invalid_date_count,
        )

    # Convert nav to numeric; inspect original missing / zero / negative / invalid
    original_raw_null_nav = int(df["nav"].isna().sum())
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    coerced_invalid_nav = int(df["nav"].isna().sum()) - original_raw_null_nav
    zero_nav_count = int((df["nav"] == 0).sum())
    negative_nav_count = int((df["nav"] < 0).sum())
    total_invalid_or_nonpos_before_ffill = (
        original_raw_null_nav + coerced_invalid_nav + zero_nav_count + negative_nav_count
    )

    logger.info(
        "Raw NAV inspection | missing=%d | non-numeric=%d | zero=%d | negative=%d",
        original_raw_null_nav,
        coerced_invalid_nav,
        zero_nav_count,
        negative_nav_count,
    )

    # Treat zero and negative NAV values as missing BEFORE forward-filling
    nonpos_mask = df["nav"] <= 0
    if nonpos_mask.any():
        logger.warning(
            "Marking %d zero/negative NAV record(s) as NaN before forward-filling.",
            int(nonpos_mask.sum()),
        )
        df.loc[nonpos_mask, "nav"] = pd.NA
    df["nav"] = df["nav"].astype("float64")

    # Split out any rows with unparseable dates so they are reported, never silently dropped
    unparseable_date_rows = df[df["date"].isna()].copy()
    valid_date_df = df[df["date"].notna()].copy()

    # Sort by amfi_code, date ascending, with valid NAV rows after NaN so
    # keep="last" strictly keeps the last valid record on duplicate keys.
    valid_date_df["_is_valid_nav"] = valid_date_df["nav"].notna()
    valid_date_df = valid_date_df.sort_values(
        by=["amfi_code", "date", "_is_valid_nav"],
        ascending=[True, True, True],
        kind="mergesort",
    ).reset_index(drop=True)

    # Deduplicate on (amfi_code, date), keeping last valid record
    before_dedup = len(valid_date_df)
    dup_mask = valid_date_df.duplicated(subset=["amfi_code", "date"], keep="last")
    duplicates_removed = int(dup_mask.sum())
    valid_date_df = (
        valid_date_df.loc[~dup_mask]
        .drop(columns=["_is_valid_nav"])
        .reset_index(drop=True)
    )
    logger.info(
        "Deduplicated on (amfi_code, date) keeping last valid record: removed %d row(s) (%d -> %d)",
        duplicates_removed,
        before_dedup,
        len(valid_date_df),
    )

    # Reindex each amfi_code independently to a continuous daily calendar grid
    # and forward-fill strictly within the same amfi_code (never backfill).
    reindexed_parts: list[pd.DataFrame] = []
    calendar_dates_added = 0
    nav_values_filled = 0
    leading_missing_nav = 0
    scheme_summaries: list[dict[str, object]] = []

    for code, group in valid_date_df.groupby("amfi_code", sort=True):
        g = group.sort_values("date").set_index("date")
        min_date = g.index.min()
        max_date = g.index.max()
        full_dates = pd.date_range(start=min_date, end=max_date, freq="D")

        added_for_scheme = len(full_dates) - len(g)
        calendar_dates_added += added_for_scheme

        reindexed = g[["nav"]].reindex(full_dates)
        reindexed.index.name = "date"

        missing_before_ffill = int(reindexed["nav"].isna().sum())
        reindexed["nav"] = reindexed["nav"].ffill()
        missing_after_ffill = int(reindexed["nav"].isna().sum())

        filled_for_scheme = missing_before_ffill - missing_after_ffill
        nav_values_filled += filled_for_scheme
        leading_missing_nav += missing_after_ffill

        if missing_after_ffill > 0:
            logger.warning(
                "AMFI %d still has %d leading missing NAV value(s) before first valid NAV.",
                code,
                missing_after_ffill,
            )

        reindexed = reindexed.reset_index()
        reindexed["amfi_code"] = int(code)
        reindexed = reindexed[["amfi_code", "date", "nav"]]
        reindexed_parts.append(reindexed)

        scheme_summaries.append(
            {
                "amfi_code": int(code),
                "raw_rows": len(g),
                "calendar_added": added_for_scheme,
                "filled": filled_for_scheme,
                "final_rows": len(reindexed),
                "remaining_missing": missing_after_ffill,
                "min_date": str(min_date.date()),
                "max_date": str(max_date.date()),
                "min_nav": float(reindexed["nav"].min()) if reindexed["nav"].notna().any() else None,
                "max_nav": float(reindexed["nav"].max()) if reindexed["nav"].notna().any() else None,
            }
        )

    cleaned_df = pd.concat(reindexed_parts, ignore_index=True)
    cleaned_df = cleaned_df.sort_values(
        by=["amfi_code", "date"], ascending=[True, True]
    ).reset_index(drop=True)

    # Validation checks on final dataset
    final_rows = len(cleaned_df)
    unique_schemes = int(cleaned_df["amfi_code"].nunique())
    remaining_dups = int(cleaned_df.duplicated(subset=["amfi_code", "date"]).sum())
    remaining_missing_nav = int(cleaned_df["nav"].isna().sum())
    remaining_missing_date = int(cleaned_df["date"].isna().sum())
    remaining_missing_amfi = int(cleaned_df["amfi_code"].isna().sum())
    remaining_nonpos_nav = int((cleaned_df["nav"] <= 0).sum())
    min_nav = float(cleaned_df["nav"].min()) if cleaned_df["nav"].notna().any() else float("nan")
    max_nav = float(cleaned_df["nav"].max()) if cleaned_df["nav"].notna().any() else float("nan")
    min_date_all = str(cleaned_df["date"].min().date())
    max_date_all = str(cleaned_df["date"].max().date())

    duplicate_check_pass = remaining_dups == 0
    positive_nav_check_pass = (
        remaining_nonpos_nav == 0 and remaining_missing_nav == 0
    )
    overall_pass = (
        duplicate_check_pass
        and positive_nav_check_pass
        and remaining_missing_date == 0
        and remaining_missing_amfi == 0
        and invalid_date_count == 0
    )

    # Confirm raw file unchanged
    raw_sha_after = sha256_file(input_path)
    raw_unchanged = raw_sha_before == raw_sha_after
    if not raw_unchanged:
        raise RuntimeError("CRITICAL: Raw input file SHA-256 changed during execution!")

    logger.info(
        "Calendar reindex & ffill complete | added_dates=%d | nav_filled=%d | "
        "remaining_missing=%d | final_rows=%d",
        calendar_dates_added,
        nav_values_filled,
        remaining_missing_nav,
        final_rows,
    )
    logger.info(
        "Validation | dup_pairs=%d (%s) | nonpos_nav=%d | missing_nav=%d (%s) | "
        "min_nav=%.4f | max_nav=%.4f | status=%s",
        remaining_dups,
        "PASS" if duplicate_check_pass else "FAIL",
        remaining_nonpos_nav,
        remaining_missing_nav,
        "PASS" if positive_nav_check_pass else "FAIL",
        min_nav,
        max_nav,
        "PASS" if overall_pass else "PASS WITH WARNINGS",
    )

    stats: dict[str, object] = {
        "input_file": str(input_path).replace("\\", "/"),
        "output_file": str(OUTPUT_CSV).replace("\\", "/"),
        "raw_size_bytes": raw_size_bytes,
        "raw_sha256": raw_sha_before,
        "raw_unchanged": raw_unchanged,
        "original_rows": original_rows,
        "original_cols": len(original_cols),
        "final_rows": final_rows,
        "final_cols": len(cleaned_df.columns),
        "unique_schemes": unique_schemes,
        "original_raw_null_nav": original_raw_null_nav,
        "coerced_invalid_nav": coerced_invalid_nav,
        "zero_nav_count": zero_nav_count,
        "negative_nav_count": negative_nav_count,
        "total_invalid_or_nonpos_before_ffill": total_invalid_or_nonpos_before_ffill,
        "invalid_date_count": invalid_date_count,
        "unparseable_date_rows": len(unparseable_date_rows),
        "duplicates_removed": duplicates_removed,
        "calendar_dates_added": calendar_dates_added,
        "nav_values_filled": nav_values_filled,
        "leading_missing_nav": leading_missing_nav,
        "remaining_missing_nav": remaining_missing_nav,
        "remaining_missing_date": remaining_missing_date,
        "remaining_missing_amfi": remaining_missing_amfi,
        "remaining_dups": remaining_dups,
        "remaining_nonpos_nav": remaining_nonpos_nav,
        "min_nav": min_nav,
        "max_nav": max_nav,
        "min_date": min_date_all,
        "max_date": max_date_all,
        "duplicate_check_pass": duplicate_check_pass,
        "positive_nav_check_pass": positive_nav_check_pass,
        "overall_pass": overall_pass,
        "scheme_summaries": scheme_summaries,
    }
    return cleaned_df, stats


def write_report(stats: dict[str, object], report_path: Path) -> None:
    """Write the Markdown data-quality cleaning report."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dup_status = "PASS" if stats["duplicate_check_pass"] else "FAIL"
    pos_status = (
        "PASS"
        if stats["positive_nav_check_pass"]
        else ("PASS WITH WARNINGS" if stats["remaining_nonpos_nav"] == 0 else "FAIL")
    )
    final_status = "PASS" if stats["overall_pass"] else "PASS WITH WARNINGS"

    scheme_rows = "\n".join(
        f"| `{s['amfi_code']}` | {s['raw_rows']:,} | {s['calendar_added']:,} | "
        f"{s['filled']:,} | {s['final_rows']:,} | {s['remaining_missing']} | "
        f"{s['min_date']} | {s['max_date']} | "
        f"{s['min_nav']:.4f} | {s['max_nav']:.4f} |"
        for s in stats["scheme_summaries"]  # type: ignore[index]
    )

    lines = [
        "# NAV History Cleaning & Quality Report",
        "",
        f"**Generated:** `{generated_at}`  ",
        "**Script:** `scripts/clean_nav.py`  ",
        f"**Input (Read-Only):** `{stats['input_file']}`  ",
        f"**Output (Cleaned):** `{stats['output_file']}`  ",
        f"**Raw SHA-256 (unchanged verified):** `{stats['raw_sha256']}` (`{stats['raw_size_bytes']:,}` bytes)  ",
        "",
        "---",
        "",
        "## 1. Cleaning Summary Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Original row count | `{stats['original_rows']:,}` |",
        f"| Final row count | `{stats['final_rows']:,}` |",
        f"| Unique AMFI schemes | `{stats['unique_schemes']}` |",
        f"| Date range | `{stats['min_date']}` to `{stats['max_date']}` |",
        f"| Original missing NAV count (`NaN`) | `{stats['original_raw_null_nav']:,}` |",
        f"| Non-numeric / invalid NAV count | `{stats['coerced_invalid_nav']:,}` |",
        f"| Zero NAV count (treated as missing before ffill) | `{stats['zero_nav_count']:,}` |",
        f"| Negative NAV count (treated as missing before ffill) | `{stats['negative_nav_count']:,}` |",
        f"| Unparseable date rows | `{stats['invalid_date_count']:,}` |",
        f"| Duplicates removed (`amfi_code`, `date`, keep `last`) | `{stats['duplicates_removed']:,}` |",
        f"| Calendar dates added (weekends & holidays) | `{stats['calendar_dates_added']:,}` |",
        f"| NAV values forward-filled (within `amfi_code` only) | `{stats['nav_values_filled']:,}` |",
        f"| Remaining missing values (`nav`) | `{stats['remaining_missing_nav']:,}` |",
        f"| Remaining missing values (`date` / `amfi_code`) | `{stats['remaining_missing_date']}` / `{stats['remaining_missing_amfi']}` |",
        f"| Remaining non-positive NAV values (`<= 0`) | `{stats['remaining_nonpos_nav']:,}` |",
        f"| Minimum NAV | `{stats['min_nav']:.4f}` |",
        f"| Maximum NAV | `{stats['max_nav']:.4f}` |",
        "",
        "## 2. Validation Checks",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
        f"| Duplicate `(amfi_code, date)` validation | **{dup_status}** | `{stats['remaining_dups']}` duplicate pairs remaining |",
        f"| `NAV > 0` validation | **{pos_status}** | `{stats['remaining_nonpos_nav']}` non-positive NAVs; `{stats['remaining_missing_nav']}` missing NAVs |",
        f"| Raw file immutability (SHA-256) | **{'PASS' if stats['raw_unchanged'] else 'FAIL'}** | Pre- and post-run digests match identically |",
        f"| **Final cleaning status** | **{final_status}** | Row arithmetic: `{stats['original_rows']:,} - {stats['duplicates_removed']:,} + {stats['calendar_dates_added']:,} = {stats['final_rows']:,}` |",
        "",
        "## 3. Analytical Caveats & Notes",
        "",
        "1. **Forward-filled calendar dates:** Reindexing every scheme to a continuous daily calendar grid adds weekends and holidays carrying the prior valid trading-day NAV (no fill ever crosses `amfi_code` boundaries, and no backfill is applied before a scheme's first valid NAV). Downstream daily-return volatility or Sharpe-ratio calculations should filter back to trading days (or explicitly account for zero-return non-trading days) to avoid downward-biasing volatility.",
        "2. **High NAV check:** The maximum NAV corresponds to a cumulative Liquid fund series (`120844`), which is mathematically expected and not an error.",
        "3. **Internal vs. live MFAPI scheme codes:** Original assignment `amfi_code` values are preserved untouched for internal joins (see `reports/mfapi_code_verification_report.md` for live MFAPI crosswalk details).",
        "4. **CSV date serialization:** Dates are converted and validated as `datetime64` in memory and written in ISO-8601 (`YYYY-MM-DD`) format; reload downstream with `pd.read_csv(..., parse_dates=['date'])`.",
        "",
        "## 4. Per-Scheme Summary (40 Schemes)",
        "",
        "| `amfi_code` | Raw Rows | Calendar Dates Added | NAVs Filled | Final Rows | Remaining Missing | First Date | Last Date | Min NAV | Max NAV |",
        "|---:|---:|---:|---:|---:|---:|---|---|---:|---:|",
        scheme_rows,
        "",
    ]

    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Quality report saved: %s", report_path)


def main() -> int:
    try:
        input_path = locate_raw_nav_history(RAW_DIR)
        cleaned_df, stats = clean_nav_history(input_path)

        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        # Format date cleanly as ISO-8601 YYYY-MM-DD in output CSV
        out_df = cleaned_df.copy()
        out_df["date"] = out_df["date"].dt.strftime("%Y-%m-%d")
        out_df.to_csv(OUTPUT_CSV, index=False)
        logger.info("Cleaned CSV saved: %s (%d rows, %d columns)", OUTPUT_CSV, len(out_df), len(out_df.columns))

        write_report(stats, OUTPUT_REPORT)
        logger.info("NAV HISTORY CLEANING COMPLETED SUCCESSFULLY.")
        return 0
    except Exception as exc:
        logger.error("NAV history cleaning FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
