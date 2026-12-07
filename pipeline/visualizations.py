"""Publication-grade Matplotlib & Seaborn chart generation module (300 DPI PNG exports)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

from pipeline.config import CATEGORY_COLORS, CHARTS_DIR, PALETTE


def _configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": PALETTE["border"],
        "axes.linewidth": 0.8,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "font.family": "DejaVu Sans",
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "text.color": PALETTE["navy"],
        "axes.labelcolor": PALETTE["slate"],
        "xtick.color": PALETTE["slate"],
        "ytick.color": PALETTE["slate"],
    })


def _add_footer(fig: plt.Figure, text: str = "Source: Synthetic E-Commerce Transaction Dataset (2025, n=clean validated orders)") -> None:
    fig.text(
        0.015, 0.01, text,
        fontsize=7.5, color=PALETTE["muted"], style="italic",
    )


def generate_all_charts(df: pd.DataFrame, summary: Dict, output_dir: Path = CHARTS_DIR) -> Dict[str, Path]:
    """Generate and export all 9 analytical charts as 300 DPI PNG files."""
    _configure_style()
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Monthly Revenue Trend & MoM Growth
    m_df = pd.DataFrame(summary["monthly"]["records"])
    fig, ax1 = plt.subplots(figsize=(11.5, 5.8))
    ax2 = ax1.twinx()

    ax2.bar(
        m_df["Month Name"], m_df["orders"],
        color="#CBD5E1", alpha=0.45, width=0.52, label="Order Volume", zorder=1,
    )
    ax1.plot(
        m_df["Month Name"], m_df["revenue"],
        color=PALETTE["cobalt"], marker="o", linewidth=2.6, markersize=7,
        label="Monthly Revenue ($)", zorder=4,
    )
    ax1.fill_between(m_df["Month Name"], m_df["revenue"], color=PALETTE["cobalt"], alpha=0.08, zorder=2)

    # Highlight peak and trough months
    max_idx = m_df["revenue"].idxmax()
    min_idx = m_df["revenue"].idxmin()
    ax1.scatter([m_df.loc[max_idx, "Month Name"]], [m_df.loc[max_idx, "revenue"]], color=PALETTE["teal"], s=110, zorder=5)
    ax1.scatter([m_df.loc[min_idx, "Month Name"]], [m_df.loc[min_idx, "revenue"]], color=PALETTE["crimson"], s=110, zorder=5)

    for i, row in m_df.iterrows():
        offset_y = 14 if i != min_idx else -22
        va = "bottom" if i != min_idx else "top"
        label = f"${row['revenue']/1000:.1f}k"
        if i > 0:
            sign = "+" if row["mom_growth_pct"] >= 0 else ""
            label += f"\n({sign}{row['mom_growth_pct']:.1f}%)"
        ax1.annotate(
            label,
            (row["Month Name"], row["revenue"]),
            textcoords="offset points", xytext=(0, offset_y),
            ha="center", va=va, fontsize=7.8, fontweight="bold" if i in (max_idx, min_idx) else "normal",
            color=PALETTE["teal"] if i == max_idx else (PALETTE["crimson"] if i == min_idx else PALETTE["navy"]),
        )

    ax1.set_title("Monthly Revenue Trend, Order Volume & MoM Growth (2025)", pad=16, loc="left")
    ax1.set_ylabel("Total Revenue (USD)")
    ax2.set_ylabel("Order Count", color=PALETTE["muted"])
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax1.set_ylim(0, m_df["revenue"].max() * 1.25)
    ax2.set_ylim(0, m_df["orders"].max() * 1.85)
    ax2.grid(False)
    ax1.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=PALETTE["border"])
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p1 = output_dir / "01_monthly_revenue_trend.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)
    saved["monthly_trend"] = p1

    # 2. Category-Wise Revenue Bar Chart
    c_df = pd.DataFrame(summary["categories"]["records"]).sort_values("revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    colors_sorted = CATEGORY_COLORS[:len(c_df)][::-1]
    bars = ax.barh(c_df["Product Category"], c_df["revenue"], color=colors_sorted, height=0.58)
    for bar, (_, row) in zip(bars, c_df.iterrows()):
        ax.text(
            bar.get_width() + c_df["revenue"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"${row['revenue']:,.0f}  ({row['revenue_share_pct']:.1f}% | AOV ${row['aov']:,.2f})",
            va="center", ha="left", fontsize=8.8, color=PALETTE["navy"], fontweight="medium",
        )
    ax.set_title("Revenue & Average Order Value by Product Category", pad=14, loc="left")
    ax.set_xlabel("Total Revenue (USD)")
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlim(0, c_df["revenue"].max() * 1.38)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p2 = output_dir / "02_category_revenue_bar.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    saved["category_bar"] = p2

    # 3. Revenue Contribution Donut Chart
    c_desc = pd.DataFrame(summary["categories"]["records"])
    fig, ax = plt.subplots(figsize=(9.5, 6.0))
    wedges, texts, autotexts = ax.pie(
        c_desc["revenue"],
        labels=None,
        autopct="%1.1f%%",
        pctdistance=0.78,
        startangle=140,
        colors=CATEGORY_COLORS[:len(c_desc)],
        wedgeprops={"width": 0.42, "edgecolor": "#FFFFFF", "linewidth": 2},
    )
    for at in autotexts:
        at.set_color("#FFFFFF")
        at.set_fontsize(8.5)
        at.set_fontweight("bold")

    total_rev = summary["kpis"]["total_revenue"]
    ax.text(0, 0.06, f"${total_rev:,.0f}", ha="center", va="center", fontsize=16, fontweight="bold", color=PALETTE["navy"])
    ax.text(0, -0.10, "Total Revenue", ha="center", va="center", fontsize=9.5, color=PALETTE["muted"])

    legend_labels = [
        f"{r['Product Category']} (${r['revenue']:,.0f} · {r['revenue_share_pct']:.1f}%)"
        for _, r in c_desc.iterrows()
    ]
    ax.legend(wedges, legend_labels, title="Product Categories", loc="center left", bbox_to_anchor=(0.95, 0.5), frameon=False, fontsize=9)
    ax.set_title("Product Category Revenue Share Distribution", pad=14, loc="left")
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p3 = output_dir / "03_category_revenue_donut.png"
    fig.savefig(p3, dpi=300)
    plt.close(fig)
    saved["category_donut"] = p3

    # 4. Top 10 Valuable Customers Chart
    t10 = pd.DataFrame(summary["customers"]["top_10_customers"]).sort_values("total_spend", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    bars = ax.barh(t10["customer_id"], t10["total_spend"], color=PALETTE["teal"], height=0.60)
    for bar, (_, row) in zip(bars, t10.iterrows()):
        ax.text(
            bar.get_width() + t10["total_spend"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"${row['total_spend']:,.2f}  ({int(row['order_count'])} orders · AOV ${row['avg_spend_per_order']:,.2f})",
            va="center", ha="left", fontsize=8.5, color=PALETTE["navy"],
        )
    ax.set_title("Top 10 Highest-Value Customers by Cumulative Spend", pad=14, loc="left")
    ax.set_xlabel("Total Customer Spend (USD)")
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlim(0, t10["total_spend"].max() * 1.40)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p4 = output_dir / "04_top10_customers.png"
    fig.savefig(p4, dpi=300)
    plt.close(fig)
    saved["top10_customers"] = p4

    # 5. Customer Pareto Analysis Chart
    cust_agg = (
        df.groupby("Customer ID", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
        .reset_index(drop=True)
    )
    cust_agg["cust_pct"] = (np.arange(1, len(cust_agg) + 1) / len(cust_agg)) * 100.0
    cust_agg["cum_rev_pct"] = (cust_agg["Revenue"].cumsum() / cust_agg["Revenue"].sum()) * 100.0
    cust_agg["decile"] = pd.qcut(cust_agg.index, 10, labels=[f"D{i}" for i in range(1, 11)])
    decile_df = cust_agg.groupby("decile", observed=False)["Revenue"].sum().reset_index()
    decile_df["rev_pct"] = (decile_df["Revenue"] / cust_agg["Revenue"].sum()) * 100.0
    decile_df["cum_pct"] = decile_df["rev_pct"].cumsum()

    fig, ax1 = plt.subplots(figsize=(10.8, 5.8))
    ax2 = ax1.twinx()
    x_pos = np.arange(len(decile_df))
    ax1.bar(x_pos, decile_df["rev_pct"], color=PALETTE["cobalt"], alpha=0.78, width=0.58, label="Decile Revenue Share (%)")
    ax2.plot(x_pos, decile_df["cum_pct"], color=PALETTE["navy"], marker="o", linewidth=2.4, label="Cumulative Revenue (%)")

    top10_share = summary["customers"]["top_10_pct_share"]
    top20_share = summary["customers"]["top_20_pct_share"]
    ax2.axhline(80.0, color=PALETTE["amber"], linestyle="--", linewidth=1.4, label="80% Pareto Benchmark")
    ax2.scatter([0, 1], [top10_share, top20_share], color=PALETTE["crimson"], s=85, zorder=5)
    ax2.annotate(
        f"Top 10% Customers:\n{top10_share:.1f}% of Revenue",
        xy=(0, top10_share), xytext=(1.3, max(25, top10_share - 6)),
        arrowprops={"arrowstyle": "->", "color": PALETTE["crimson"], "lw": 1.2},
        fontsize=9, fontweight="bold", color=PALETTE["crimson"],
    )
    ax2.annotate(
        f"Top 20% Customers:\n{top20_share:.1f}% of Revenue",
        xy=(1, top20_share), xytext=(2.6, min(92, top20_share + 4)),
        arrowprops={"arrowstyle": "->", "color": PALETTE["navy"], "lw": 1.2},
        fontsize=9, fontweight="bold", color=PALETTE["navy"],
    )

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([f"Top {i*10}%" if i == 1 else f"{(i-1)*10}-{i*10}%" for i in range(1, 11)], fontsize=8.5)
    ax1.set_xlabel("Customer Spend Deciles (Ranked Highest to Lowest)")
    ax1.set_ylabel("Decile Share of Total Revenue (%)")
    ax2.set_ylabel("Cumulative Revenue (%)")
    ax1.set_ylim(0, max(45, decile_df["rev_pct"].max() * 1.25))
    ax2.set_ylim(0, 108)
    ax2.grid(False)
    ax1.spines["top"].set_visible(False)
    ax2.spines["top"].set_visible(False)
    ax1.set_title("Customer Revenue Concentration: Empirical Pareto Test", pad=14, loc="left")

    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="center right", frameon=True, facecolor="#FFFFFF", edgecolor=PALETTE["border"])
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p5 = output_dir / "05_customer_pareto_chart.png"
    fig.savefig(p5, dpi=300)
    plt.close(fig)
    saved["pareto"] = p5

    # 6. Region-Wise Sales Comparison
    r_df = pd.DataFrame(summary["regions"])
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.5, 5.0))
    bars_l = ax_l.bar(r_df["Region"], r_df["revenue"], color=[PALETTE["cobalt"], PALETTE["teal"], PALETTE["indigo"], PALETTE["amber"]], width=0.55)
    for b, (_, row) in zip(bars_l, r_df.iterrows()):
        ax_l.text(b.get_x() + b.get_width() / 2, b.get_height() + r_df["revenue"].max() * 0.02, f"${row['revenue']:,.0f}\n({row['revenue_share_pct']:.1f}%)", ha="center", va="bottom", fontsize=8.5)
    ax_l.set_title("Total Revenue by Region", pad=12, loc="left")
    ax_l.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_l.set_ylim(0, r_df["revenue"].max() * 1.22)
    ax_l.spines["top"].set_visible(False)
    ax_l.spines["right"].set_visible(False)

    bars_r = ax_r.bar(r_df["Region"], r_df["aov"], color=PALETTE["slate"], width=0.50)
    for b, (_, row) in zip(bars_r, r_df.iterrows()):
        ax_r.text(b.get_x() + b.get_width() / 2, b.get_height() + r_df["aov"].max() * 0.02, f"${row['aov']:,.2f}\n({int(row['orders'])} orders)", ha="center", va="bottom", fontsize=8.5)
    ax_r.set_title("Average Order Value (AOV) & Order Volume by Region", pad=12, loc="left")
    ax_r.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_r.set_ylim(0, r_df["aov"].max() * 1.25)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p6 = output_dir / "06_region_sales_comparison.png"
    fig.savefig(p6, dpi=300)
    plt.close(fig)
    saved["region_comparison"] = p6

    # 7. Monthly Category Heatmap (Pivot Table)
    pivot_df = pd.DataFrame.from_dict(summary["categories"]["pivot_matrix"], orient="index")
    pivot_df = pivot_df.reindex(summary["categories"]["pivot_months"])[summary["categories"]["pivot_categories"]]
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    sns.heatmap(
        pivot_df.T / 1000.0,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        linewidths=0.6,
        linecolor="#FFFFFF",
        cbar_kws={"label": "Revenue ($ Thousands)"},
        ax=ax,
    )
    ax.set_title("Monthly Revenue Heatmap by Product Category ($ Thousands)", pad=14, loc="left")
    ax.set_xlabel("Order Month (2025)")
    ax.set_ylabel("")
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p7 = output_dir / "07_monthly_category_heatmap.png"
    fig.savefig(p7, dpi=300)
    plt.close(fig)
    saved["monthly_category_heatmap"] = p7

    # 8. Order Value Distribution & Payment Method Split
    fig, (ax_hist, ax_pay) = plt.subplots(1, 2, figsize=(11.8, 5.0))
    order_totals = df.groupby("Order ID")["Revenue"].sum()
    sns.histplot(order_totals, bins=32, kde=True, color=PALETTE["cobalt"], edgecolor="#FFFFFF", alpha=0.72, ax=ax_hist)
    mean_val = float(order_totals.mean())
    med_val = float(order_totals.median())
    ax_hist.axvline(mean_val, color=PALETTE["crimson"], linestyle="--", linewidth=1.6, label=f"Mean: ${mean_val:,.2f}")
    ax_hist.axvline(med_val, color=PALETTE["teal"], linestyle="-.", linewidth=1.6, label=f"Median: ${med_val:,.2f}")
    ax_hist.set_title("Order Value Distribution (Skewness Check)", pad=12, loc="left")
    ax_hist.set_xlabel("Order Revenue (USD)")
    ax_hist.set_ylabel("Number of Orders")
    ax_hist.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_hist.legend(frameon=True, facecolor="#FFFFFF")
    ax_hist.spines["top"].set_visible(False)
    ax_hist.spines["right"].set_visible(False)

    pay_df = pd.DataFrame(summary["payments"]).sort_values("revenue", ascending=True)
    bars_p = ax_pay.barh(pay_df["Payment Method"], pay_df["revenue"], color=PALETTE["indigo"], height=0.56)
    for b, (_, row) in zip(bars_p, pay_df.iterrows()):
        ax_pay.text(b.get_width() + pay_df["revenue"].max() * 0.02, b.get_y() + b.get_height() / 2, f"${row['revenue']:,.0f} ({row['order_share_pct']:.1f}% orders)", va="center", fontsize=8.3)
    ax_pay.set_title("Revenue & Order Share by Payment Method", pad=12, loc="left")
    ax_pay.set_xlabel("Total Revenue (USD)")
    ax_pay.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_pay.set_xlim(0, pay_df["revenue"].max() * 1.45)
    ax_pay.spines["top"].set_visible(False)
    ax_pay.spines["right"].set_visible(False)

    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p8 = output_dir / "08_order_distribution_and_payment.png"
    fig.savefig(p8, dpi=300)
    plt.close(fig)
    saved["order_dist_payment"] = p8

    # 9. Stacked Monthly Category Performance Bar Chart
    fig, ax = plt.subplots(figsize=(11.5, 5.5))
    pivot_df.plot(
        kind="bar",
        stacked=True,
        color=CATEGORY_COLORS[:len(pivot_df.columns)],
        width=0.64,
        ax=ax,
    )
    ax.set_title("Monthly Stacked Revenue Composition by Product Category", pad=14, loc="left")
    ax.set_xlabel("Order Month (2025)")
    ax.set_ylabel("Total Revenue (USD)")
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    plt.setp(ax.get_xticklabels(), rotation=0)
    ax.legend(title="Category", bbox_to_anchor=(1.01, 1), loc="upper left", frameon=False, fontsize=8.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _add_footer(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    p9 = output_dir / "09_monthly_category_stacked.png"
    fig.savefig(p9, dpi=300)
    plt.close(fig)
    saved["monthly_category_stacked"] = p9

    return saved
