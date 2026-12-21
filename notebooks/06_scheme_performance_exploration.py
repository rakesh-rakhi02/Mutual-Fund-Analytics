"""
EDA 6 - Scheme Performance Exploration
Uses actual columns from scheme_performance.csv (strictly read-only).
Generates 7 Matplotlib/Seaborn charts in reports/figures/.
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

matches = sorted(RAW_DIR.glob("*scheme_performance*.csv"))
if not matches:
    raise FileNotFoundError("No *scheme_performance*.csv file found in data/raw/")
PERF_FILE = matches[0]
FM_FILE = RAW_DIR / "1788499983024-b042c300-01_fund_master.csv"

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 25)
pd.set_option("display.width", 200)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 90)
print("EDA 6: SCHEME PERFORMANCE EXPLORATION")
print("Dataset:", PERF_FILE)
print("=" * 90)

# Load read-only
df_raw = pd.read_csv(PERF_FILE)
fm = pd.read_csv(FM_FILE)[["amfi_code", "category", "sub_category", "expense_ratio_pct", "risk_category"]]

# ------------------------------------------------------------------
# 1. DATASET OVERVIEW
# ------------------------------------------------------------------
print("\n[1] DATASET OVERVIEW")
print("-" * 90)
print("Shape:", df_raw.shape)
print("Columns:", list(df_raw.columns))
print("\nData Types:")
print(df_raw.dtypes)
print("\nMissing Values:")
print(df_raw.isnull().sum().to_string())
print("Total Missing Values:", int(df_raw.isnull().sum().sum()))
print("Exact Duplicate Rows:", int(df_raw.duplicated().sum()))
print("Unique AMFI codes (schemes):", int(df_raw["amfi_code"].nunique()))
print("Unique fund houses:", int(df_raw["fund_house"].nunique()))
print("Unique categories (note: sub-category level in this CSV):", sorted(df_raw["category"].unique().tolist()))
print("Unique plans:", df_raw["plan"].value_counts().to_dict())
print("Unique risk grades:", df_raw["risk_grade"].value_counts().to_dict())

# Join asset class (Equity/Debt) from fund_master (keeping original CSV columns clear)
df = df_raw.merge(
    fm.rename(columns={"category": "asset_class", "sub_category": "fm_sub_category", "expense_ratio_pct": "fm_expense_ratio_pct", "risk_category": "fm_risk_category"}),
    on="amfi_code",
    how="left",
)

# ------------------------------------------------------------------
# 2. RETURN ANALYSIS (1Y, 3Y, 5Y)
# ------------------------------------------------------------------
print("\n[2] RETURN ANALYSIS (1Y, 3Y, 5Y %)")
print("-" * 90)
ret_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]
ret_summary = pd.DataFrame({
    "mean": df[ret_cols].mean(),
    "median": df[ret_cols].median(),
    "min": df[ret_cols].min(),
    "max": df[ret_cols].max(),
    "std": df[ret_cols].std(),
}).round(2)
print(ret_summary.to_string())

print("\nTop 10 Schemes by 3-Year Return (%):")
top10 = df.sort_values("return_3yr_pct", ascending=False).head(10)
print(top10[["amfi_code", "scheme_name", "fund_house", "category", "plan", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]].to_string(index=False))

print("\nBottom 10 Schemes by 3-Year Return (%):")
bottom10 = df.sort_values("return_3yr_pct", ascending=True).head(10)
print(bottom10[["amfi_code", "scheme_name", "fund_house", "category", "plan", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct"]].to_string(index=False))

print("\nReturns by Asset Class (from fund_master: Equity vs Debt):")
print(df.groupby("asset_class")[ret_cols].agg(["count", "mean"]).round(2).to_string())

print("\nReturns by Sub-Category ('category' column in scheme_performance.csv):")
cat_perf = (
    df.groupby("category")
    .agg(
        schemes=("amfi_code", "count"),
        mean_1y=("return_1yr_pct", "mean"),
        mean_3y=("return_3yr_pct", "mean"),
        mean_5y=("return_5yr_pct", "mean"),
        mean_sharpe=("sharpe_ratio", "mean"),
        mean_exp=("expense_ratio_pct", "mean"),
    )
    .round(2)
    .sort_values("mean_3y", ascending=False)
    .reset_index()
)
print(cat_perf.to_string(index=False))

print("\nDirect vs Regular Plan Average Returns & Expense Ratios:")
print(df.groupby("plan")[["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "expense_ratio_pct"]].mean().round(2).to_string())

# ------------------------------------------------------------------
# 3. RISK & RISK-ADJUSTED ANALYSIS
# ------------------------------------------------------------------
print("\n[3] RISK & RISK-ADJUSTED ANALYSIS")
print("-" * 90)
risk_perf = (
    df.groupby("risk_grade")
    .agg(
        schemes=("amfi_code", "count"),
        mean_1y=("return_1yr_pct", "mean"),
        mean_3y=("return_3yr_pct", "mean"),
        mean_5y=("return_5yr_pct", "mean"),
        mean_std=("std_dev_ann_pct", "mean"),
        mean_dd=("max_drawdown_pct", "mean"),
        mean_sharpe=("sharpe_ratio", "mean"),
        mean_sortino=("sortino_ratio", "mean"),
    )
    .round(2)
    .sort_values("mean_3y", ascending=False)
    .reset_index()
)
print(risk_perf.to_string(index=False))

# Check synthetic formula artifacts on risk metrics
print("\nSynthetic-data formula audit:")
calc_alpha = (df["return_3yr_pct"] - df["benchmark_3yr_pct"]).round(2)
print("  Max |alpha - (return_3yr - benchmark_3yr)|:", float((df["alpha"] - calc_alpha).abs().max()))
print("  Schemes with negative alpha:", int((df["alpha"] < 0).sum()), "/", len(df))
calc_sharpe_rf0 = (df["return_3yr_pct"] / df["std_dev_ann_pct"].clip(lower=1.0)).round(2)
print("  Max |sharpe_ratio - (return_3yr / max(std_dev, 1.0))|:", float((df["sharpe_ratio"] - calc_sharpe_rf0).abs().max()))
print("  Unique std_dev_ann_pct per category:")
for cat, vals in df.groupby("category")["std_dev_ann_pct"].unique().items():
    print(f"    {cat:16s}: {sorted(vals.tolist())}")

# ------------------------------------------------------------------
# 4. FUND-HOUSE ANALYSIS
# ------------------------------------------------------------------
print("\n[4] FUND-HOUSE ANALYSIS")
print("-" * 90)
fh_perf = (
    df.groupby("fund_house")
    .agg(
        schemes=("amfi_code", "count"),
        mean_1y=("return_1yr_pct", "mean"),
        mean_3y=("return_3yr_pct", "mean"),
        mean_5y=("return_5yr_pct", "mean"),
        mean_alpha=("alpha", "mean"),
        mean_exp=("expense_ratio_pct", "mean"),
        total_aum_cr=("aum_crore", "sum"),
    )
    .round(2)
    .sort_values("mean_3y", ascending=False)
    .reset_index()
)
print(fh_perf.to_string(index=False))
print(f"\nStrongest fund house (avg 3Y return): {fh_perf.iloc[0]['fund_house']} ({fh_perf.iloc[0]['mean_3y']:.2f}%)")
print(f"Weakest fund house (avg 3Y return):   {fh_perf.iloc[-1]['fund_house']} ({fh_perf.iloc[-1]['mean_3y']:.2f}%)")

# ------------------------------------------------------------------
# 5. BENCHMARK COMPARISON
# ------------------------------------------------------------------
print("\n[5] BENCHMARK COMPARISON (benchmark_3yr_pct vs return_3yr_pct)")
print("-" * 90)
df["excess_3yr_pct"] = (df["return_3yr_pct"] - df["benchmark_3yr_pct"]).round(2)
print(f"Schemes outperforming benchmark_3yr_pct: {int((df['excess_3yr_pct'] > 0).sum())} / {len(df)}")
print(f"Average 3Y excess return (alpha): {df['excess_3yr_pct'].mean():.2f}% (min={df['excess_3yr_pct'].min():.2f}%, max={df['excess_3yr_pct'].max():.2f}%)")
print(
    df.sort_values("excess_3yr_pct", ascending=False)[
        ["amfi_code", "scheme_name", "category", "return_3yr_pct", "benchmark_3yr_pct", "excess_3yr_pct", "alpha"]
    ]
    .head(5)
    .to_string(index=False)
)
print("  LIMITATION: 100% of schemes beat their benchmark by +0.51% to +1.98%, and all beta/alpha")
print("  figures should be treated as synthetic (not live realized alpha).")

# ------------------------------------------------------------------
# 6. EXPENSE RATIO ANALYSIS
# ------------------------------------------------------------------
print("\n[6] EXPENSE RATIO ANALYSIS")
print("-" * 90)
print(df["expense_ratio_pct"].describe().round(2).to_string())
for col in ret_cols:
    r_all = df["expense_ratio_pct"].corr(df[col])
    r_eq = df.loc[df["asset_class"] == "Equity", "expense_ratio_pct"].corr(df.loc[df["asset_class"] == "Equity", col])
    print(f"  Pearson r(expense_ratio_pct, {col}): all={r_all:+.4f} | Equity-only={r_eq:+.4f}")
print("  NOTE: Correlation does NOT imply causation; plan mix (Direct vs Regular) and asset class confound expense ratios.")

# ------------------------------------------------------------------
# 7. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[7] DATA-QUALITY CHECKS")
print("-" * 90)
dup_amfi = df_raw[df_raw.duplicated(subset=["amfi_code"], keep=False)]
invalid_exp = df_raw[(df_raw["expense_ratio_pct"].isna()) | (df_raw["expense_ratio_pct"] <= 0) | (df_raw["expense_ratio_pct"] > 5)]
invalid_ret = df_raw[df_raw[ret_cols].isna().any(axis=1) | (df_raw[ret_cols] < -100).any(axis=1) | (df_raw[ret_cols] > 200).any(axis=1)]
unmatched_perf = sorted(set(int(x) for x in df_raw["amfi_code"]) - set(int(x) for x in fm["amfi_code"]))
unmatched_fm = sorted(set(int(x) for x in fm["amfi_code"]) - set(int(x) for x in df_raw["amfi_code"]))
exp_mismatch = df[df["expense_ratio_pct"] != df["fm_expense_ratio_pct"]]
risk_mismatch = df[df["risk_grade"] != df["fm_risk_category"]]

print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate amfi_code rows:", len(dup_amfi))
print("Invalid expense ratios (<=0, >5%, NaN):", len(invalid_exp))
print("Invalid/extreme return values (<-100%, >200%, NaN):", len(invalid_ret))
print("Unmatched AMFI codes in scheme_performance:", unmatched_perf)
print("Unmatched AMFI codes in fund_master:", unmatched_fm)
print("Expense ratio mismatches vs fund_master:", len(exp_mismatch))
print("Risk grade mismatches vs fund_master:", len(risk_mismatch))

# ------------------------------------------------------------------
# 8. VISUALIZATIONS (7 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[8] GENERATING 7 CHARTS IN reports/figures/")
print("-" * 90)

# 1. scheme_return_distribution.png
fig, ax = plt.subplots(figsize=(11, 5.5))
ret_long = df.melt(id_vars=["amfi_code", "scheme_name"], value_vars=ret_cols, var_name="horizon", value_name="return_pct")
horizon_labels = {"return_1yr_pct": "1-Year", "return_3yr_pct": "3-Year", "return_5yr_pct": "5-Year"}
ret_long["horizon"] = ret_long["horizon"].map(horizon_labels)
sns.histplot(data=ret_long, x="return_pct", hue="horizon", kde=True, bins=20, element="step", ax=ax)
ax.set_title("Distribution of Scheme Returns (1Y, 3Y, 5Y %)", fontsize=13, fontweight="bold")
ax.set_xlabel("Annualized Return (%)")
ax.set_ylabel("Number of Schemes")
fig.tight_layout()
p1 = FIGURES_DIR / "scheme_return_distribution.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. top_10_scheme_returns.png
fig, ax = plt.subplots(figsize=(12, 6.5))
t10 = top10.sort_values("return_3yr_pct", ascending=True).copy()
t10["label"] = t10.apply(lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:36]}", axis=1)
ax.barh(t10["label"], t10["return_3yr_pct"], color="#55a868")
ax.set_title("Top 10 Schemes by 3-Year Return (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("3-Year Return (%)")
ax.set_ylabel("Scheme")
for i, (_, r) in enumerate(t10.iterrows()):
    ax.text(r["return_3yr_pct"] + 0.3, i, f"{r['return_3yr_pct']:.2f}% ({r['category']})", va="center", fontsize=8.5)
ax.set_xlim(0, t10["return_3yr_pct"].max() * 1.28)
fig.tight_layout()
p2 = FIGURES_DIR / "top_10_scheme_returns.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. bottom_10_scheme_returns.png
fig, ax = plt.subplots(figsize=(12, 6.5))
b10 = bottom10.sort_values("return_3yr_pct", ascending=True).copy()
b10["label"] = b10.apply(lambda r: f"{int(r['amfi_code'])} | {str(r['scheme_name'])[:36]}", axis=1)
ax.barh(b10["label"], b10["return_3yr_pct"], color="#c44e52")
ax.set_title("Bottom 10 Schemes by 3-Year Return (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("3-Year Return (%)")
ax.set_ylabel("Scheme")
for i, (_, r) in enumerate(b10.iterrows()):
    ax.text(r["return_3yr_pct"] + 0.2, i, f"{r['return_3yr_pct']:.2f}% ({r['category']})", va="center", fontsize=8.5)
ax.set_xlim(0, b10["return_3yr_pct"].max() * 1.32)
fig.tight_layout()
p3 = FIGURES_DIR / "bottom_10_scheme_returns.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. category_performance_comparison.png
fig, ax = plt.subplots(figsize=(12, 6))
cp = cat_perf.set_index("category")[["mean_1y", "mean_3y", "mean_5y"]]
cp.columns = ["1-Year Avg", "3-Year Avg", "5-Year Avg"]
cp.plot(kind="bar", ax=ax, width=0.78)
ax.set_title("Average Scheme Returns by Sub-Category (1Y, 3Y, 5Y %)", fontsize=13, fontweight="bold")
ax.set_xlabel("Category (Sub-Category)")
ax.set_ylabel("Average Return (%)")
ax.tick_params(axis="x", rotation=35)
ax.legend(fontsize=9)
fig.tight_layout()
p4 = FIGURES_DIR / "category_performance_comparison.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. fund_house_performance.png
fig, ax = plt.subplots(figsize=(11.5, 6))
fhp = fh_perf.sort_values("mean_3y", ascending=True)
ax.barh(fhp["fund_house"], fhp["mean_3y"], color="#4c72b0")
ax.set_title("Average 3-Year Return by Fund House (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("Average 3-Year Return (%)")
ax.set_ylabel("Fund House")
for i, (_, r) in enumerate(fhp.iterrows()):
    ax.text(r["mean_3y"] + 0.25, i, f"{r['mean_3y']:.2f}% ({int(r['schemes'])} schemes)", va="center", fontsize=8.5)
ax.set_xlim(0, fhp["mean_3y"].max() * 1.28)
fig.tight_layout()
p5 = FIGURES_DIR / "fund_house_performance.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

# 6. expense_ratio_vs_return.png
fig, ax = plt.subplots(figsize=(10.5, 6))
sns.scatterplot(
    data=df,
    x="expense_ratio_pct",
    y="return_3yr_pct",
    hue="asset_class",
    style="plan",
    s=90,
    ax=ax,
)
r_val = df["expense_ratio_pct"].corr(df["return_3yr_pct"])
ax.set_title(f"Expense Ratio vs 3-Year Return (r = {r_val:+.3f}; correlation != causation)", fontsize=12.5, fontweight="bold")
ax.set_xlabel("Expense Ratio (%)")
ax.set_ylabel("3-Year Return (%)")
ax.legend(fontsize=8.5, loc="best")
fig.tight_layout()
p6 = FIGURES_DIR / "expense_ratio_vs_return.png"
fig.savefig(p6, dpi=150)
plt.close(fig)
print("Saved:", p6)

# 7. risk_category_performance.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
risk_order = ["Low", "Moderate", "Moderately High", "High", "Very High"]
rp = risk_perf.set_index("risk_grade").reindex([r for r in risk_order if r in risk_perf["risk_grade"].values]).reset_index()
sns.boxplot(data=df, x="risk_grade", y="return_3yr_pct", order=rp["risk_grade"].tolist(), hue="risk_grade", legend=False, ax=axes[0])
axes[0].set_title("3-Year Return by Risk Grade (%)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Risk Grade")
axes[0].set_ylabel("3-Year Return (%)")
axes[0].tick_params(axis="x", rotation=20)

sns.barplot(data=rp, x="risk_grade", y="mean_sharpe", order=rp["risk_grade"].tolist(), hue="risk_grade", legend=False, ax=axes[1])
axes[1].set_title("Avg Sharpe Ratio by Risk Grade\n(Synthetic: Rf=0%, std_dev floored at 1.0)", fontsize=11.5, fontweight="bold")
axes[1].set_xlabel("Risk Grade")
axes[1].set_ylabel("Average Sharpe Ratio")
axes[1].tick_params(axis="x", rotation=20)
for i, row in rp.iterrows():
    axes[1].text(i, row["mean_sharpe"] + 0.1, f"{row['mean_sharpe']:.2f}", ha="center", fontsize=8.5)
axes[1].set_ylim(0, rp["mean_sharpe"].max() * 1.18)
fig.tight_layout()
p7 = FIGURES_DIR / "risk_category_performance.png"
fig.savefig(p7, dpi=150)
plt.close(fig)
print("Saved:", p7)

print("\n" + "=" * 90)
print("EDA 6: SCHEME PERFORMANCE EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 90)
