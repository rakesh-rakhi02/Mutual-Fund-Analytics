"""
EDA 7 - AUM by Fund House Exploration
Handles the actual irregular snapshot dates (3-, 6-, and 9-month intervals).
Original raw CSV is strictly read-only and never modified.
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

matches = sorted(RAW_DIR.glob("*aum*.csv"))
if not matches:
    raise FileNotFoundError("No *aum*.csv file found in data/raw/")
AUM_FILE = matches[0]

pd.set_option("display.max_rows", 120)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 7: AUM BY FUND HOUSE EXPLORATION")
print("Dataset:", AUM_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(AUM_FILE)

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
df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
df = df.sort_values(["date_dt", "fund_house"]).reset_index(drop=True)

fund_houses = sorted(df["fund_house"].unique().tolist())
dates = sorted(df["date_dt"].dropna().unique())
print(f"\nUnique fund houses ({len(fund_houses)}):", fund_houses)
print(f"Unique snapshot dates ({len(dates)}):", [str(d.date()) for d in dates])
print(f"Date coverage: {dates[0].date()} to {dates[-1].date()}")

# Check snapshot cadence (crucial: NOT monthly!)
gaps_months = []
for i in range(1, len(dates)):
    delta_days = (dates[i] - dates[i - 1]).days
    approx_m = round(delta_days / 30.44)
    gaps_months.append((str(dates[i - 1].date()), str(dates[i].date()), delta_days, approx_m))
print("\nSnapshot intervals (IMPORTANT: irregular cadence, NOT monthly):")
for d0, d1, dd, mm in gaps_months:
    print(f"  {d0} -> {d1}: {dd} days (~{mm} months)")

# ------------------------------------------------------------------
# 2. AUM ANALYSIS (SNAPSHOT & LATEST DATE)
# ------------------------------------------------------------------
print("\n[2] AUM ANALYSIS (USING aum_lakh_crore & aum_crore)")
print("-" * 85)
latest_date = dates[-1]
earliest_date = dates[0]
latest_df = df[df["date_dt"] == latest_date].sort_values("aum_lakh_crore", ascending=False).reset_index(drop=True)
earliest_df = df[df["date_dt"] == earliest_date].sort_values("aum_lakh_crore", ascending=False).reset_index(drop=True)

total_earliest = float(earliest_df["aum_lakh_crore"].sum())
total_latest = float(latest_df["aum_lakh_crore"].sum())

print(f"Total AUM across Top-10 AMCs on earliest date ({earliest_date.date()}): INR {total_earliest:.2f} Lakh Cr (INR {earliest_df['aum_crore'].sum():,.0f} Cr)")
print(f"Total AUM across Top-10 AMCs on latest date   ({latest_date.date()}):   INR {total_latest:.2f} Lakh Cr (INR {latest_df['aum_crore'].sum():,.0f} Cr)")
print(f"Average / Median AMC AUM on latest date:       INR {latest_df['aum_lakh_crore'].mean():.2f} / {latest_df['aum_lakh_crore'].median():.2f} Lakh Cr")
print(f"Min / Max AMC AUM on latest date:              INR {latest_df['aum_lakh_crore'].min():.2f} / {latest_df['aum_lakh_crore'].max():.2f} Lakh Cr")

print(f"\nTop 10 Fund Houses by AUM on Latest Comparable Date ({latest_date.date()}):")
print(latest_df[["fund_house", "aum_lakh_crore", "aum_crore", "num_schemes"]].to_string(index=False))

# ------------------------------------------------------------------
# 3. TIME-SERIES ANALYSIS (TOTAL INDUSTRY AUM & PERIOD GROWTH)
# ------------------------------------------------------------------
print("\n[3] TIME-SERIES ANALYSIS (TOTAL AUM & PERIOD-OVER-PERIOD GROWTH)")
print("-" * 85)
ts = (
    df.groupby("date_dt")
    .agg(amc_count=("fund_house", "nunique"), total_aum_lcr=("aum_lakh_crore", "sum"), total_aum_cr=("aum_crore", "sum"))
    .reset_index()
    .sort_values("date_dt")
)
ts["date_str"] = ts["date_dt"].dt.strftime("%Y-%m-%d")
ts["abs_chg_lcr"] = ts["total_aum_lcr"].diff().round(2)
ts["pct_chg"] = (ts["total_aum_lcr"].pct_change() * 100.0).round(2)
ts["days_gap"] = ts["date_dt"].diff().dt.days
ts["approx_months"] = (ts["days_gap"] / 30.44).round(0)
ts["approx_monthly_rate_pct"] = (
    ((ts["total_aum_lcr"] / ts["total_aum_lcr"].shift(1)) ** (1.0 / ts["approx_months"]) - 1.0) * 100.0
).round(2)

print(ts[["date_str", "amc_count", "total_aum_lcr", "abs_chg_lcr", "pct_chg", "approx_months", "approx_monthly_rate_pct"]].to_string(index=False))

high_m = ts.loc[ts["total_aum_lcr"].idxmax()]
low_m = ts.loc[ts["total_aum_lcr"].idxmin()]
print(f"\nHighest Total AUM Snapshot: {high_m['date_str']} (INR {high_m['total_aum_lcr']:.2f} Lakh Cr)")
print(f"Lowest Total AUM Snapshot:  {low_m['date_str']} (INR {low_m['total_aum_lcr']:.2f} Lakh Cr)")

# Flag fund-house declines or flat periods between consecutive snapshots
df_sorted = df.sort_values(["fund_house", "date_dt"]).copy()
df_sorted["prev_aum"] = df_sorted.groupby("fund_house")["aum_lakh_crore"].shift(1)
df_sorted["period_pct_chg"] = ((df_sorted["aum_lakh_crore"] / df_sorted["prev_aum"]) - 1.0) * 100.0
non_growth = df_sorted[df_sorted["period_pct_chg"] <= 0].dropna(subset=["period_pct_chg"])
print(f"\nFund-house periods with zero or negative AUM change ({len(non_growth)}):")
if not non_growth.empty:
    print(non_growth[["date", "fund_house", "prev_aum", "aum_lakh_crore", "period_pct_chg"]].round(2).to_string(index=False))

# ------------------------------------------------------------------
# 4. MARKET SHARE & CONCENTRATION (HHI) ON COMPARABLE DATES
# ------------------------------------------------------------------
print("\n[4] MARKET SHARE & CONCENTRATION (LATEST DATE & OVER TIME)")
print("-" * 85)
latest_df["share_pct"] = (latest_df["aum_lakh_crore"] / total_latest * 100.0).round(2)
latest_df["rank"] = np.arange(1, len(latest_df) + 1)
print(f"Market Share Ranking on {latest_date.date()} (within 10 tracked AMCs):")
print(latest_df[["rank", "fund_house", "aum_lakh_crore", "share_pct"]].to_string(index=False))

top3_share = float(latest_df.head(3)["share_pct"].sum())
top5_share = float(latest_df.head(5)["share_pct"].sum())
hhi_latest = float(((latest_df["aum_lakh_crore"] / total_latest * 100.0) ** 2).sum())
print(f"\nTop-3 concentration (latest {latest_date.date()}): {top3_share:.2f}%")
print(f"Top-5 concentration (latest {latest_date.date()}): {top5_share:.2f}%")
print(f"HHI (sum of squared % shares, 0-10,000 scale): {hhi_latest:.2f}")
print("  DOJ/FTC reference bands: <1,500 Unconcentrated | 1,500-2,500 Moderately Concentrated | >2,500 Highly Concentrated")

# HHI and Top-3 / Top-5 over all 9 comparable snapshot dates
conc_rows = []
for d in dates:
    sub = df[df["date_dt"] == d].sort_values("aum_lakh_crore", ascending=False)
    tot = float(sub["aum_lakh_crore"].sum())
    shares = sub["aum_lakh_crore"] / tot * 100.0
    conc_rows.append({
        "date": str(d.date()),
        "top3_share_pct": round(float(shares.head(3).sum()), 2),
        "top5_share_pct": round(float(shares.head(5).sum()), 2),
        "hhi": round(float((shares ** 2).sum()), 2),
    })
conc_df = pd.DataFrame(conc_rows)
print("\nConcentration Metrics Across All 9 Snapshots:")
print(conc_df.to_string(index=False))

# ------------------------------------------------------------------
# 5. GROWTH ANALYSIS (OVERALL & FUND-HOUSE-WISE)
# ------------------------------------------------------------------
print("\n[5] GROWTH ANALYSIS (2022-03-31 TO 2025-12-31)")
print("-" * 85)
overall_abs = total_latest - total_earliest
overall_pct = (total_latest / total_earliest - 1.0) * 100.0
cal_years = (latest_date - earliest_date).days / 365.25
overall_cagr = ((total_latest / total_earliest) ** (1.0 / cal_years) - 1.0) * 100.0
print(f"Overall AUM Growth: +INR {overall_abs:.2f} Lakh Cr | +{overall_pct:.2f}% | CAGR: {overall_cagr:.2f}% ({cal_years:.2f} years)")

fh_growth = earliest_df[["fund_house", "aum_lakh_crore"]].rename(columns={"aum_lakh_crore": "start_lcr"}).merge(
    latest_df[["fund_house", "aum_lakh_crore"]].rename(columns={"aum_lakh_crore": "end_lcr"}),
    on="fund_house",
)
fh_growth["abs_growth_lcr"] = (fh_growth["end_lcr"] - fh_growth["start_lcr"]).round(2)
fh_growth["pct_growth"] = ((fh_growth["end_lcr"] / fh_growth["start_lcr"] - 1.0) * 100.0).round(2)
fh_growth["cagr_pct"] = (((fh_growth["end_lcr"] / fh_growth["start_lcr"]) ** (1.0 / cal_years) - 1.0) * 100.0).round(2)
fh_growth = fh_growth.sort_values("pct_growth", ascending=False).reset_index(drop=True)
print("\nFund-House Growth Ranking (sorted by % growth):")
print(fh_growth.to_string(index=False))

print(f"\nFastest-growing fund house (%): {fh_growth.iloc[0]['fund_house']} (+{fh_growth.iloc[0]['pct_growth']:.2f}%, +INR {fh_growth.iloc[0]['abs_growth_lcr']:.2f} L Cr)")
print(f"Slowest-growing fund house (%): {fh_growth.iloc[-1]['fund_house']} (+{fh_growth.iloc[-1]['pct_growth']:.2f}%, +INR {fh_growth.iloc[-1]['abs_growth_lcr']:.2f} L Cr)")
print(f"Largest absolute grower:        {fh_growth.sort_values('abs_growth_lcr', ascending=False).iloc[0]['fund_house']} (+INR {fh_growth.sort_values('abs_growth_lcr', ascending=False).iloc[0]['abs_growth_lcr']:.2f} L Cr)")

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
dup_fh_date = df[df.duplicated(subset=["fund_house", "date_dt"], keep=False)]
neg_aum = df[(df["aum_lakh_crore"] <= 0) | (df["aum_crore"] <= 0)]
bad_dates = df[df["date_dt"].isna()]
unit_mismatch = df[(df["aum_lakh_crore"] * 100000 - df["aum_crore"]).abs() > 1.0]
const_schemes = df.groupby("fund_house")["num_schemes"].nunique()
print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate (fund_house, date) rows:", len(dup_fh_date))
print("Invalid / non-positive AUM rows:", len(neg_aum))
print("Invalid / unparseable dates:", len(bad_dates))
print("Unit mismatch (aum_lakh_crore*100000 != aum_crore):", len(unit_mismatch))
print("AMCs with static num_schemes across all 9 snapshots:", int((const_schemes == 1).sum()), "/", len(const_schemes))
print("Irregular snapshot cadence detected: YES (intervals of 3, 6, and 9 months — NOT monthly).")

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (6 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 6 CHARTS IN reports/figures/")
print("-" * 85)

# 1. total_aum_trend.png
fig, ax = plt.subplots(figsize=(11.5, 5.5))
ax.plot(ts["date_str"], ts["total_aum_lcr"], marker="o", linewidth=2.2, color="#4c72b0")
ax.set_title("Total AUM Trend – Top 10 Tracked Fund Houses (INR Lakh Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Snapshot Date (Irregular: 3-, 6-, and 9-Month Intervals)")
ax.set_ylabel("Total AUM (INR Lakh Crore)")
ax.tick_params(axis="x", rotation=35)
for _, r in ts.iterrows():
    ax.text(r["date_str"], r["total_aum_lcr"] + 0.8, f"₹{r['total_aum_lcr']:.1f}", ha="center", va="bottom", fontsize=8.5)
ax.set_ylim(ts["total_aum_lcr"].min() * 0.9, ts["total_aum_lcr"].max() * 1.12)
fig.tight_layout()
p1 = FIGURES_DIR / "total_aum_trend.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. top_10_fund_house_aum.png
fig, ax = plt.subplots(figsize=(11.5, 6))
lt_plot = latest_df.sort_values("aum_lakh_crore", ascending=True)
ax.barh(lt_plot["fund_house"], lt_plot["aum_lakh_crore"], color="#55a868")
ax.set_title(f"Top 10 Fund Houses by AUM on {latest_date.date()} (INR Lakh Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("AUM (INR Lakh Crore)")
ax.set_ylabel("Fund House")
for i, (_, r) in enumerate(lt_plot.iterrows()):
    ax.text(r["aum_lakh_crore"] + 0.15, i, f"₹{r['aum_lakh_crore']:.2f} L Cr ({r['share_pct']:.1f}%)", va="center", fontsize=8.5)
ax.set_xlim(0, lt_plot["aum_lakh_crore"].max() * 1.32)
fig.tight_layout()
p2 = FIGURES_DIR / "top_10_fund_house_aum.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. fund_house_market_share.png
fig, ax = plt.subplots(figsize=(10.5, 6))
ms_plot = latest_df.sort_values("share_pct", ascending=True)
ax.barh(ms_plot["fund_house"], ms_plot["share_pct"], color="#8172b3")
ax.set_title(f"Market Share of Tracked Fund Houses ({latest_date.date()}, % of Top-10 AUM)", fontsize=12.5, fontweight="bold")
ax.set_xlabel("Market Share (%)")
ax.set_ylabel("Fund House")
for i, (_, r) in enumerate(ms_plot.iterrows()):
    ax.text(r["share_pct"] + 0.25, i, f"{r['share_pct']:.2f}%", va="center", fontsize=8.5)
ax.set_xlim(0, ms_plot["share_pct"].max() * 1.2)
fig.tight_layout()
p3 = FIGURES_DIR / "fund_house_market_share.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. monthly_aum_growth.png (Clearly labeled as period-over-period growth + interval months!)
ts_g = ts.dropna(subset=["pct_chg"]).copy()
ts_g["period_label"] = ts_g.apply(lambda r: f"{r['date_str']}\n(~{int(r['approx_months'])}m gap)", axis=1)
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))
axes[0].bar(ts_g["period_label"], ts_g["pct_chg"], color="#4c72b0")
axes[0].set_title("Period-over-Period Total AUM Growth (%)\n(Note: irregular 3m / 6m / 9m snapshots)", fontsize=11.5, fontweight="bold")
axes[0].set_ylabel("Period Growth (%)")
axes[0].tick_params(axis="x", rotation=35, labelsize=8)
axes[0].set_ylim(0, ts_g["pct_chg"].max() * 1.2)
for i, val in enumerate(ts_g["pct_chg"]):
    axes[0].text(i, val + 0.4, f"{val:.1f}%", ha="center", fontsize=8)

axes[1].bar(ts_g["period_label"], ts_g["approx_monthly_rate_pct"], color="#dd8452")
axes[1].set_title("Normalized Avg Monthly Growth Rate (% / month)\n(Compounded over snapshot interval)", fontsize=11.5, fontweight="bold")
axes[1].set_ylabel("Avg Monthly Growth Rate (%)")
axes[1].tick_params(axis="x", rotation=35, labelsize=8)
axes[1].set_ylim(0, ts_g["approx_monthly_rate_pct"].max() * 1.22)
for i, val in enumerate(ts_g["approx_monthly_rate_pct"]):
    axes[1].text(i, val + 0.08, f"{val:.2f}%", ha="center", fontsize=8)
fig.tight_layout()
p4 = FIGURES_DIR / "monthly_aum_growth.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. fund_house_aum_comparison.png
fig, ax = plt.subplots(figsize=(12.5, 6.2))
for fh in latest_df["fund_house"].tolist():
    sub = df[df["fund_house"] == fh].sort_values("date_dt")
    ax.plot(sub["date_dt"], sub["aum_lakh_crore"], marker="o", linewidth=1.7, label=fh)
ax.set_title("Fund-House AUM Comparison Over Time (INR Lakh Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Snapshot Date")
ax.set_ylabel("AUM (INR Lakh Crore)")
ax.legend(fontsize=8, loc="upper left", ncol=2, frameon=True)
fig.tight_layout()
p5 = FIGURES_DIR / "fund_house_aum_comparison.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

# 6. aum_market_concentration.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
axes[0].plot(conc_df["date"], conc_df["top3_share_pct"], marker="o", linewidth=2, label="Top-3 Share (%)")
axes[0].plot(conc_df["date"], conc_df["top5_share_pct"], marker="s", linewidth=2, label="Top-5 Share (%)")
axes[0].set_title("Top-3 & Top-5 Fund-House Concentration (%)", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Market Share (%)")
axes[0].tick_params(axis="x", rotation=35)
axes[0].set_ylim(40, 82)
axes[0].legend(fontsize=9)

axes[1].plot(conc_df["date"], conc_df["hhi"], marker="D", linewidth=2, color="#c44e52")
axes[1].axhline(1500, color="gray", linestyle="--", linewidth=1, label="Moderate Threshold (1,500)")
axes[1].set_title("Market Concentration – HHI Over Time\n(Sum of squared % shares; 0–10,000 scale)", fontsize=11.5, fontweight="bold")
axes[1].set_ylabel("HHI")
axes[1].tick_params(axis="x", rotation=35)
axes[1].set_ylim(1150, 1600)
axes[1].legend(fontsize=8.5)
fig.tight_layout()
p6 = FIGURES_DIR / "aum_market_concentration.png"
fig.savefig(p6, dpi=150)
plt.close(fig)
print("Saved:", p6)

print("\n" + "=" * 85)
print("EDA 7: AUM BY FUND HOUSE EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
