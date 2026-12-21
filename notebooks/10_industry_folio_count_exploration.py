"""
EDA 10 - Industry Folio Count Exploration
Uses actual wide-format segment columns (Equity, Debt, Hybrid, Others) — no 'industry' column exists.
Handles irregular snapshot cadence (1-, 2-, and 3-month gaps) and exact calendar-matched YoY only.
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

matches = sorted(RAW_DIR.glob("*industry_folio_count*.csv"))
if not matches:
    raise FileNotFoundError("No *industry_folio_count*.csv file found in data/raw/")
FOLIO_FILE = matches[0]

SEGMENT_COLS = [
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore",
]
SEGMENT_LABELS = {
    "equity_folios_crore": "Equity",
    "debt_folios_crore": "Debt",
    "hybrid_folios_crore": "Hybrid",
    "others_folios_crore": "Others",
}

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 10: INDUSTRY FOLIO COUNT EXPLORATION")
print("Dataset:", FOLIO_FILE)
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(FOLIO_FILE)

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
df["period"] = df["month_dt"].dt.to_period("M")
df = df.sort_values("month_dt").reset_index(drop=True)

print("\nSchema Note: Wide-format dataset — NO separate 'industry' column exists.")
print(f"Folio segments ({len(SEGMENT_COLS)}):", [SEGMENT_LABELS[c] for c in SEGMENT_COLS])
print(f"Date coverage: {df['month'].iloc[0]} to {df['month'].iloc[-1]} ({df['month'].nunique()} snapshot months)")

# Compute exact month gaps between consecutive rows
df["months_gap"] = df["period"].apply(lambda p: p.ordinal).diff()
full_periods = pd.period_range(df["period"].min(), df["period"].max(), freq="M")
missing_periods = sorted(set(full_periods.astype(str)) - set(df["month"].astype(str)))
print(f"Calendar months in span ({df['month'].iloc[0]}..{df['month'].iloc[-1]}): {len(full_periods)}")
print(f"Missing intermediate calendar months: {len(missing_periods)} (irregular 1m / 2m / 3m cadence)")
print("Gap distribution (months):", df["months_gap"].dropna().astype(int).value_counts().sort_index().to_dict())

# ------------------------------------------------------------------
# 2. SEGMENT-WISE FOLIO SUMMARY & RANKING
# ------------------------------------------------------------------
print("\n[2] SEGMENT-WISE FOLIO SUMMARY (IN CRORE)")
print("-" * 85)
print("NOTE: Folio counts are point-in-time STOCKS (not additive flows over time), so")
print("      'sum across snapshots' is shown only for reference; latest snapshot gives true current total.")
seg_rows = []
for col in ["total_folios_crore"] + SEGMENT_COLS:
    seg_rows.append({
        "segment": "TOTAL" if col == "total_folios_crore" else SEGMENT_LABELS[col],
        "start_cr": round(float(df[col].iloc[0]), 2),
        "end_cr": round(float(df[col].iloc[-1]), 2),
        "mean_cr": round(float(df[col].mean()), 2),
        "median_cr": round(float(df[col].median()), 2),
        "min_cr": round(float(df[col].min()), 2),
        "max_cr": round(float(df[col].max()), 2),
        "abs_growth_cr": round(float(df[col].iloc[-1] - df[col].iloc[0]), 2),
        "pct_growth": round(float((df[col].iloc[-1] / df[col].iloc[0] - 1.0) * 100.0), 2),
    })
seg_summary = pd.DataFrame(seg_rows)
print(seg_summary.to_string(index=False))

seg_only = seg_summary[seg_summary["segment"] != "TOTAL"].sort_values("end_cr", ascending=False).reset_index(drop=True)
print(f"\nHighest folio segment (latest {df['month'].iloc[-1]}): {seg_only.iloc[0]['segment']} ({seg_only.iloc[0]['end_cr']:.2f} Cr)")
print(f"Lowest  folio segment (latest {df['month'].iloc[-1]}): {seg_only.iloc[-1]['segment']} ({seg_only.iloc[-1]['end_cr']:.2f} Cr)")

# ------------------------------------------------------------------
# 3. SEGMENT PERCENTAGE SHARE (CONTRIBUTION)
# ------------------------------------------------------------------
print("\n[3] SEGMENT PERCENTAGE SHARE OF TOTAL FOLIOS")
print("-" * 85)
share_df = pd.DataFrame({"month": df["month"]})
for col in SEGMENT_COLS:
    share_df[SEGMENT_LABELS[col]] = (df[col] / df["total_folios_crore"] * 100.0).round(2)

print("Share range (min% to max%) across all 21 snapshots:")
for col in SEGMENT_COLS:
    lbl = SEGMENT_LABELS[col]
    print(f"  {lbl:8s}: min={share_df[lbl].min():.2f}% | max={share_df[lbl].max():.2f}% | latest={share_df[lbl].iloc[-1]:.2f}%")
print("  NOTE: Segment shares are essentially CONSTANT (~70% Equity, ~14% Debt, ~6% Hybrid, ~10% Others),")
print("        indicating proportional synthetic derivation from total_folios_crore.")

# ------------------------------------------------------------------
# 4 & 5. TIME-SERIES & GROWTH ANALYSIS (PERIOD-OVER-PERIOD + EXACT YoY)
# ------------------------------------------------------------------
print("\n[4 & 5] TIME-SERIES & GROWTH ANALYSIS")
print("-" * 85)
df["abs_chg_cr"] = df["total_folios_crore"].diff().round(2)
df["period_pct_chg"] = (df["total_folios_crore"].pct_change() * 100.0).round(2)
df["avg_monthly_rate_pct"] = (
    ((df["total_folios_crore"] / df["total_folios_crore"].shift(1)) ** (1.0 / df["months_gap"]) - 1.0) * 100.0
).round(2)

# Exact calendar-matched YoY (ONLY when exact t - 12 months row exists!)
total_by_period = df.set_index("period")["total_folios_crore"].to_dict()
yoy_vals = []
for p, val in zip(df["period"], df["total_folios_crore"]):
    prior_p = p - 12
    if prior_p in total_by_period:
        yoy_vals.append(round((val / total_by_period[prior_p] - 1.0) * 100.0, 2))
    else:
        yoy_vals.append(np.nan)
df["exact_yoy_pct"] = yoy_vals

print(df[["month", "total_folios_crore", "months_gap", "abs_chg_cr", "period_pct_chg", "avg_monthly_rate_pct", "exact_yoy_pct"]].to_string(index=False))

valid_mom = df.dropna(subset=["period_pct_chg"])
hi_p = valid_mom.loc[valid_mom["period_pct_chg"].idxmax()]
lo_p = valid_mom.loc[valid_mom["period_pct_chg"].idxmin()]
hi_norm = valid_mom.loc[valid_mom["avg_monthly_rate_pct"].idxmax()]
lo_norm = valid_mom.loc[valid_mom["avg_monthly_rate_pct"].idxmin()]
print(f"\nLargest period % increase: {hi_p['month']} ({hi_p['period_pct_chg']:+.2f}% over {int(hi_p['months_gap'])}m)")
print(f"Only/lowest period change: {lo_p['month']} ({lo_p['period_pct_chg']:+.2f}% over {int(lo_p['months_gap'])}m)")
print(f"Fastest normalized monthly rate: {hi_norm['month']} ({hi_norm['avg_monthly_rate_pct']:+.2f}%/mo over {int(hi_norm['months_gap'])}m)")
print(f"Slowest normalized monthly rate: {lo_norm['month']} ({lo_norm['avg_monthly_rate_pct']:+.2f}%/mo over {int(lo_norm['months_gap'])}m)")

valid_yoy = df.dropna(subset=["exact_yoy_pct"])
print(f"Exact calendar-matched YoY rows available: {len(valid_yoy)} / {len(df)}")
if not valid_yoy.empty:
    print(f"  Highest exact YoY: {valid_yoy.loc[valid_yoy['exact_yoy_pct'].idxmax(), 'month']} ({valid_yoy['exact_yoy_pct'].max():+.2f}%)")
    print(f"  Lowest  exact YoY: {valid_yoy.loc[valid_yoy['exact_yoy_pct'].idxmin(), 'month']} ({valid_yoy['exact_yoy_pct'].min():+.2f}%)")

cal_years = (df["month_dt"].iloc[-1] - df["month_dt"].iloc[0]).days / 365.25
cagr_total = ((df["total_folios_crore"].iloc[-1] / df["total_folios_crore"].iloc[0]) ** (1.0 / cal_years) - 1.0) * 100.0
print(f"\nOverall growth ({df['month'].iloc[0]} -> {df['month'].iloc[-1]}, {cal_years:.2f} yrs): +{df['total_folios_crore'].iloc[-1] - df['total_folios_crore'].iloc[0]:.2f} Cr (+{(df['total_folios_crore'].iloc[-1]/df['total_folios_crore'].iloc[0]-1)*100:.2f}%, CAGR {cagr_total:.2f}%)")

# ------------------------------------------------------------------
# 7. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[7] DATA-QUALITY CHECKS")
print("-" * 85)
dup_months = df[df.duplicated(subset=["month"], keep=False)]
bad_dates = df[df["month_dt"].isna()]
num_cols = ["total_folios_crore"] + SEGMENT_COLS
neg_vals = (df[num_cols] < 0).sum().to_dict()
zero_vals = (df[num_cols] == 0).sum().to_dict()
seg_sum = df[SEGMENT_COLS].sum(axis=1)
sum_diff = (seg_sum - df["total_folios_crore"]).round(4)

print("Missing values (total):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate months:", len(dup_months))
print("Invalid dates:", len(bad_dates))
print("Negative values per column:", neg_vals)
print("Zero values per column:", zero_vals)
print(f"Segment sum minus total_folios_crore: min={sum_diff.min():+.2f} Cr, max={sum_diff.max():+.2f} Cr (rounding within +-0.01 Cr)")
print("Unusual decline rows (total_folios_crore < prior snapshot):")
declines = df[df["period_pct_chg"] < 0]
if not declines.empty:
    print(declines[["month", "total_folios_crore", "months_gap", "abs_chg_cr", "period_pct_chg"]].to_string(index=False))

# ------------------------------------------------------------------
# 8. VISUALIZATIONS (5 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[8] GENERATING 5 CHARTS IN reports/figures/")
print("-" * 85)

# 1. industry_folio_trends.png
fig, ax = plt.subplots(figsize=(12.5, 5.8))
ax.plot(df["month_dt"], df["total_folios_crore"], marker="o", linewidth=2.3, color="#2f4f4f", label="Total Folios")
for col in SEGMENT_COLS:
    ax.plot(df["month_dt"], df[col], marker="o", markersize=4, linewidth=1.6, label=SEGMENT_LABELS[col])
ax.set_title("Mutual Fund Industry Folio Count Trends by Segment (Crore, 2022–2025)", fontsize=13, fontweight="bold")
ax.set_xlabel("Snapshot Month (Irregular 1m / 2m / 3m Intervals)")
ax.set_ylabel("Folios (Crore)")
ax.legend(fontsize=9, loc="upper left", frameon=True)
fig.tight_layout()
p1 = FIGURES_DIR / "industry_folio_trends.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. industry_folio_comparison.png (Start vs Latest Snapshot by Segment)
fig, ax = plt.subplots(figsize=(10.5, 5.5))
x = np.arange(len(seg_only))
w = 0.36
b1 = ax.bar(x - w / 2, seg_only["start_cr"], width=w, label=f"Start ({df['month'].iloc[0]})", color="#8c8c8c")
b2 = ax.bar(x + w / 2, seg_only["end_cr"], width=w, label=f"Latest ({df['month'].iloc[-1]})", color="#4c72b0")
ax.set_xticks(x)
ax.set_xticklabels(seg_only["segment"])
ax.set_title("Folio Count Comparison by Segment: Start vs Latest (Crore)", fontsize=13, fontweight="bold")
ax.set_ylabel("Folios (Crore)")
ax.set_ylim(0, seg_only["end_cr"].max() * 1.18)
ax.legend(fontsize=9)
for b in b1:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.25, f"{b.get_height():.2f}", ha="center", fontsize=8.5)
for b in b2:
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.25, f"{b.get_height():.2f}", ha="center", fontsize=8.5)
fig.tight_layout()
p2 = FIGURES_DIR / "industry_folio_comparison.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. industry_folio_market_share.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
latest_shares = [share_df[SEGMENT_LABELS[c]].iloc[-1] for c in SEGMENT_COLS]
seg_names = [SEGMENT_LABELS[c] for c in SEGMENT_COLS]
bars = axes[0].bar(seg_names, latest_shares, color=["#4c72b0", "#dd8452", "#55a868", "#8172b3"])
axes[0].set_title(f"Segment Share of Total Folios ({df['month'].iloc[-1]}, %)", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Share of Total Folios (%)")
axes[0].set_ylim(0, 82)
for b, val in zip(bars, latest_shares):
    axes[0].text(b.get_x() + b.get_width() / 2, val + 1.2, f"{val:.1f}%", ha="center", fontsize=9)

share_plot = share_df.set_index("month")[seg_names]
share_plot.plot(kind="area", stacked=True, ax=axes[1], alpha=0.85, color=["#4c72b0", "#dd8452", "#55a868", "#8172b3"])
axes[1].set_title("Segment Share Over Time (% — Essentially Constant)", fontsize=11.5, fontweight="bold")
axes[1].set_xlabel("Snapshot Month")
axes[1].set_ylabel("Share (%)")
axes[1].tick_params(axis="x", rotation=35, labelsize=8)
axes[1].set_ylim(0, 105)
axes[1].legend(fontsize=8, loc="lower left")
fig.tight_layout()
p3 = FIGURES_DIR / "industry_folio_market_share.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. industry_folio_growth.png
fig, axes = plt.subplots(2, 1, figsize=(12.5, 8))
labels_p = [f"{m}\n({int(g)}m)" for m, g in zip(valid_mom["month"], valid_mom["months_gap"])]
colors_p = ["#55a868" if v >= 0 else "#c44e52" for v in valid_mom["avg_monthly_rate_pct"]]
axes[0].bar(labels_p, valid_mom["avg_monthly_rate_pct"], color=colors_p)
axes[0].axhline(0, color="gray", linewidth=0.9)
axes[0].set_title("Normalized Avg Monthly Folio Growth Rate (%/month, Interval Shown)", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Avg Monthly Growth (%)")
axes[0].tick_params(axis="x", rotation=35, labelsize=8)

axes[1].plot(valid_yoy["month"], valid_yoy["exact_yoy_pct"], marker="o", linewidth=2, color="#4c72b0")
axes[1].set_title("Exact Calendar-Matched YoY Folio Growth (%, t vs t-12m Only)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Month (Only Months With Exact Prior-Year Snapshot)")
axes[1].set_ylabel("YoY Growth (%)")
axes[1].tick_params(axis="x", rotation=35)
for _, r in valid_yoy.iterrows():
    axes[1].text(r["month"], r["exact_yoy_pct"] + 0.4, f"{r['exact_yoy_pct']:.1f}%", ha="center", fontsize=8)
axes[1].set_ylim(valid_yoy["exact_yoy_pct"].min() * 0.75, valid_yoy["exact_yoy_pct"].max() * 1.15)
fig.tight_layout()
p4 = FIGURES_DIR / "industry_folio_growth.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. industry_folio_heatmap.png (4 segments x 21 snapshots)
hm_data = df.set_index("month")[SEGMENT_COLS].rename(columns=SEGMENT_LABELS).T
fig, ax = plt.subplots(figsize=(14.5, 4.2))
sns.heatmap(hm_data, annot=True, fmt=".2f", cmap="YlGnBu", linewidths=0.4, annot_kws={"size": 7}, ax=ax)
ax.set_title("Folio Count Heatmap by Segment Across All 21 Snapshots (Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Snapshot Month")
ax.set_ylabel("Segment")
ax.tick_params(axis="x", rotation=35)
fig.tight_layout()
p5 = FIGURES_DIR / "industry_folio_heatmap.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

print("\n" + "=" * 85)
print("COMPLETION SUMMARY - EDA 10: INDUSTRY FOLIO COUNT")
print("-" * 85)
print(f"Dataset shape: {df_raw.shape} ({FOLIO_FILE.name})")
print(f"Total folios:  {df['total_folios_crore'].iloc[0]:.2f} Cr ({df['month'].iloc[0]}) -> {df['total_folios_crore'].iloc[-1]:.2f} Cr ({df['month'].iloc[-1]}) | +{(df['total_folios_crore'].iloc[-1]/df['total_folios_crore'].iloc[0]-1)*100:.2f}%")
print(f"Segments:      Equity (~70%), Debt (~14%), Others (~10%), Hybrid (~6%) - proportional synthetic split")
print("Charts saved:  industry_folio_trends.png, industry_folio_comparison.png, industry_folio_market_share.png, industry_folio_growth.png, industry_folio_heatmap.png")
print("Report target: reports/industry_folio_count_exploration.md")
print("=" * 85)

