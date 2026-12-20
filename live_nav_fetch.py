
import requests
import pandas as pd
from pathlib import Path

# ==========================================
# API CONFIGURATION
# ==========================================

ASSIGNMENT_SCHEME_CODE = 125497
SCHEME_CODE = 119018  # Verified HDFC Large Cap (formerly HDFC Top 100, renamed Jan 1, 2025)
EXPECTED_ISIN = "INF179K01YV8"

API_URL = f"https://api.mfapi.in/mf/{SCHEME_CODE}"

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "hdfc_top100_nav.csv"

print("=" * 60)
print("LIVE MUTUAL FUND NAV FETCH (HDFC)")
print("=" * 60)

# 0. Check original assignment endpoint (never save mismatched scheme as HDFC)
print(f"\nChecking assignment-provided code {ASSIGNMENT_SCHEME_CODE}...")
try:
    check_resp = requests.get(f"https://api.mfapi.in/mf/{ASSIGNMENT_SCHEME_CODE}", timeout=30)
    check_resp.raise_for_status()
    check_json = check_resp.json()
    check_meta = check_json.get("meta") if isinstance(check_json, dict) else None
    if not isinstance(check_meta, dict):
        print("WARNING: Assignment code response missing valid metadata.")
    else:
        print("  Returned Fund House:", check_meta.get("fund_house"))
        print("  Returned Scheme Name:", check_meta.get("scheme_name"))
        print("  Returned Category:", check_meta.get("scheme_category"))
        if "HDFC" not in str(check_meta.get("fund_house", "")).upper():
            print(f"  NOTE: Code {ASSIGNMENT_SCHEME_CODE} is NOT HDFC — refusing to label it as HDFC.")
            print(f"  Proceeding with verified HDFC alternative code {SCHEME_CODE} (ISIN {EXPECTED_ISIN}).")
except requests.exceptions.RequestException as err:
    print(f"  WARNING: Could not verify assignment code {ASSIGNMENT_SCHEME_CODE}: {err}")
except ValueError as err:
    print(f"  WARNING: Invalid JSON from assignment code {ASSIGNMENT_SCHEME_CODE}: {err}")

try:

    # 1. Send GET request
    print(f"\nConnecting to MFAPI for verified HDFC code {SCHEME_CODE}...")

    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()

    # 2. Parse JSON response
    try:
        json_data = response.json()
    except ValueError as json_err:
        raise ValueError(f"Invalid JSON returned by MFAPI: {json_err}") from json_err

    if not isinstance(json_data, dict) or "meta" not in json_data or "data" not in json_data:
        raise ValueError("Missing required 'meta' or 'data' keys in MFAPI response!")

    # 3. Extract fund metadata
    metadata = json_data["meta"]
    if not isinstance(metadata, dict):
        raise ValueError("Invalid 'meta' object in MFAPI response!")

    for required_key in ("fund_house", "scheme_name", "scheme_code"):
        if not metadata.get(required_key):
            raise ValueError(f"Missing required metadata field: {required_key}")

    fund_house = metadata["fund_house"]
    scheme_name = metadata["scheme_name"]
    scheme_code = metadata["scheme_code"]
    scheme_category = metadata.get("scheme_category", "")
    isin_growth = metadata.get("isin_growth")

    print("\nFUND DETAILS")
    print("-" * 40)

    print("Fund House:", fund_house)
    print("Scheme Name:", scheme_name)
    print("Scheme Code:", scheme_code)
    print("Scheme Category:", scheme_category)
    print("ISIN (Growth):", isin_growth)

    # 4. Validate fund identity strictly
    scheme_name_upper = scheme_name.upper()
    category_upper = scheme_category.upper()

    if int(scheme_code) != SCHEME_CODE:
        raise ValueError(f"Returned scheme code {scheme_code} does not match expected {SCHEME_CODE}!")

    if "HDFC" not in fund_house.upper():
        raise ValueError("Incorrect fund house returned!")

    if "LARGE CAP" not in category_upper or "LARGE & MID" in category_upper:
        raise ValueError(f"Unexpected scheme category returned: {scheme_category}")

    if not (
        ("TOP 100" in scheme_name_upper or
         "LARGE CAP" in scheme_name_upper)
        and "LARGE & MID" not in scheme_name_upper
        and "DIRECT" in scheme_name_upper
        and "GROWTH" in scheme_name_upper
    ):
        raise ValueError("Incorrect mutual fund scheme returned!")

    if isin_growth != EXPECTED_ISIN:
        raise ValueError(f"Unexpected ISIN returned: {isin_growth} (expected {EXPECTED_ISIN})")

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
    print("Duplicate Dates:", df["date"].duplicated().sum())
    print("Non-Positive NAV Rows:", (df["nav"] <= 0).sum())

    if (df["nav"] <= 0).any():
        print("WARNING: Non-positive NAV record(s) detected and preserved in raw CSV.")

    # Remove invalid records only if unparseable, logging count transparently
    before_count = len(df)
    df = df.dropna(subset=["date", "nav"])
    dropped_unparseable = before_count - len(df)
    if dropped_unparseable:
        print(f"WARNING: Dropped {dropped_unparseable} row(s) with unparseable date/NAV.")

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