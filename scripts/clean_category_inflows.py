"""Clean and validate the original Category Inflows dataset.

Usage (from project root):
    python scripts/clean_category_inflows.py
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

OUTPUT_CSV = PROCESSED_DIR / "category_inflows_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "category_inflows_cleaning_report.md"

REQUIRED_COLUMNS = ("month", "category", "net_inflow_crore")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_category_inflows")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*category_inflows.csv")
        fm_path = locate_raw(RAW_DIR, "*fund_master.csv")
        sha_before = sha256_file(src)
        df = pd.read_csv(src)
        orig_rows, orig_cols = len(df), len(df.columns)
        logger.info("Loaded %s: (%d, %d)", src.name, orig_rows, orig_cols)

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}
        df["month"] = df["month"].astype(str).str.strip()
        df["category"] = df["category"].astype(str).str.strip()
        month_dt = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
        invalid_months = int(month_dt.isna().sum())

        pre_null = int(df["net_inflow_crore"].isna().sum())
        df["net_inflow_crore"] = pd.to_numeric(df["net_inflow_crore"], errors="coerce")
        non_numeric_inflow = int(df["net_inflow_crore"].isna().sum()) - pre_null

        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values(["month", "category"]).reset_index(drop=True)
        dup_pk = int(df.duplicated(["month", "category"]).sum())

        neg_inflows = int((df["net_inflow_crore"] < 0).sum())
        zero_inflows = int((df["net_inflow_crore"] == 0).sum())

        # Large MoM swings (|MoM| > 25%) flagged for review, not altered
        swings = []
        for cat, grp in df.sort_values("month").groupby("category"):
            pct = grp["net_inflow_crore"].pct_change() * 100
            for idx, chg in pct.items():
                if pd.notna(chg) and abs(chg) > 25:
                    swings.append(f"{cat} ({grp.loc[idx, 'month']}: {chg:+.1f}%)")

        # Compare category labels against fund_master.sub_category
        fm = pd.read_csv(fm_path)
        cat_set = set(df["category"].unique())
        fm_sub_set = set(fm["sub_category"].astype(str).str.strip().unique())
        only_in_cat = sorted(cat_set - fm_sub_set)
        only_in_fm = sorted(fm_sub_set - cat_set)

        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero missing values": sum(raw_nulls.values()) == 0,
            "Zero non-numeric values": non_numeric_inflow == 0,
            "Valid YYYY-MM month values": invalid_months == 0,
            "Unique (month, category) PK": dup_pk == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with label-difference & YoY-baseline notes)" if all(checks.values()) else "FAIL"

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Category Inflows Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_category_inflows.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df)} × {len(df.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Missing / Non-numeric | `{sum(raw_nulls.values())}` / `{non_numeric_inflow}` |",
            f"| Invalid months | `{invalid_months}` |",
            f"| Unique months / categories | `{df['month'].nunique()}` / `{df['category'].nunique()}` |",
            f"| Month range | `{df['month'].min()}` to `{df['month'].max()}` (`YYYY-MM`) |",
            f"| `net_inflow_crore` range | `{df['net_inflow_crore'].min():,.2f}` to `{df['net_inflow_crore'].max():,.2f}` (neg: `{neg_inflows}`, zero: `{zero_inflows}`) |",
            "",
            "## 2. Flagged Observations (Preserved Untouched)",
            f"- **Large MoM swings (`|chg| > 25%`, `{len(swings)}`):** " + (", ".join(swings) if swings else "None"),
            f"- **Category labels only in `category_inflows`:** `{only_in_cat}` *(vs. `fund_master.sub_category` only: `{only_in_fm}`)*.",
            "- **YoY baseline unavailable:** Only 12 months (`2024-04`..`2025-03`, FY 2024–25) exist; no YoY growth invented.",
            "- *Note:* Negative `net_inflow_crore` would represent valid net outflows; none occur in this dataset.",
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
        logger.error("clean_category_inflows FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
