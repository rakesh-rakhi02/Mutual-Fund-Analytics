import time
import requests
import pandas as pd
from pathlib import Path

# ==========================================
# SCHEME CONFIGURATION (Verified Large Cap Direct-Growth codes)
# ==========================================

SCHEMES = {
    119018: {
        "name": "HDFC Large Cap",
        "house": "HDFC",
        "filename": "hdfc_top100_nav.csv",
    },
    119598: {
        "name": "SBI Large Cap",
        "house": "SBI",
        "filename": "sbi_large_cap_nav.csv",
    },
    120586: {
        "name": "ICICI Prudential Large Cap",
        "house": "ICICI",
        "filename": "icici_large_cap_nav.csv",
    },
    118632: {
        "name": "Nippon India Large Cap",
        "house": "NIPPON",
        "filename": "nippon_large_cap_nav.csv",
    },
    120465: {
        "name": "Axis Large Cap",
        "house": "AXIS",
        "filename": "axis_large_cap_nav.csv",
    },
    120152: {
        "name": "Kotak Large Cap",
        "house": "KOTAK",
        "filename": "kotak_large_cap_nav.csv",
    },
}

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://api.mfapi.in/mf/"

# ==========================================
# NAV FETCH FUNCTION
# ==========================================

def fetch_nav(scheme_code, config):

    expected_name = config["name"]
    expected_house = config["house"]
    filename = config["filename"]

    print("\n" + "=" * 65)
    print("FETCHING:", expected_name)
    print("SCHEME CODE:", scheme_code)
    print("=" * 65)

    try:

        # 1. API GET request
        url = f"{BASE_URL}{scheme_code}"

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # 2. Parse JSON
        json_data = response.json()

        # 3. Extract metadata
        metadata = json_data["meta"]

        fund_house = metadata["fund_house"]
        scheme_name = metadata["scheme_name"]

        print("Fund House:", fund_house)
        print("Scheme Name:", scheme_name)

        # 4. Validate scheme identity
        actual_name = scheme_name.upper()

        if expected_house.upper() not in fund_house.upper():
            print("WARNING: Fund house mismatch.")
            print("Expected fund house containing:", expected_house)
            print("Actual:", fund_house)
            return False

        if (
            "LARGE CAP" not in actual_name
            or "LARGE & MID" in actual_name
            or "DIRECT" not in actual_name
            or "GROWTH" not in actual_name
        ):
            print("WARNING: Scheme name does not match expected Large Cap Direct Growth fund.")
            print("Expected:", expected_name)
            print("Actual:", scheme_name)
            return False

        # 5. Extract NAV data
        nav_data = json_data["data"]

        if not nav_data:
            print("No NAV records available.")
            return False

        # 6. Convert to DataFrame
        df = pd.DataFrame(nav_data)

        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        # 7. Add scheme information
        df["scheme_code"] = scheme_code
        df["scheme_name"] = scheme_name
        df["fund_house"] = fund_house

        # 8. Data quality checks (preserve raw API data verbatim)
        missing_values = df.isnull().sum().sum()
        duplicates = df.duplicated().sum()

        # 9. Save raw CSV verbatim (never alter or drop upstream records in data/raw/)
        output_file = OUTPUT_DIR / filename

        df.to_csv(output_file, index=False)

        # 10. Detect non-positive NAVs and emit cleaned copy to data/processed/ if needed
        invalid_nav_rows = df[df["nav"].isna() | (df["nav"] <= 0)]
        if not invalid_nav_rows.empty:
            print(f"\nWARNING: {len(invalid_nav_rows)} NON-POSITIVE/INVALID NAV RECORD(S) PRESERVED IN RAW CSV:")
            for _, row in invalid_nav_rows.iterrows():
                day_name = row["date"].day_name() if pd.notna(row["date"]) else "Unknown"
                print(f"  date={row['date'].date() if pd.notna(row['date']) else row['date']} ({day_name}), nav={row['nav']}")

            clean_df = df.dropna(subset=["date", "nav"])
            clean_df = clean_df[clean_df["nav"] > 0]
            clean_file = PROCESSED_DIR / filename.replace(".csv", "_clean.csv")
            clean_df.to_csv(clean_file, index=False)
            print(f"CLEANED COPY SAVED (nav > 0 only): {clean_file} ({len(clean_df)} rows)")

        # 10. Display results
        print("\nDATA SHAPE:", df.shape)

        print("\nFIRST FIVE RECORDS:")
        print(df.head())

        print("\nMissing Values:", missing_values)
        print("Duplicate Rows:", duplicates)

        print("\nDATE RANGE:")
        print(df["date"].min(), "to", df["date"].max())

        print("\nCSV SAVED:", output_file)

        print("\nSTATUS: SUCCESS")

        return True

    except requests.exceptions.RequestException as error:

        print("API ERROR:", error)
        return False

    except (KeyError, ValueError, TypeError) as error:

        print("DATA ERROR:", error)
        return False


# ==========================================
# MAIN PROGRAM
# ==========================================

print("\nMULTIPLE MUTUAL FUND NAV FETCHING")

successful = 0
failed = 0

for code, config in SCHEMES.items():

    result = fetch_nav(code, config)

    if result:
        successful += 1
    else:
        failed += 1

    # Be considerate to the public API
    time.sleep(1)

# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 65)
print("NAV FETCHING SUMMARY")
print("=" * 65)

print("Total Schemes:", len(SCHEMES))
print("Successful:", successful)
print("Failed / Identity Mismatch:", failed)

print("\nNAV FETCHING PROCESS COMPLETED")