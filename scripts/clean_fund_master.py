"""Clean and validate the original Fund Master dataset.

Usage (from project root):
    python scripts/clean_fund_master.py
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

OUTPUT_CSV = PROCESSED_DIR / "fund_master_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "fund_master_cleaning_report.md"

REQUIRED_COLUMNS = (
    "amfi_code", "fund_house", "scheme_name", "category", "sub_category",
    "plan", "launch_date", "benchmark", "expense_ratio_pct", "exit_load_pct",
    "min_sip_amount", "min_lumpsum_amount", "fund_manager", "risk_category",
    "sebi_category_code",
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_fund_master")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}: {[m.name for m in matches]}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*fund_master.csv")
        sha_before = sha256_file(src)
        df = pd.read_csv(src)
        orig_rows, orig_cols = len(df), len(df.columns)
        logger.info("Loaded %s: (%d, %d)", src.name, orig_rows, orig_cols)

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        df = df[list(orig_cols_names := list(df.columns))].copy()
        raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}

        # Strip whitespace on string columns without changing valid labels
        str_trimmed = 0
        for col in df.select_dtypes(include=["object", "string"]).columns:
            if col == "launch_date":
                continue
            orig_s = df[col].dropna().astype(str)
            clean_s = orig_s.str.strip()
            str_trimmed += int((orig_s != clean_s).sum())
            df.loc[df[col].notna(), col] = clean_s

        # Validate & parse launch_date
        launch_dt = pd.to_datetime(df["launch_date"], format="%Y-%m-%d", errors="coerce")
        invalid_dates = int(launch_dt.isna().sum())

        # Validate numeric columns
        num_cols = ("amfi_code", "expense_ratio_pct", "exit_load_pct", "min_sip_amount", "min_lumpsum_amount")
        non_numeric = {}
        for col in num_cols:
            pre_null = int(df[col].isna().sum())
            coerced = pd.to_numeric(df[col], errors="coerce")
            non_numeric[col] = int(coerced.isna().sum()) - pre_null
            if col in ("amfi_code", "min_sip_amount", "min_lumpsum_amount") and coerced.notna().all() and (coerced % 1 == 0).all():
                df[col] = coerced.astype("int64")
            else:
                df[col] = coerced

        # Remove exact duplicates only
        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values("amfi_code").reset_index(drop=True)
        dup_amfi = int(df["amfi_code"].duplicated().sum())

        # Check ranges & suspicious patterns
        er_out_of_band = int(((df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)).sum())
        neg_exit_load = int((df["exit_load_pct"] < 0).sum())
        bad_min_sip = int((df["min_sip_amount"] <= 0).sum())
        bad_min_lump = int((df["min_lumpsum_amount"] <= 0).sum())

        # Detect consecutive (+1) placeholder AMFI code clusters per fund_house
        cluster_houses = []
        for house, grp in df.groupby("fund_house"):
            codes = sorted(grp["amfi_code"].tolist())
            diffs = [b - a for a, b in zip(codes, codes[1:])]
            if diffs and all(d == 1 for d in diffs):
                cluster_houses.append(f"{house} ({codes[0]}–{codes[-1]})")

        if invalid_dates == 0:
            df["launch_date"] = pd.to_datetime(df["launch_date"], format="%Y-%m-%d", errors="coerce").dt.strftime("%Y-%m-%d")

        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero missing values": sum(raw_nulls.values()) == 0,
            "Zero non-numeric values": sum(non_numeric.values()) == 0,
            "Valid launch_date values": invalid_dates == 0,
            "Unique amfi_code PK": dup_amfi == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "Valid numeric ranges": er_out_of_band == 0 and neg_exit_load == 0 and bad_min_sip == 0 and bad_min_lump == 0,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with documented placeholder AMFI code observation)" if all(checks.values()) and cluster_houses else ("PASS" if all(checks.values()) else "FAIL")

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Fund Master Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_fund_master.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df)} × {len(df.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Duplicate `amfi_code` values | `{dup_amfi}` |",
            f"| Whitespace-trimmed string cells | `{str_trimmed}` |",
            f"| Missing values (total) | `{sum(raw_nulls.values())}` |",
            f"| Non-numeric values (numeric cols) | `{sum(non_numeric.values())}` |",
            f"| Invalid `launch_date` values | `{invalid_dates}` |",
            f"| `launch_date` range | `{df['launch_date'].min()}` to `{df['launch_date'].max()}` |",
            f"| Unique AMCs / Categories / Sub-Categories | `{df['fund_house'].nunique()}` / `{df['category'].nunique()}` / `{df['sub_category'].nunique()}` |",
            f"| Plan distribution | `{df['plan'].value_counts().to_dict()}` |",
            "",
            "## 2. Range Checks",
            f"- `expense_ratio_pct`: `{df['expense_ratio_pct'].min():.2f}%` to `{df['expense_ratio_pct'].max():.2f}%` (outside `[0.1%, 2.5%]`: `{er_out_of_band}`)",
            f"- `exit_load_pct`: `{df['exit_load_pct'].min():.2f}%` to `{df['exit_load_pct'].max():.2f}%` (negative: `{neg_exit_load}`; zero exit-load schemes: `{int((df['exit_load_pct']==0).sum())}`)",
            f"- `min_sip_amount`: `{int(df['min_sip_amount'].min())}` to `{int(df['min_sip_amount'].max())}` (non-positive: `{bad_min_sip}`)",
            f"- `min_lumpsum_amount`: `{int(df['min_lumpsum_amount'].min())}` to `{int(df['min_lumpsum_amount'].max())}` (non-positive: `{bad_min_lump}`)",
            "",
            "## 3. Flagged Observations (Preserved Untouched)",
            f"- **Consecutive (`+1`) placeholder `amfi_code` blocks (`{len(cluster_houses)}` AMCs):** " + ", ".join(cluster_houses),
            "- **Internal vs. live MFAPI codes:** Original `amfi_code` values are preserved verbatim for internal joins (`118632` is labeled `Regular` internally vs. `Direct` on live MFAPI). See `reports/mfapi_code_verification_report.md`.",
            "- **Shared `sebi_category_code` values:** `DC02` (`Gilt`, `Short Duration`), `EC04` (`Flexi Cap`, `Large & Mid Cap`), `EI01` (`Index`, `Index/ETF`).",
            "",
            "## 4. Validation Results",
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
        logger.error("clean_fund_master FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
