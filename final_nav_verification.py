import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")

FILES = {
    "sbi_large_cap_nav.csv": 119598,
    "icici_large_cap_nav.csv": 120586,
    "nippon_large_cap_nav.csv": 118632,
    "axis_large_cap_nav.csv": 120465,
    "kotak_large_cap_nav.csv": 120152,
    "hdfc_top100_nav.csv": 119018
}

overall = True

for filename, expected_code in FILES.items():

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

    checks = {
        "Records available": len(df) > 0,
        "Correct code": (
            df["scheme_code"].nunique() == 1
            and int(df["scheme_code"].iloc[0]) == expected_code
        ),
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

    print("Scheme:", df["scheme_name"].iloc[0])
    print("Fund house:", df["fund_house"].iloc[0])
    print("Records:", len(df))

print("\n" + "=" * 60)

if overall:
    print("ALL STRUCTURAL CHECKS PASSED")
else:
    print("SOME CHECKS FAILED")