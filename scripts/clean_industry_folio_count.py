"""Clean and validate the original Industry Folio Count dataset.

Usage (from project root):
    python scripts/clean_industry_folio_count.py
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

OUTPUT_CSV = PROCESSED_DIR / "industry_folio_count_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "industry_folio_count_cleaning_report.md"

REQUIRED_COLUMNS = (
    "month", "total_folios_crore", "equity_folios_crore",
    "debt_folios_crore", "hybrid_folios_crore", "others_folios_crore",
)
SEGMENT_COLS = (
    "equity_folios_crore", "debt_folios_crore",
    "hybrid_folios_crore", "others_folios_crore",
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_industry_folio_count")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*industry_folio_count.csv")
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

        non_numeric = {}
        for col in ("total_folios_crore",) + SEGMENT_COLS:
            pre_null = int(df[col].isna().sum())
            coerced = pd.to_numeric(df[col], errors="coerce")
            non_numeric[col] = int(coerced.isna().sum()) - pre_null
            df[col] = coerced

        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values("month").reset_index(drop=True)
        dup_months = int(df["month"].duplicated().sum())

        nonpos_count = sum(int((df[c] <= 0).sum()) for c in ("total_folios_crore",) + SEGMENT_COLS)
        seg_sum = df[list(SEGMENT_COLS)].sum(axis=1)
        max_sum_diff = float((seg_sum - df["total_folios_crore"]).abs().max())
        sum_tolerance_ok = max_sum_diff <= 0.02

        # Exact calendar-matched 12-month YoY availability audit (reported, no fabricated columns/values)
        dt_series = pd.to_datetime(df["month"], format="%Y-%m")
        periods = dt_series.dt.to_period("M")
        period_set = set(periods)
        yoy_valid = [str(p) for p in periods if (p - 12) in period_set]
        yoy_unavail = [str(p) for p in periods if (p - 12) not in period_set]

        # Period-over-period gaps & declines
        gaps = sorted({int((p2 - p1).n) for p1, p2 in zip(periods, periods[1:])})
        pop_chg = df["total_folios_crore"].pct_change() * 100
        declines = [
            f"{df.loc[i, 'month']} ({chg:+.2f}%)"
            for i, chg in pop_chg.items()
            if pd.notna(chg) and chg < 0
        ]

        # Check constant synthetic proportional shares
        share_stds = {
            c: round(float((df[c] / df["total_folios_crore"] * 100).std()), 4)
            for c in SEGMENT_COLS
        }

        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero missing values": sum(raw_nulls.values()) == 0,
            "Zero non-numeric values": sum(non_numeric.values()) == 0,
            "Valid YYYY-MM month values": invalid_months == 0,
            "Unique month PK": dup_months == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "All folio counts > 0": nonpos_count == 0,
            "Segment sum within ±0.02 Cr rounding": sum_tolerance_ok,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with irregular-cadence & synthetic-share notes)" if all(checks.values()) else "FAIL"

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Industry Folio Count Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_industry_folio_count.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df)} × {len(df.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Missing / Non-numeric | `{sum(raw_nulls.values())}` / `{sum(non_numeric.values())}` |",
            f"| Invalid months | `{invalid_months}` |",
            f"| Month range | `{df['month'].min()}` to `{df['month'].max()}` (`YYYY-MM`) |",
            f"| `total_folios_crore` range | `{df['total_folios_crore'].min():.2f}` to `{df['total_folios_crore'].max():.2f}` |",
            f"| Max `|sum(segments) - total|` | `{max_sum_diff:.4f}` Cr (rounding) |",
            "",
            "## 2. Exact Calendar-Matched YoY Availability & Flagged Observations",
            f"- **Irregular reporting gaps (months, NOT interpolated):** `{gaps}`.",
            f"- **Valid exact 12-month YoY (`{len(yoy_valid)}/{len(df)}`):** `{', '.join(yoy_valid)}`.",
            f"- **Unavailable exact 12-month YoY (`{len(yoy_unavail)}/{len(df)}`):** `{', '.join(yoy_unavail)}`.",
            f"- **Period-over-period declines:** " + (", ".join(declines) if declines else "None"),
            f"- **Synthetic constant segment shares (std dev % pts):** `{share_stds}` (~70% Equity, ~14% Debt, ~6% Hybrid, ~10% Others across all snapshots).",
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
        logger.error("clean_industry_folio_count FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
