"""
EDA 8 - Monthly SIP Inflows Exploration
Uses actual columns from monthly_sip_inflows CSV (strictly read-only).
Missing YoY baseline values (2022-01..2022-12) are preserved as NaN and NEVER filled with 0.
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

matches = sorted(RAW_DIR.glob("*monthly_sip_inflows*.csv"))
if not matches:
    raise FileNotFoundError("No *monthly_sip_inflows*.csv file found in data/raw/")
SIP_FILE = matches[0]

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 8: MONTHLY SIP INFLOWS EXPLORATION")
print("Dataset:", SIP_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(SIP_FILE)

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
df = df.sort_values("month_dt").reset_index(drop=True)
df["year"] = df["month_dt"].dt.year
df["cal_month"] = df["month_dt"].dt.month

print(f"\nDate coverage: {df['month'].iloc[0]} to {df['month'].iloc[-1]}")
print("Unique months:", int(df["month"].nunique()))
full_months = pd.period_range(df["month_dt"].min(), df["month_dt"].max(), freq="M")
missing_months_grid = sorted(set(full_months.astype(str)) - set(df["month"].astype(str)))
print("Missing calendar months in range:", missing_months_grid)

# ------------------------------------------------------------------
# 2. SIP INFLOW ANALYSIS
# ------------------------------------------------------------------
print("\n[2] SIP INFLOW ANALYSIS (sip_inflow_crore)")
print("-" * 85)
total_inflow = float(df["sip_inflow_crore"].sum())
print(f"Total SIP Inflows (48 months): INR {total_inflow:,.0f} Cr (INR {total_inflow/1e5:.2f} Lakh Cr)")
print(f"Average Monthly Inflow:        INR {df['sip_inflow_crore'].mean():,.2f} Cr")
print(f"Median Monthly Inflow:         INR {df['sip_inflow_crore'].median():,.2f} Cr")
print(f"Std Dev Monthly Inflow:        INR {df['sip_inflow_crore'].std():,.2f} Cr")
print(f"Minimum Monthly Inflow:        INR {df['sip_inflow_crore'].min():,.0f} Cr ({df.loc[df['sip_inflow_crore'].idxmin(), 'month']})")
print(f"Maximum Monthly Inflow:        INR {df['sip_inflow_crore'].max():,.0f} Cr ({df.loc[df['sip_inflow_crore'].idxmax(), 'month']})")

print("\nYearly SIP Inflow Summary:")
yr = df.groupby("year").agg(
    months=("month", "count"),
    total_inflow_cr=("sip_inflow_crore", "sum"),
    avg_monthly_cr=("sip_inflow_crore", "mean"),
    end_active_cr=("active_sip_accounts_crore", "last"),
    end_sip_aum_lcr=("sip_aum_lakh_crore", "last"),
).round(2)
print(yr.to_string())

# ------------------------------------------------------------------
# 3. GROWTH ANALYSIS (MoM & YoY; PRESERVE NaN BASELINES)
# ------------------------------------------------------------------
print("\n[3] GROWTH ANALYSIS (MoM & YoY)")
print("-" * 85)
df["mom_growth_pct"] = df["sip_inflow_crore"].pct_change() * 100.0
df["calc_yoy_growth_pct"] = df["sip_inflow_crore"].pct_change(periods=12) * 100.0
df["yoy_diff_vs_reported"] = (df["calc_yoy_growth_pct"] - df["yoy_growth_pct"]).abs()

print("Formulas:")
print("  MoM growth (%) = (inflow_t / inflow_{t-1} - 1) * 100")
print("  YoY growth (%) = (inflow_t / inflow_{t-12} - 1) * 100  (NaN when t-12 absent; NOT filled)")

missing_yoy_months = df.loc[df["yoy_growth_pct"].isna(), "month"].tolist()
print(f"\nMonths with unavailable prior-year YoY baseline ({len(missing_yoy_months)}): {missing_yoy_months[0]}..{missing_yoy_months[-1]}")
print("Max discrepancy between reported yoy_growth_pct and calculated YoY:", round(float(df["yoy_diff_vs_reported"].max()), 4), "%")

print("\nStrongest MoM Growth Months (Top 5):")
print(df.nlargest(5, "mom_growth_pct")[["month", "sip_inflow_crore", "mom_growth_pct"]].round(2).to_string(index=False))

print("\nWeakest / Negative MoM Growth Months (Bottom 5):")
print(df.nsmallest(5, "mom_growth_pct")[["month", "sip_inflow_crore", "mom_growth_pct"]].round(2).to_string(index=False))

print("\nStrongest & Weakest YoY Growth Months (where baseline exists):")
valid_yoy = df.dropna(subset=["yoy_growth_pct"])
print("  Highest YoY:", valid_yoy.loc[valid_yoy["yoy_growth_pct"].idxmax(), ["month", "yoy_growth_pct"]].to_dict())
print("  Lowest  YoY:", valid_yoy.loc[valid_yoy["yoy_growth_pct"].idxmin(), ["month", "yoy_growth_pct"]].to_dict())

overall_pct = (df["sip_inflow_crore"].iloc[-1] / df["sip_inflow_crore"].iloc[0] - 1.0) * 100.0
print(f"\nOverall SIP inflow growth ({df['month'].iloc[0]} -> {df['month'].iloc[-1]}): +{overall_pct:.2f}%")

# ------------------------------------------------------------------
# 4. SIP ACCOUNT ANALYSIS
# ------------------------------------------------------------------
print("\n[4] SIP ACCOUNT ANALYSIS")
print("-" * 85)
active_pct = (df["active_sip_accounts_crore"].iloc[-1] / df["active_sip_accounts_crore"].iloc[0] - 1.0) * 100.0
print(f"Active SIP accounts: {df['active_sip_accounts_crore'].iloc[0]:.2f} Cr ({df['month'].iloc[0]}) -> {df['active_sip_accounts_crore'].iloc[-1]:.2f} Cr ({df['month'].iloc[-1]}) | +{active_pct:.2f}%")
print(f"  vs. SIP inflow growth over same window: +{overall_pct:.2f}% (inflows grew faster -> rising average ticket size)")

df["avg_inflow_per_active_inr"] = (df["sip_inflow_crore"] * 1e7) / (df["active_sip_accounts_crore"] * 1e7)  # = crore / crore = INR!
df["inflow_per_new_acct_inr"] = (df["sip_inflow_crore"] * 1e7) / (df["new_sip_accounts_lakh"] * 1e5)

print(f"Avg monthly inflow per ACTIVE SIP account: INR {df['avg_inflow_per_active_inr'].iloc[0]:,.0f} ({df['month'].iloc[0]}) -> INR {df['avg_inflow_per_active_inr'].iloc[-1]:,.0f} ({df['month'].iloc[-1]})")
print(f"New SIP accounts (lakh): mean={df['new_sip_accounts_lakh'].mean():.2f}, median={df['new_sip_accounts_lakh'].median():.2f}, min={df['new_sip_accounts_lakh'].min():.2f}, max={df['new_sip_accounts_lakh'].max():.2f} ({df.loc[df['new_sip_accounts_lakh'].idxmax(), 'month']})")
print("  NOTE: 'sip_inflow_crore / new_sip_accounts_lakh' is total-inflow-to-new-account ratio (NOT solely new-account inflow),")
print("        because sip_inflow_crore combines both existing and new SIP accounts.")
print(f"  Total inflow / new accounts ratio: median INR {df['inflow_per_new_acct_inr'].median():,.0f} | min INR {df['inflow_per_new_acct_inr'].min():,.0f} ({df.loc[df['inflow_per_new_acct_inr'].idxmin(), 'month']})")

# ------------------------------------------------------------------
# 5. TREND, SPIKES & SEASONALITY (4 FULL YEARS: 2022–2025)
# ------------------------------------------------------------------
print("\n[5] TREND, SPIKES & SEASONALITY (4 FULL YEARS)")
print("-" * 85)
season = (
    df.dropna(subset=["mom_growth_pct"])
    .groupby("cal_month")["mom_growth_pct"]
    .agg(obs="count", avg_mom_pct="mean", median_mom_pct="median")
    .round(2)
)
print("Average MoM growth (%) by calendar month (2022–2025; note small n=3–4 per month):")
print(season.to_string())

# Flag SIP AUM jump
df["sip_aum_mom_pct"] = df["sip_aum_lakh_crore"].pct_change() * 100.0
big_aum_jumps = df[df["sip_aum_mom_pct"].abs() > 10]
if not big_aum_jumps.empty:
    print("\nLarge SIP AUM MoM jumps (>10%):")
    print(big_aum_jumps[["month", "sip_aum_lakh_crore", "sip_aum_mom_pct"]].round(2).to_string(index=False))

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
dup_months = df[df.duplicated(subset=["month"], keep=False)]
neg_inflows = df[df["sip_inflow_crore"] <= 0]
bad_dates = df[df["month_dt"].isna()]

# Outlier check on new_sip_accounts_lakh (3xIQR) and sip_inflow_crore
for col in ["sip_inflow_crore", "new_sip_accounts_lakh", "active_sip_accounts_crore"]:
    q1, q3 = df[col].quantile([0.25, 0.75])
    iqr = q3 - q1
    fence_hi = q3 + 3 * iqr
    fence_lo = q1 - 3 * iqr
    out = df[(df[col] > fence_hi) | (df[col] < fence_lo)]
    print(f"3xIQR check on {col:26s}: fence=[{fence_lo:,.2f}, {fence_hi:,.2f}] | outliers={len(out)}")
    if not out.empty:
        print(out[["month", col]].to_string(index=False))

print("\nDuplicate months:", len(dup_months))
print("Invalid / non-positive SIP inflows:", len(neg_inflows))
print("Invalid / unparseable dates:", len(bad_dates))
print("Missing YoY baseline rows (expected NaN, NOT filled):", int(df["yoy_growth_pct"].isna().sum()))

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (5 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 5 CHARTS IN reports/figures/")
print("-" * 85)

# 1. monthly_sip_inflow_trend.png
fig, ax = plt.subplots(figsize=(12.5, 5.5))
ax.plot(df["month_dt"], df["sip_inflow_crore"], marker="o", markersize=4.5, linewidth=2, color="#4c72b0", label="Monthly SIP Inflow")
z = np.polyfit(np.arange(len(df)), df["sip_inflow_crore"], 1)
ax.plot(df["month_dt"], np.polyval(z, np.arange(len(df))), linestyle="--", linewidth=1.5, color="#c44e52", label=f"Linear Trend (+₹{z[0]:.0f} Cr/mo)")
ax.set_title("Monthly SIP Inflow Trend (Jan 2022 – Dec 2025, INR Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("SIP Inflow (INR Crore)")
ax.legend(fontsize=9, loc="upper left")
fig.tight_layout()
p1 = FIGURES_DIR / "monthly_sip_inflow_trend.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. sip_inflow_growth.png
fig, axes = plt.subplots(2, 1, figsize=(12.5, 8), sharex=True)
mom_valid = df.dropna(subset=["mom_growth_pct"])
colors_mom = ["#55a868" if v >= 0 else "#c44e52" for v in mom_valid["mom_growth_pct"]]
axes[0].bar(mom_valid["month_dt"], mom_valid["mom_growth_pct"], width=22, color=colors_mom)
axes[0].axhline(0, color="gray", linewidth=0.9)
axes[0].set_title("Month-over-Month SIP Inflow Growth (%)", fontsize=12, fontweight="bold")
axes[0].set_ylabel("MoM Growth (%)")

yoy_valid = df.dropna(subset=["yoy_growth_pct"])
axes[1].plot(yoy_valid["month_dt"], yoy_valid["yoy_growth_pct"], marker="o", markersize=4.5, linewidth=2, color="#4c72b0")
axes[1].set_title("Year-over-Year SIP Inflow Growth (% — 2022 Omitted: No Prior-Year Baseline)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Month")
axes[1].set_ylabel("YoY Growth (%)")
fig.tight_layout()
p2 = FIGURES_DIR / "sip_inflow_growth.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. new_sip_accounts_trend.png
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
axes[0].plot(df["month_dt"], df["new_sip_accounts_lakh"], marker="o", markersize=4.5, linewidth=1.8, color="#dd8452")
out_row = df.loc[df["new_sip_accounts_lakh"].idxmax()]
axes[0].annotate(
    f"Outlier: {out_row['month']} ({out_row['new_sip_accounts_lakh']:.1f} L)",
    xy=(out_row["month_dt"], out_row["new_sip_accounts_lakh"]),
    xytext=(-135, -18),
    textcoords="offset points",
    arrowprops=dict(arrowstyle="->", color="#c44e52"),
    fontsize=8.5,
    color="#c44e52",
    fontweight="bold",
)
axes[0].set_title("New SIP Accounts Registered per Month (Lakh)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("New SIP Accounts (Lakh)")

axes[1].plot(df["month_dt"], df["active_sip_accounts_crore"], marker="o", markersize=4.5, linewidth=2, color="#55a868")
axes[1].set_title("Active SIP Accounts Over Time (Crore)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Month")
axes[1].set_ylabel("Active SIP Accounts (Crore)")
fig.tight_layout()
p3 = FIGURES_DIR / "new_sip_accounts_trend.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. sip_inflow_distribution.png
fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
sns.histplot(df["sip_inflow_crore"], bins=15, kde=True, ax=axes[0], color="#4c72b0")
axes[0].set_title("Monthly SIP Inflow Distribution (INR Crore)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("SIP Inflow (INR Crore)")
axes[0].set_ylabel("Number of Months")

sns.boxplot(data=df, x="year", y="sip_inflow_crore", hue="year", legend=False, ax=axes[1])
axes[1].set_title("Monthly SIP Inflows by Year (INR Crore)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Year")
axes[1].set_ylabel("SIP Inflow (INR Crore)")
fig.tight_layout()
p4 = FIGURES_DIR / "sip_inflow_distribution.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. sip_inflow_vs_accounts.png
fig, ax = plt.subplots(figsize=(10.5, 5.8))
sc = ax.scatter(df["active_sip_accounts_crore"], df["sip_inflow_crore"], c=df["year"], cmap="viridis", s=70, edgecolor="white")
cbar = fig.colorbar(sc, ax=ax)
cbar.set_label("Year")
corr_act = df["active_sip_accounts_crore"].corr(df["sip_inflow_crore"])
ax.set_title(f"Monthly SIP Inflow vs Active SIP Accounts (r = {corr_act:+.3f})", fontsize=13, fontweight="bold")
ax.set_xlabel("Active SIP Accounts (Crore)")
ax.set_ylabel("Monthly SIP Inflow (INR Crore)")
fig.tight_layout()
p5 = FIGURES_DIR / "sip_inflow_vs_accounts.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

print("\n" + "=" * 85)
print("EDA 8: MONTHLY SIP INFLOWS EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
