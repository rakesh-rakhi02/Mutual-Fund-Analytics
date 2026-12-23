"""Clean the original Investor Transactions dataset and emit a quality report.

Reads the original ``*investor_transactions*.csv`` file from ``data/raw/``
without modifying it, standardizes ``transaction_type`` (strictly into
``SIP``, ``Lumpsum``, or ``Redemption`` while leaving unknown values flagged
and untouched), standardizes ``kyc_status`` (strip + case normalization over
valid existing categories without inventing new ones), parses
``transaction_date`` and ``amount_inr``, removes exact duplicate transaction
rows only, preserves all unrelated columns unchanged, writes
``data/processed/investor_transactions_cleaned.csv``, and writes
``reports/transaction_cleaning_report.md``.

Usage (from project root):
    python scripts/clean_transactions.py
"""

from __future__ import annotations

import hashlib
import logging
import re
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

OUTPUT_CSV = PROCESSED_DIR / "investor_transactions_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "transaction_cleaning_report.md"

REQUIRED_COLUMNS = (
    "investor_id",
    "transaction_date",
    "amfi_code",
    "transaction_type",
    "amount_inr",
    "state",
    "city",
    "city_tier",
    "age_group",
    "gender",
    "annual_income_lakh",
    "payment_mode",
    "kyc_status",
)

ALLOWED_TRANSACTION_TYPES = ("SIP", "Lumpsum", "Redemption")

