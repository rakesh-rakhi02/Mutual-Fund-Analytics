
import requests
import pandas as pd
from pathlib import Path

# ==========================================
# API CONFIGURATION
# ==========================================

SCHEME_CODE = 119018

API_URL = f"https://api.mfapi.in/mf/{SCHEME_CODE}"

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "hdfc_top100_nav.csv"

print("=" * 60)
print("LIVE MUTUAL FUND NAV FETCH")
print("=" * 60)

try:

    # 1. Send GET request
    print("\nConnecting to MFAPI...")

    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()

    # 2. Parse JSON response
    json_data = response.json()

    # 3. Extract fund metadata
    metadata = json_data["meta"]

    fund_house = metadata["fund_house"]
    scheme_name = metadata["scheme_name"]
    scheme_code = metadata["scheme_code"]

    print("\nFUND DETAILS")
    print("-" * 40)

    print("Fund House:", fund_house)
    print("Scheme Name:", scheme_name)
    print("Scheme Code:", scheme_code)

    # 4. Validate fund identity
    scheme_name_upper = scheme_name.upper()

    if "HDFC" not in fund_house.upper():
        raise ValueError("Incorrect fund house returned!")

    if not (
        ("TOP 100" in scheme_name_upper or
         "LARGE CAP" in scheme_name_upper)
        and "DIRECT" in scheme_name_upper
        and "GROWTH" in scheme_name_upper
    ):
        raise ValueError("Incorrect mutual fund scheme returned!")

    # 5. Extract NAV records
    nav_data = json_data["data"]

    if not nav_data:
        raise ValueError("No NAV records returned by API!")

    # 6. Convert JSON into DataFrame
    df = pd.DataFrame(nav_data)

    # 7. Data type conversion
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df["date"] = pd.to_datetime(
        df["date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    # 8. Add fund information
    df["scheme_code"] = SCHEME_CODE
    df["scheme_name"] = scheme_name
    df["fund_house"] = fund_house

    # 9. Data quality checks
    print("\nDATA QUALITY CHECK")
    print("-" * 40)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:", df.duplicated().sum())

    # Remove invalid records
    df = df.dropna(subset=["date", "nav"])

    # 10. Save CSV file
    df.to_csv(OUTPUT_FILE, index=False)

    # 11. Display results
    print("\nNAV DATA SHAPE:")
    print(df.shape)

    print("\nDATA TYPES:")
    print(df.dtypes)

    print("\nFIRST FIVE RECORDS:")
    print(df.head())

    print("\nLATEST NAV RECORD:")
    print(df.iloc[0])

    print("\nDATE RANGE:")
    print(df["date"].min(), "to", df["date"].max())

    print("\nSAVED FILE:", OUTPUT_FILE)

    print("\n" + "=" * 60)
    print("NAV FETCH COMPLETED SUCCESSFULLY!")
    print("=" * 60)

except requests.exceptions.RequestException as error:

    print("\nAPI REQUEST ERROR:", error)

except (KeyError, ValueError, TypeError) as error:

    print("\nDATA PROCESSING ERROR:", error)