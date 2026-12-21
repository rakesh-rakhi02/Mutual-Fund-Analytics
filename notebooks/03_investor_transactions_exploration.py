"""
EDA 3 - Investor Transactions Exploration
Covers dataset overview, investor analysis, transaction analysis, time-based trends,
fund analysis, data-quality checks, and 7 Matplotlib/Seaborn charts.
Original raw CSV files are strictly read-only and never modified.
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
FIGURES_DIR = ROOT / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

matches = sorted(RAW_DIR.glob("*investor_transactions*.csv"))
if not matches:
    raise FileNotFoundError("No *investor_transactions*.csv file found in data/raw/")
TXN_FILE = matches[0]

FM_FILE = RAW_DIR / "1788499983024-b042c300-01_fund_master.csv"

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 3: INVESTOR TRANSACTIONS EXPLORATION")
print("Dataset:", TXN_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(TXN_FILE)
fund_master = pd.read_csv(FM_FILE)[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]]

# ------------------------------------------------------------------
# 1. DATASET OVERVIEW
# ------------------------------------------------------------------
print("\n[1] DATASET OVERVIEW")
print("-" * 85)
print("Shape:", df_raw.shape)
print("Columns:", list(df_raw.columns))
print("\nData Types:")
print(df_raw.dtypes)
print("\nFirst Five Records:")
print(df_raw.head(5).to_string())
print("\nLast Five Records:")
print(df_raw.tail(5).to_string())
print("\nMissing Values:")
print(df_raw.isnull().sum().to_string())
print("Total Missing Values:", int(df_raw.isnull().sum().sum()))
print("Exact Duplicate Rows:", int(df_raw.duplicated().sum()))

# Working copy for parsing & derived fields (raw CSV untouched)
df = df_raw.copy()
df["date_dt"] = pd.to_datetime(df["transaction_date"], errors="coerce")
df["amount_num"] = pd.to_numeric(df["amount_inr"], errors="coerce")
df["year_month"] = df["date_dt"].dt.to_period("M").astype(str)
df["year"] = df["date_dt"].dt.year

# Define Purchase vs Redemption explicitly from actual values
PURCHASE_TYPES = {"SIP", "Lumpsum"}
REDEMPTION_TYPES = {"Redemption"}
df["flow_group"] = np.where(
    df["transaction_type"].isin(PURCHASE_TYPES),
    "Purchase (SIP + Lumpsum)",
    np.where(df["transaction_type"].isin(REDEMPTION_TYPES), "Redemption", "Unexpected"),
)

# ------------------------------------------------------------------
# 2. INVESTOR ANALYSIS
# ------------------------------------------------------------------
print("\n[2] INVESTOR ANALYSIS")
print("-" * 85)
unique_investors = int(df["investor_id"].nunique())
print("Total unique investors:", unique_investors)

inv_summary = (
    df.groupby("investor_id")
    .agg(
        txn_count=("amount_num", "size"),
        total_amount_inr=("amount_num", "sum"),
        avg_txn_inr=("amount_num", "mean"),
    )
    .sort_values("total_amount_inr", ascending=False)
    .reset_index()
)
inv_summary["avg_txn_inr"] = inv_summary["avg_txn_inr"].round(2)

print(f"Average total value per investor (INR): {inv_summary['total_amount_inr'].mean():,.2f}")
print(f"Median total value per investor (INR):  {inv_summary['total_amount_inr'].median():,.2f}")
print(f"Average transactions per investor:      {inv_summary['txn_count'].mean():.2f}")
print(f"Median transactions per investor:       {inv_summary['txn_count'].median():.2f}")
print(f"Min / Max transactions per investor:    {inv_summary['txn_count'].min()} / {inv_summary['txn_count'].max()}")

print("\nDistribution of transaction counts per investor:")
print(inv_summary["txn_count"].describe().round(2).to_string())

print("\nTop 10 investors by total transaction value (INR):")
top10_inv = inv_summary.head(10).copy()
print(top10_inv.to_string(index=False))

# ------------------------------------------------------------------
# 3. TRANSACTION ANALYSIS
# ------------------------------------------------------------------
print("\n[3] TRANSACTION ANALYSIS")
print("-" * 85)
print("Total transactions:", len(df))
txn_type_stats = (
    df.groupby("transaction_type")
    .agg(
        count=("amount_num", "size"),
        total_inr=("amount_num", "sum"),
        mean_inr=("amount_num", "mean"),
        median_inr=("amount_num", "median"),
        min_inr=("amount_num", "min"),
        max_inr=("amount_num", "max"),
    )
    .sort_values("count", ascending=False)
    .reset_index()
)
txn_type_stats["share_pct"] = (txn_type_stats["count"] / len(df) * 100).round(2)
txn_type_stats["mean_inr"] = txn_type_stats["mean_inr"].round(2)
print(txn_type_stats.to_string(index=False))

total_purchase = float(df.loc[df["transaction_type"].isin(PURCHASE_TYPES), "amount_num"].sum())
total_redemption = float(df.loc[df["transaction_type"].isin(REDEMPTION_TYPES), "amount_num"].sum())
net_flow = total_purchase - total_redemption
print(f"\nTotal Purchase Amount (SIP + Lumpsum): INR {total_purchase:,.2f} (INR {total_purchase/1e7:,.2f} Cr)")
print(f"Total Redemption Amount:               INR {total_redemption:,.2f} (INR {total_redemption/1e7:,.2f} Cr)")
print(f"Net Flow (Purchase - Redemption):      INR {net_flow:,.2f} (INR {net_flow/1e7:,.2f} Cr)")
print(f"Overall Average Transaction Amount:    INR {df['amount_num'].mean():,.2f}")
print(f"Overall Median Transaction Amount:     INR {df['amount_num'].median():,.2f}")
print(f"Minimum Transaction Amount:            INR {df['amount_num'].min():,.2f}")
print(f"Maximum Transaction Amount:            INR {df['amount_num'].max():,.2f}")

# ------------------------------------------------------------------
# 4. TIME-BASED ANALYSIS
# ------------------------------------------------------------------
print("\n[4] TIME-BASED ANALYSIS")
print("-" * 85)
print(f"Date range: {df['date_dt'].min().date()} to {df['date_dt'].max().date()}")

monthly = (
    df.groupby("year_month")
    .agg(
        txn_count=("amount_num", "size"),
        total_amount_inr=("amount_num", "sum"),
        avg_amount_inr=("amount_num", "mean"),
    )
    .reset_index()
    .sort_values("year_month")
)
monthly["total_amount_cr"] = (monthly["total_amount_inr"] / 1e7).round(2)
monthly["avg_amount_inr"] = monthly["avg_amount_inr"].round(2)
print("\nMonthly Transactions:")
print(monthly[["year_month", "txn_count", "total_amount_inr", "total_amount_cr", "avg_amount_inr"]].to_string(index=False))

high_cnt_m = monthly.loc[monthly["txn_count"].idxmax()]
low_cnt_m = monthly.loc[monthly["txn_count"].idxmin()]
high_amt_m = monthly.loc[monthly["total_amount_inr"].idxmax()]
low_amt_m = monthly.loc[monthly["total_amount_inr"].idxmin()]

print(f"\nHighest transaction count month:  {high_cnt_m['year_month']} ({int(high_cnt_m['txn_count'])} txns)")
print(f"Lowest transaction count month:   {low_cnt_m['year_month']} ({int(low_cnt_m['txn_count'])} txns)")
print(f"Highest transaction amount month: {high_amt_m['year_month']} (INR {high_amt_m['total_amount_inr']:,.0f} / {high_amt_m['total_amount_cr']:.2f} Cr)")
print(f"Lowest transaction amount month:  {low_amt_m['year_month']} (INR {low_amt_m['total_amount_inr']:,.0f} / {low_amt_m['total_amount_cr']:.2f} Cr)")

yearly = (
    df.groupby("year")
    .agg(
        months_present=("year_month", "nunique"),
        txn_count=("amount_num", "size"),
        total_amount_inr=("amount_num", "sum"),
        avg_amount_inr=("amount_num", "mean"),
    )
    .reset_index()
)
yearly["total_amount_cr"] = (yearly["total_amount_inr"] / 1e7).round(2)
yearly["avg_amount_inr"] = yearly["avg_amount_inr"].round(2)
print("\nYearly Transaction Trends (Note: 2025 covers Jan–May partial year):")
print(yearly.to_string(index=False))

# ------------------------------------------------------------------
# 5. FUND ANALYSIS
# ------------------------------------------------------------------
print("\n[5] FUND ANALYSIS")
print("-" * 85)
txn_codes = set(int(x) for x in df["amfi_code"].unique())
fm_codes = set(int(x) for x in fund_master["amfi_code"].unique())
print("Unique schemes in transactions:", len(txn_codes))
print("Unmatched in fund_master:", sorted(txn_codes - fm_codes))
print("In fund_master but absent in transactions:", sorted(fm_codes - txn_codes))

df_merged = df.merge(fund_master, on="amfi_code", how="left")
scheme_agg = (
    df_merged.groupby(["amfi_code", "scheme_name", "fund_house"], dropna=False)
    .agg(
        txn_count=("amount_num", "size"),
        total_amount_inr=("amount_num", "sum"),
        purchase_inr=("amount_num", lambda s: s[df_merged.loc[s.index, "flow_group"] == "Purchase (SIP + Lumpsum)"].sum()),
        redemption_inr=("amount_num", lambda s: s[df_merged.loc[s.index, "flow_group"] == "Redemption"].sum()),
    )
    .reset_index()
)
scheme_agg["net_flow_inr"] = scheme_agg["purchase_inr"] - scheme_agg["redemption_inr"]
scheme_agg["total_amount_cr"] = (scheme_agg["total_amount_inr"] / 1e7).round(2)

print("\nTop 10 Most Frequently Transacted Schemes:")
print(
    scheme_agg.sort_values("txn_count", ascending=False)[["amfi_code", "scheme_name", "fund_house", "txn_count", "total_amount_cr"]]
    .head(10)
    .to_string(index=False)
)

top10_schemes = scheme_agg.sort_values("total_amount_inr", ascending=False).head(10).copy()
print("\nTop 10 Schemes by Total Transaction Value:")
print(
    top10_schemes[["amfi_code", "scheme_name", "txn_count", "total_amount_cr", "purchase_inr", "redemption_inr", "net_flow_inr"]]
    .to_string(index=False)
)

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
invalid_amounts = df[df["amount_num"].isna() | (df["amount_num"] <= 0)]
invalid_dates = df[df["date_dt"].isna()]
expected_types = {"SIP", "Lumpsum", "Redemption"}
unexpected_types = df[~df["transaction_type"].isin(expected_types)]

# Natural duplicate transaction candidates (same investor, date, scheme, type, amount)
natural_dups = df[df.duplicated(subset=["investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr"], keep=False)]

# Suspiciously large transactions: 3xIQR overall + per transaction_type
q1, q3 = df["amount_num"].quantile([0.25, 0.75])
iqr = q3 - q1
upper_fence = q3 + 3 * iqr
large_overall = df[df["amount_num"] > upper_fence]
p99 = df["amount_num"].quantile(0.99)
large_p99 = df[df["amount_num"] >= p99]

print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Near-duplicate rows (same investor+date+scheme+type+amount):", len(natural_dups))
print("Invalid / non-positive amounts (<= 0 or NaN):", len(invalid_amounts))
print("Invalid / unparseable dates:", len(invalid_dates))
print("Unexpected transaction types:", len(unexpected_types))
print(f"Overall 3xIQR upper fence: INR {upper_fence:,.2f} (Q1={q1:,.2f}, Q3={q3:,.2f})")
print(f"Rows above overall 3xIQR fence: {len(large_overall)} ({len(large_overall)/len(df)*100:.2f}%)")
print(f"99th percentile amount: INR {p99:,.2f} | Rows >= P99: {len(large_p99)}")

print("\nPer-transaction-type 3xIQR outlier counts (important: SIP vs Lumpsum/Redemption scales differ):")
for ttype, grp in df.groupby("transaction_type"):
    gq1, gq3 = grp["amount_num"].quantile([0.25, 0.75])
    giqr = gq3 - gq1
    g_upper = gq3 + 3 * giqr
    g_out = grp[grp["amount_num"] > g_upper]
    print(f"  {ttype:10s}: Q1={gq1:10,.2f} | Q3={gq3:10,.2f} | 3xIQR fence={g_upper:11,.2f} | outliers={len(g_out)}")

# Additional domain-level quality checks
pending_kyc = df[df["kyc_status"] == "Pending"]
print(f"\nTransactions with KYC status = 'Pending': {len(pending_kyc)} ({len(pending_kyc)/len(df)*100:.2f}%) | total INR {pending_kyc['amount_num'].sum():,.0f}")
print("  Pending KYC breakdown by transaction_type:", pending_kyc["transaction_type"].value_counts().to_dict())

# Check demographic consistency per investor_id
demo_cols = ["state", "city", "city_tier", "age_group", "gender"]
inconsistent_inv = {}
for col in demo_cols:
    n_bad = int((df.groupby("investor_id")[col].nunique() > 1).sum())
    inconsistent_inv[col] = n_bad
print("\nInvestors with multiple distinct demographic values across rows:", inconsistent_inv)

# Check city-state sample anomalies (e.g., Noida listed under Delhi)
noida_states = df.loc[df["city"] == "Noida", "state"].value_counts().to_dict()
if noida_states:
    print("Geographic check - 'Noida' mapped to states:", noida_states)

# Top 5 largest single transactions
print("\nTop 5 Largest Single Transactions:")
print(
    df_merged.sort_values("amount_num", ascending=False)[
        ["investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr", "kyc_status", "payment_mode"]
    ]
    .head(5)
    .to_string(index=False)
)

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (7 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 7 CHARTS IN reports/figures/")
print("-" * 85)

# 1. transaction_type_distribution.png
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
order = txn_type_stats["transaction_type"].tolist()
sns.barplot(data=txn_type_stats, x="transaction_type", y="count", order=order, hue="transaction_type", legend=False, ax=axes[0])
axes[0].set_title("Transaction Count by Type", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Transaction Type")
axes[0].set_ylabel("Number of Transactions")
for i, row in txn_type_stats.iterrows():
    axes[0].text(i, row["count"] + 250, f"{int(row['count']):,}\n({row['share_pct']:.1f}%)", ha="center", va="bottom", fontsize=9)
axes[0].set_ylim(0, txn_type_stats["count"].max() * 1.18)

txn_type_stats["total_cr"] = txn_type_stats["total_inr"] / 1e7
sns.barplot(data=txn_type_stats, x="transaction_type", y="total_cr", order=order, hue="transaction_type", legend=False, ax=axes[1])
axes[1].set_title("Total Transaction Value by Type (INR Crore)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Transaction Type")
axes[1].set_ylabel("Total Value (INR Crore)")
for i, row in txn_type_stats.iterrows():
    axes[1].text(i, row["total_cr"] + 3, f"₹{row['total_cr']:,.1f} Cr", ha="center", va="bottom", fontsize=9)
axes[1].set_ylim(0, txn_type_stats["total_cr"].max() * 1.15)
fig.tight_layout()
p1 = FIGURES_DIR / "transaction_type_distribution.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. monthly_transaction_trend.png
fig, ax = plt.subplots(figsize=(12, 5.5))
ax.plot(monthly["year_month"], monthly["txn_count"], marker="o", linewidth=2, color="#4c72b0")
ax.set_title("Monthly Transaction Count Trend (Jan 2024 – May 2025)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Transaction Count")
ax.tick_params(axis="x", rotation=45)
for _, r in monthly.iterrows():
    ax.annotate(f"{int(r['txn_count'])}", (r["year_month"], r["txn_count"]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
fig.tight_layout()
p2 = FIGURES_DIR / "monthly_transaction_trend.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. monthly_transaction_amount.png
fig, ax = plt.subplots(figsize=(12, 5.5))
bars = ax.bar(monthly["year_month"], monthly["total_amount_cr"], color="#55a868")
ax.set_title("Monthly Transaction Value (INR Crore, Jan 2024 – May 2025)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Total Transaction Value (INR Crore)")
ax.tick_params(axis="x", rotation=45)
for bar, val in zip(bars, monthly["total_amount_cr"]):
    ax.text(bar.get_x() + bar.get_width() / 2, val + 0.4, f"{val:.1f}", ha="center", va="bottom", fontsize=8)
ax.set_ylim(0, monthly["total_amount_cr"].max() * 1.16)
fig.tight_layout()
p3 = FIGURES_DIR / "monthly_transaction_amount.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. top_10_investors.png
fig, ax = plt.subplots(figsize=(11, 6))
t10i = top10_inv.sort_values("total_amount_inr", ascending=True).copy()
t10i["value_lakh"] = t10i["total_amount_inr"] / 1e5
ax.barh(t10i["investor_id"], t10i["value_lakh"], color="#4c72b0")
ax.set_title("Top 10 Investors by Total Transaction Value (INR Lakh)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Transaction Value (INR Lakh)")
ax.set_ylabel("Investor ID")
for i, (_, r) in enumerate(t10i.iterrows()):
    ax.text(r["value_lakh"] + 0.3, i, f"₹{r['value_lakh']:.2f} L ({int(r['txn_count'])} txns)", va="center", fontsize=8.5)
ax.set_xlim(0, t10i["value_lakh"].max() * 1.25)
fig.tight_layout()
p4 = FIGURES_DIR / "top_10_investors.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. top_10_schemes.png
fig, ax = plt.subplots(figsize=(12, 6.5))
t10s = top10_schemes.sort_values("total_amount_inr", ascending=True).copy()
t10s["label"] = t10s.apply(lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:38]}", axis=1)
ax.barh(t10s["label"], t10s["total_amount_cr"], color="#c44e52")
ax.set_title("Top 10 Schemes by Total Transaction Value (INR Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Transaction Value (INR Crore)")
ax.set_ylabel("Scheme (amfi_code | scheme_name)")
for i, (_, r) in enumerate(t10s.iterrows()):
    ax.text(r["total_amount_cr"] + 0.2, i, f"₹{r['total_amount_cr']:.2f} Cr ({int(r['txn_count'])} txns)", va="center", fontsize=8.5)
ax.set_xlim(0, t10s["total_amount_cr"].max() * 1.25)
fig.tight_layout()
p5 = FIGURES_DIR / "top_10_schemes.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

# 6. purchase_vs_redemption.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
flow_monthly = df.groupby(["year_month", "flow_group"])["amount_num"].sum().unstack(fill_value=0) / 1e7
flow_monthly.plot(kind="bar", ax=axes[0], color=["#55a868", "#dd8452"])
axes[0].set_title("Monthly Purchase vs Redemption (INR Crore)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Amount (INR Crore)")
axes[0].tick_params(axis="x", rotation=45)
axes[0].legend(fontsize=8)

top_pvr = top10_schemes.sort_values("total_amount_inr", ascending=True).copy()
y_pos = np.arange(len(top_pvr))
labels = [f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:26]}" for _, r in top_pvr.iterrows()]
axes[1].barh(y_pos - 0.18, top_pvr["purchase_inr"] / 1e7, height=0.35, label="Purchase (SIP + Lumpsum)", color="#55a868")
axes[1].barh(y_pos + 0.18, top_pvr["redemption_inr"] / 1e7, height=0.35, label="Redemption", color="#dd8452")
axes[1].set_yticks(y_pos)
axes[1].set_yticklabels(labels, fontsize=8)
axes[1].set_title("Top 10 Schemes: Purchase vs Redemption", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Amount (INR Crore)")
axes[1].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=True)
fig.tight_layout()
p6 = FIGURES_DIR / "purchase_vs_redemption.png"
fig.savefig(p6, dpi=150)
plt.close(fig)
print("Saved:", p6)

# 7. transaction_amount_distribution.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(df["amount_num"], bins=50, log_scale=True, ax=axes[0], color="#4c72b0")
axes[0].set_title("Transaction Amount Distribution (Log Scale, INR)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Amount (INR, log scale)")
axes[0].set_ylabel("Frequency")
axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))

sns.boxplot(data=df, x="transaction_type", y="amount_num", hue="transaction_type", legend=False, ax=axes[1])
axes[1].set_yscale("log")
axes[1].set_title("Amount Distribution by Transaction Type (Log Scale)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Transaction Type")
axes[1].set_ylabel("Amount (INR, log scale)")
axes[1].yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
fig.tight_layout()
p7 = FIGURES_DIR / "transaction_amount_distribution.png"
fig.savefig(p7, dpi=150)
plt.close(fig)
print("Saved:", p7)

print("\n" + "=" * 85)
print("EDA 3: INVESTOR TRANSACTIONS EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
