"""
EDA 4 - Portfolio Holdings Exploration
Uses actual scheme-level equity holdings columns (no investor_id exists in this CSV).
Original raw CSV files are strictly read-only and never modified.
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

matches = sorted(RAW_DIR.glob("*portfolio_holdings*.csv"))
if not matches:
    raise FileNotFoundError("No *portfolio_holdings*.csv file found in data/raw/")
HOLDINGS_FILE = matches[0]
FM_FILE = RAW_DIR / "1788499983024-b042c300-01_fund_master.csv"

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 4: PORTFOLIO HOLDINGS EXPLORATION")
print("Dataset:", HOLDINGS_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(HOLDINGS_FILE)
fund_master = pd.read_csv(FM_FILE)[
    ["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan", "risk_category"]
]

# ------------------------------------------------------------------
# 1. DATASET OVERVIEW
# ------------------------------------------------------------------
print("\n[1] DATASET OVERVIEW")
print("-" * 85)
print("Shape:", df_raw.shape)
print("Columns:", list(df_raw.columns))
print("\nData Types:")
print(df_raw.dtypes)
print("\nFirst Five Rows:")
print(df_raw.head(5).to_string())
print("\nMissing Values:")
print(df_raw.isnull().sum().to_string())
print("Total Missing Values:", int(df_raw.isnull().sum().sum()))
print("Exact Duplicate Rows:", int(df_raw.duplicated().sum()))

has_investor_col = any("investor" in c.lower() for c in df_raw.columns)
print("Contains investor_id column?:", has_investor_col)
if not has_investor_col:
    print(
        "  NOTE: This CSV contains SCHEME-LEVEL stock holdings (not investor-level holdings).\n"
        "  Investor-level metrics cannot be computed directly; scheme-level concentration is analyzed instead."
    )
print("Unique mutual fund schemes (amfi_code):", int(df_raw["amfi_code"].nunique()))
print("Unique stocks (stock_symbol):", int(df_raw["stock_symbol"].nunique()))
print("Unique sectors:", int(df_raw["sector"].nunique()))
print("Portfolio snapshot date(s):", sorted(df_raw["portfolio_date"].unique().tolist()))

# Working copy & join with fund_master
df = df_raw.copy()
df["portfolio_date_dt"] = pd.to_datetime(df["portfolio_date"], errors="coerce")
merged = df.merge(fund_master, on="amfi_code", how="left")

# ------------------------------------------------------------------
# 2. PORTFOLIO VALUE ANALYSIS (HOLDING-LEVEL & SCHEME-LEVEL)
# ------------------------------------------------------------------
print("\n[2] PORTFOLIO VALUE ANALYSIS")
print("-" * 85)
total_mv = float(df["market_value_cr"].sum())
print(f"Total Portfolio Market Value (all holdings): INR {total_mv:,.2f} Cr")
print(f"Holding-level Mean / Median (INR Cr):        {df['market_value_cr'].mean():,.2f} / {df['market_value_cr'].median():,.2f}")
print(f"Holding-level Min / Max (INR Cr):            {df['market_value_cr'].min():,.2f} / {df['market_value_cr'].max():,.2f}")
print(f"Holding-level Std Dev (INR Cr):              {df['market_value_cr'].std():,.2f}")

scheme_summary = (
    merged.groupby(["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "risk_category"], dropna=False)
    .agg(
        holdings_count=("stock_symbol", "size"),
        total_mv_cr=("market_value_cr", "sum"),
        total_weight_pct=("weight_pct", "sum"),
        max_stock_weight=("weight_pct", "max"),
        top3_weight=("weight_pct", lambda s: s.nlargest(3).sum()),
        hhi_weight=("weight_pct", lambda s: (s ** 2).sum()),  # sum of squared % weights (max=10000)
    )
    .reset_index()
    .sort_values("total_mv_cr", ascending=False)
)
scheme_summary["total_mv_cr"] = scheme_summary["total_mv_cr"].round(2)
scheme_summary["total_weight_pct"] = scheme_summary["total_weight_pct"].round(2)
scheme_summary["top3_weight"] = scheme_summary["top3_weight"].round(2)
scheme_summary["hhi_weight"] = scheme_summary["hhi_weight"].round(1)

print(f"\nScheme-level Total Portfolio Value – Mean / Median (INR Cr): {scheme_summary['total_mv_cr'].mean():,.2f} / {scheme_summary['total_mv_cr'].median():,.2f}")
print(f"Scheme-level Total Portfolio Value – Min / Max (INR Cr):     {scheme_summary['total_mv_cr'].min():,.2f} / {scheme_summary['total_mv_cr'].max():,.2f}")
print("\nDistribution of holdings count per scheme:")
print(scheme_summary["holdings_count"].describe().round(2).to_string())

print("\nSmallest and Largest Single Stock Holdings (INR Cr):")
print(df.nsmallest(3, "market_value_cr")[["amfi_code", "stock_symbol", "sector", "weight_pct", "market_value_cr"]].to_string(index=False))
print(df.nlargest(3, "market_value_cr")[["amfi_code", "stock_symbol", "sector", "weight_pct", "market_value_cr"]].to_string(index=False))

# ------------------------------------------------------------------
# 3. FUND, FUND HOUSE, CATEGORY & EQUITY VS DEBT ANALYSIS
# ------------------------------------------------------------------
print("\n[3] FUND, FUND HOUSE & CATEGORY ANALYSIS")
print("-" * 85)
print("\nTop 10 Schemes by Total Portfolio Value (INR Cr):")
top10_schemes = scheme_summary.head(10).copy()
print(top10_schemes[["amfi_code", "scheme_name", "fund_house", "sub_category", "holdings_count", "total_mv_cr"]].to_string(index=False))

fh_dist = (
    merged.groupby("fund_house", dropna=False)
    .agg(schemes=("amfi_code", "nunique"), holdings=("stock_symbol", "size"), total_mv_cr=("market_value_cr", "sum"))
    .sort_values("total_mv_cr", ascending=False)
    .reset_index()
)
fh_dist["share_pct"] = (fh_dist["total_mv_cr"] / total_mv * 100).round(2)
fh_dist["total_mv_cr"] = fh_dist["total_mv_cr"].round(2)
print("\nFund-House-Wise Portfolio Distribution:")
print(fh_dist.to_string(index=False))

cat_dist = (
    merged.groupby("category", dropna=False)
    .agg(schemes=("amfi_code", "nunique"), holdings=("stock_symbol", "size"), total_mv_cr=("market_value_cr", "sum"))
    .sort_values("total_mv_cr", ascending=False)
    .reset_index()
)
cat_dist["share_pct"] = (cat_dist["total_mv_cr"] / total_mv * 100).round(2)
cat_dist["total_mv_cr"] = cat_dist["total_mv_cr"].round(2)
print("\nCategory-Wise Portfolio Distribution (Holdings File):")
print(cat_dist.to_string(index=False))

# Equity vs Debt comparison (include schemes in fund_master absent from holdings)
fm_cat_counts = fund_master["category"].value_counts().to_dict()
holdings_cat_counts = merged.drop_duplicates("amfi_code")["category"].value_counts().to_dict()
print("\nEquity vs Debt Scheme Presence (fund_master vs portfolio_holdings):")
for cat in sorted(fm_cat_counts.keys()):
    print(f"  {cat}: {holdings_cat_counts.get(cat, 0)} / {fm_cat_counts[cat]} schemes present in holdings CSV")

# ------------------------------------------------------------------
# 4. ALLOCATION & CONCENTRATION ANALYSIS
# ------------------------------------------------------------------
print("\n[4] ALLOCATION & CONCENTRATION ANALYSIS")
print("-" * 85)
sub_dist = (
    merged.groupby("sub_category", dropna=False)
    .agg(schemes=("amfi_code", "nunique"), holdings=("stock_symbol", "size"), total_mv_cr=("market_value_cr", "sum"))
    .sort_values("total_mv_cr", ascending=False)
    .reset_index()
)
sub_dist["share_pct"] = (sub_dist["total_mv_cr"] / total_mv * 100).round(2)
sub_dist["total_mv_cr"] = sub_dist["total_mv_cr"].round(2)
print("\nSub-Category Allocation (incl. Large Cap, Mid Cap, Small Cap):")
print(sub_dist.to_string(index=False))

sector_dist = (
    df.groupby("sector")
    .agg(holdings=("stock_symbol", "size"), total_mv_cr=("market_value_cr", "sum"), avg_weight_pct=("weight_pct", "mean"))
    .sort_values("total_mv_cr", ascending=False)
    .reset_index()
)
sector_dist["share_pct"] = (sector_dist["total_mv_cr"] / total_mv * 100).round(2)
sector_dist["avg_weight_pct"] = sector_dist["avg_weight_pct"].round(2)
sector_dist["total_mv_cr"] = sector_dist["total_mv_cr"].round(2)
print("\nSector Allocation:")
print(sector_dist.to_string(index=False))

print("\nMost Concentrated Schemes (by HHI of stock weight_pct):")
top_conc = scheme_summary.sort_values("hhi_weight", ascending=False).head(10)
print(top_conc[["amfi_code", "scheme_name", "holdings_count", "max_stock_weight", "top3_weight", "hhi_weight"]].to_string(index=False))

# ------------------------------------------------------------------
# 5. RISK ANALYSIS
# ------------------------------------------------------------------
print("\n[5] RISK ANALYSIS")
print("-" * 85)
risk_dist = (
    merged.groupby("risk_category", dropna=False)
    .agg(schemes=("amfi_code", "nunique"), holdings=("stock_symbol", "size"), total_mv_cr=("market_value_cr", "sum"))
    .sort_values("total_mv_cr", ascending=False)
    .reset_index()
)
risk_dist["share_pct"] = (risk_dist["total_mv_cr"] / total_mv * 100).round(2)
risk_dist["total_mv_cr"] = risk_dist["total_mv_cr"].round(2)
print("\nPortfolio Distribution Across Risk Categories:")
print(risk_dist.to_string(index=False))

high_risk = scheme_summary[scheme_summary["risk_category"].isin(["High", "Very High"])].sort_values("total_mv_cr", ascending=False)
print(f"\nHigh / Very High Risk Schemes: {len(high_risk)} / {len(scheme_summary)} schemes | INR {high_risk['total_mv_cr'].sum():,.2f} Cr ({high_risk['total_mv_cr'].sum()/total_mv*100:.2f}% of holdings value)")
print(high_risk[["amfi_code", "scheme_name", "risk_category", "sub_category", "total_mv_cr"]].to_string(index=False))

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
dup_scheme_stock = df[df.duplicated(subset=["amfi_code", "stock_symbol", "portfolio_date"], keep=False)]
neg_values = df[(df["weight_pct"] <= 0) | (df["market_value_cr"] <= 0) | (df["current_price_inr"] <= 0)]
bad_dates = df[df["portfolio_date_dt"].isna()]

hold_codes = set(int(x) for x in df["amfi_code"].unique())
fm_codes = set(int(x) for x in fund_master["amfi_code"].unique())
only_in_hold = sorted(hold_codes - fm_codes)
only_in_fm = sorted(fm_codes - hold_codes)

# Check weight_pct sum per scheme
w_sums = df.groupby("amfi_code")["weight_pct"].sum()
w_off = w_sums[(w_sums < 99.5) | (w_sums > 100.5)]

# CRITICAL CHECK: proportionality between weight_pct and market_value_cr within each scheme
implied_total = df["market_value_cr"] / (df["weight_pct"] / 100.0)
df_check = df.assign(implied_scheme_total_cr=implied_total)
corr_weight_mv = float(df.groupby("amfi_code").apply(lambda g: g["weight_pct"].corr(g["market_value_cr"]), include_groups=False).mean())
cv_implied = float(df_check.groupby("amfi_code")["implied_scheme_total_cr"].apply(lambda s: s.std() / s.mean()).mean())

# Outlier check on market_value_cr (3xIQR)
q1, q3 = df["market_value_cr"].quantile([0.25, 0.75])
iqr = q3 - q1
mv_outliers = df[df["market_value_cr"] > q3 + 3 * iqr]

print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate (amfi_code, stock_symbol, portfolio_date) rows:", len(dup_scheme_stock))
print("Invalid / non-positive weight, market_value_cr, or price rows:", len(neg_values))
print("Invalid / unparseable portfolio_date rows:", len(bad_dates))
print(f"Unmatched AMFI codes in holdings (not in fund_master): {len(only_in_hold)} -> {only_in_hold}")
print(f"Fund master schemes absent from holdings: {len(only_in_fm)} -> {only_in_fm}")
if only_in_fm:
    print(fund_master[fund_master["amfi_code"].isin(only_in_fm)][["amfi_code", "fund_house", "scheme_name", "category", "sub_category"]].to_string(index=False))
print(f"Schemes with weight_pct sum outside [99.5, 100.5]: {len(w_off)} (actual min={w_sums.min():.2f}%, max={w_sums.max():.2f}%)")
print(f"3xIQR upper fence for holding market_value_cr: INR {q3 + 3*iqr:,.2f} Cr | outliers={len(mv_outliers)}")
print(f"\nANOMALY CHECK - weight_pct vs market_value_cr proportionality:")
print(f"  Avg within-scheme Pearson correlation(weight_pct, market_value_cr): {corr_weight_mv:.4f} (expected ~1.00 if proportional)")
print(f"  Avg CV of implied scheme AUM (market_value_cr / weight_pct):        {cv_implied:.4f} (expected ~0.00 if proportional)")
if abs(corr_weight_mv) < 0.8:
    print("  WARNING: weight_pct and market_value_cr are NOT mutually consistent within schemes (appear independently generated).")

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (7 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 7 CHARTS IN reports/figures/")
print("-" * 85)

# 1. portfolio_value_distribution.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
sns.histplot(df["market_value_cr"], bins=30, kde=True, ax=axes[0], color="#4c72b0")
axes[0].set_title("Holding-Level Market Value Distribution (INR Cr)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Holding Market Value (INR Cr)")
axes[0].set_ylabel("Number of Holdings")

sns.histplot(scheme_summary["total_mv_cr"], bins=15, kde=True, ax=axes[1], color="#55a868")
axes[1].set_title("Scheme-Level Total Portfolio Value (INR Cr)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Total Scheme Holdings Value (INR Cr)")
axes[1].set_ylabel("Number of Schemes")
fig.tight_layout()
p1 = FIGURES_DIR / "portfolio_value_distribution.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. top_10_schemes_portfolio.png
fig, ax = plt.subplots(figsize=(12, 6.5))
t10 = top10_schemes.sort_values("total_mv_cr", ascending=True).copy()
t10["label"] = t10.apply(lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:36]}", axis=1)
ax.barh(t10["label"], t10["total_mv_cr"], color="#4c72b0")
ax.set_title("Top 10 Schemes by Total Portfolio Holdings Value (INR Cr)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Holdings Market Value (INR Cr)")
ax.set_ylabel("Scheme (amfi_code | scheme_name)")
for i, (_, r) in enumerate(t10.iterrows()):
    ax.text(r["total_mv_cr"] + 150, i, f"₹{r['total_mv_cr']:,.0f} Cr ({int(r['holdings_count'])} stocks)", va="center", fontsize=8.5)
ax.set_xlim(0, t10["total_mv_cr"].max() * 1.28)
fig.tight_layout()
p2 = FIGURES_DIR / "top_10_schemes_portfolio.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. fund_house_allocation.png
fig, ax = plt.subplots(figsize=(11, 6))
fh_plot = fh_dist.sort_values("total_mv_cr", ascending=True)
ax.barh(fh_plot["fund_house"], fh_plot["total_mv_cr"], color="#55a868")
ax.set_title("Portfolio Holdings Value by Fund House (INR Cr)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Market Value (INR Cr)")
ax.set_ylabel("Fund House")
for i, (_, r) in enumerate(fh_plot.iterrows()):
    ax.text(r["total_mv_cr"] + 400, i, f"₹{r['total_mv_cr']:,.0f} Cr ({r['share_pct']:.1f}%, {int(r['schemes'])} schemes)", va="center", fontsize=8.5)
ax.set_xlim(0, fh_plot["total_mv_cr"].max() * 1.35)
fig.tight_layout()
p3 = FIGURES_DIR / "fund_house_allocation.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. category_allocation.png (Sub-Category breakdown since Category is 100% Equity)
fig, ax = plt.subplots(figsize=(11, 5.5))
sub_plot = sub_dist.sort_values("total_mv_cr", ascending=True)
ax.barh(sub_plot["sub_category"], sub_plot["total_mv_cr"], color="#8172b3")
ax.set_title("Portfolio Holdings Allocation by Sub-Category (INR Cr)", fontsize=13, fontweight="bold")
ax.set_xlabel("Total Market Value (INR Cr)")
ax.set_ylabel("Sub-Category (All 34 Schemes Are Equity)")
for i, (_, r) in enumerate(sub_plot.iterrows()):
    ax.text(r["total_mv_cr"] + 1500, i, f"₹{r['total_mv_cr']:,.0f} Cr ({r['share_pct']:.1f}%, {int(r['schemes'])} schemes)", va="center", fontsize=8.5)
ax.set_xlim(0, sub_plot["total_mv_cr"].max() * 1.36)
fig.tight_layout()
p4 = FIGURES_DIR / "category_allocation.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. equity_vs_debt_allocation.png
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
eq_mv = float(cat_dist.loc[cat_dist["category"] == "Equity", "total_mv_cr"].sum())
debt_mv = float(cat_dist.loc[cat_dist["category"] == "Debt", "total_mv_cr"].sum())
bars = axes[0].bar(["Equity", "Debt"], [eq_mv, debt_mv], color=["#4c72b0", "#dd8452"])
axes[0].set_title("Holdings Market Value: Equity vs Debt (INR Cr)", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Total Market Value (INR Cr)")
axes[0].set_ylim(0, max(eq_mv, 1) * 1.16)
for b, val in zip(bars, [eq_mv, debt_mv]):
    axes[0].text(b.get_x() + b.get_width() / 2, val + 5000, f"₹{val:,.0f} Cr\n({val/total_mv*100:.1f}%)", ha="center", va="bottom", fontsize=9)

x_cat = ["Equity", "Debt"]
fm_vals = [fm_cat_counts.get("Equity", 0), fm_cat_counts.get("Debt", 0)]
hold_vals = [holdings_cat_counts.get("Equity", 0), holdings_cat_counts.get("Debt", 0)]
xpos = np.arange(2)
axes[1].bar(xpos - 0.18, fm_vals, width=0.35, label="In fund_master.csv (40 total)", color="#8c8c8c")
axes[1].bar(xpos + 0.18, hold_vals, width=0.35, label="In portfolio_holdings.csv (34 total)", color="#4c72b0")
axes[1].set_xticks(xpos)
axes[1].set_xticklabels(x_cat)
axes[1].set_title("Scheme Count: Fund Master vs Equity Holdings CSV", fontsize=12, fontweight="bold")
axes[1].set_ylabel("Number of Schemes")
axes[1].set_ylim(0, max(fm_vals) * 1.2)
axes[1].legend(fontsize=8.5)
for i in range(2):
    axes[1].text(xpos[i] - 0.18, fm_vals[i] + 0.8, str(fm_vals[i]), ha="center", fontsize=9)
    axes[1].text(xpos[i] + 0.18, hold_vals[i] + 0.8, str(hold_vals[i]), ha="center", fontsize=9)
fig.tight_layout()
p5 = FIGURES_DIR / "equity_vs_debt_allocation.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

# 6. risk_category_distribution.png
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
risk_order = ["Moderate", "High", "Very High", "Moderately High", "Low"]
risk_plot = risk_dist.set_index("risk_category").reindex([r for r in risk_order if r in risk_dist["risk_category"].values]).reset_index()
sns.barplot(data=risk_plot, x="risk_category", y="total_mv_cr", hue="risk_category", legend=False, ax=axes[0])
axes[0].set_title("Portfolio Market Value by Risk Category (INR Cr)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Risk Category")
axes[0].set_ylabel("Total Market Value (INR Cr)")
axes[0].set_ylim(0, risk_plot["total_mv_cr"].max() * 1.18)
for i, row in risk_plot.iterrows():
    axes[0].text(i, row["total_mv_cr"] + 3000, f"₹{row['total_mv_cr']:,.0f}\n({row['share_pct']:.1f}%)", ha="center", fontsize=8.5)

sns.barplot(data=risk_plot, x="risk_category", y="holdings", hue="risk_category", legend=False, ax=axes[1])
axes[1].set_title("Number of Stock Holdings by Risk Category", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Risk Category")
axes[1].set_ylabel("Number of Holdings")
axes[1].set_ylim(0, risk_plot["holdings"].max() * 1.18)
for i, row in risk_plot.iterrows():
    axes[1].text(i, row["holdings"] + 3, f"{int(row['holdings'])}\n({int(row['schemes'])} schemes)", ha="center", fontsize=8.5)
fig.tight_layout()
p6 = FIGURES_DIR / "risk_category_distribution.png"
fig.savefig(p6, dpi=150)
plt.close(fig)
print("Saved:", p6)

# 7. investor_portfolio_concentration.png (HONESTLY labeled scheme-level concentration)
fig, ax = plt.subplots(figsize=(12, 6.5))
conc_plot = top_conc.sort_values("hhi_weight", ascending=True).copy()
conc_plot["label"] = conc_plot.apply(lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:34]}", axis=1)
ax.barh(conc_plot["label"], conc_plot["hhi_weight"], color="#c44e52")
ax.set_title("Top 10 Most Concentrated Portfolios – Scheme-Level HHI\n(No investor_id in dataset; computed from stock weight_pct)", fontsize=12, fontweight="bold")
ax.set_xlabel("Herfindahl-Hirschman Index (HHI = sum of squared weight_pct)")
ax.set_ylabel("Scheme (amfi_code | scheme_name)")
for i, (_, r) in enumerate(conc_plot.iterrows()):
    ax.text(r["hhi_weight"] + 25, i, f"HHI {r['hhi_weight']:.0f} | Top-3: {r['top3_weight']:.1f}% | {int(r['holdings_count'])} stocks", va="center", fontsize=8)
ax.set_xlim(0, conc_plot["hhi_weight"].max() * 1.38)
fig.tight_layout()
p7 = FIGURES_DIR / "investor_portfolio_concentration.png"
fig.savefig(p7, dpi=150)
plt.close(fig)
print("Saved:", p7)

print("\n" + "=" * 85)
print("EDA 4: PORTFOLIO HOLDINGS EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
