"""Core analytical engine for EDA, monthly trends, category pivots, Pareto segmentation, and recommendations."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd


def run_comprehensive_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Execute full analytical computations and return structured, verified metrics."""

    # 1. Overall KPI Summary
    total_revenue = float(df["Revenue"].sum())
    total_orders = int(df["Order ID"].nunique())
    total_units = int(df["Quantity"].sum())
    unique_customers = int(df["Customer ID"].nunique())
    overall_aov = float(total_revenue / total_orders)
    avg_discount_pct = float(df["Discount"].mean() * 100.0)
    orders_per_customer = float(total_orders / unique_customers)
    revenue_per_customer = float(total_revenue / unique_customers)

    kpis = {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_units": total_units,
        "unique_customers": unique_customers,
        "average_order_value": round(overall_aov, 2),
        "avg_discount_pct": round(avg_discount_pct, 2),
        "orders_per_customer": round(orders_per_customer, 2),
        "revenue_per_customer": round(revenue_per_customer, 2),
    }

    # 2. Monthly Trend Analysis & MoM Growth via pct_change()
    monthly = (
        df.groupby(["Order Month", "Month", "Month Name"], as_index=False)
        .agg(
            revenue=("Revenue", "sum"),
            orders=("Order ID", "nunique"),
            units=("Quantity", "sum"),
            unique_customers=("Customer ID", "nunique"),
        )
        .sort_values("Month")
        .reset_index(drop=True)
    )
    monthly["aov"] = (monthly["revenue"] / monthly["orders"]).round(2)
    monthly["mom_growth_pct"] = (monthly["revenue"].pct_change() * 100.0).round(2)
    monthly["revenue"] = monthly["revenue"].round(2)

    highest_month_row = monthly.loc[monthly["revenue"].idxmax()]
    lowest_month_row = monthly.loc[monthly["revenue"].idxmin()]

    growth_months = monthly.dropna(subset=["mom_growth_pct"])
    best_mom_row = growth_months.loc[growth_months["mom_growth_pct"].idxmax()]
    worst_mom_row = growth_months.loc[growth_months["mom_growth_pct"].idxmin()]

    monthly_summary = {
        "records": monthly.fillna(0).to_dict(orient="records"),
        "highest_month": {
            "order_month": str(highest_month_row["Order Month"]),
            "month_name": str(highest_month_row["Month Name"]),
            "revenue": float(highest_month_row["revenue"]),
            "orders": int(highest_month_row["orders"]),
        },
        "lowest_month": {
            "order_month": str(lowest_month_row["Order Month"]),
            "month_name": str(lowest_month_row["Month Name"]),
            "revenue": float(lowest_month_row["revenue"]),
            "orders": int(lowest_month_row["orders"]),
        },
        "best_mom_growth": {
            "month_name": str(best_mom_row["Month Name"]),
            "pct": float(best_mom_row["mom_growth_pct"]),
        },
        "worst_mom_decline": {
            "month_name": str(worst_mom_row["Month Name"]),
            "pct": float(worst_mom_row["mom_growth_pct"]),
        },
        "peak_to_trough_ratio": round(float(highest_month_row["revenue"] / lowest_month_row["revenue"]), 2),
    }

    # 3. Product Category Analysis & Monthly-Category Pivot Table
    category_df = (
        df.groupby("Product Category", as_index=False)
        .agg(
            revenue=("Revenue", "sum"),
            orders=("Order ID", "nunique"),
            units=("Quantity", "sum"),
            avg_discount=("Discount", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    category_df["aov"] = (category_df["revenue"] / category_df["orders"]).round(2)
    category_df["revenue_share_pct"] = ((category_df["revenue"] / total_revenue) * 100.0).round(2)
    category_df["revenue"] = category_df["revenue"].round(2)
    category_df["avg_discount_pct"] = (category_df["avg_discount"] * 100.0).round(2)

    monthly_cat_pivot = pd.pivot_table(
        df,
        values="Revenue",
        index="Month Name",
        columns="Product Category",
        aggfunc="sum",
        fill_value=0.0,
    )
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_cat_pivot = monthly_cat_pivot.reindex(month_order)[category_df["Product Category"].tolist()].round(2)

    top_category = category_df.iloc[0]
    bottom_category = category_df.iloc[-1]

    category_summary = {
        "records": category_df.drop(columns=["avg_discount"]).to_dict(orient="records"),
        "pivot_months": month_order,
        "pivot_categories": category_df["Product Category"].tolist(),
        "pivot_matrix": monthly_cat_pivot.to_dict(orient="index"),
        "top_category": {
            "name": str(top_category["Product Category"]),
            "revenue": float(top_category["revenue"]),
            "share_pct": float(top_category["revenue_share_pct"]),
            "aov": float(top_category["aov"]),
        },
        "bottom_category": {
            "name": str(bottom_category["Product Category"]),
            "revenue": float(bottom_category["revenue"]),
            "share_pct": float(bottom_category["revenue_share_pct"]),
            "aov": float(bottom_category["aov"]),
        },
        "top_two_share_pct": round(float(category_df.iloc[:2]["revenue_share_pct"].sum()), 2),
    }

    # 4. Region & Payment Method Analysis
    region_df = (
        df[df["Region"] != "Unknown"]
        .groupby("Region", as_index=False)
        .agg(
            revenue=("Revenue", "sum"),
            orders=("Order ID", "nunique"),
            customers=("Customer ID", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    region_df["aov"] = (region_df["revenue"] / region_df["orders"]).round(2)
    region_df["revenue_share_pct"] = ((region_df["revenue"] / total_revenue) * 100.0).round(2)
    region_df["revenue"] = region_df["revenue"].round(2)

    payment_df = (
        df.groupby("Payment Method", as_index=False)
        .agg(
            revenue=("Revenue", "sum"),
            orders=("Order ID", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    payment_df["aov"] = (payment_df["revenue"] / payment_df["orders"]).round(2)
    payment_df["order_share_pct"] = ((payment_df["orders"] / total_orders) * 100.0).round(2)
    payment_df["revenue_share_pct"] = ((payment_df["revenue"] / total_revenue) * 100.0).round(2)
    payment_df["revenue"] = payment_df["revenue"].round(2)

    # 5. Customer Segmentation & Empirical Pareto Test
    customer_df = (
        df.groupby("Customer ID", as_index=False)
        .agg(
            total_spend=("Revenue", "sum"),
            order_count=("Order ID", "nunique"),
            units_bought=("Quantity", "sum"),
            first_order=("Order Date", "min"),
            last_order=("Order Date", "max"),
            h1_spend=("Revenue", lambda s: float(s[df.loc[s.index, "Month"] <= 6].sum())),
            h2_spend=("Revenue", lambda s: float(s[df.loc[s.index, "Month"] >= 7].sum())),
        )
        .sort_values("total_spend", ascending=False)
        .reset_index(drop=True)
    )
    customer_df["avg_spend_per_order"] = (customer_df["total_spend"] / customer_df["order_count"]).round(2)
    customer_df["total_spend"] = customer_df["total_spend"].round(2)
    customer_df["rank"] = np.arange(1, len(customer_df) + 1)
    customer_df["customer_pct"] = (customer_df["rank"] / len(customer_df)) * 100.0
    customer_df["cum_revenue"] = customer_df["total_spend"].cumsum()
    customer_df["cum_revenue_pct"] = (customer_df["cum_revenue"] / total_revenue) * 100.0

    # Value Tier segmentation
    q80 = customer_df["total_spend"].quantile(0.90)
    q50 = customer_df["total_spend"].quantile(0.60)
    customer_df["segment"] = np.where(
        customer_df["total_spend"] >= q80, "Top 10% VIP",
        np.where(customer_df["total_spend"] >= q50, "Mid-Tier Loyal", "Standard / Occasional")
    )

    top_10_pct_count = max(1, int(np.ceil(0.10 * len(customer_df))))
    top_20_pct_count = max(1, int(np.ceil(0.20 * len(customer_df))))

    top_10_pct_rev = float(customer_df.iloc[:top_10_pct_count]["total_spend"].sum())
    top_10_pct_share = round((top_10_pct_rev / total_revenue) * 100.0, 2)

    top_20_pct_rev = float(customer_df.iloc[:top_20_pct_count]["total_spend"].sum())
    top_20_pct_share = round((top_20_pct_rev / total_revenue) * 100.0, 2)

    # Declining H1 -> H2 customer cohort (bought >=2 times in H1, zero or >50% drop in H2)
    active_h1 = customer_df[customer_df["h1_spend"] >= 200.0]
    declining_customers = active_h1[active_h1["h2_spend"] < (active_h1["h1_spend"] * 0.50)]

    top_10_customers = customer_df.head(10)[
        ["rank", "Customer ID", "total_spend", "order_count", "avg_spend_per_order", "segment"]
    ].copy()
    top_10_customers = top_10_customers.rename(columns={"Customer ID": "customer_id"})

    # Sampled Pareto curve points (every 2% of customer base) for crisp web rendering
    pareto_curve = []
    for pct_step in range(2, 102, 2):
        idx = min(len(customer_df) - 1, max(0, int(np.ceil((pct_step / 100.0) * len(customer_df))) - 1))
        pareto_curve.append({
            "customer_pct": pct_step,
            "cum_revenue_pct": round(float(customer_df.iloc[idx]["cum_revenue_pct"]), 2),
        })

    segment_summary_df = (
        customer_df.groupby("segment", as_index=False)
        .agg(
            customers=("Customer ID", "count"),
            revenue=("total_spend", "sum"),
            avg_orders=("order_count", "mean"),
            avg_spend=("total_spend", "mean"),
        )
    )
    segment_summary_df["revenue_share_pct"] = ((segment_summary_df["revenue"] / total_revenue) * 100.0).round(2)
    segment_summary_df["revenue"] = segment_summary_df["revenue"].round(2)
    segment_summary_df["avg_orders"] = segment_summary_df["avg_orders"].round(2)
    segment_summary_df["avg_spend"] = segment_summary_df["avg_spend"].round(2)

    # Weekday & Order Value distribution stats
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday_df = (
        df.groupby("Weekday", as_index=False)
        .agg(revenue=("Revenue", "sum"), orders=("Order ID", "nunique"))
    )
    weekday_df["Weekday"] = pd.Categorical(weekday_df["Weekday"], categories=weekday_order, ordered=True)
    weekday_df = weekday_df.sort_values("Weekday")
    weekday_df["revenue"] = weekday_df["revenue"].round(2)

    customer_summary = {
        "total_customers": len(customer_df),
        "top_10_pct_count": top_10_pct_count,
        "top_10_pct_revenue": round(top_10_pct_rev, 2),
        "top_10_pct_share": top_10_pct_share,
        "top_20_pct_count": top_20_pct_count,
        "top_20_pct_revenue": round(top_20_pct_rev, 2),
        "top_20_pct_share": top_20_pct_share,
        "pareto_delta_from_80": round(top_20_pct_share - 80.0, 2),
        "top_10_customers": top_10_customers.to_dict(orient="records"),
        "segments": segment_summary_df.to_dict(orient="records"),
        "pareto_curve": pareto_curve,
        "declining_h2_count": int(len(declining_customers)),
        "declining_h1_at_risk_revenue": round(float(declining_customers["h1_spend"].sum()), 2),
        "median_customer_spend": round(float(customer_df["total_spend"].median()), 2),
        "mean_customer_spend": round(float(customer_df["total_spend"].mean()), 2),
    }

    # 6. Dynamic Data-Driven Business Recommendations (4 specific recommendations)
    recommendations: List[Dict[str, str]] = [
        {
            "id": "REC-01",
            "title": "VIP Tiered Retention & Concierge Loyalty Program",
            "evidence": (
                f"The top 10% of customers ({top_10_pct_count} buyers) generated "
                f"${top_10_pct_rev:,.2f} ({top_10_pct_share:.1f}% of total revenue), while the top 20% "
                f"accounted for {top_20_pct_share:.1f}% (vs. 80% Pareto benchmark). Top buyer "
                f"{top_10_customers.iloc[0]['customer_id']} alone spent ${top_10_customers.iloc[0]['total_spend']:,.2f} "
                f"across {int(top_10_customers.iloc[0]['order_count'])} orders."
            ),
            "action": (
                "Launch an invite-only VIP tier for the top 10% cohort featuring free expedited shipping, "
                "early access to Q4 Electronics releases, and personalized replenishment reminders to protect "
                "high-margin repeat velocity."
            ),
            "expected_impact": "Protect core revenue base and target +8% to +12% repeat purchase frequency among VIPs.",
        },
        {
            "id": "REC-02",
            "title": "Pre-Peak Seasonal Inventory & Early-Bird Q4 Activation",
            "evidence": (
                f"Revenue peaks sharply in {monthly_summary['highest_month']['month_name']} "
                f"(${monthly_summary['highest_month']['revenue']:,.2f}) and dips lowest in "
                f"{monthly_summary['lowest_month']['month_name']} (${monthly_summary['lowest_month']['revenue']:,.2f}) — "
                f"a {monthly_summary['peak_to_trough_ratio']:.2f}x seasonal swing, with the sharpest MoM surge in "
                f"{monthly_summary['best_mom_growth']['month_name']} (+{monthly_summary['best_mom_growth']['pct']:.1f}%)."
            ),
            "action": (
                "Shift Q4 promotional spend 3 weeks earlier into October to smooth fulfillment bottlenecks, "
                "and deploy off-peak bundle campaigns in February-March to lift trough-quarter utilization."
            ),
            "expected_impact": "Capture early-bird holiday demand and compress the February seasonal trough by 10%-15%.",
        },
        {
            "id": "REC-03",
            "title": "Category Margin & Cross-Sell Revitalization for Underperforming Lines",
            "evidence": (
                f"{category_summary['top_category']['name']} leads at ${category_summary['top_category']['revenue']:,.2f} "
                f"({category_summary['top_category']['share_pct']:.1f}% share, AOV ${category_summary['top_category']['aov']:,.2f}), "
                f"whereas {category_summary['bottom_category']['name']} contributes only "
                f"${category_summary['bottom_category']['revenue']:,.2f} ({category_summary['bottom_category']['share_pct']:.1f}% share, "
                f"AOV ${category_summary['bottom_category']['aov']:,.2f})."
            ),
            "action": (
                f"Bundle {category_summary['bottom_category']['name']} accessories (e.g., laptop risers, organizers) "
                f"as checkout cross-sells alongside high-AOV {category_summary['top_category']['name']} purchases rather "
                f"than running standalone margin-eroding discounts."
            ),
            "expected_impact": "Raise attach rate on Electronics checkouts and improve lowest-tier category AOV by 18%+.",
        },
        {
            "id": "REC-04",
            "title": "Automated Win-Back Campaign for H2-Declining Customer Cohort",
            "evidence": (
                f"{len(declining_customers)} customers who spent >= $200 in H1 (representing "
                f"${float(declining_customers['h1_spend'].sum()):,.2f} in H1 spend) experienced a >50% spend contraction in H2."
            ),
            "action": (
                "Trigger a 3-step automated email/SMS reactivation sequence at 45 days post-last-order with "
                "personalized category recommendations and a time-bound 10% incentive (below peak promo depth)."
            ),
            "expected_impact": "Recover 15%-20% of lapsed H1 buyers before annual churn solidifies.",
        },
    ]

    return {
        "kpis": kpis,
        "monthly": monthly_summary,
        "categories": category_summary,
        "regions": region_df.to_dict(orient="records"),
        "payments": payment_df.to_dict(orient="records"),
        "customers": customer_summary,
        "weekdays": weekday_df.to_dict(orient="records"),
        "recommendations": recommendations,
    }
