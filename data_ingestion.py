import pandas as pd
from pathlib import Path

# Step 1: Define the raw data folder
data_folder = Path("data/raw")

# Step 2: Find all CSV files
csv_files = list(data_folder.glob("*.csv"))

print("=" * 60)
print("MUTUAL FUND DATA INGESTION")
print("=" * 60)

print("Total CSV files found:", len(csv_files))

# Step 3: Check whether 10 files exist
if len(csv_files) != 10:
    print("WARNING: Expected 10 CSV files!")

# Step 4: Load and inspect every CSV
datasets = {}

for file in csv_files:

    print("\n")
    print("=" * 60)
    print("DATASET:", file.name)
    print("=" * 60)

    try:
        # Load CSV
        df = pd.read_csv(file)

        # Store dataset
        datasets[file.stem] = df

        # Print shape
        print("\nSHAPE:")
        print(df.shape)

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
        print("\nDUPLICATE ROWS:")
        print(df.duplicated().sum())

        # Check completely empty columns
        print("\nEMPTY COLUMNS:")
        print(df.columns[df.isnull().all()].tolist())

    except Exception as e:
        print("ERROR:", e)

print("\n")
print("=" * 60)
print("DATA INGESTION COMPLETED")
print("=" * 60)
