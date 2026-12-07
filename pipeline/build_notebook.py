"""Programmatic Jupyter Notebook builder and real-kernel executor using nbformat & nbclient."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

from pipeline.config import NOTEBOOKS_DIR


def build_and_execute_notebook(out_path: Path = NOTEBOOKS_DIR / "ecommerce_sales_intelligence.ipynb") -> Path:
    """Construct the complete analytical Jupyter Notebook and execute all cells via Python kernel."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()
    cells = []

    def md(text: str):
        cells.append(nbf.v4.new_markdown_cell(text.strip()))

    def code(src: str):
        cells.append(nbf.v4.new_code_cell(src.strip()))

    md("""
# E-Commerce Sales Intelligence: Customer Segmentation, Revenue Trend Analysis & Business Insights

**Author:** Senior Data Analytics & BI Team  
**Tech Stack:** Python 3.11, Pandas, NumPy, Matplotlib, Seaborn  

> **SYNTHETIC DATASET DISCLOSURE:** All transactional records analyzed in this notebook are reproducibly generated synthetic data (`RANDOM_SEED = 42`) simulating 12 months of multi-region e-commerce operations across 2025. Simulated outcomes are strictly for analytical methodology demonstration and must not be represented as actual company financial performance.

## Business Questions Addressed
1. Which months generate the highest and lowest revenue?
2. Which product categories contribute the most to total revenue?
3. Who are the most valuable customers?
4. What percentage of revenue comes from the top 10% of customers?
5. How does revenue change month over month?
6. Which categories require improvement?
7. What business strategies can improve customer retention and sales?
""")

    md("## 1. Environment Setup & Modular Pipeline Imports")
    code("""
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

from pipeline.config import PALETTE, CATEGORY_COLORS, RAW_DATA_PATH, CLEAN_DATA_PATH, SYNTHETIC_DATA_DISCLOSURE
from pipeline.data_generator import generate_synthetic_dataset
from pipeline.data_cleaning import clean_ecommerce_data
from pipeline.feature_engineering import engineer_features
from pipeline.analytics import run_comprehensive_analysis

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 120
pd.set_option("display.max_columns", 25)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

print("Environment initialized. Project root:", PROJECT_ROOT)
print(SYNTHETIC_DATA_DISCLOSURE)
""")

    md("## 2. Synthetic Dataset Generation & Structural Inspection")
    code("""
raw_df = generate_synthetic_dataset()
print(f"Raw dataset shape: {raw_df.shape[0]:,} rows x {raw_df.shape[1]} columns")
print("\\nColumn Data Types & Non-Null Counts:")
print(raw_df.info())
raw_df.head(8)
""")

    md("## 3. Data Cleaning, Validation & Quality Audit")
    code("""
clean_df, audit = clean_ecommerce_data(raw_df)

print("=== DATA QUALITY AUDIT SUMMARY ===")
print(f"Raw Rows:                       {audit.raw_rows:,}")
print(f"Exact Duplicates Removed:       {audit.duplicates_removed}")
print(f"Invalid Order Dates Removed:    {audit.invalid_order_date_removed}")
print(f"Non-Positive Quantity Removed:  {audit.invalid_quantity_removed}")
print(f"Invalid Unit Price Removed:     {audit.invalid_unit_price_removed}")
print(f"Missing Discounts Imputed:      {audit.missing_discount_imputed}")
print(f"Missing Region/Payment Imputed: {audit.missing_categorical_imputed}")
print(f"Whitespace/Casing Standardized: {audit.whitespace_standardized}")
print(f"Total Amount Reconciled:        {audit.total_amount_reconciled}")
print(f"Clean Validated Rows:           {audit.clean_rows:,} ({audit.retention_rate_pct:.2f}% retention)")

print("\\nRemaining Null Values After Cleaning:")
print(clean_df.isna().sum())
""")

    md("## 4. Feature Engineering")
    code("""
df = engineer_features(clean_df)
df.to_csv(CLEAN_DATA_PATH, index=False)

engineered_cols = [
    "Order ID", "Order Date", "Year", "Month", "Month Name", "Quarter",
    "Weekday", "Order Month", "Revenue", "Customer Purchase Frequency", "Average Order Value"
]
print("Clean & feature-engineered dataset saved to:", CLEAN_DATA_PATH)
df[engineered_cols].head(8)
""")

    md("## 5. Exploratory Data Analysis (EDA)")
    code("""
summary = run_comprehensive_analysis(df)
k = summary["kpis"]

kpi_table = pd.DataFrame([
    {"Metric": "Total Net Revenue", "Value": f"${k['total_revenue']:,.2f}"},
    {"Metric": "Validated Orders", "Value": f"{k['total_orders']:,}"},
    {"Metric": "Total Units Sold", "Value": f"{k['total_units']:,}"},
    {"Metric": "Unique Customers", "Value": f"{k['unique_customers']:,}"},
    {"Metric": "Average Order Value (AOV)", "Value": f"${k['average_order_value']:,.2f}"},
    {"Metric": "Mean Discount Depth", "Value": f"{k['avg_discount_pct']:.2f}%"},
    {"Metric": "Avg Orders per Customer", "Value": f"{k['orders_per_customer']:.2f}"},
    {"Metric": "Avg Revenue per Customer", "Value": f"${k['revenue_per_customer']:,.2f}"},
])
display(kpi_table)
print("\\nNumerical Summary Statistics:")
df[["Quantity", "Unit Price", "Discount", "Revenue"]].describe().T
""")

    md("## 6. Monthly Revenue Trend & Month-over-Month Growth (`pct_change()`)")
    code("""
monthly_df = pd.DataFrame(summary["monthly"]["records"])
display(monthly_df[["Order Month", "Month Name", "revenue", "orders", "units", "aov", "mom_growth_pct"]])

m_info = summary["monthly"]
print(f"Highest Revenue Month: {m_info['highest_month']['month_name']} (${m_info['highest_month']['revenue']:,.2f})")
print(f"Lowest Revenue Month:  {m_info['lowest_month']['month_name']} (${m_info['lowest_month']['revenue']:,.2f})")
print(f"Peak-to-Trough Ratio:  {m_info['peak_to_trough_ratio']:.2f}x")
print(f"Best MoM Growth:       {m_info['best_mom_growth']['month_name']} (+{m_info['best_mom_growth']['pct']:.2f}%)")
print(f"Sharpest MoM Decline:  {m_info['worst_mom_decline']['month_name']} ({m_info['worst_mom_decline']['pct']:.2f}%)")

fig, ax1 = plt.subplots(figsize=(11, 4.8))
ax1.plot(monthly_df["Month Name"], monthly_df["revenue"], marker="o", color=PALETTE["cobalt"], linewidth=2.4, label="Revenue ($)")
ax1.fill_between(monthly_df["Month Name"], monthly_df["revenue"], color=PALETTE["cobalt"], alpha=0.08)
ax1.set_title("Monthly Revenue Trend (2025)", fontweight="bold", loc="left")
ax1.set_ylabel("Revenue (USD)")
ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
plt.tight_layout()
plt.show()
""")

    md("## 7. Product Category Analysis, Stacked Composition & Monthly Pivot Table")
    code("""
cat_df = pd.DataFrame(summary["categories"]["records"])
display(cat_df)

pivot_df = pd.DataFrame.from_dict(summary["categories"]["pivot_matrix"], orient="index")
pivot_df = pivot_df.reindex(summary["categories"]["pivot_months"])[summary["categories"]["pivot_categories"]]
print("\\nMonthly-Category Revenue Pivot Table ($):")
display(pivot_df)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
cat_sorted = cat_df.sort_values("revenue", ascending=True)
axes[0].barh(cat_sorted["Product Category"], cat_sorted["revenue"], color=CATEGORY_COLORS[:len(cat_sorted)][::-1])
axes[0].set_title("Total Revenue by Product Category", fontweight="bold", loc="left")
axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))

pivot_df.plot(kind="bar", stacked=True, color=CATEGORY_COLORS[:len(pivot_df.columns)], ax=axes[1])
axes[1].set_title("Monthly Stacked Revenue by Category", fontweight="bold", loc="left")
axes[1].yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
axes[1].legend(fontsize=7.5, loc="upper left")
plt.setp(axes[1].get_xticklabels(), rotation=0)
plt.tight_layout()
plt.show()

fig, ax = plt.subplots(figsize=(11, 4.8))
sns.heatmap(pivot_df.T / 1000.0, annot=True, fmt=".1f", cmap="YlGnBu", linewidths=0.5, ax=ax, cbar_kws={"label": "Revenue ($K)"})
ax.set_title("Monthly x Product Category Revenue Heatmap ($ Thousands)", fontweight="bold", loc="left")
plt.tight_layout()
plt.show()
""")

    md("## 8. Customer Segmentation & Empirical Pareto Test")
    code("""
cu = summary["customers"]
print(f"Total Active Customers:         {cu['total_customers']}")
print(f"Top 10% Customers ({cu['top_10_pct_count']} buyers):   ${cu['top_10_pct_revenue']:,.2f} ({cu['top_10_pct_share']:.2f}% of revenue)")
print(f"Top 20% Customers ({cu['top_20_pct_count']} buyers):   ${cu['top_20_pct_revenue']:,.2f} ({cu['top_20_pct_share']:.2f}% of revenue)")
print(f"Variance vs. 80/20 Benchmark:   {cu['pareto_delta_from_80']:+.2f} percentage points")
print(f"H1->H2 Declining Cohort (>50%): {cu['declining_h2_count']} buyers (${cu['declining_h1_at_risk_revenue']:,.2f} prior H1 spend)")

print("\\nTop 10 Highest-Value Customers:")
top10_df = pd.DataFrame(cu["top_10_customers"])
display(top10_df)

print("\\nCustomer Value Segments:")
display(pd.DataFrame(cu["segments"]))

pareto_pts = pd.DataFrame(cu["pareto_curve"])
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(pareto_pts["customer_pct"], pareto_pts["cum_revenue_pct"], color=PALETTE["cobalt"], linewidth=2.5, label="Cumulative Revenue Curve")
ax.axhline(80.0, color=PALETTE["amber"], linestyle="--", label="80% Pareto Benchmark")
ax.axvline(20.0, color=PALETTE["muted"], linestyle=":", label="Top 20% Customer Threshold")
ax.scatter([10, 20], [cu["top_10_pct_share"], cu["top_20_pct_share"]], color=PALETTE["crimson"], s=70, zorder=5)
ax.set_title("Customer Cumulative Revenue Curve (Empirical Pareto Test)", fontweight="bold", loc="left")
ax.set_xlabel("Cumulative Share of Customers (Ranked Highest to Lowest %)")
ax.set_ylabel("Cumulative Share of Revenue (%)")
ax.legend()
plt.tight_layout()
plt.show()
""")

    md("## 9. Regional, Payment Method & Order Value Distribution")
    code("""
reg_df = pd.DataFrame(summary["regions"])
pay_df = pd.DataFrame(summary["payments"])
print("Regional Sales Breakdown:")
display(reg_df)
print("\\nPayment Method Breakdown:")
display(pay_df)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.4))
ax1.bar(reg_df["Region"], reg_df["revenue"], color=[PALETTE["cobalt"], PALETTE["teal"], PALETTE["indigo"], PALETTE["amber"]])
ax1.set_title("Revenue by Region", fontweight="bold", loc="left")
ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))

order_totals = df.groupby("Order ID")["Revenue"].sum()
sns.histplot(order_totals, bins=30, kde=True, color=PALETTE["teal"], ax=ax2)
ax2.axvline(order_totals.mean(), color=PALETTE["crimson"], linestyle="--", label=f"Mean ${order_totals.mean():,.2f}")
ax2.axvline(order_totals.median(), color=PALETTE["navy"], linestyle="-.", label=f"Median ${order_totals.median():,.2f}")
ax2.set_title("Order Value Distribution", fontweight="bold", loc="left")
ax2.legend()
plt.tight_layout()
plt.show()
""")

    md("## 10. Actionable Business Recommendations (Evidence-Backed)")
    code("""
for rec in summary["recommendations"]:
    print(f"[{rec['id']}] {rec['title']}")
    print(f"  Evidence: {rec['evidence']}")
    print(f"  Action:   {rec['action']}")
    print(f"  Impact:   {rec['expected_impact']}\\n")
""")

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "version": "3.11.2",
        },
    }

    with open(out_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    # Execute the notebook using nbclient so all cell outputs & inline plots are real and persisted
    client = NotebookClient(
        nb,
        timeout=180,
        kernel_name="python3",
        resources={"metadata": {"path": str(out_path.parent)}},
    )
    client.execute()

    with open(out_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    return out_path
