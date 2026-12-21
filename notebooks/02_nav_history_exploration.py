"""
NAV History Dataset Exploration
Covers all 14 analytical checks and generates 4 Matplotlib/Seaborn charts.
Original raw CSV files are strictly read-only and never modified.
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")  # Non-interactive backend for clean script execution
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
NAV_FILE = ROOT / "data" / "raw" / "1788499983331-4389156d-02_nav_history.csv"
FUND_MASTER_FILE = ROOT / "data" / "raw" / "1788499983024-b042c300-01_fund_master.csv"
FIGURES_DIR = ROOT / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("NAV HISTORY DATASET EXPLORATION")
print("Dataset:", NAV_FILE)
print("=" * 85)

# Load raw datasets read-only
nav_raw = pd.read_csv(NAV_FILE)
fund_master = pd.read_csv(FUND_MASTER_FILE)

# 1. Shape, columns, and data types
print("\n[1] SHAPE, COLUMNS, AND DATA TYPES (RAW)")
print("-" * 85)
print("Shape:", nav_raw.shape)
print("Columns:", list(nav_raw.columns))
print("\nData Types:")
print(nav_raw.dtypes)

# 11. Convert date column to datetime & NAV to numeric on a working copy
nav = nav_raw.copy()
nav["date_dt"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav_num"] = pd.to_numeric(nav["nav"], errors="coerce")

print("\n[11] DATETIME CONVERSION CHECK (ON WORKING COPY)")
print("-" * 85)
print("Invalid/unparseable dates:", int(nav["date_dt"].isna().sum()))
print("Invalid/non-numeric NAVs:", int(nav["nav_num"].isna().sum()))
print("date_dt dtype:", nav["date_dt"].dtype)

# 2. Count unique AMFI scheme codes
print("\n[2] UNIQUE AMFI SCHEME CODES")
print("-" * 85)
unique_nav_codes = sorted(nav["amfi_code"].unique().tolist())
print("Unique AMFI codes in nav_history:", len(unique_nav_codes))
print("Codes:", unique_nav_codes)

# 3. Count NAV records per scheme
print("\n[3] NAV RECORDS PER SCHEME")
print("-" * 85)
records_per_scheme = (
    nav.groupby("amfi_code")
    .agg(
        record_count=("nav_num", "size"),
        first_date=("date_dt", "min"),
        last_date=("date_dt", "max"),
    )
    .reset_index()
    .sort_values(["record_count", "amfi_code"], ascending=[True, True])
)
print(records_per_scheme.to_string(index=False))

# 4. Earliest and latest NAV dates
print("\n[4] EARLIEST AND LATEST NAV DATES (OVERALL)")
print("-" * 85)
print("Earliest date:", nav["date_dt"].min().date())
print("Latest date:", nav["date_dt"].max().date())
print("Total unique calendar dates:", int(nav["date_dt"].nunique()))
weekend_rows = nav[nav["date_dt"].dt.day_of_week >= 5]
print("Weekend records (Sat/Sun):", len(weekend_rows))

# 5. Missing values
print("\n[5] MISSING VALUES (RAW)")
print("-" * 85)
missing = nav_raw.isnull().sum()
print(missing.to_string())
print("Total missing values:", int(missing.sum()))

# 6. Duplicate rows
print("\n[6] DUPLICATE ROWS (RAW)")
print("-" * 85)
dup_rows = int(nav_raw.duplicated().sum())
print("Exact duplicate rows:", dup_rows)

# 7. Duplicate dates within each scheme
print("\n[7] DUPLICATE DATES WITHIN EACH SCHEME")
print("-" * 85)
dup_scheme_dates = nav[nav.duplicated(subset=["amfi_code", "date_dt"], keep=False)]
print("Duplicate (amfi_code, date) rows:", len(dup_scheme_dates))
if not dup_scheme_dates.empty:
    print(dup_scheme_dates.head(20).to_string(index=False))

# 8. Minimum, maximum, average, and median NAV
print("\n[8] OVERALL NAV SUMMARY STATISTICS")
print("-" * 85)
print(f"Minimum NAV: {nav['nav_num'].min():.4f}")
print(f"Maximum NAV: {nav['nav_num'].max():.4f}")
print(f"Average NAV: {nav['nav_num'].mean():.4f}")
print(f"Median  NAV: {nav['nav_num'].median():.4f}")
print(f"Std Dev NAV: {nav['nav_num'].std():.4f}")

print("\nPer-scheme NAV statistics:")
scheme_stats = (
    nav.groupby("amfi_code")["nav_num"]
    .agg(min_nav="min", max_nav="max", mean_nav="mean", median_nav="median")
    .round(4)
    .reset_index()
)
print(scheme_stats.to_string(index=False))

# 12. Invalid or non-positive NAV values
print("\n[12] INVALID OR NON-POSITIVE NAV VALUES")
print("-" * 85)
invalid_nav = nav[nav["nav_num"].isna() | (nav["nav_num"] <= 0)]
print("Invalid/non-positive NAV rows:", len(invalid_nav))
if not invalid_nav.empty:
    print(invalid_nav[["amfi_code", "date", "nav"]].head(20).to_string(index=False))

# 13 & 14. Merge with Fund Master and find unmatched codes
print("\n[13] MERGE WITH FUND MASTER (LEFT JOIN ON amfi_code)")
print("-" * 85)
fm_subset = fund_master[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]]
merged = nav.merge(fm_subset, on="amfi_code", how="left", indicator=True)
print("Merged shape:", merged.shape)
print("Match counts:")
print(merged["_merge"].value_counts().to_string())

print("\n[14] UNMATCHED AMFI CODES BETWEEN DATASETS")
print("-" * 85)
nav_codes_set = {int(x) for x in nav["amfi_code"].unique()}
fm_codes_set = {int(x) for x in fund_master["amfi_code"].unique()}
only_in_nav = sorted(nav_codes_set - fm_codes_set)
only_in_fm = sorted(fm_codes_set - nav_codes_set)
matched_codes = sorted(nav_codes_set & fm_codes_set)

print(f"Matched AMFI codes ({len(matched_codes)}):", matched_codes)
print(f"Only in nav_history ({len(only_in_nav)}):", only_in_nav)
print(f"Only in fund_master ({len(only_in_fm)}):", only_in_fm)
if only_in_fm:
    print("\nSchemes in fund_master missing from nav_history:")
    print(fund_master[fund_master["amfi_code"].isin(only_in_fm)][["amfi_code", "fund_house", "scheme_name"]].to_string(index=False))

# 9. Schemes with highest and lowest NAV values (with Fund Master labels)
print("\n[9] SCHEMES WITH HIGHEST AND LOWEST NAV VALUES")
print("-" * 85)
stats_named = scheme_stats.merge(fm_subset, on="amfi_code", how="left")
stats_named = stats_named.merge(records_per_scheme[["amfi_code", "record_count", "first_date", "last_date"]], on="amfi_code", how="left")

highest_row = nav.loc[nav["nav_num"].idxmax()]
lowest_row = nav.loc[nav["nav_num"].idxmin()]

highest_meta = fm_subset[fm_subset["amfi_code"] == highest_row["amfi_code"]]
lowest_meta = fm_subset[fm_subset["amfi_code"] == lowest_row["amfi_code"]]

print(
    f"Highest single NAV: {highest_row['nav_num']:.4f} | code={int(highest_row['amfi_code'])} | "
    f"date={highest_row['date_dt'].date()} | "
    f"scheme={highest_meta['scheme_name'].iloc[0] if not highest_meta.empty else 'UNMATCHED'}"
)
print(
    f"Lowest single NAV:  {lowest_row['nav_num']:.4f} | code={int(lowest_row['amfi_code'])} | "
    f"date={lowest_row['date_dt'].date()} | "
    f"scheme={lowest_meta['scheme_name'].iloc[0] if not lowest_meta.empty else 'UNMATCHED'}"
)

print("\nTop 5 schemes by max NAV:")
print(stats_named.sort_values("max_nav", ascending=False)[["amfi_code", "fund_house", "scheme_name", "max_nav", "min_nav", "mean_nav"]].head(5).to_string(index=False))

print("\nBottom 5 schemes by min NAV:")
print(stats_named.sort_values("min_nav", ascending=True)[["amfi_code", "fund_house", "scheme_name", "min_nav", "max_nav", "mean_nav"]].head(5).to_string(index=False))

# 10. Schemes with incomplete historical records
print("\n[10] SCHEMES WITH INCOMPLETE HISTORICAL RECORDS")
print("-" * 85)
max_records = int(records_per_scheme["record_count"].max())
total_unique_dates = int(nav["date_dt"].nunique())
print(f"Max records for any single scheme: {max_records}")
print(f"Total unique dates across dataset: {total_unique_dates}")

incomplete = stats_named[stats_named["record_count"] < max_records].sort_values("record_count")
print(f"Schemes with fewer than {max_records} records: {len(incomplete)}")
if not incomplete.empty:
    print(incomplete[["amfi_code", "fund_house", "scheme_name", "record_count", "first_date", "last_date"]].to_string(index=False))
else:
    print("All schemes have identical record count:", max_records)

# Check if all schemes span the exact same min/max dates
unique_spans = records_per_scheme[["first_date", "last_date", "record_count"]].drop_duplicates()
print("\nDistinct (first_date, last_date, record_count) profiles:")
print(unique_spans.to_string(index=False))

# Note on mapping caveat
print("\n[MAPPING CAVEAT]")
print("-" * 85)
print(
    "WARNING: AMFI codes in this assignment dataset come from fund_master.csv's internal "
    "synthetic/placeholder numbering (many consecutive +1 clusters). Do NOT assume they "
    "match live MFAPI/AMFI scheme codes without metadata verification."
)

# =====================================================================
# VISUALIZATIONS (SAVED TO reports/figures/)
# =====================================================================
print("\n[CHARTS] GENERATING FIGURES IN reports/figures/")
print("-" * 85)

# Chart 1: NAV History Over Time (selected diverse schemes for readability)
# Pick up to 6 matched Equity/Debt schemes spanning key AMCs
selected_candidates = [119551, 125497, 120503, 118632, 119092, 120841]
selected_codes = [c for c in selected_candidates if c in nav_codes_set]
if len(selected_codes) < 4:
    selected_codes = sorted(nav_codes_set)[:6]

fig, ax = plt.subplots(figsize=(12, 6))
for code in selected_codes:
    sub = merged[merged["amfi_code"] == code].sort_values("date_dt")
    label_name = sub["scheme_name"].dropna().iloc[0] if sub["scheme_name"].notna().any() else str(code)
    ax.plot(sub["date_dt"], sub["nav_num"], linewidth=1.6, label=f"{code}: {label_name}")

ax.set_title("NAV History Over Time – Selected Key Schemes (Raw NAV, INR)", fontsize=13, fontweight="bold")
ax.set_xlabel("Date")
ax.set_ylabel("NAV (INR)")
ax.legend(fontsize=8, loc="upper left", frameon=True)
fig.tight_layout()
fig1_path = FIGURES_DIR / "nav_history_over_time.png"
fig.savefig(fig1_path, dpi=150)
plt.close(fig)
print("Saved:", fig1_path)

# Chart 2: Number of NAV Records per Scheme
rec_named = records_per_scheme.merge(fm_subset[["amfi_code", "scheme_name"]], on="amfi_code", how="left")
rec_named["label"] = rec_named.apply(
    lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:38]}" if pd.notna(r["scheme_name"]) else f"{int(r['amfi_code'])} | UNMATCHED",
    axis=1,
)
rec_plot = rec_named.sort_values("record_count", ascending=True)

fig, ax = plt.subplots(figsize=(12, max(6, len(rec_plot) * 0.28)))
colors = ["#4c72b0" if c == max_records else "#dd8452" for c in rec_plot["record_count"]]
ax.barh(rec_plot["label"], rec_plot["record_count"], color=colors)
ax.set_title("Number of NAV Records per Scheme (amfi_code | scheme_name)", fontsize=13, fontweight="bold")
ax.set_xlabel("Record Count")
ax.set_ylabel("Scheme")
ax.axvline(max_records, color="#2f4f4f", linestyle="--", linewidth=1, label=f"Max = {max_records}")
ax.legend(loc="lower right")
fig.tight_layout()
fig2_path = FIGURES_DIR / "nav_records_per_scheme.png"
fig.savefig(fig2_path, dpi=150)
plt.close(fig)
print("Saved:", fig2_path)

# Chart 3: NAV Distribution (Histogram + Boxplot)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(nav["nav_num"].dropna(), bins=50, kde=True, ax=axes[0], color="#4c72b0")
axes[0].set_title("Overall NAV Distribution (INR)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("NAV (INR)")
axes[0].set_ylabel("Frequency")

merged_valid = merged.dropna(subset=["nav_num"]).copy()
merged_valid["cat_label"] = merged_valid["category"].fillna("Unmatched")
sns.boxplot(data=merged_valid, x="cat_label", y="nav_num", ax=axes[1], hue="cat_label", legend=False)
axes[1].set_title("NAV Distribution by Fund Category", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Category (from fund_master)")
axes[1].set_ylabel("NAV (INR)")
fig.tight_layout()
fig3_path = FIGURES_DIR / "nav_distribution.png"
fig.savefig(fig3_path, dpi=150)
plt.close(fig)
print("Saved:", fig3_path)

# Chart 4: Indexed Comparison of Selected Key Schemes (Base = 100 on common start date)
fig, ax = plt.subplots(figsize=(12, 6))
common_dates = None
series_map = {}
for code in selected_codes:
    sub = merged[merged["amfi_code"] == code].sort_values("date_dt").dropna(subset=["date_dt", "nav_num"])
    s = sub.set_index("date_dt")["nav_num"]
    series_map[code] = (s, sub["scheme_name"].dropna().iloc[0] if sub["scheme_name"].notna().any() else str(code))
    common_dates = s.index if common_dates is None else common_dates.intersection(s.index)

if common_dates is not None and len(common_dates) > 0:
    base_date = common_dates.min()
    for code, (s, label_name) in series_map.items():
        base_val = s.loc[base_date]
        if base_val > 0:
            rebased = (s.loc[common_dates] / base_val) * 100.0
            ax.plot(common_dates, rebased, linewidth=1.6, label=f"{code}: {label_name}")
    ax.axhline(100, color="gray", linestyle="--", linewidth=0.9)
    ax.set_title(f"Indexed NAV Comparison – Selected Schemes (Base = 100 on {base_date.date()})", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Indexed NAV (Base = 100)")
    ax.legend(fontsize=8, loc="upper left", frameon=True)
else:
    ax.text(0.5, 0.5, "No overlapping dates across selected schemes", ha="center", va="center")

fig.tight_layout()
fig4_path = FIGURES_DIR / "selected_schemes_comparison.png"
fig.savefig(fig4_path, dpi=150)
plt.close(fig)
print("Saved:", fig4_path)

print("\n" + "=" * 85)
print("NAV HISTORY EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
