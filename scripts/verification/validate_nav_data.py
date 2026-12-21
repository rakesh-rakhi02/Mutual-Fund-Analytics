import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw")

FILES = [
    "sbi_large_cap_nav.csv",
    "icici_large_cap_nav.csv",
    "nippon_large_cap_nav.csv",
    "axis_large_cap_nav.csv",
    "kotak_large_cap_nav.csv",
    "hdfc_top100_nav.csv"
]

for filename in FILES:

    path = DATA_DIR / filename

    print("\n" + "=" * 60)
    print("FILE:", filename)

    if not path.exists():
        print("STATUS: FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print("Shape:", df.shape)
    print("Columns:", list(df.columns))
    print("Missing Values:", df.isnull().sum().sum())
    print("Duplicate Rows:", df.duplicated().sum())

    if "nav" in df.columns:
        df["nav"] = pd.to_numeric(
            df["nav"], errors="coerce"
        )

        print("Invalid NAV:", df["nav"].isnull().sum())
        print("Zero/Negative NAV:", (df["nav"] <= 0).sum())

    if "date" in df.columns:
        df["date"] = pd.to_datetime(
            df["date"], errors="coerce"
        )

        print("Invalid Dates:", df["date"].isnull().sum())
        print("Date Range:",
              df["date"].min(),
              "to",
              df["date"].max())

    print("\nFirst 5 Records:")
    print(df.head())

    print("\nSTATUS: VALIDATION COMPLETED")