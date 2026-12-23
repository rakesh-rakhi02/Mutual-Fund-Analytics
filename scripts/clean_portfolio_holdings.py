"""Clean and validate the original Portfolio Holdings dataset.

Flags weight_pct > 10% strictly as an analytical concentration indicator
(NOT automatically a regulatory violation) and documents the synthetic
non-proportionality between weight_pct and market_value_cr.

Usage (from project root):
    python scripts/clean_portfolio_holdings.py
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

OUTPUT_CSV = PROCESSED_DIR / "portfolio_holdings_cleaned.csv"
OUTPUT_REPORT = REPORTS_DIR / "portfolio_holdings_cleaning_report.md"

REQUIRED_COLUMNS = (
    "amfi_code", "stock_symbol", "stock_name", "sector",
    "weight_pct", "market_value_cr", "current_price_inr", "portfolio_date",
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("clean_portfolio_holdings")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def locate_raw(raw_dir: Path, pattern: str) -> Path:
    matches = sorted(raw_dir.glob(pattern))
    if len(matches) != 1:
        raise ValueError(f"Expected 1 file matching '{pattern}' in {raw_dir}, found {len(matches)}")
    return matches[0]


def main() -> int:
    try:
        src = locate_raw(RAW_DIR, "*portfolio_holdings.csv")
        fm_path = locate_raw(RAW_DIR, "*fund_master.csv")
        sha_before = sha256_file(src)
        df = pd.read_csv(src)
        orig_rows, orig_cols = len(df), len(df.columns)
        logger.info("Loaded %s: (%d, %d)", src.name, orig_rows, orig_cols)

        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required column(s): {missing_cols}")

        raw_nulls = {c: int(df[c].isna().sum()) for c in df.columns}
        for col in ("stock_symbol", "stock_name", "sector"):
            df[col] = df[col].astype(str).str.strip()

        df["portfolio_date"] = pd.to_datetime(df["portfolio_date"], format="%Y-%m-%d", errors="coerce")
        invalid_dates = int(df["portfolio_date"].isna().sum())

        non_numeric = {}
        for col in ("amfi_code", "weight_pct", "market_value_cr", "current_price_inr"):
            pre_null = int(df[col].isna().sum())
            coerced = pd.to_numeric(df[col], errors="coerce")
            non_numeric[col] = int(coerced.isna().sum()) - pre_null
            if col == "amfi_code" and coerced.notna().all() and (coerced % 1 == 0).all():
                df[col] = coerced.astype("int64")
            else:
                df[col] = coerced

        dup_removed = int(df.duplicated(keep="first").sum())
        df = df.drop_duplicates(keep="first").sort_values(
            ["amfi_code", "weight_pct", "stock_symbol"], ascending=[True, False, True]
        ).reset_index(drop=True)
        dup_pk = int(df.duplicated(["amfi_code", "stock_symbol", "portfolio_date"]).sum())

        nonpos_count = sum(int((df[c] <= 0).sum()) for c in ("weight_pct", "market_value_cr", "current_price_inr"))
        w_sums = df.groupby("amfi_code")["weight_pct"].sum()
        w_sum_min, w_sum_max = float(w_sums.min()), float(w_sums.max())
        w_sum_ok = bool(((w_sums >= 99.5) & (w_sums <= 100.5)).all())

        # Analytical concentration indicator (NOT labeled a regulatory violation)
        gt10_rows = int((df["weight_pct"] > 10.0).sum())
        gt10_schemes = int(df.loc[df["weight_pct"] > 10.0, "amfi_code"].nunique())

        # Non-proportionality diagnostic (weight_pct vs market_value_cr)
        pooled_r = float(df["weight_pct"].corr(df["market_value_cr"]))
        within_corrs = [float(g["weight_pct"].corr(g["market_value_cr"])) for _, g in df.groupby("amfi_code")]
        avg_within_r = sum(within_corrs) / len(within_corrs)

        # FK check against fund_master (expect 34/34 Equity; 6 Debt absent)
        fm = pd.read_csv(fm_path)
        unmatched_codes = sorted(set(df["amfi_code"]) - set(fm["amfi_code"]))
        absent_from_ph = fm[~fm["amfi_code"].isin(df["amfi_code"])]
        absent_cats = absent_from_ph["category"].value_counts().to_dict()

        df_out = df.copy()
        df_out["portfolio_date"] = df_out["portfolio_date"].dt.strftime("%Y-%m-%d")
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df_out.to_csv(OUTPUT_CSV, index=False)

        sha_after = sha256_file(src)
        if sha_before != sha_after:
            raise RuntimeError("CRITICAL: Raw file SHA-256 changed!")

        checks = {
            "Zero missing values": sum(raw_nulls.values()) == 0,
            "Zero non-numeric values": sum(non_numeric.values()) == 0,
            "Valid portfolio_date values": invalid_dates == 0,
            "Unique (amfi_code, stock_symbol, portfolio_date) PK": dup_pk == 0,
            "Zero exact duplicates remaining": int(df.duplicated().sum()) == 0,
            "All weight/value/price > 0": nonpos_count == 0,
            "Per-scheme weight sums in [99.5%, 100.5%]": w_sum_ok,
            "All amfi_code match fund_master": len(unmatched_codes) == 0,
            "Raw SHA-256 unchanged": sha_before == sha_after,
        }
        status = "PASS (with analytical concentration & synthetic-data notes)" if all(checks.values()) else "FAIL"

        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        lines = [
            "# Portfolio Holdings Cleaning & Validation Report",
            "",
            f"**Generated:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`  ",
            "**Script:** `scripts/clean_portfolio_holdings.py`  ",
            f"**Input (Read-Only):** `{src.as_posix()}` (`SHA-256: {sha_before}`)  ",
            f"**Output (Cleaned):** `{OUTPUT_CSV.as_posix()}`  ",
            "",
            "## 1. Row Count & Cleaning Summary",
            "| Metric | Value |",
            "|---|---:|",
            f"| Original rows × columns | `{orig_rows} × {orig_cols}` |",
            f"| Cleaned rows × columns | `{len(df_out)} × {len(df_out.columns)}` |",
            f"| Exact duplicates removed | `{dup_removed}` |",
            f"| Missing / Non-numeric | `{sum(raw_nulls.values())}` / `{sum(non_numeric.values())}` |",
            f"| Invalid `portfolio_date` | `{invalid_dates}` |",
            f"| Snapshot date(s) | `{sorted(df_out['portfolio_date'].unique().tolist())}` |",
            f"| Unique schemes / stocks / sectors | `{df['amfi_code'].nunique()}` / `{df['stock_symbol'].nunique()}` / `{df['sector'].nunique()}` |",
            f"| Per-scheme `weight_pct` sum range | `{w_sum_min:.2f}%` to `{w_sum_max:.2f}%` |",
            "",
            "## 2. Flagged Observations (Preserved Untouched)",
            f"- **Analytical concentration indicator (`weight_pct > 10%`):** `{gt10_rows}` / `{len(df)}` rows across `{gt10_schemes}` schemes *(indicator only — NOT automatically labeled a regulatory violation)*.",
            f"- **Synthetic non-proportionality:** `weight_pct` vs. `market_value_cr` pooled Pearson `r = {pooled_r:.4f}`, avg within-scheme `r = {avg_within_r:.4f}` — do not derive implied AUM from their ratio.",
            f"- **Absent `fund_master` schemes (`{len(absent_from_ph)}`):** `{absent_cats}` (fixed-income Debt schemes expectedly have no equity holdings).",
            "- **Schema note:** No `investor_id` column exists in this dataset.",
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
        logger.error("clean_portfolio_holdings FAILED: %s", exc, exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
