"""Clean and validate the original AUM by Fund House dataset.

Usage (from project root):
    python scripts/clean_aum_by_fund_house.py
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

OUTPUT_CSV = PROCESSED_DIR / "aum_by_fund_house_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "aum_by_fund_house_cleaning_report.md"

REQUIRED_COLUMNS = ("date", "fund_house", "aum_lakh_crore", "aum_crore", "num_schemes")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_aum_by_fund_house")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*aum_by_fund_house.csv")
        fm_path = locate_raw(RAW_DIR, "*fund_master.csv")
        sha_before = sha256_file(src)
        df = pd.read_csv(src)
        orig_rows, orig_cols = len(df), len(df.columns)
        logger.info("Loaded %s: (%d, %d)", src.name, orig_rows, orig_cols)

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}
        df["fund_house"] = df["fund_house"].astype(str).str.strip()
        df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
        invalid_dates = int(df["date"].isna().sum())

        non_numeric = {}
        for col in ("aum_lakh_crore", "aum_crore", "num_schemes"):
            pre_null = int(df[col].isna().sum())
            coerced = pd.to_numeric(df[col], errors="coerce")
            non_numeric[col] = int(coerced.isna().sum()) - pre_null
            if col in ("aum_crore", "num_schemes") and coerced.notna().all() and (coerced % 1 == 0).all():
                df[col] = coerced.astype("int64")
            else:
                df[col] = coerced

        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values(["date", "fund_house"]).reset_index(drop=True)
        dup_pk = int(df.duplicated(["fund_house", "date"]).sum())

        # Unit consistency check: aum_lakh_crore * 100,000 == aum_crore
        unit_diff = (df["aum_lakh_crore"] * 100_000 - df["aum_crore"]).abs()
        unit_mismatches = int((unit_diff > 1).sum())
        nonpos_aum = int(((df["aum_lakh_crore"] <= 0) | (df["aum_crore"] <= 0) | (df["num_schemes"] <= 0)).sum())

        # Check fund_house FK match against fund_master
        fm = pd.read_csv(fm_path)
        unmatched_houses = sorted(set(df["fund_house"]) - set(fm["fund_house"].astype(str).str.strip()))

        # Cadence & static num_schemes checks
        unique_dates = sorted(df["date"].dropna().unique())
        month_gaps = sorted({
            (d2.year - d1.year) * 12 + (d2.month - d1.month)
            for d1, d2 in zip(unique_dates, unique_dates[1:])
        })
        static_num_schemes = bool((df.groupby("fund_house")["num_schemes"].nunique() == 1).all())

        # Detect period-over-period declines or flat intervals
        declines = []
        for house, grp in df.sort_values("date").groupby("fund_house"):
            pct = grp["aum_crore"].pct_change() * 100
            for idx, chg in pct.items():
                if pd.notna(chg) and chg <= 0:
                    declines.append(f"{house} ({grp.loc[idx, 'date'].date()}: {chg:.2f}%)")

        df_out = df.copy()
        df_out["date"] = df_out["date"].dt.strftime("%Y-%m-%d")
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df_out.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero missing values": sum(raw_nulls.values()) == 0,
            "Zero non-numeric values": sum(non_numeric.values()) == 0,
            "Valid date values": invalid_dates == 0,
            "Unique (fund_house, date) PK": dup_pk == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "All AUM & scheme counts > 0": nonpos_aum == 0,
            "Unit consistency (lakh Cr vs Cr)": unit_mismatches == 0,
            "fund_house matches fund_master": len(unmatched_houses) == 0,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with irregular-cadence observations documented)" if all(checks.values()) else "FAIL"

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# AUM by Fund House Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_aum_by_fund_house.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df_out)} × {len(df_out.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Missing values / Non-numeric | `{sum(raw_nulls.values())}` / `{sum(non_numeric.values())}` |",
            f"| Invalid dates | `{invalid_dates}` |",
            f"| Unique fund houses / snapshot dates | `{df['fund_house'].nunique()}` / `{len(unique_dates)}` |",
            f"| Date range | `{df_out['date'].min()}` to `{df_out['date'].max()}` |",
            f"| `aum_crore` range | `{df['aum_crore'].min():,}` to `{df['aum_crore'].max():,}` |",
            f"| Unit mismatches (`lakh Cr` vs `Cr`) | `{unit_mismatches}` |",
            "",
            "## 2. Flagged Observations (Preserved Untouched)",
            f"- **Irregular reporting cadence (NOT interpolated):** Snapshot gaps in months = `{month_gaps}` (not strictly monthly or quarterly).",
            f"- **Static `num_schemes` across all snapshots:** `{static_num_schemes}`.",
            f"- **Flat or declining periods (`{len(declines)}`):** " + (", ".join(declines) if declines else "None"),
            "- **Granularity note:** Dataset is fund-house-level (no `amfi_code`) — cannot populate scheme-level `fact_aum`.",
            "",
            "## 3. Validation Results",
            "| Check | Status |",
            "|---|---|",
            *[f"| {k} | **{'PASS' if v else 'FAIL'}** |" for k, v in checks.items()],
            f"| **Final Status** | **{status}** |",
            "",
        ]
        OUTPUT_REPORT.write_text("\n".join(lines), encoding="utf-8")
        logger.info("Saved %s (%d rows, %d cols) | %s", OUTPUT_CSV, len(df_out), len(df_out.columns), status)
        return 0 if all(checks.values()) else 1
    except Exception as exc:
        logger.error("clean_aum_by_fund_house FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
