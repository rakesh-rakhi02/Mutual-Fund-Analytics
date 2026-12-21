"""
Fund Master Dataset Exploration
Covers all 14 exploration tasks using Pandas without modifying the raw CSV.
"""

from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/raw")
matches = sorted(DATA_DIR.glob("*fund_master.csv"))

if not matches:
    raise FileNotFoundError("No *fund_master.csv file found in data/raw/")
if len(matches) > 1:
    raise ValueError(f"Expected 1 *fund_master.csv file, found {len(matches)}: {matches}")

DATA_FILE = matches[0]
df = pd.read_csv(DATA_FILE)

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 160)

print("=" * 80)
print("FUND MASTER EXPLORATION")
print("Dataset:", DATA_FILE)
print("=" * 80)

# 1. Dataset shape, columns, and data types
print("\n[1] SHAPE, COLUMNS, AND DATA TYPES")
print("-" * 80)
print("Shape:", df.shape)
print("\nColumns:")
print(list(df.columns))
print("\nData Types:")
print(df.dtypes)

# 2. Unique fund houses
print("\n[2] UNIQUE FUND HOUSES")
print("-" * 80)
fund_houses = sorted(df["fund_house"].dropna().unique().tolist())
print(f"Count: {len(fund_houses)}")
for fh in fund_houses:
    print(" -", fh)

# 3. Unique categories
print("\n[3] UNIQUE CATEGORIES")
print("-" * 80)
categories = sorted(df["category"].dropna().unique().tolist())
print(f"Count: {len(categories)}")
for cat in categories:
    print(" -", cat)

# 4. Unique sub-categories
print("\n[4] UNIQUE SUB-CATEGORIES")
print("-" * 80)
sub_categories = sorted(df["sub_category"].dropna().unique().tolist())
print(f"Count: {len(sub_categories)}")
for sub in sub_categories:
    print(" -", sub)

# 5. Unique risk categories
print("\n[5] UNIQUE RISK CATEGORIES")
print("-" * 80)
risk_categories = sorted(df["risk_category"].dropna().unique().tolist())
print(f"Count: {len(risk_categories)}")
for risk in risk_categories:
    print(" -", risk)

# 6. Number of schemes under each fund house
print("\n[6] NUMBER OF SCHEMES PER FUND HOUSE")
print("-" * 80)
fh_counts = df["fund_house"].value_counts().rename_axis("fund_house").reset_index(name="scheme_count")
print(fh_counts.to_string(index=False))

# 7. Number of schemes under each category
print("\n[7] NUMBER OF SCHEMES PER CATEGORY")
print("-" * 80)
cat_counts = df["category"].value_counts().rename_axis("category").reset_index(name="scheme_count")
print(cat_counts.to_string(index=False))

# 8. Number of schemes under each sub-category
print("\n[8] NUMBER OF SCHEMES PER SUB-CATEGORY")
print("-" * 80)
sub_counts = df["sub_category"].value_counts().rename_axis("sub_category").reset_index(name="scheme_count")
print(sub_counts.to_string(index=False))

# 9. Distribution of risk categories
print("\n[9] RISK CATEGORY DISTRIBUTION")
print("-" * 80)
risk_dist = (
    df["risk_category"]
    .value_counts()
    .rename_axis("risk_category")
    .reset_index(name="scheme_count")
)
risk_dist["share_pct"] = (risk_dist["scheme_count"] / len(df) * 100).round(2)
print(risk_dist.to_string(index=False))

# 10. AMFI scheme codes alongside scheme names and fund houses
print("\n[10] AMFI SCHEME CODES, SCHEME NAMES, AND FUND HOUSES")
print("-" * 80)
print(df[["amfi_code", "scheme_name", "fund_house"]].to_string(index=False))

# 11. Duplicate AMFI codes
print("\n[11] DUPLICATE AMFI CODES")
print("-" * 80)
dup_amfi = df[df.duplicated(subset=["amfi_code"], keep=False)]
print("Duplicate AMFI code rows:", len(dup_amfi))
print("Unique AMFI codes:", df["amfi_code"].nunique(), "/", len(df))
if not dup_amfi.empty:
    print(dup_amfi[["amfi_code", "scheme_name", "fund_house"]].to_string(index=False))

