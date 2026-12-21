"""
EDA 9 - Category Inflows Exploration
Uses actual columns from category_inflows CSV (strictly read-only).
Note: Only 12 months (2024-04..2025-03) exist, so YoY growth has no prior-year baseline.
Generates 5 Matplotlib/Seaborn charts in reports/figures/.
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
FIGURES_DIR = ROOT / "reports" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

matches = sorted(RAW_DIR.glob("*category_inflows*.csv"))
if not matches:
    raise FileNotFoundError("No *category_inflows*.csv file found in data/raw/")
CAT_FILE = matches[0]

pd.set_option("display.max_rows", 160)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 9: CATEGORY INFLOWS EXPLORATION")
print("Dataset:", CAT_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(CAT_FILE)

# ------------------------------------------------------------------
# 1. DATASET OVERVIEW
# ------------------------------------------------------------------
print("\n[1] DATASET OVERVIEW")
print("-" * 85)
print("Shape:", df_raw.shape)
print("Columns:", list(df_raw.columns))
print("\nData Types:")
print(df_raw.dtypes)
print("\nMissing Values:")
print(df_raw.isnull().sum().to_string())
print("Total Missing Values:", int(df_raw.isnull().sum().sum()))
print("Exact Duplicate Rows:", int(df_raw.duplicated().sum()))

df = df_raw.copy()
df["month_dt"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
df = df.sort_values(["category", "month_dt"]).reset_index(drop=True)

categories = sorted(df["category"].unique().tolist())
print(f"\nUnique categories ({len(categories)}):", categories)
print(f"Date coverage: {df['month'].min()} to {df['month'].max()} ({df['month'].nunique()} unique months)")
full_months = pd.period_range(df["month_dt"].min(), df["month_dt"].max(), freq="M")
missing_months = sorted(set(full_months.astype(str)) - set(df["month"].astype(str)))
print("Missing calendar months:", missing_months)

# ------------------------------------------------------------------
# 2. CATEGORY-WISE INFLOW ANALYSIS
# ------------------------------------------------------------------
print("\n[2] CATEGORY-WISE INFLOW ANALYSIS (net_inflow_crore)")
print("-" * 85)
grand_total = float(df["net_inflow_crore"].sum())
cat_summary = (
    df.groupby("category")
    .agg(
        months=("net_inflow_crore", "size"),
        total_cr=("net_inflow_crore", "sum"),
        mean_cr=("net_inflow_crore", "mean"),
        median_cr=("net_inflow_crore", "median"),
        min_cr=("net_inflow_crore", "min"),
        max_cr=("net_inflow_crore", "max"),
    )
    .sort_values("total_cr", ascending=False)
    .reset_index()
)
cat_summary["share_pct"] = (cat_summary["total_cr"] / grand_total * 100.0).round(2)
cat_summary["rank"] = np.arange(1, len(cat_summary) + 1)
for col in ["total_cr", "mean_cr", "median_cr", "min_cr", "max_cr"]:
    cat_summary[col] = cat_summary[col].round(2)

print(f"Grand Total Net Inflows (FY 2024-25, 12 months): INR {grand_total:,.2f} Cr (INR {grand_total/1e5:.2f} Lakh Cr)")
print(cat_summary[["rank", "category", "months", "total_cr", "share_pct", "mean_cr", "median_cr", "min_cr", "max_cr"]].to_string(index=False))

print(f"\nHighest inflow category: {cat_summary.iloc[0]['category']} (INR {cat_summary.iloc[0]['total_cr']:,.2f} Cr, {cat_summary.iloc[0]['share_pct']:.2f}%)")
print(f"Lowest inflow category:  {cat_summary.iloc[-1]['category']} (INR {cat_summary.iloc[-1]['total_cr']:,.2f} Cr, {cat_summary.iloc[-1]['share_pct']:.2f}%)")

# ------------------------------------------------------------------
# 3. TIME-SERIES ANALYSIS
# ------------------------------------------------------------------
print("\n[3] TIME-SERIES ANALYSIS")
print("-" * 85)
monthly_total = df.groupby("month")["net_inflow_crore"].sum().sort_index()
print("Monthly total net inflows across all 12 categories (INR Cr):")
print(monthly_total.round(2).to_string())
print(f"\nHighest total month: {monthly_total.idxmax()} (INR {monthly_total.max():,.2f} Cr)")
print(f"Lowest  total month: {monthly_total.idxmin()} (INR {monthly_total.min():,.2f} Cr)")

print("\nHighest and lowest inflow months per category:")
ext_rows = []
for cat in categories:
    sub = df[df["category"] == cat].sort_values("month_dt")
    hi = sub.loc[sub["net_inflow_crore"].idxmax()]
    lo = sub.loc[sub["net_inflow_crore"].idxmin()]
    start_val = float(sub["net_inflow_crore"].iloc[0])
    end_val = float(sub["net_inflow_crore"].iloc[-1])
    pct_span = (end_val / start_val - 1.0) * 100.0
    slope = float(np.polyfit(np.arange(len(sub)), sub["net_inflow_crore"], 1)[0])
    ext_rows.append({
        "category": cat,
        "high_month": hi["month"],
        "high_cr": round(float(hi["net_inflow_crore"]), 1),
        "low_month": lo["month"],
        "low_cr": round(float(lo["net_inflow_crore"]), 1),
        "first_to_last_pct": round(pct_span, 2),
        "trend_slope_cr_mo": round(slope, 2),
    })
ext_df = pd.DataFrame(ext_rows).sort_values("first_to_last_pct", ascending=False)
print(ext_df.to_string(index=False))

# ------------------------------------------------------------------
# 4. GROWTH ANALYSIS (MoM SEPARATELY PER CATEGORY; YoY NOT AVAILABLE)
# ------------------------------------------------------------------
print("\n[4] GROWTH ANALYSIS (MoM PER CATEGORY; YoY UNAVAILABLE)")
print("-" * 85)
df["mom_growth_pct"] = df.groupby("category")["net_inflow_crore"].pct_change() * 100.0
df["yoy_growth_pct"] = df.groupby("category")["net_inflow_crore"].pct_change(periods=12) * 100.0
print("YoY growth valid rows:", int(df["yoy_growth_pct"].notna().sum()), "/ 144")
print("  REASON: Dataset covers exactly 12 months (2024-04..2025-03); no prior-year baseline exists.")

print("\nLargest MoM Increases (Top 5):")
print(df.nlargest(5, "mom_growth_pct")[["month", "category", "net_inflow_crore", "mom_growth_pct"]].round(2).to_string(index=False))

print("\nLargest MoM Decreases (Bottom 5):")
print(df.nsmallest(5, "mom_growth_pct")[["month", "category", "net_inflow_crore", "mom_growth_pct"]].round(2).to_string(index=False))

print("\nAverage MoM Growth (%) by Category:")
avg_mom = df.groupby("category")["mom_growth_pct"].mean().sort_values(ascending=False).round(2)
print(avg_mom.to_string())

# ------------------------------------------------------------------
# 5. MARKET COMPOSITION (EXPLICIT SEBI-STYLE GROUPING ASSUMPTION)
# ------------------------------------------------------------------
print("\n[5] MARKET COMPOSITION")
print("-" * 85)
print("NOTE: Broad asset-class column is NOT in the CSV. Standard SEBI grouping is applied for context:")
sebi_group_map = {
    "Large Cap": "Equity",
    "Mid Cap": "Equity",
    "Small Cap": "Equity",
    "Flexi Cap": "Equity",
    "Large & Mid Cap": "Equity",
    "ELSS": "Equity",
    "Value/Contra": "Equity",
    "Sectoral/Thematic": "Equity",
    "Liquid": "Debt",
    "Short Duration": "Debt",
    "Gilt": "Debt",
    "Hybrid": "Hybrid",
}
unmapped = sorted(set(categories) - set(sebi_group_map.keys()))
print("Unmapped categories:", unmapped)
df["broad_group_derived"] = df["category"].map(sebi_group_map)
broad_summary = (
    df.groupby("broad_group_derived")
    .agg(categories=("category", "nunique"), total_cr=("net_inflow_crore", "sum"))
    .sort_values("total_cr", ascending=False)
    .reset_index()
)
broad_summary["share_pct"] = (broad_summary["total_cr"] / grand_total * 100.0).round(2)
broad_summary["total_cr"] = broad_summary["total_cr"].round(2)
print(broad_summary.to_string(index=False))

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
dup_cat_month = df[df.duplicated(subset=["category", "month"], keep=False)]
neg_inflows = df[df["net_inflow_crore"] < 0]
zero_inflows = df[df["net_inflow_crore"] == 0]
bad_dates = df[df["month_dt"].isna()]
big_mom = df[df["mom_growth_pct"].abs() > 25]

print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate (category, month) rows:", len(dup_cat_month))
print("Negative net inflow rows (outflows):", len(neg_inflows))
print("Zero net inflow rows:", len(zero_inflows))
print("Invalid / unparseable dates:", len(bad_dates))
print(f"Large MoM swings (|MoM| > 25%): {len(big_mom)}")
if not big_mom.empty:
    print(big_mom[["month", "category", "net_inflow_crore", "mom_growth_pct"]].round(2).to_string(index=False))

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (5 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 5 CHARTS IN reports/figures/")
print("-" * 85)

# 1. category_inflow_trends.png (Split Liquid vs Other 11 so Liquid doesn't squash all equity lines!)
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8))
non_liq = [c for c in cat_summary["category"].tolist() if c != "Liquid"]
for cat in non_liq:
    sub = df[df["category"] == cat].sort_values("month_dt")
    axes[0].plot(sub["month_dt"], sub["net_inflow_crore"], marker="o", markersize=3.5, linewidth=1.4, label=cat)
axes[0].set_title("Monthly Net Inflows – 11 Non-Liquid Categories (INR Cr)", fontsize=11.5, fontweight="bold")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Net Inflow (INR Crore)")
axes[0].tick_params(axis="x", rotation=35)
axes[0].legend(fontsize=7.2, loc="upper left", ncol=2, frameon=True)

liq_sub = df[df["category"] == "Liquid"].sort_values("month_dt")
axes[1].plot(liq_sub["month_dt"], liq_sub["net_inflow_crore"], marker="o", markersize=5, linewidth=2.2, color="#c44e52", label="Liquid")
axes[1].set_title("Monthly Net Inflows – Liquid Category (INR Cr)\n(Separate scale: ~10x larger than equity flows)", fontsize=11.5, fontweight="bold")
axes[1].set_xlabel("Month")
axes[1].set_ylabel("Net Inflow (INR Crore)")
axes[1].tick_params(axis="x", rotation=35)
axes[1].legend(fontsize=9)
fig.tight_layout()
p1 = FIGURES_DIR / "category_inflow_trends.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. category_inflow_comparison.png
fig, ax = plt.subplots(figsize=(11.5, 6.2))
cs_plot = cat_summary.sort_values("total_cr", ascending=True)
ax.barh(cs_plot["category"], cs_plot["total_cr"], color="#4c72b0")
ax.set_title("Total Net Inflows by Category (FY 2024–25, INR Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Net Inflow (INR Crore)")
ax.set_ylabel("Category")
for i, (_, r) in enumerate(cs_plot.iterrows()):
    ax.text(r["total_cr"] + 4000, i, f"₹{r['total_cr']:,.0f} Cr ({r['share_pct']:.1f}%)", va="center", fontsize=8.3)
ax.set_xlim(0, cs_plot["total_cr"].max() * 1.28)
fig.tight_layout()
p2 = FIGURES_DIR / "category_inflow_comparison.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. category_market_share.png
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))
ms_plot = cat_summary.sort_values("share_pct", ascending=True)
axes[0].barh(ms_plot["category"], ms_plot["share_pct"], color="#8172b3")
axes[0].set_title("Category Share of Total Net Inflows (%)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Share (%)")
for i, (_, r) in enumerate(ms_plot.iterrows()):
    axes[0].text(r["share_pct"] + 0.4, i, f"{r['share_pct']:.1f}%", va="center", fontsize=8)
axes[0].set_xlim(0, ms_plot["share_pct"].max() * 1.18)

colors_bg = ["#dd8452", "#4c72b0", "#55a868"]
axes[1].bar(broad_summary["broad_group_derived"], broad_summary["share_pct"], color=colors_bg[: len(broad_summary)])
axes[1].set_title("Derived SEBI Broad-Group Share (%)\n(Analytical grouping; not a CSV column)", fontsize=11.5, fontweight="bold")
axes[1].set_ylabel("Share of Total Net Inflows (%)")
axes[1].set_ylim(0, broad_summary["share_pct"].max() * 1.22)
for i, (_, r) in enumerate(broad_summary.iterrows()):
    axes[1].text(i, r["share_pct"] + 1.0, f"{r['share_pct']:.1f}%\n(₹{r['total_cr']:,.0f} Cr)", ha="center", fontsize=8.5)
fig.tight_layout()
p3 = FIGURES_DIR / "category_market_share.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. category_growth_comparison.png
fig, ax = plt.subplots(figsize=(11.5, 6))
ext_plot = ext_df.sort_values("first_to_last_pct", ascending=True)
colors_g = ["#55a868" if v >= 0 else "#c44e52" for v in ext_plot["first_to_last_pct"]]
ax.barh(ext_plot["category"], ext_plot["first_to_last_pct"], color=colors_g)
ax.axvline(0, color="gray", linewidth=0.9)
ax.set_title("Net Inflow Change from 2024-04 to 2025-03 by Category (%)", fontsize=12.5, fontweight="bold")
ax.set_xlabel("% Change (2024-04 vs 2025-03)")
ax.set_ylabel("Category")
for i, (_, r) in enumerate(ext_plot.iterrows()):
    val = r["first_to_last_pct"]
    ha = "left" if val >= 0 else "right"
    offset = 1.0 if val >= 0 else -1.0
    ax.text(val + offset, i, f"{val:+.1f}%", va="center", ha=ha, fontsize=8.5)
xmin = min(ext_plot["first_to_last_pct"].min() * 1.25, -5)
xmax = max(ext_plot["first_to_last_pct"].max() * 1.22, 5)
ax.set_xlim(xmin, xmax)
fig.tight_layout()
p4 = FIGURES_DIR / "category_growth_comparison.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. category_inflow_heatmap.png
pivot = df.pivot(index="category", columns="month", values="net_inflow_crore")
pivot = pivot.loc[cat_summary["category"].tolist()]
fig, ax = plt.subplots(figsize=(13.5, 6.5))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.4, annot_kws={"size": 7.5}, ax=ax)
ax.set_title("Monthly Net Inflow Heatmap by Category (INR Crore, FY 2024–25)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Category")
ax.tick_params(axis="x", rotation=35)
fig.tight_layout()
p5 = FIGURES_DIR / "category_inflow_heatmap.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

print("\n" + "=" * 85)
print("EDA 9: CATEGORY INFLOWS EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
