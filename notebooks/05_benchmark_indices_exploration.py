"""
EDA 5 - Benchmark Indices Exploration
Covers dataset overview, coverage, performance, volatility, drawdown, correlation,
data-quality checks, and 6 Matplotlib/Seaborn charts.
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

matches = sorted(RAW_DIR.glob("*benchmark_indices*.csv"))
if not matches:
    raise FileNotFoundError("No *benchmark_indices*.csv file found in data/raw/")
BENCH_FILE = matches[0]

TRADING_DAYS_PER_YEAR = 252  # Explicit annualization convention

pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 180)
sns.set_theme(style="whitegrid", palette="deep")

print("=" * 85)
print("EDA 5: BENCHMARK INDICES EXPLORATION")
print("Dataset:", BENCH_FILE)
print(f"Annualization assumption: {TRADING_DAYS_PER_YEAR} trading days/year")
print("=" * 85)

# Load read-only
df_raw = pd.read_csv(BENCH_FILE)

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

benchmarks = sorted(df_raw["index_name"].dropna().unique().tolist())
print(f"Unique Benchmark Names ({len(benchmarks)}):", benchmarks)

# Working copy with parsed datetime & numeric close, sorted per benchmark
df = df_raw.copy()
df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")
df["close_num"] = pd.to_numeric(df["close_value"], errors="coerce")
df = df.sort_values(["index_name", "date_dt"]).reset_index(drop=True)

# ------------------------------------------------------------------
# 2. BENCHMARK COVERAGE & MISSING DATE RANGES
# ------------------------------------------------------------------
print("\n[2] BENCHMARK COVERAGE")
print("-" * 85)
coverage = (
    df.groupby("index_name")
    .agg(
        record_count=("close_num", "size"),
        first_date=("date_dt", "min"),
        last_date=("date_dt", "max"),
    )
    .reset_index()
    .sort_values("index_name")
)
print(coverage.to_string(index=False))

all_dates = set(df["date_dt"].dropna().unique())
print(f"\nOverall Earliest Date: {df['date_dt'].min().date()}")
print(f"Overall Latest Date:   {df['date_dt'].max().date()}")
print(f"Total Unique Trading Dates: {len(all_dates)}")

weekend_rows = int((df["date_dt"].dt.day_of_week >= 5).sum())
print(f"Weekend Records (Sat/Sun): {weekend_rows}")

# Check date gaps relative to weekday calendar & across benchmarks
full_weekdays = pd.date_range(df["date_dt"].min(), df["date_dt"].max(), freq="B")
missing_weekdays = sorted(set(full_weekdays) - all_dates)
print(f"Business-day calendar dates ({df['date_dt'].min().date()}..{df['date_dt'].max().date()}): {len(full_weekdays)}")
print(f"Missing business days (common gaps/holidays): {len(missing_weekdays)}")
if missing_weekdays:
    print("  Sample missing weekdays:", [str(d.date()) for d in missing_weekdays[:15]])

print("\nPer-benchmark dates missing relative to union of dataset dates:")
for name in benchmarks:
    b_dates = set(df.loc[df["index_name"] == name, "date_dt"].dropna().unique())
    diff = sorted(all_dates - b_dates)
    print(f"  {name:16s}: missing {len(diff)} date(s)")

# ------------------------------------------------------------------
# 3 & 4. PERFORMANCE & VOLATILITY ANALYSIS (PER BENCHMARK)
# ------------------------------------------------------------------
print("\n[3 & 4] PERFORMANCE, VOLATILITY & DRAWDOWN ANALYSIS")
print("-" * 85)
print(f"Note: Annualized return = (1 + cum_return)**({TRADING_DAYS_PER_YEAR} / N_returns) - 1")
print(f"Note: Annualized volatility = std(daily_return) * sqrt({TRADING_DAYS_PER_YEAR})")

metrics_rows = []
daily_ret_dict = {}
cum_ret_dict = {}
drawdown_dict = {}

for name in benchmarks:
    sub = df[df["index_name"] == name].sort_values("date_dt").dropna(subset=["date_dt", "close_num"]).copy()
    sub["daily_ret"] = sub["close_num"].pct_change()
    sub["cum_ret"] = sub["close_num"] / sub["close_num"].iloc[0] - 1.0
    sub["running_max"] = sub["close_num"].cummax()
    sub["drawdown"] = (sub["close_num"] / sub["running_max"]) - 1.0

    start_val = float(sub["close_num"].iloc[0])
    end_val = float(sub["close_num"].iloc[-1])
    abs_chg = end_val - start_val
    pct_chg = (end_val / start_val - 1.0) * 100.0
    n_rets = int(sub["daily_ret"].notna().sum())
    avg_daily_ret = float(sub["daily_ret"].mean())
    daily_vol = float(sub["daily_ret"].std(ddof=1))
    ann_ret = ((end_val / start_val) ** (TRADING_DAYS_PER_YEAR / n_rets) - 1.0) * 100.0
    ann_vol = daily_vol * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0
    max_dd = float(sub["drawdown"].min()) * 100.0
    max_dd_date = sub.loc[sub["drawdown"].idxmin(), "date_dt"].date()

    # Daily extreme check
    min_ret = float(sub["daily_ret"].min()) * 100.0
    max_ret = float(sub["daily_ret"].max()) * 100.0

    metrics_rows.append({
        "index_name": name,
        "start_val": round(start_val, 2),
        "end_val": round(end_val, 2),
        "abs_change": round(abs_chg, 2),
        "cum_return_pct": round(pct_chg, 2),
        "avg_daily_ret_pct": round(avg_daily_ret * 100.0, 4),
        "ann_return_pct": round(ann_ret, 2),
        "daily_vol_pct": round(daily_vol * 100.0, 4),
        "ann_vol_pct": round(ann_vol, 2),
        "max_drawdown_pct": round(max_dd, 2),
        "max_dd_date": str(max_dd_date),
        "min_daily_pct": round(min_ret, 2),
        "max_daily_pct": round(max_ret, 2),
    })

    daily_ret_dict[name] = sub.set_index("date_dt")["daily_ret"]
    cum_ret_dict[name] = sub.set_index("date_dt")["cum_ret"] * 100.0
    drawdown_dict[name] = sub.set_index("date_dt")["drawdown"] * 100.0

metrics_df = pd.DataFrame(metrics_rows).sort_values("cum_return_pct", ascending=False).reset_index(drop=True)
print("\nPerformance Summary:")
print(metrics_df[["index_name", "start_val", "end_val", "abs_change", "cum_return_pct", "avg_daily_ret_pct", "ann_return_pct"]].to_string(index=False))

print("\nVolatility & Drawdown Summary:")
print(metrics_df[["index_name", "daily_vol_pct", "ann_vol_pct", "max_drawdown_pct", "max_dd_date", "min_daily_pct", "max_daily_pct"]].to_string(index=False))

best_perf = metrics_df.loc[metrics_df["cum_return_pct"].idxmax()]
worst_perf = metrics_df.loc[metrics_df["cum_return_pct"].idxmin()]
most_vol = metrics_df.loc[metrics_df["ann_vol_pct"].idxmax()]
least_vol = metrics_df.loc[metrics_df["ann_vol_pct"].idxmin()]

print(f"\nHighest Performing Benchmark: {best_perf['index_name']} ({best_perf['cum_return_pct']:+.2f}% cumulative, {best_perf['ann_return_pct']:+.2f}% annualized)")
print(f"Lowest Performing Benchmark:  {worst_perf['index_name']} ({worst_perf['cum_return_pct']:+.2f}% cumulative, {worst_perf['ann_return_pct']:+.2f}% annualized)")
print(f"Most Volatile Benchmark:      {most_vol['index_name']} ({most_vol['ann_vol_pct']:.2f}% annualized vol, max DD {most_vol['max_drawdown_pct']:.2f}%)")
print(f"Least Volatile Benchmark:     {least_vol['index_name']} ({least_vol['ann_vol_pct']:.2f}% annualized vol, max DD {least_vol['max_drawdown_pct']:.2f}%)")

# ------------------------------------------------------------------
# 5. CORRELATION ANALYSIS (DAILY RETURNS)
# ------------------------------------------------------------------
print("\n[5] CORRELATION ANALYSIS (DAILY RETURNS)")
print("-" * 85)
daily_ret_df = pd.DataFrame(daily_ret_dict).dropna(how="all")
corr_matrix = daily_ret_df.corr().round(4)
print(corr_matrix.to_string())

print("\nBenchmark Pairs Sorted by |Correlation| (Top 10):")
pairs = []
cols = corr_matrix.columns.tolist()
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):
        pairs.append((cols[i], cols[j], float(corr_matrix.iloc[i, j])))
pairs_sorted = sorted(pairs, key=lambda x: abs(x[2]), reverse=True)
for a, b, val in pairs_sorted[:10]:
    strength = "Strong" if abs(val) >= 0.7 else ("Moderate" if abs(val) >= 0.4 else "Weak/None")
    print(f"  {a:16s} vs {b:16s}: r = {val:+.4f} ({strength})")

# ------------------------------------------------------------------
# 6. DATA-QUALITY CHECKS (NON-DESTRUCTIVE)
# ------------------------------------------------------------------
print("\n[6] DATA-QUALITY CHECKS")
print("-" * 85)
dup_bench_date = df[df.duplicated(subset=["index_name", "date_dt"], keep=False)]
invalid_close = df[df["close_num"].isna() | (df["close_num"] <= 0)]
invalid_dates = df[df["date_dt"].isna()]

# Extreme single-day jumps (>10% or <-10%)
jump_rows = []
for name, s in daily_ret_dict.items():
    extremes = s[s.abs() > 0.10]
    for dt, r in extremes.items():
        jump_rows.append((name, str(dt.date()), round(float(r * 100), 2)))

print("Missing values (raw):", int(df_raw.isnull().sum().sum()))
print("Exact duplicate rows:", int(df_raw.duplicated().sum()))
print("Duplicate (index_name, date) rows:", len(dup_bench_date))
print("Invalid / non-positive close_value rows:", len(invalid_close))
print("Invalid / unparseable dates:", len(invalid_dates))
print("Extreme daily moves (|return| > 10%):", len(jump_rows))
if jump_rows:
    print("  Details:", jump_rows[:10])

# ------------------------------------------------------------------
# 7. VISUALIZATIONS (6 REQUIRED PNG CHARTS)
# ------------------------------------------------------------------
print("\n[7] GENERATING 6 CHARTS IN reports/figures/")
print("-" * 85)

# 1. benchmark_index_trends.png (Split Equity vs Debt so scales are crystal clear)
equity_names = [b for b in benchmarks if "CRISIL" not in b]
debt_names = [b for b in benchmarks if "CRISIL" in b]

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
for name in equity_names:
    sub = df[df["index_name"] == name].sort_values("date_dt")
    axes[0].plot(sub["date_dt"], sub["close_num"], linewidth=1.4, label=name)
axes[0].set_title("Equity Benchmark Index Levels (2022–2026)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Date")
axes[0].set_ylabel("Index Close Value")
axes[0].legend(fontsize=8.5, loc="upper left")

for name in debt_names:
    sub = df[df["index_name"] == name].sort_values("date_dt")
    axes[1].plot(sub["date_dt"], sub["close_num"], linewidth=1.8, label=name)
axes[1].set_title("Debt Benchmark Index Levels (2022–2026)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Date")
axes[1].set_ylabel("Index Close Value")
axes[1].legend(fontsize=8.5, loc="upper left")
fig.tight_layout()
p1 = FIGURES_DIR / "benchmark_index_trends.png"
fig.savefig(p1, dpi=150)
plt.close(fig)
print("Saved:", p1)

# 2. benchmark_cumulative_returns.png
fig, ax = plt.subplots(figsize=(12.5, 6))
for name in benchmarks:
    s = cum_ret_dict[name]
    ax.plot(s.index, s.values, linewidth=1.6, label=f"{name} ({s.iloc[-1]:+.1f}%)")
ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
ax.set_title("Cumulative Return by Benchmark Index (%, 2022-01-03 Base)", fontsize=13, fontweight="bold")
ax.set_xlabel("Date")
ax.set_ylabel("Cumulative Return (%)")
ax.legend(fontsize=8.5, loc="upper left", ncol=2, frameon=True)
fig.tight_layout()
p2 = FIGURES_DIR / "benchmark_cumulative_returns.png"
fig.savefig(p2, dpi=150)
plt.close(fig)
print("Saved:", p2)

# 3. benchmark_daily_returns.png
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))
ret_melt = daily_ret_df.melt(var_name="index_name", value_name="daily_ret").dropna()
ret_melt["daily_ret_pct"] = ret_melt["daily_ret"] * 100.0
sns.boxplot(data=ret_melt, x="index_name", y="daily_ret_pct", hue="index_name", legend=False, ax=axes[0])
axes[0].set_title("Daily Return Distribution by Benchmark (%)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Benchmark Index")
axes[0].set_ylabel("Daily Return (%)")
axes[0].tick_params(axis="x", rotation=35)

for name in equity_names[:3]:
    sns.kdeplot(daily_ret_dict[name].dropna() * 100.0, ax=axes[1], label=name, linewidth=1.6)
for name in debt_names:
    sns.kdeplot(daily_ret_dict[name].dropna() * 100.0, ax=axes[1], label=name, linewidth=1.4, linestyle="--")
axes[1].set_title("Daily Return Density – Selected Indices (%)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Daily Return (%)")
axes[1].set_ylabel("Density")
axes[1].set_xlim(-4, 4)
axes[1].legend(fontsize=8)
fig.tight_layout()
p3 = FIGURES_DIR / "benchmark_daily_returns.png"
fig.savefig(p3, dpi=150)
plt.close(fig)
print("Saved:", p3)

# 4. benchmark_volatility_comparison.png
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
vol_plot = metrics_df.sort_values("ann_vol_pct", ascending=True)
axes[0].barh(vol_plot["index_name"], vol_plot["ann_vol_pct"], color="#dd8452")
axes[0].set_title(f"Annualized Volatility (%) [{TRADING_DAYS_PER_YEAR} Trading Days]", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Annualized Volatility (%)")
for i, (_, r) in enumerate(vol_plot.iterrows()):
    axes[0].text(r["ann_vol_pct"] + 0.3, i, f"{r['ann_vol_pct']:.2f}%", va="center", fontsize=8.5)
axes[0].set_xlim(0, vol_plot["ann_vol_pct"].max() * 1.2)

dd_plot = metrics_df.sort_values("max_drawdown_pct", ascending=True)
axes[1].barh(dd_plot["index_name"], dd_plot["max_drawdown_pct"], color="#c44e52")
axes[1].set_title("Maximum Drawdown (%)", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Max Drawdown (%)")
for i, (_, r) in enumerate(dd_plot.iterrows()):
    axes[1].text(r["max_drawdown_pct"] - 0.5, i, f"{r['max_drawdown_pct']:.2f}%", va="center", ha="right", fontsize=8.5)
axes[1].set_xlim(dd_plot["max_drawdown_pct"].min() * 1.24, 1)
fig.tight_layout()
p4 = FIGURES_DIR / "benchmark_volatility_comparison.png"
fig.savefig(p4, dpi=150)
plt.close(fig)
print("Saved:", p4)

# 5. benchmark_correlation_heatmap.png
fig, ax = plt.subplots(figsize=(8.5, 6.8))
sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".3f",
    cmap="RdBu_r",
    center=0,
    vmin=-1,
    vmax=1,
    square=True,
    linewidths=0.5,
    ax=ax,
)
ax.set_title("Daily Return Correlation Matrix – Benchmark Indices", fontsize=13, fontweight="bold")
fig.tight_layout()
p5 = FIGURES_DIR / "benchmark_correlation_heatmap.png"
fig.savefig(p5, dpi=150)
plt.close(fig)
print("Saved:", p5)

# 6. benchmark_drawdown.png
fig, ax = plt.subplots(figsize=(12.5, 6))
for name in benchmarks:
    s = drawdown_dict[name]
    ax.plot(s.index, s.values, linewidth=1.3, label=f"{name} (min {s.min():.1f}%)")
ax.axhline(0, color="gray", linestyle="--", linewidth=0.8)
ax.set_title("Drawdown Over Time – Benchmark Indices (%)", fontsize=13, fontweight="bold")
ax.set_xlabel("Date")
ax.set_ylabel("Drawdown from Peak (%)")
ax.legend(fontsize=8.5, loc="lower left", ncol=2, frameon=True)
fig.tight_layout()
p6 = FIGURES_DIR / "benchmark_drawdown.png"
fig.savefig(p6, dpi=150)
plt.close(fig)
print("Saved:", p6)

print("\n" + "=" * 85)
print("EDA 5: BENCHMARK INDICES EXPLORATION COMPLETED SUCCESSFULLY")
print("=" * 85)