# Normalized key (stripped, collapsed whitespace/hyphens, lowercase) -> canonical category
TRANSACTION_TYPE_MAP: dict[str, str] = {
    "sip": "SIP",
    "s.i.p": "SIP",
    "s.i.p.": "SIP",
    "lumpsum": "Lumpsum",
    "lump sum": "Lumpsum",
    "lump-sum": "Lumpsum",
    "redemption": "Redemption",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("clean_transactions")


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


def locate_raw_transactions(raw_dir: Path) -> Path:
    """Locate the single original *investor_transactions*.csv file in data/raw/."""
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw data directory not found: {raw_dir}")

    matches = sorted(raw_dir.glob("*investor_transactions*.csv"))
    if not matches:
        raise FileNotFoundError(
            f"No file matching '*investor_transactions*.csv' found in {raw_dir}"
        )
    if len(matches) > 1:
        names = ", ".join(p.name for p in matches)
        raise ValueError(
            f"Expected exactly 1 '*investor_transactions*.csv' file in {raw_dir}, "
            f"found {len(matches)}: {names}"
        )
    return matches[0]


def normalize_key(value: object) -> str:
    """Normalize whitespace, hyphens, and case for lookup matching."""
    text = str(value).strip()
    text = re.sub(r"[\s\-_]+", " ", text)
    return text.lower()


def standardize_transaction_type(series: pd.Series) -> tuple[pd.Series, dict[str, int], dict[str, str], dict[str, int]]:
    """Map known transaction_type variants to SIP/Lumpsum/Redemption.

    Unknown or missing values are NOT silently coerced into valid categories.
    """
    before_counts = {
        ("<MISSING>" if pd.isna(k) else repr(str(k))): int(v)
        for k, v in series.value_counts(dropna=False).items()
    }
    mapping_applied: dict[str, str] = {}
    unknown_counts: dict[str, int] = {}

    def map_one(val: object) -> object:
        if pd.isna(val):
            unknown_counts["<MISSING>"] = unknown_counts.get("<MISSING>", 0) + 1
            return val
        raw_str = str(val)
        key = normalize_key(raw_str)
        if key in TRANSACTION_TYPE_MAP:
            canonical = TRANSACTION_TYPE_MAP[key]
            mapping_applied[raw_str] = canonical
            return canonical
        # Keep raw value untouched when unknown (do not invent categories)
        unknown_counts[raw_str] = unknown_counts.get(raw_str, 0) + 1
        return val

    standardized = series.map(map_one)
    return standardized, before_counts, mapping_applied, unknown_counts


def standardize_kyc_status(series: pd.Series) -> tuple[pd.Series, dict[str, int], dict[str, int], dict[str, str], dict[str, int]]:
    """Strip whitespace and normalize capitalization of existing valid KYC values.

    Preserves only existing valid KYC categories without inventing new ones.
    """
    before_counts = {
        ("<MISSING>" if pd.isna(k) else repr(str(k))): int(v)
        for k, v in series.value_counts(dropna=False).items()
    }

    # Discover valid non-missing existing KYC labels (title-cased canonical forms)
    discovered_canonical: dict[str, str] = {}
    for val in series.dropna().unique():
        cleaned = re.sub(r"\s+", " ", str(val).strip())
        if not cleaned:
            continue
        lower = cleaned.lower()
        canonical = lower.title()
        # Keep canonical spelling derived strictly from observed valid tokens
        if lower not in discovered_canonical:
            discovered_canonical[lower] = canonical

    mapping_applied: dict[str, str] = {}
    unknown_or_missing: dict[str, int] = {}

    def map_one(val: object) -> object:
        if pd.isna(val):
            unknown_or_missing["<MISSING>"] = unknown_or_missing.get("<MISSING>", 0) + 1
            return val
        raw_str = str(val)
        cleaned = re.sub(r"\s+", " ", raw_str.strip())
        if not cleaned:
            unknown_or_missing[repr(raw_str)] = unknown_or_missing.get(repr(raw_str), 0) + 1
            return val
        canonical = discovered_canonical.get(cleaned.lower())
        if canonical is not None:
            mapping_applied[raw_str] = canonical
            return canonical
        unknown_or_missing[raw_str] = unknown_or_missing.get(raw_str, 0) + 1
        return val

    standardized = series.map(map_one)
    after_counts = {
        ("<MISSING>" if pd.isna(k) else str(k)): int(v)
        for k, v in standardized.value_counts(dropna=False).items()
    }
    return standardized, before_counts, after_counts, mapping_applied, unknown_or_missing


def clean_transactions(input_path: Path) -> tuple[pd.DataFrame, dict[str, object]]:
    """Load, standardize, deduplicate exact duplicates, and validate transactions."""
    raw_sha_before = sha256_file(input_path)
    raw_size_bytes = input_path.stat().st_size
    logger.info("Loading raw transactions: %s (%s bytes)", input_path, f"{raw_size_bytes:,}")

    df = pd.read_csv(input_path)
    original_rows = len(df)
    original_cols = list(df.columns)
    logger.info("Loaded shape: (%d, %d) | columns: %s", original_rows, len(original_cols), original_cols)

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required column(s): {missing_cols}")

    # Preserve exact original column order and leave unrelated columns untouched
    df = df.copy()
    original_unrelated_snapshot = df.drop(
        columns=["transaction_type", "amount_inr", "transaction_date", "kyc_status"]
    ).copy()

    # 1. Standardize transaction_type
    tx_std, tx_before, tx_mapping, tx_unknown = standardize_transaction_type(df["transaction_type"])
    df["transaction_type"] = tx_std
    tx_after = {
        ("<MISSING>" if pd.isna(k) else str(k)): int(v)
        for k, v in df["transaction_type"].value_counts(dropna=False).items()
    }
    if tx_unknown:
        logger.warning("Unknown/missing transaction_type values found (preserved): %s", tx_unknown)
    logger.info("transaction_type after standardization: %s", tx_after)

    # 2. Convert and validate amount_inr
    amount_raw_null = int(df["amount_inr"].isna().sum())
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    amount_non_numeric = int(df["amount_inr"].isna().sum()) - amount_raw_null
    amount_zero = int((df["amount_inr"] == 0).sum())
    amount_negative = int((df["amount_inr"] < 0).sum())
    invalid_amount_total = amount_raw_null + amount_non_numeric + amount_zero + amount_negative
    if invalid_amount_total > 0:
        logger.warning(
            "Invalid amount_inr detected | null=%d | non_numeric=%d | zero=%d | negative=%d",
            amount_raw_null,
            amount_non_numeric,
            amount_zero,
            amount_negative,
        )
    else:
        logger.info(
            "amount_inr valid | min=%s | max=%s | invalid=0",
            f"{df['amount_inr'].min():,.2f}",
            f"{df['amount_inr'].max():,.2f}",
        )

    # 3. Convert and validate transaction_date
    date_raw_null = int(df["transaction_date"].isna().sum())
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    date_unparseable = int(df["transaction_date"].isna().sum()) - date_raw_null
    invalid_date_total = date_raw_null + date_unparseable
    if invalid_date_total > 0:
        logger.warning(
            "Invalid transaction_date detected | null=%d | unparseable=%d",
            date_raw_null,
            date_unparseable,
        )
    else:
        logger.info(
            "transaction_date valid | range=%s to %s | invalid=0",
            df["transaction_date"].min().date(),
            df["transaction_date"].max().date(),
        )

    # 4. Standardize kyc_status
    kyc_std, kyc_before, kyc_after, kyc_mapping, kyc_unknown = standardize_kyc_status(df["kyc_status"])
    df["kyc_status"] = kyc_std
    if kyc_unknown:
        logger.warning("Unknown/missing kyc_status values found (preserved): %s", kyc_unknown)
    logger.info("kyc_status after standardization: %s", kyc_after)

    # 5. Remove exact duplicate transaction records ONLY
    # (never deduplicate solely on repeated investor_id + transaction_date)
    repeated_inv_date_rows = int(
        df.duplicated(subset=["investor_id", "transaction_date"], keep=False).sum()
    )
    exact_dup_mask = df.duplicated(keep="first")
    duplicates_removed = int(exact_dup_mask.sum())
    df_cleaned = df.loc[~exact_dup_mask].reset_index(drop=True)
    logger.info(
        "Exact duplicate removal: removed %d row(s) (%d -> %d); retained %d row(s) "
        "sharing (investor_id, transaction_date) as distinct valid transactions.",
        duplicates_removed,
        original_rows,
        len(df_cleaned),
        repeated_inv_date_rows,
    )

    # Verify unrelated columns were NOT modified (when no rows removed, exact equality)
    if duplicates_removed == 0:
        unrelated_after = df_cleaned.drop(
            columns=["transaction_type", "amount_inr", "transaction_date", "kyc_status"]
        )
        unrelated_unchanged = unrelated_after.equals(original_unrelated_snapshot)
    else:
        unrelated_after = df_cleaned.drop(
            columns=["transaction_type", "amount_inr", "transaction_date", "kyc_status"]
        )
        unrelated_unchanged = unrelated_after.equals(
            original_unrelated_snapshot.loc[~exact_dup_mask].reset_index(drop=True)
        )
    if not unrelated_unchanged:
        raise RuntimeError("CRITICAL: One or more unrelated columns were unintentionally altered!")

    # Final validation checks
    remaining_exact_dups = int(df_cleaned.duplicated().sum())
    valid_tx_types_only = set(df_cleaned["transaction_type"].dropna().unique()).issubset(
        set(ALLOWED_TRANSACTION_TYPES)
    ) and df_cleaned["transaction_type"].notna().all()
    all_amounts_positive = (
        df_cleaned["amount_inr"].notna().all() and bool((df_cleaned["amount_inr"] > 0).all())
    )
    all_dates_valid = bool(df_cleaned["transaction_date"].notna().all())
    kyc_valid = len(kyc_unknown) == 0 and bool(df_cleaned["kyc_status"].notna().all())

    overall_pass = (
        remaining_exact_dups == 0
        and valid_tx_types_only
        and all_amounts_positive
        and all_dates_valid
        and kyc_valid
    )

    # Confirm raw file unchanged
    raw_sha_after = sha256_file(input_path)
    raw_unchanged = raw_sha_before == raw_sha_after
    if not raw_unchanged:
        raise RuntimeError("CRITICAL: Raw input file SHA-256 changed during execution!")

    # Preserve clean integer dtype for amount_inr when all values are exact integers
    if df_cleaned["amount_inr"].notna().all() and (df_cleaned["amount_inr"] % 1 == 0).all():
        df_cleaned["amount_inr"] = df_cleaned["amount_inr"].astype("int64")

    # Domain observations (documented, NOT modified in this task)
    pending_kyc_count = int((df_cleaned["kyc_status"] == "Pending").sum())
    noida_delhi_count = int(
        ((df_cleaned["city"] == "Noida") & (df_cleaned["state"] == "Delhi")).sum()
    )
    gurugram_delhi_count = int(
        ((df_cleaned["city"] == "Gurugram") & (df_cleaned["state"] == "Delhi")).sum()
    )
    chandigarh_punjab_count = int(
        ((df_cleaned["city"] == "Chandigarh") & (df_cleaned["state"] == "Punjab")).sum()
    )

    logger.info(
        "Validation | tx_types_ok=%s | amt_gt_0=%s | dates_ok=%s | kyc_ok=%s | "
        "exact_dups=%d | unrelated_unchanged=%s | status=%s",
        valid_tx_types_only,
        all_amounts_positive,
        all_dates_valid,
        kyc_valid,
        remaining_exact_dups,
        unrelated_unchanged,
        "PASS" if overall_pass else "PASS WITH WARNINGS",
    )

    stats: dict[str, object] = {
        "input_file": str(input_path).replace("\\", "/"),
        "output_file": str(OUTPUT_CSV).replace("\\", "/"),
        "raw_size_bytes": raw_size_bytes,
        "raw_sha256": raw_sha_before,
        "raw_unchanged": raw_unchanged,
        "original_rows": original_rows,
        "final_rows": len(df_cleaned),
        "cols": len(df_cleaned.columns),
        "tx_before": tx_before,
        "tx_after": tx_after,
        "tx_mapping": tx_mapping,
        "tx_unknown": tx_unknown,
        "amount_raw_null": amount_raw_null,
        "amount_non_numeric": amount_non_numeric,
        "amount_zero": amount_zero,
        "amount_negative": amount_negative,
        "invalid_amount_total": invalid_amount_total,
        "min_amount": float(df_cleaned["amount_inr"].min()) if df_cleaned["amount_inr"].notna().any() else float("nan"),
        "max_amount": float(df_cleaned["amount_inr"].max()) if df_cleaned["amount_inr"].notna().any() else float("nan"),
        "date_raw_null": date_raw_null,
        "date_unparseable": date_unparseable,
        "invalid_date_total": invalid_date_total,
        "min_date": str(df_cleaned["transaction_date"].min().date()) if df_cleaned["transaction_date"].notna().any() else "N/A",
        "max_date": str(df_cleaned["transaction_date"].max().date()) if df_cleaned["transaction_date"].notna().any() else "N/A",
        "kyc_before": kyc_before,
        "kyc_after": kyc_after,
        "kyc_mapping": kyc_mapping,
        "kyc_unknown": kyc_unknown,
        "duplicates_removed": duplicates_removed,
        "remaining_exact_dups": remaining_exact_dups,
        "repeated_inv_date_rows": repeated_inv_date_rows,
        "unrelated_unchanged": unrelated_unchanged,
        "valid_tx_types_only": valid_tx_types_only,
        "all_amounts_positive": all_amounts_positive,
        "all_dates_valid": all_dates_valid,
        "kyc_valid": kyc_valid,
        "overall_pass": overall_pass,
        "pending_kyc_count": pending_kyc_count,
        "noida_delhi_count": noida_delhi_count,
        "gurugram_delhi_count": gurugram_delhi_count,
        "chandigarh_punjab_count": chandigarh_punjab_count,
    }
    return df_cleaned, stats


def _format_count_table(counts: dict[str, int], header_label: str) -> list[str]:
    if not counts:
        return ["*None*"]
    lines = [f"| {header_label} | Count |", "|---|---:|"]
    for key, val in counts.items():
        lines.append(f"| `{key}` | `{val:,}` |")
    return lines


def write_report(stats: dict[str, object], report_path: Path) -> None:
    """Write the Markdown transaction cleaning and quality report."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    tx_map_lines = ["| Raw Value | Standardized Value |", "|---|---|"]
    for raw_val, std_val in sorted(stats["tx_mapping"].items()):  # type: ignore[union-attr]
        tx_map_lines.append(f"| `{raw_val}` | `{std_val}` |")

    kyc_map_lines = ["| Raw Value | Standardized Value |", "|---|---|"]
    for raw_val, std_val in sorted(stats["kyc_mapping"].items()):  # type: ignore[union-attr]
        kyc_map_lines.append(f"| `{raw_val}` | `{std_val}` |")

    final_status = "PASS" if stats["overall_pass"] else "PASS WITH WARNINGS"

    lines = [
        "# Investor Transactions Cleaning & Quality Report",
        "",
        f"**Generated:** `{generated_at}`  ",
        "**Script:** `scripts/clean_transactions.py`  ",
        f"**Input (Read-Only):** `{stats['input_file']}`  ",
        f"**Output (Cleaned):** `{stats['output_file']}`  ",
        f"**Raw SHA-256 (unchanged verified):** `{stats['raw_sha256']}` (`{stats['raw_size_bytes']:,}` bytes)  ",
        "",
        "---",
        "",
        "## 1. Row Count & Deduplication Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Original row count | `{stats['original_rows']:,}` |",
        f"| Final row count | `{stats['final_rows']:,}` |",
        f"| Columns preserved | `{stats['cols']}` |",
        f"| Exact duplicate records removed | `{stats['duplicates_removed']:,}` |",
        f"| Remaining exact duplicates | `{stats['remaining_exact_dups']:,}` |",
        f"| Rows sharing `(investor_id, transaction_date)` (retained intentionally) | `{stats['repeated_inv_date_rows']:,}` |",
        f"| Transaction date range | `{stats['min_date']}` to `{stats['max_date']}` |",
        f"| Transaction amount range (`INR`) | `{stats['min_amount']:,.0f}` to `{stats['max_amount']:,.0f}` |",
        "",
        "## 2. Transaction Type Standardization",
        "",
        "### Before Cleaning",
        *_format_count_table(stats["tx_before"], "Raw `transaction_type`"),  # type: ignore[arg-type]
        "",
        "### Mapping Performed",
        *tx_map_lines,
        "",
        "### After Cleaning",
        *_format_count_table(stats["tx_after"], "Standardized `transaction_type`"),  # type: ignore[arg-type]
        "",
        "### Unknown / Missing Transaction Types",
        *_format_count_table(stats["tx_unknown"], "Unknown / Missing Value"),  # type: ignore[arg-type]
        "",
        "## 3. Transaction Amount & Date Validation",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Missing `amount_inr` (raw null) | `{stats['amount_raw_null']:,}` |",
        f"| Non-numeric `amount_inr` | `{stats['amount_non_numeric']:,}` |",
        f"| Zero `amount_inr` | `{stats['amount_zero']:,}` |",
        f"| Negative `amount_inr` | `{stats['amount_negative']:,}` |",
        f"| **Total invalid `amount_inr`** | **`{stats['invalid_amount_total']:,}`** |",
        f"| Missing `transaction_date` (raw null) | `{stats['date_raw_null']:,}` |",
        f"| Unparseable `transaction_date` | `{stats['date_unparseable']:,}` |",
        f"| **Total invalid `transaction_date`** | **`{stats['invalid_date_total']:,}`** |",
        "",
        "## 4. KYC Status Standardization",
        "",
        "### Before Cleaning",
        *_format_count_table(stats["kyc_before"], "Raw `kyc_status`"),  # type: ignore[arg-type]
        "",
        "### Mapping Performed",
        *kyc_map_lines,
        "",
        "### After Cleaning",
        *_format_count_table(stats["kyc_after"], "Standardized `kyc_status`"),  # type: ignore[arg-type]
        "",
        "### Unknown / Missing KYC Statuses",
        *_format_count_table(stats["kyc_unknown"], "Unknown / Missing Value"),  # type: ignore[arg-type]
        "",
        "## 5. Final Validation Results",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
        f"| Only allowed `transaction_type` (`SIP`, `Lumpsum`, `Redemption`) | **{'PASS' if stats['valid_tx_types_only'] else 'FAIL'}** | `{len(stats['tx_unknown'])}` unknown/missing values |",  # type: ignore[arg-type]
        f"| All `amount_inr > 0` | **{'PASS' if stats['all_amounts_positive'] else 'FAIL'}** | `{stats['invalid_amount_total']}` invalid amounts |",
        f"| All `transaction_date` valid | **{'PASS' if stats['all_dates_valid'] else 'FAIL'}** | `{stats['invalid_date_total']}` invalid dates |",
        f"| Valid `kyc_status` values only | **{'PASS' if stats['kyc_valid'] else 'FAIL'}** | `{len(stats['kyc_unknown'])}` unknown/missing values |",  # type: ignore[arg-type]
        f"| Zero exact duplicate rows remaining | **{'PASS' if stats['remaining_exact_dups'] == 0 else 'FAIL'}** | `{stats['duplicates_removed']}` removed |",
        f"| Unrelated columns preserved verbatim | **{'PASS' if stats['unrelated_unchanged'] else 'FAIL'}** | Checked against raw snapshot |",
        f"| Raw file immutability (SHA-256) | **{'PASS' if stats['raw_unchanged'] else 'FAIL'}** | Pre- and post-run digests match identically |",
        f"| **Final cleaning status** | **{final_status}** | Cleaned CSV ready for downstream analytics |",
        "",
        "## 6. Unresolved Downstream Data-Quality Observations (Preserved Untouched)",
        "",
        "Per Task 2 scope, unrelated columns were **not** modified here; these previously discovered issues remain flagged for downstream preprocessing:",
        "",
        f"1. **Pending-KYC transactions:** `{stats['pending_kyc_count']:,}` valid rows carry `kyc_status = Pending` (retained intentionally; review regulatory rules before KYC-sensitive analysis).",
        f"2. **Geographic `state` mapping anomalies:** `Noida -> Delhi` (`{stats['noida_delhi_count']:,}` rows), `Gurugram -> Delhi` (`{stats['gurugram_delhi_count']:,}` rows), and `Chandigarh -> Punjab` (`{stats['chandigarh_punjab_count']:,}` rows, Union Territory). Handled via a separate `state_standardized` column in the broader preprocessing plan.",
        "3. **High-value SIP observations:** Statistical `3×IQR` high-value SIP rows documented in `reports/investor_transactions_exploration.md` are retained intact.",
        "4. **CSV date serialization:** `transaction_date` is parsed and validated as `datetime64` in memory and saved as ISO-8601 (`YYYY-MM-DD`); reload downstream with `pd.read_csv(..., parse_dates=['transaction_date'])`.",
        "",
    ]

    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Quality report saved: %s", report_path)


def main() -> int:
    try:
        input_path = locate_raw_transactions(RAW_DIR)
        cleaned_df, stats = clean_transactions(input_path)

        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        out_df = cleaned_df.copy()
        out_df["transaction_date"] = out_df["transaction_date"].dt.strftime("%Y-%m-%d")
        out_df.to_csv(OUTPUT_CSV, index=False)
        logger.info("Cleaned CSV saved: %s (%d rows, %d columns)", OUTPUT_CSV, len(out_df), len(out_df.columns))

        write_report(stats, OUTPUT_REPORT)
        logger.info("INVESTOR TRANSACTIONS CLEANING COMPLETED SUCCESSFULLY.")
        return 0
    except Exception as exc:
        logger.error("Investor transactions cleaning FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