# 12. Missing values
print("\n[12] MISSING VALUES")
print("-" * 80)
missing = df.isnull().sum()
print(missing.to_string())
print("Total missing values:", int(missing.sum()))

# 13. Relationship between AMFI codes and scheme metadata
print("\n[13] RELATIONSHIP BETWEEN AMFI CODES AND SCHEME METADATA")
print("-" * 80)
print("Note: AMFI codes are opaque numeric identifiers, NOT semantic encodings.")
print("\nAMFI code min/max/span per Fund House:")
fh_ranges = (
    df.groupby("fund_house")["amfi_code"]
    .agg(count="count", min_code="min", max_code="max", span=lambda s: int(s.max() - s.min()))
    .sort_values("min_code")
)
print(fh_ranges.to_string())

print("\nAMFI code min/max per Category:")
print(df.groupby("category")["amfi_code"].agg(count="count", min_code="min", max_code="max").to_string())

print("\nAMFI code min/max per Plan:")
print(df.groupby("plan")["amfi_code"].agg(count="count", min_code="min", max_code="max").to_string())

print("\nAMFI code min/max per Risk Category:")
print(df.groupby("risk_category")["amfi_code"].agg(count="count", min_code="min", max_code="max").to_string())

# Verify whether sequential blocks exist inside fund_master.csv (synthetic pattern check)
print("\nConsecutive AMFI code differences within each Fund House (checks for placeholder clustering):")
for fh, grp in df.sort_values("amfi_code").groupby("fund_house"):
    codes = grp["amfi_code"].tolist()
    diffs = [codes[i + 1] - codes[i] for i in range(len(codes) - 1)]
    print(f"  {fh}: codes={codes} | diffs={diffs}")

print("\nRegular vs Direct plan pairs in fund_master.csv:")
print(df.groupby("plan").size().to_string())

print("\nSEBI Category Code -> Category / Sub-Category / Risk mapping in dataset:")
sebi_map = (
    df.groupby(["sebi_category_code", "category", "sub_category", "risk_category"])
    .size()
    .reset_index(name="scheme_count")
)
print(sebi_map.to_string(index=False))

# Check SEBI codes mapped to more than one sub_category
print("\nSEBI codes shared across multiple sub-categories:")
multi_sub = df.groupby("sebi_category_code")["sub_category"].unique()
for code, subs in multi_sub.items():
    if len(subs) > 1:
        print(f"  {code} -> {list(subs)}")

# 14. Difference between AMFI scheme codes and SEBI category codes
print("\n[14] AMFI SCHEME CODES vs. SEBI CATEGORY CODES")
print("-" * 80)
print(
    "- AMFI scheme code (amfi_code): Unique numeric identifier assigned to each individual "
    "scheme/plan/option (e.g., 119551, 119552). It acts as a primary key / lookup ID in feeds "
    "like MFAPI and does NOT reliably encode fund house, asset class, sub-category, plan, or risk."
)
print(
    "- SEBI category code (sebi_category_code): Structured classification code describing the "
    "regulatory fund category (e.g., EC01 = Equity Large Cap, EC02 = Mid Cap, EC03 = Small Cap, "
    "EI01 = Index/ETF, DC01 = Liquid Debt, DC02 = Gilt/Short Duration Debt). Many schemes across "
    "different AMCs share the same SEBI category code."
)
print(
    "- Critical dataset observation: Several codes in this fund_master.csv appear in consecutive "
    "numeric clusters (e.g., 120503..120507, 118632..118636, 120841..120844, 119092..119095, "
    "148567..148569, 149322..149324), explaining why they conflict with live MFAPI/AMFI mappings "
    "(e.g., 125497 is SBI Small Cap live on MFAPI, whereas fund_master.csv labels it HDFC Top 100 Direct)."
)

print("\n" + "=" * 80)
print("EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 80)
