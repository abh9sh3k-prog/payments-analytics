"""
analyze_and_visualize.py
-------------------------
Runs every named query in sql/kpi_queries.sql against payments.db,
saves each result as a CSV report, and builds a set of styled charts
(using seaborn on top of matplotlib) that together act as a static
"dashboard" - no external BI tool required.

Run this after generate_transactions.py and load_to_sqlite.py.
"""

import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DB_PATH = "payments.db"
SQL_PATH = "sql/kpi_queries.sql"
OUTPUT_DIR = "outputs"
CHART_DIR = os.path.join(OUTPUT_DIR, "charts")

# A consistent, professional look for every chart in the project.
sns.set_theme(style="whitegrid")
ACCENT = "#5F259F"   # purple accent - nods to the payments/fintech theme
PALETTE = "Purples_r"


def load_named_queries(sql_path):
    """Parses queries.sql into a dict of {query_name: sql_text}."""
    with open(sql_path, "r") as f:
        content = f.read()

    queries = {}
    current_name = None
    current_lines = []

    for line in content.splitlines():
        if line.strip().startswith("-- name:"):
            if current_name:
                queries[current_name] = "\n".join(current_lines).strip()
            current_name = line.split("-- name:")[1].strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_name:
        queries[current_name] = "\n".join(current_lines).strip()

    return queries


def run_queries(conn, queries):
    results = {}
    for name, sql in queries.items():
        results[name] = pd.read_sql_query(sql, conn)
        print(f"Ran query '{name}' -> {len(results[name])} rows")
    return results


def save_reports(results, outdir):
    os.makedirs(outdir, exist_ok=True)
    for name, df in results.items():
        path = os.path.join(outdir, f"{name}.csv")
        df.to_csv(path, index=False)
        print(f"Saved {path}")


def chart_daily_trend(daily, chart_dir):
    """Line chart: daily transaction volume and success rate (dual axis)."""
    daily = daily.copy()
    daily["date"] = pd.to_datetime(daily["date"])

    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax2 = ax1.twinx()

    ax1.bar(daily["date"], daily["total_transactions"], color="#D9C4EC", label="Total Transactions")
    ax2.plot(daily["date"], daily["success_rate_pct"], color=ACCENT, linewidth=2, label="Success Rate %")

    ax1.set_ylabel("Total Transactions")
    ax2.set_ylabel("Success Rate (%)")
    ax2.set_ylim(90, 100)
    ax1.set_title("Daily Transaction Volume & Success Rate", fontsize=13, fontweight="bold")
    fig.autofmt_xdate(rotation=45)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "01_daily_trend.png"), dpi=150)
    plt.close()


def chart_category_performance(category, chart_dir):
    """Bar chart: total transaction value by merchant category."""
    category = category.sort_values("total_value", ascending=True)
    plt.figure(figsize=(9, 6))
    sns.barplot(data=category, y="merchant_category", x="total_value", palette=PALETTE, hue="merchant_category", legend=False)
    plt.title("Total Transaction Value by Merchant Category", fontsize=13, fontweight="bold")
    plt.xlabel("Total Value (₹)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "02_category_value.png"), dpi=150)
    plt.close()


def chart_category_failure_rate(category, chart_dir):
    """Bar chart: failure rate by category, sorted worst-first."""
    category = category.sort_values("failure_rate_pct", ascending=False)
    plt.figure(figsize=(9, 6))
    sns.barplot(data=category, y="merchant_category", x="failure_rate_pct", palette=PALETTE, hue="merchant_category", legend=False)
    plt.title("Failure Rate (%) by Merchant Category", fontsize=13, fontweight="bold")
    plt.xlabel("Failure Rate (%)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "03_category_failure_rate.png"), dpi=150)
    plt.close()


def chart_payment_method_mix(methods, chart_dir):
    """Donut chart: share of transactions by payment method."""
    plt.figure(figsize=(7, 7))
    colors = sns.color_palette(PALETTE, n_colors=len(methods))
    wedges, texts, autotexts = plt.pie(
        methods["pct_of_total"],
        labels=methods["payment_method"],
        autopct="%1.1f%%",
        startangle=90,
        colors=colors,
        wedgeprops=dict(width=0.4),
    )
    plt.title("Payment Method Mix", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "04_payment_method_mix.png"), dpi=150)
    plt.close()


def chart_city_performance(city, chart_dir):
    """Grouped bar chart: success rate by city, colored by city tier."""
    city = city.sort_values("success_rate_pct", ascending=True)
    plt.figure(figsize=(9, 6))
    sns.barplot(data=city, y="city", x="success_rate_pct", hue="city_tier", palette=PALETTE, dodge=False)
    plt.title("Transaction Success Rate by City (colored by tier)", fontsize=13, fontweight="bold")
    plt.xlabel("Success Rate (%)")
    plt.ylabel("")
    plt.xlim(90, 100)
    plt.legend(title="City Tier")
    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "05_city_success_rate.png"), dpi=150)
    plt.close()


def chart_hourly_pattern(hourly, chart_dir):
    """Area chart: transaction volume by hour of day."""
    plt.figure(figsize=(10, 5))
    plt.fill_between(hourly["hour"], hourly["total_transactions"], color="#D9C4EC")
    plt.plot(hourly["hour"], hourly["total_transactions"], color=ACCENT, linewidth=2)
    plt.title("Transaction Volume by Hour of Day", fontsize=13, fontweight="bold")
    plt.xlabel("Hour (24h)")
    plt.ylabel("Total Transactions")
    plt.xticks(range(0, 24, 2))
    plt.tight_layout()
    plt.savefig(os.path.join(chart_dir, "06_hourly_pattern.png"), dpi=150)
    plt.close()


def print_summary(results):
    """Prints a quick executive summary to the console, like a report header."""
    daily = results["daily_kpis"]
    category = results["category_performance"]
    methods = results["payment_method_mix"]

    total_txns = daily["total_transactions"].sum()
    total_value = daily["total_value"].sum()
    avg_success = round(daily["success_rate_pct"].mean(), 2)
    top_category = category.sort_values("total_value", ascending=False).iloc[0]["merchant_category"]
    top_method = methods.sort_values("pct_of_total", ascending=False).iloc[0]["payment_method"]

    print("\n" + "=" * 50)
    print("EXECUTIVE SUMMARY")
    print("=" * 50)
    print(f"Total Transactions:      {total_txns:,}")
    print(f"Total Value:             ₹{total_value:,.2f}")
    print(f"Avg Daily Success Rate:  {avg_success}%")
    print(f"Top Category by Value:   {top_category}")
    print(f"Most Used Payment Method:{top_method}")
    print("=" * 50)


def main():
    conn = sqlite3.connect(DB_PATH)
    queries = load_named_queries(SQL_PATH)
    results = run_queries(conn, queries)
    conn.close()

    save_reports(results, OUTPUT_DIR)
    os.makedirs(CHART_DIR, exist_ok=True)

    chart_daily_trend(results["daily_kpis"], CHART_DIR)
    chart_category_performance(results["category_performance"], CHART_DIR)
    chart_category_failure_rate(results["category_performance"], CHART_DIR)
    chart_payment_method_mix(results["payment_method_mix"], CHART_DIR)
    chart_city_performance(results["city_performance"], CHART_DIR)
    chart_hourly_pattern(results["hourly_pattern"], CHART_DIR)

    print(f"\nSaved 6 charts to {CHART_DIR}")
    print_summary(results)
    print("\nDone. Everything is in outputs/ - no external BI tool needed.")


if __name__ == "__main__":
    main()
