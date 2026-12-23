"""Clean and validate the original Monthly SIP Inflows dataset.

Preserves all 12 expected NaN values in ``yoy_growth_pct`` (2022-01..2022-12)
without imputing or fabricating prior-year baselines.

Usage (from project root):
    python scripts/clean_monthly_sip_inflows.py
"""

from __future__ import annotations

import hashlib
import logging
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")

OUTPUT_CSV = PROCESSED_DIR / "monthly_sip_inflows_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "monthly_sip_inflows_cleaning_report.md"

REQUIRED_COLUMNS = (
    "month", "sip_inflow_crore", "active_sip_accounts_crore",
    "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct",
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_monthly_sip_inflows")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*monthly_sip_inflows.csv")
        sha_before = sha256_file(src)
        df = pd.read_csv(src)
        orig_rows, orig_cols = len(df), len(df.columns)
        logger.info("Loaded %s: (%d, %d)", src.name, orig_rows, orig_cols)

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}
        df["month"] = df["month"].astype(str).str.strip()
        month_dt = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
        invalid_months = int(month_dt.isna().sum())

        num_cols = ("sip_inflow_crore", "active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct")
        non_numeric = {}
        for col in num_cols:
            pre_null = int(df[col].isna().sum())
            coerced = pd.to_numeric(df[col], errors="coerce")
            non_numeric[col] = int(coerced.isna().sum()) - pre_null
            if col == "sip_inflow_crore" and coerced.notna().all() and (coerced % 1 == 0).all():
                df[col] = coerced.astype("int64")
            else:
                df[col] = coerced

        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values("month").reset_index(drop=True)
        dup_months = int(df["month"].duplicated().sum())

        # Verify expected positive metrics (yoy_growth_pct can legitimately be negative or NaN)
        pos_cols = ("sip_inflow_crore", "active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore")
        nonpos_count = sum(int((df[c] <= 0).sum()) for c in pos_cols)
        other_nulls = sum(int(df[c].isna().sum()) for c in df.columns if c != "yoy_growth_pct")

        # Expected missing YoY months (no 2021 baseline)
        missing_yoy_months = df.loc[df["yoy_growth_pct"].isna(), "month"].tolist()

        # Flag 3*IQR outliers on new_sip_accounts_lakh & large AUM MoM jumps (>20%)
        q1 = df["new_sip_accounts_lakh"].quantile(0.25)
        q3 = df["new_sip_accounts_lakh"].quantile(0.75)
        iqr = q3 - q1
        upper_3iqr = q3 + 3 * iqr
        sip_outliers = df[df["new_sip_accounts_lakh"] > upper_3iqr]
        outlier_notes = [
            f"{r['month']}: new_sip_accounts_lakh={r['new_sip_accounts_lakh']} (3×IQR upper fence={upper_3iqr:.2f})"
            for _, r in sip_outliers.iterrows()
        ]

        aum_mom = df["sip_aum_lakh_crore"].pct_change() * 100
        aum_jumps = [
            f"{df.loc[i, 'month']}: sip_aum_lakh_crore MoM {chg:+.2f}% ({df.loc[i-1, 'sip_aum_lakh_crore']} -> {df.loc[i, 'sip_aum_lakh_crore']})"
            for i, chg in aum_mom.items()
            if pd.notna(chg) and abs(chg) > 20
        ]

        # Save preserving exact YYYY-MM month format (no fabricated day-of-month)
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero non-numeric values": sum(non_numeric.values()) == 0,
            "Valid YYYY-MM month values": invalid_months == 0,
            "Unique month PK": dup_months == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "Zero unexpected nulls (non-YoY)": other_nulls == 0,
            "Preserved 12 2022 YoY NaNs (not imputed)": len(missing_yoy_months) == 12 and missing_yoy_months[0] == "2022-01" and missing_yoy_months[-1] == "2022-12",
            "Positive inflow/account/AUM metrics": nonpos_count == 0,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with flagged outliers & expected 2022 YoY NaNs preserved)" if all(checks.values()) else "FAIL"

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Monthly SIP Inflows Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_monthly_sip_inflows.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df)} × {len(df.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Duplicate months | `{dup_months}` |",
            f"| Missing values (`yoy_growth_pct`, preserved) | `{raw_nulls['yoy_growth_pct']}` |",
            f"| Missing values (all other columns) | `{other_nulls}` |",
            f"| Non-numeric values | `{sum(non_numeric.values())}` |",
            f"| Month range | `{df['month'].min()}` to `{df['month'].max()}` (`YYYY-MM`, no day invented) |",
            f"| `sip_inflow_crore` range | `{df['sip_inflow_crore'].min():,}` to `{df['sip_inflow_crore'].max():,}` |",
            "",
            "## 2. Missing YoY Values & Flagged Anomalies (Preserved Untouched)",
            f"- **Expected missing `yoy_growth_pct` (`{len(missing_yoy_months)}` rows):** `{missing_yoy_months[0]}`..`{missing_yoy_months[-1]}` (no 2021 baseline; preserved as `NaN`).",
            f"- **`new_sip_accounts_lakh` `3×IQR` outliers (`{len(outlier_notes)}`):** " + ("; ".join(outlier_notes) if outlier_notes else "None"),
            f"- **Large `sip_aum_lakh_crore` MoM jumps (`|chg| > 20%`, `{len(aum_jumps)}`):** " + ("; ".join(aum_jumps) if aum_jumps else "None"),
            "",
            "## 3. Validation Results",
            "| Check | Status |",
            "|---|---|",
            *[f"| {k} | **{'PASS' if v else 'FAIL'}** |" for k, v in checks.items()],
            f"| **Final Status** | **{status}** |",
            "",
        ]
        OUTPUT_REPORT.write_text("\n".join(lines), encoding="utf-8")
        logger.info("Saved %s (%d rows, %d cols) | %s", OUTPUT_CSV, len(df), len(df.columns), status)
        return 0 if all(checks.values()) else 1
    except Exception as exc:
        logger.error("clean_monthly_sip_inflows FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
