import pandas as pd
from pathlib import Path

# Step 1: Define the raw data folder
data_folder = Path("data/raw")

# Step 2: Explicit list of the 10 original assignment datasets
# (Excludes live MFAPI NAV files such as *_nav.csv)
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

csv_files = [data_folder / name for name in ORIGINAL_DATASETS]
missing_files = [f.name for f in csv_files if not f.exists()]
all_csv_files = list(data_folder.glob("*.csv"))
excluded_files = sorted(f.name for f in all_csv_files if f.name not in ORIGINAL_DATASETS)

print("=" * 60)
print("MUTUAL FUND DATA INGESTION (ORIGINAL 10 DATASETS)")
print("=" * 60)

print("Original assignment datasets configured:", len(ORIGINAL_DATASETS))
print("Total CSV files present in data/raw/:", len(all_csv_files))
print("Excluded non-original CSV files (e.g., live MFAPI NAVs):", len(excluded_files))
for name in excluded_files:
    print("  - excluded:", name)

if missing_files:
    print("WARNING: Missing expected dataset(s):", missing_files)

# Step 3: Load, inspect, and flag anomalies for each original dataset
datasets = {}
total_rows = 0
total_cols = 0

for file in csv_files:

    print("\n")
    print("=" * 60)
    print("DATASET:", file.name)
    print("=" * 60)

    if not file.exists():
        print("ERROR: File not found")
        continue

    try:
        # Load CSV without altering data
        df = pd.read_csv(file)

        # Store dataset
        datasets[file.stem] = df
        total_rows += len(df)
        total_cols += len(df.columns)

        # Print shape
        print("\nSHAPE:")
        print(df.shape)

        # Print column names
        print("\nCOLUMNS:")
        print(list(df.columns))

        # Print data types
        print("\nDATA TYPES:")
        print(df.dtypes)

        # Print first five rows
        print("\nFIRST FIVE ROWS:")
        print(df.head())

        # Check missing values
        print("\nMISSING VALUES:")
        print(df.isnull().sum())

        # Check duplicate rows
        dup_count = int(df.duplicated().sum())
        print("\nDUPLICATE ROWS:")
        print(dup_count)

        # Check completely empty columns
        empty_cols = df.columns[df.isnull().all()].tolist()
        print("\nEMPTY COLUMNS:")
        print(empty_cols)

        # Data-quality anomalies
        print("\nDATA-QUALITY ANOMALIES:")
        anomalies = []

        if dup_count > 0:
            anomalies.append(f"{dup_count} duplicate row(s) detected")

        if empty_cols:
            anomalies.append(f"Completely empty column(s): {empty_cols}")

        # Flag missing values with context
        for col, n_miss in df.isnull().sum().items():
            if n_miss > 0:
                if "monthly_sip_inflows" in file.name and col == "yoy_growth_pct":
                    missing_months = df.loc[df[col].isna(), "month"].tolist()
                    anomalies.append(
                        f"{col}: {n_miss} missing value(s) in {missing_months[0]}..{missing_months[-1]} "
                        "(expected: first 12 months lack prior-year baseline; NOT filled)"
                    )
                else:
                    anomalies.append(f"{col}: {n_miss} missing value(s)")

        # Check string-typed date/month columns
        date_like_cols = [c for c in df.columns if "date" in c.lower() or "month" in c.lower()]
        for col in date_like_cols:
            if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object:
                anomalies.append(f"{col}: stored as string/object (convert to datetime during preprocessing)")

        # Check non-positive values in positive-only metric columns
        positive_hints = ("nav", "aum", "price", "value", "folio", "amount", "close", "index")
        for col in df.select_dtypes(include="number").columns:
            if any(h in col.lower() for h in positive_hints) and "growth" not in col.lower() and "return" not in col.lower() and "change" not in col.lower():
                nonpos_count = int((df[col] <= 0).sum())
                if nonpos_count > 0:
                    anomalies.append(f"{col}: {nonpos_count} zero/negative value(s)")

        # Dataset-specific outlier check on monthly_sip_inflows
        if "monthly_sip_inflows" in file.name and "new_sip_accounts_lakh" in df.columns:
            q1 = df["new_sip_accounts_lakh"].quantile(0.25)
            q3 = df["new_sip_accounts_lakh"].quantile(0.75)
            iqr = q3 - q1
            outliers = df[df["new_sip_accounts_lakh"] > q3 + 3 * iqr]
            for _, row in outliers.iterrows():
                anomalies.append(
                    f"new_sip_accounts_lakh extreme outlier: {row['month']} = {row['new_sip_accounts_lakh']} "
                    f"(typical IQR: {q1:.2f}–{q3:.2f})"
                )

        if anomalies:
            for item in anomalies:
                print("  -", item)
        else:
            print("  - None detected")

    except Exception as e:
        print("ERROR:", e)

print("\n")
print("=" * 60)
print("DATA INGESTION SUMMARY")
print("=" * 60)
print("Datasets loaded:", len(datasets), "/ 10")
print("Total rows:", total_rows)
print("Total columns:", total_cols)
print("DATA INGESTION COMPLETED")
print("=" * 60)
