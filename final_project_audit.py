import importlib
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_DIRS = [
    "data/raw",
    "data/processed",
    "notebooks",
    "sql",
    "dashboard",
    "reports",
]

REQUIRED_PACKAGES = [
    "pandas",
    "numpy",
    "matplotlib",
    "seaborn",
    "plotly",
    "sqlalchemy",
    "requests",
    "scipy",
    "jupyter",
]

ORIGINAL_DATASETS = [
    "1788499983024-b042c300-01_fund_master.csv",
    "1788499983331-4389156d-02_nav_history.csv",
    "1788499984134-b0cbf625-03_aum_by_fund_house.csv",
    "1788499984405-d702a6c6-04_monthly_sip_inflows.csv",
    "1788499984721-4b860901-05_category_inflows.csv",
    "1788499985036-da4a0c4a-06_industry_folio_count.csv",
    "1788499985420-bb134abf-07_scheme_performance.csv",
    "1788499980509-304c1255-08_investor_transactions (1).csv",
    "1788499982117-e3d6ab98-09_portfolio_holdings.csv",
    "1788499982615-f9647ab2-10_benchmark_indices.csv",
]

EXPECTED_REMOTE = "https://github.com/rakesh-rakhi02/Mutual-Fund-Analytics.git"

HDFC_ASSIGNMENT_CODE = 125497
HDFC_VERIFIED_CODE = 119018
HDFC_EXPECTED_ISIN = "INF179K01YV8"

PEER_SCHEMES = [
    {
        "label": "SBI Bluechip / Large Cap",
        "original_code": 119551,
        "corrected_code": 119598,
        "expected_house": "SBI",
        "filename": "sbi_large_cap_nav.csv",
    },
    {
        "label": "ICICI Prudential Bluechip / Large Cap",
        "original_code": 120503,
        "corrected_code": 120586,
        "expected_house": "ICICI",
        "filename": "icici_large_cap_nav.csv",
    },
    {
        "label": "Nippon India Large Cap",
        "original_code": 118632,
        "corrected_code": 118632,
        "expected_house": "NIPPON",
        "filename": "nippon_large_cap_nav.csv",
    },
    {
        "label": "Axis Bluechip / Large Cap",
        "original_code": 119092,
        "corrected_code": 120465,
        "expected_house": "AXIS",
        "filename": "axis_large_cap_nav.csv",
    },
    {
        "label": "Kotak Bluechip / Large Cap",
        "original_code": 120841,
        "corrected_code": 120152,
        "expected_house": "KOTAK",
        "filename": "kotak_large_cap_nav.csv",
    },
]

ALLOWED_LABELS = {"PASS", "FAIL", "BLOCKED", "PARTIALLY COMPLETED"}


