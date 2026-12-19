import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

FILES = {
    "sbi_large_cap_nav.csv": (119598, "SBI"),
    "icici_large_cap_nav.csv": (120586, "ICICI"),
    "nippon_large_cap_nav.csv": (118632, "NIPPON"),
    "axis_large_cap_nav.csv": (120465, "AXIS"),
    "kotak_large_cap_nav.csv": (120152, "KOTAK"),
    "hdfc_top100_nav.csv": (119018, "HDFC")
}

overall = True
processed_ok = True

for filename, (expected_code, expected_house) in FILES.items():

    print("\n" + "=" * 60)
    print("FILE:", filename)

    path = DATA_DIR / filename

    if not path.exists():
        print("FAIL: File not found")
        overall = False
        continue

    df = pd.read_csv(path)

    required = [
        "date", "nav", "scheme_code",
        "scheme_name", "fund_house"
    ]

    if not all(col in df.columns for col in required):
        print("FAIL: Missing required columns")
        overall = False
        continue

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    scheme_name = str(df["scheme_name"].iloc[0])
    fund_house = str(df["fund_house"].iloc[0])

    checks = {
        "Records available": len(df) > 0,
        "Correct code": (
            df["scheme_code"].nunique() == 1
            and int(df["scheme_code"].iloc[0]) == expected_code
        ),
        "Fund house match": (
            df["fund_house"].nunique() == 1
            and expected_house in fund_house.upper()
        ),
        "Scheme name consistent": df["scheme_name"].nunique() == 1,
        "No missing values": df.isnull().sum().sum() == 0,
        "No duplicate rows": df.duplicated().sum() == 0,
        "No duplicate dates": df["date"].duplicated().sum() == 0,
        "Valid dates": df["date"].notna().all(),
        "Positive NAV": (df["nav"] > 0).all()
    }

    for name, passed in checks.items():
        print(name, ":", "PASS" if passed else "FAIL")

        if not passed:
            overall = False

    nonpos = df[df["nav"].isna() | (df["nav"] <= 0)]
    if not nonpos.empty:
        print("UPSTREAM ANOMALY DETAIL (preserved in raw CSV):")
        for _, row in nonpos.iterrows():
            day_name = row["date"].day_name() if pd.notna(row["date"]) else "Unknown"
            dt_str = str(row["date"].date()) if pd.notna(row["date"]) else str(row["date"])
            print(f"  date={dt_str} ({day_name}), nav={row['nav']}")

        clean_path = PROCESSED_DIR / filename.replace(".csv", "_clean.csv")
        if clean_path.exists():
            clean_df = pd.read_csv(clean_path)
            clean_df["date"] = pd.to_datetime(clean_df["date"], errors="coerce")
            clean_df["nav"] = pd.to_numeric(clean_df["nav"], errors="coerce")
            clean_valid = (
                len(clean_df) > 0
                and clean_df.isnull().sum().sum() == 0
                and clean_df.duplicated().sum() == 0
                and clean_df["date"].duplicated().sum() == 0
                and clean_df["date"].notna().all()
                and (clean_df["nav"] > 0).all()
            )
            print(f"Cleaned copy ({clean_path.name}, {len(clean_df)} rows):", "PASS" if clean_valid else "FAIL")
            if not clean_valid:
                processed_ok = False
        else:
            print(f"Cleaned copy ({clean_path.name}): MISSING")
            processed_ok = False

    print("Scheme:", scheme_name)
    print("Fund house:", fund_house)
    print("Records:", len(df))
    print("Date Range:", df["date"].min().date(), "to", df["date"].max().date())

print("\n" + "=" * 60)

if overall:
    print("ALL RAW STRUCTURAL CHECKS PASSED")
else:
    print("RAW CHECKS: SOME CHECKS FAILED (see upstream anomaly details above)")
    print("PROCESSED CLEANED CHECKS:", "PASS" if processed_ok else "FAIL")