def run_git(args):
    result = subprocess.run(
        ["git"] + args,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def fetch_mfapi(code):
    url = f"https://api.mfapi.in/mf/{code}"
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        meta = payload.get("meta", {}) if isinstance(payload, dict) else {}
        data = payload.get("data", []) if isinstance(payload, dict) else []
        return {
            "ok": True,
            "code": code,
            "fund_house": meta.get("fund_house"),
            "scheme_name": meta.get("scheme_name"),
            "scheme_category": meta.get("scheme_category"),
            "isin_growth": meta.get("isin_growth"),
            "records": len(data),
            "error": None,
        }
    except Exception as exc:
        return {
            "ok": False,
            "code": code,
            "fund_house": None,
            "scheme_name": None,
            "scheme_category": None,
            "isin_growth": None,
            "records": 0,
            "error": str(exc),
        }


def validate_nav_csv(filename, expected_code, expected_house):
    path = RAW_DIR / filename
    if not path.exists():
        return {"exists": False, "passed": False, "error": "File missing"}

    df = pd.read_csv(path)
    required = ["date", "nav", "scheme_code", "scheme_name", "fund_house"]
    if not all(c in df.columns for c in required):
        return {"exists": True, "passed": False, "error": "Missing required columns"}

    dt = pd.to_datetime(df["date"], errors="coerce")
    nav = pd.to_numeric(df["nav"], errors="coerce")
    nonpos = df[nav.isna() | (nav <= 0)].copy()
    nonpos_details = []
    for _, row in nonpos.iterrows():
        parsed_dt = pd.to_datetime(row["date"], errors="coerce")
        day = parsed_dt.day_name() if pd.notna(parsed_dt) else "Unknown"
        dt_str = str(parsed_dt.date()) if pd.notna(parsed_dt) else str(row["date"])
        nonpos_details.append(f"{dt_str} ({day}): nav={row['nav']}")

    checks = {
        "rows_gt_0": len(df) > 0,
        "code_match": df["scheme_code"].nunique() == 1 and int(df["scheme_code"].iloc[0]) == expected_code,
        "house_match": df["fund_house"].nunique() == 1 and expected_house in str(df["fund_house"].iloc[0]).upper(),
        "name_consistent": df["scheme_name"].nunique() == 1,
        "no_missing": int(df.isnull().sum().sum()) == 0,
        "no_dup_rows": int(df.duplicated().sum()) == 0,
        "no_dup_dates": int(dt.duplicated().sum()) == 0,
        "valid_dates": bool(dt.notna().all()),
        "positive_nav": bool((nav > 0).all()),
    }

    clean_status = None
    clean_rows = None
    clean_path = PROCESSED_DIR / filename.replace(".csv", "_clean.csv")
    if not checks["positive_nav"] and clean_path.exists():
        cdf = pd.read_csv(clean_path)
        cdt = pd.to_datetime(cdf["date"], errors="coerce")
        cnav = pd.to_numeric(cdf["nav"], errors="coerce")
        clean_rows = len(cdf)
        clean_ok = (
            len(cdf) > 0
            and int(cdf.isnull().sum().sum()) == 0
            and int(cdf.duplicated().sum()) == 0
            and int(cdt.duplicated().sum()) == 0
            and bool(cdt.notna().all())
            and bool((cnav > 0).all())
        )
        clean_status = "PASS" if clean_ok else "FAIL"

    return {
        "exists": True,
        "filename": filename,
        "rows": len(df),
        "scheme_code": int(df["scheme_code"].iloc[0]),
        "scheme_name": str(df["scheme_name"].iloc[0]),
        "fund_house": str(df["fund_house"].iloc[0]),
        "date_min": str(dt.min().date()) if dt.notna().any() else "N/A",
        "date_max": str(dt.max().date()) if dt.notna().any() else "N/A",
        "missing": int(df.isnull().sum().sum()),
        "dup_rows": int(df.duplicated().sum()),
        "dup_dates": int(dt.duplicated().sum()),
        "nonpos_details": nonpos_details,
        "checks": checks,
        "passed": all(checks.values()),
        "clean_file": clean_path.name if clean_status else None,
        "clean_rows": clean_rows,
        "clean_status": clean_status,
    }


def main():
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("=" * 70)
    print("MUTUAL FUND ANALYTICS - FINAL PROJECT AUDIT")
    print("=" * 70)

    # ----------------------------------------------------------
    # TASK 1: PROJECT STRUCTURE & GIT
    # ----------------------------------------------------------
    dir_checks = {d: (ROOT / d).is_dir() for d in REQUIRED_DIRS}
    base_files = {f: (ROOT / f).is_file() for f in ["requirements.txt", ".gitignore", "README.md"]}
    gitignore_text = (ROOT / ".gitignore").read_text(encoding="utf-8") if (ROOT / ".gitignore").exists() else ""
    gi_rules = {
        rule: rule in gitignore_text
        for rule in ["venv/", "__pycache__/", ".env", ".ipynb_checkpoints/", "data/raw/*.csv", "data/processed/*.csv"]
    }
    _, branch, _ = run_git(["branch", "--show-current"])
    _, remotes, _ = run_git(["remote", "-v"])
    _, git_status_short, _ = run_git(["status", "-s"])
    _, tracked_csvs, _ = run_git(["ls-files", "*.csv"])
    _, ahead_behind, _ = run_git(["status", "-sb"])

    remote_ok = EXPECTED_REMOTE in remotes
    git_clean_csvs = tracked_csvs == ""
    task1_ok = (
        all(dir_checks.values())
        and all(base_files.values())
        and all(gi_rules.values())
        and branch == "main"
        and remote_ok
        and git_clean_csvs
    )
    task1_status = "PASS" if task1_ok else "PARTIALLY COMPLETED"

    # ----------------------------------------------------------
    # TASK 2: DEPENDENCIES
    # ----------------------------------------------------------
    raw_req_bytes = (ROOT / "requirements.txt").read_bytes()
    if raw_req_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        req_text = raw_req_bytes.decode("utf-16")
    else:
        req_text = raw_req_bytes.decode("utf-8-sig")

    req_lines = [
        line.strip().lower()
        for line in req_text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    req_names = {line.split("==")[0].split(">=")[0].split("<=")[0].strip() for line in req_lines}

    pkg_results = {}
    for pkg in REQUIRED_PACKAGES:
        in_req = pkg.lower() in req_names
        try:
            mod = importlib.import_module(pkg)
            ver = getattr(mod, "__version__", "installed")
            import_ok = True
        except Exception as exc:
            ver = f"ERROR: {exc}"
            import_ok = False
        pkg_results[pkg] = {"in_requirements": in_req, "import_ok": import_ok, "version": ver}

    task2_ok = all(v["in_requirements"] and v["import_ok"] for v in pkg_results.values())
    task2_status = "PASS" if task2_ok else "FAIL"

    # ----------------------------------------------------------
    # TASK 3: 10 ORIGINAL CSV DATASETS
    # ----------------------------------------------------------
    orig_results = []
    anomalies_summary = []
    for name in ORIGINAL_DATASETS:
        p = RAW_DIR / name
        if not p.exists():
            orig_results.append({"name": name, "ok": False, "rows": 0, "cols": 0, "missing": -1, "dups": -1})
            continue
        df = pd.read_csv(p)
        miss = int(df.isnull().sum().sum())
        dups = int(df.duplicated().sum())
        orig_results.append({
            "name": name,
            "ok": True,
            "rows": len(df),
            "cols": len(df.columns),
            "missing": miss,
            "dups": dups,
        })
        if "monthly_sip_inflows" in name:
            miss_months = df.loc[df["yoy_growth_pct"].isna(), "month"].tolist()
            if miss_months:
                anomalies_summary.append(
                    f"`{name}`: {len(miss_months)} expected missing values in `yoy_growth_pct` ({miss_months[0]}..{miss_months[-1]}, no 2021 baseline; NOT filled)."
                )
            q1 = df["new_sip_accounts_lakh"].quantile(0.25)
            q3 = df["new_sip_accounts_lakh"].quantile(0.75)
            iqr = q3 - q1
            for _, row in df[df["new_sip_accounts_lakh"] > q3 + 3 * iqr].iterrows():
                anomalies_summary.append(
                    f"`{name}`: extreme outlier `new_sip_accounts_lakh` at `{row['month']}` = `{row['new_sip_accounts_lakh']}` (IQR: {q1:.2f}–{q3:.2f})."
                )

    total_orig_rows = sum(r["rows"] for r in orig_results if r["ok"])
    total_orig_cols = sum(r["cols"] for r in orig_results if r["ok"])
    task3_ok = len(orig_results) == 10 and all(r["ok"] for r in orig_results)
    task3_status = "PASS" if task3_ok else "FAIL"

    # ----------------------------------------------------------
    # TASK 4: HDFC TOP 100 (125497 vs 119018)
    # ----------------------------------------------------------
    api_125497 = fetch_mfapi(HDFC_ASSIGNMENT_CODE)
    api_119018 = fetch_mfapi(HDFC_VERIFIED_CODE)
    hdfc_csv = validate_nav_csv("hdfc_top100_nav.csv", HDFC_VERIFIED_CODE, "HDFC")
    literal_125497_is_hdfc = (
        api_125497["ok"] and "HDFC" in str(api_125497["fund_house"]).upper()
    )
    if literal_125497_is_hdfc and hdfc_csv["passed"]:
        task4_status = "PASS"
    elif api_119018["ok"] and api_119018["isin_growth"] == HDFC_EXPECTED_ISIN and hdfc_csv["passed"]:
        task4_status = "PARTIALLY COMPLETED"
    else:
        task4_status = "BLOCKED"

    # ----------------------------------------------------------
    # TASK 5: 5 KEY MUTUAL FUNDS
    # ----------------------------------------------------------
    peer_api_rows = []
    peer_csv_results = []
    any_original_mismatch = False
    all_peer_csv_valid_or_clean = True

    for item in PEER_SCHEMES:
        orig_api = fetch_mfapi(item["original_code"])
        if item["original_code"] != item["corrected_code"]:
            any_original_mismatch = True
            corr_api = fetch_mfapi(item["corrected_code"])
        else:
            corr_api = orig_api

        csv_res = validate_nav_csv(item["filename"], item["corrected_code"], item["expected_house"])
        peer_csv_results.append(csv_res)

        if not csv_res["passed"] and csv_res.get("clean_status") != "PASS":
            all_peer_csv_valid_or_clean = False

        if csv_res.get("nonpos_details"):
            for detail in csv_res["nonpos_details"]:
                anomalies_summary.append(
                    f"`{item['filename']}` (raw preserved): non-positive upstream NAV `{detail}`."
                )

        peer_api_rows.append({
            "label": item["label"],
            "original_code": item["original_code"],
            "orig_api": orig_api,
            "corrected_code": item["corrected_code"],
            "corr_api": corr_api,
            "csv": csv_res,
        })

    if all_peer_csv_valid_or_clean and not any_original_mismatch and all(r["passed"] for r in peer_csv_results):
        task5_status = "PASS"
    elif all_peer_csv_valid_or_clean:
        task5_status = "PARTIALLY COMPLETED"
    else:
        task5_status = "FAIL"

    # Verify companion reports exist
    companion_reports = {
        name: (REPORTS_DIR / name).is_file() and (REPORTS_DIR / name).stat().st_size > 0
        for name in [
            "data_quality_summary.md",
            "nav_code_discrepancy.md",
            "final_project_status.md",
        ]
    }

    # Compute transparent completion score
    statuses = [task1_status, task2_status, task3_status, task4_status, task5_status]
    assert all(s in ALLOWED_LABELS for s in statuses)
    weights = {"PASS": 1.0, "PARTIALLY COMPLETED": 0.5, "BLOCKED": 0.0, "FAIL": 0.0}
    completion_pct = round(sum(weights[s] for s in statuses) / len(statuses) * 100)

    # ----------------------------------------------------------
    # GENERATE reports/final_verification_report.md
    # ----------------------------------------------------------
    lines = [
        "# Mutual Fund Analytics – Final Verification Report",
        "",
        f"**Generated:** {timestamp}  ",
        f"**Generated by:** `final_project_audit.py`",
        "",
        "## 1–5. Task Status Summary",
        "",
        "| Task | Status | Notes |",
        "|---|---|---|",
        f"| Task 1 – Project Structure & Git/GitHub | **{task1_status}** | Branch: `{branch}`; remote OK: `{remote_ok}`; tracked CSVs: `{0 if git_clean_csvs else 'FOUND'}`. Keep repository visibility **PRIVATE** on GitHub. |",
        f"| Task 2 – Python Dependencies (`requirements.txt`) | **{task2_status}** | `{sum(1 for v in pkg_results.values() if v['in_requirements'] and v['import_ok'])}/9` required packages listed and importable in active `venv`. |",
        f"| Task 3 – Load & Analyse 10 Original CSVs | **{task3_status}** | `{sum(1 for r in orig_results if r['ok'])}/10` datasets readable (`{total_orig_rows:,}` rows, `{total_orig_cols}` cols); live `*_nav.csv` excluded. |",
        f"| Task 4 – Fetch Live HDFC Top 100 NAV (`125497`) | **{task4_status}** | Literal assignment code `125497` returns **SBI Small Cap** on MFAPI (not HDFC). Officially renamed scheme `119018` (`HDFC Large Cap`, ISIN `{HDFC_EXPECTED_ISIN}`) fetched & verified. |",
        f"| Task 5 – Fetch 5 Key Mutual Funds NAV | **{task5_status}** | 4/5 original codes pointed to unrelated schemes; all 5 verified Large Cap Direct–Growth CSVs present. Axis raw (`120465`) preserves 1 upstream Sunday zero NAV; cleaned copy passes. |",
        "",
        "## 6. Actual Live API Verification Results",
        "",
        "### HDFC Codes",
        f"- Assignment code **`125497`**: ok=`{api_125497['ok']}` | Fund House=`{api_125497['fund_house']}` | Scheme=`{api_125497['scheme_name']}` | Category=`{api_125497['scheme_category']}` | ISIN=`{api_125497['isin_growth']}` | Records=`{api_125497['records']}`" + (f" | Error=`{api_125497['error']}`" if api_125497["error"] else ""),
        f"- Verified alternative **`119018`**: ok=`{api_119018['ok']}` | Fund House=`{api_119018['fund_house']}` | Scheme=`{api_119018['scheme_name']}` | Category=`{api_119018['scheme_category']}` | ISIN=`{api_119018['isin_growth']}` | Records=`{api_119018['records']}`" + (f" | Error=`{api_119018['error']}`" if api_119018["error"] else ""),
        "",
        "### Five Key Funds (Original vs. Verified Codes)",
        "",
        "| Fund | Original Code | Actual Returned Scheme (Original Code) | Corrected Code | Verified Fund House | Verified Scheme Name | Final CSV | NAV Records | Raw Check |",
        "|---|---:|---|---:|---|---|---|---:|---|",
    ]

    for row in peer_api_rows:
        orig_name = row["orig_api"]["scheme_name"] if row["orig_api"]["ok"] else f"API ERROR: {row['orig_api']['error']}"
        corr_house = row["corr_api"]["fund_house"] if row["corr_api"]["ok"] else row["csv"].get("fund_house", "N/A")
        corr_name = row["corr_api"]["scheme_name"] if row["corr_api"]["ok"] else row["csv"].get("scheme_name", "N/A")
        raw_status = "PASS" if row["csv"]["passed"] else f"FAIL (clean: {row['csv'].get('clean_status', 'N/A')})"
        lines.append(
            f"| {row['label']} | `{row['original_code']}` | {orig_name} | `{row['corrected_code']}` | {corr_house} | {corr_name} | `{row['csv']['filename']}` | {row['csv']['rows']:,} | {raw_status} |"
        )

    lines.extend([
        "",
        "## 7. All Dataset Filenames and Record Counts",
        "",
        "### Original 10 Datasets (`data/raw/`)",
        "",
        "| Filename | Rows | Columns | Missing | Duplicates |",
        "|---|---:|---:|---:|---:|",
    ])
    for r in orig_results:
        lines.append(f"| `{r['name']}` | {r['rows']:,} | {r['cols']} | {r['missing']} | {r['dups']} |")

    lines.extend([
        "",
        "### Live NAV Datasets (`data/raw/` & `data/processed/`)",
        "",
        "| Filename | Scheme Code | Rows | Date Range | Missing | Dup Rows | Dup Dates | Raw Status |",
        "|---|---:|---:|---|---:|---:|---:|---|",
    ])
    for c in [hdfc_csv] + peer_csv_results:
        status_txt = "PASS" if c["passed"] else f"FAIL (`{c.get('clean_file')}`: {c.get('clean_status')}, {c.get('clean_rows')} rows)"
        lines.append(
            f"| `{c['filename']}` | `{c['scheme_code']}` | {c['rows']:,} | {c['date_min']} to {c['date_max']} | {c['missing']} | {c['dup_rows']} | {c['dup_dates']} | {status_txt} |"
        )

    lines.extend([
        "",
        "## 8. Data-Quality Anomalies",
        "",
    ])
    for item in anomalies_summary:
        lines.append(f"- {item}")

    lines.extend([
        "",
        "## 9. Scheme-Code Discrepancies",
        "",
        "- **Task 4 (`125497` → `119018`):** `125497` returns **SBI Small Cap Fund - Direct Plan - Growth** (`SBI Mutual Fund`). Verified HDFC Large Cap Direct–Growth (formerly HDFC Top 100, renamed Jan 1, 2025) is `119018` (ISIN `INF179K01YV8`).",
        "- **Task 5 (4 of 5 original codes mismatched):** `119551` → `119598` (SBI), `120503` → `120586` (ICICI Prudential), `119092` → `120465` (Axis), `120841` → `120152` (Kotak). Only `118632` (Nippon India) matched originally.",
        "",
        "## 10. GitHub Synchronization Status",
        "",
        "- **Branch / Sync:**",
        "```text",
        ahead_behind,
        "```",
        "- **Remote:**",
        "```text",
        remotes,
        "```",
        f"- **Tracked CSV files:** `{'None' if git_clean_csvs else tracked_csvs}`",
        f"- **Uncommitted changes:** `{'None' if not git_status_short else 'Present (see git status)'}`",
        f"- **Companion reports present:** `{companion_reports}`",
        "- **Repository visibility:** Must remain **PRIVATE** on GitHub (not verifiable purely from local Git).",
        "",
        "## 11. Missing / Unsatisfied Literal Requirements",
        "",
        "- Literal endpoint `https://api.mfapi.in/mf/125497` does **not** return HDFC Top 100 data (upstream assignment code error). Resolved transparently using officially renamed HDFC code `119018`.",
        "- Four of five literal Task 5 codes (`119551`, `120503`, `119092`, `120841`) do **not** return the named Large Cap funds. Resolved transparently using verified Direct–Growth Large Cap codes.",
        "- Raw `data/raw/axis_large_cap_nav.csv` contains 1 upstream Sunday zero-NAV record (`2013-04-07`, `0.0`); preserved verbatim, with cleaned dataset at `data/processed/axis_large_cap_nav_clean.csv`.",
        "- Remote GitHub visibility (`PRIVATE`) must be confirmed manually in GitHub repository settings.",
        "",
        "## 12. Overall Completion Percentage",
        "",
        f"- **Task Counts:** `{statuses.count('PASS')}/5 PASS`, `{statuses.count('PARTIALLY COMPLETED')}/5 PARTIALLY COMPLETED`, `{statuses.count('BLOCKED')}/5 BLOCKED`, `{statuses.count('FAIL')}/5 FAIL`",
        f"- **Weighted Completion Score:** **`{completion_pct}%`** (`PASS = 1.0`, `PARTIALLY COMPLETED = 0.5`, `BLOCKED/FAIL = 0.0` — intentionally below 100% because literal assignment scheme codes differed from live MFAPI metadata and Axis raw CSV preserves 1 upstream zero-NAV row).",
        "",
        "### Required Dependencies Check",
        "",
        "| Package | In `requirements.txt` | Import OK | Version |",
        "|---|---|---|---|",
    ])
    for pkg, info in pkg_results.items():
        lines.append(f"| `{pkg}` | `{info['in_requirements']}` | `{info['import_ok']}` | `{info['version']}` |")

    report_path = REPORTS_DIR / "final_verification_report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Console summary
    print(f"Task 1 (Structure & Git): {task1_status}")
    print(f"Task 2 (Dependencies):    {task2_status}")
    print(f"Task 3 (10 Original CSV): {task3_status} ({total_orig_rows:,} rows, {total_orig_cols} cols)")
    print(f"Task 4 (HDFC 125497/119018): {task4_status}")
    print(f"Task 5 (5 Key Funds):     {task5_status}")
    print(f"Overall Completion Score: {completion_pct}% ({statuses.count('PASS')}/5 PASS, {statuses.count('PARTIALLY COMPLETED')}/5 PARTIALLY COMPLETED)")
    print(f"Report written: {report_path}")
    print("=" * 70)


if __name__ == "__main__":
    main()
