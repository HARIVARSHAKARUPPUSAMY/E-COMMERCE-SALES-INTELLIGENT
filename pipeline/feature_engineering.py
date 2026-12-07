"""Feature engineering module for temporal, transactional, and customer-level features."""

from __future__ import annotations

import pandas as pd


def engineer_features(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Create standardized time, revenue, and customer behavioral features."""
    df = clean_df.copy()

    # Ensure datetime
    df["Order Date"] = pd.to_datetime(df["Order Date"])

    # Temporal dimensions
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.strftime("%b")
    df["Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str)
    df["Weekday"] = df["Order Date"].dt.day_name()
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)

    # Consistent Revenue definition: Quantity * Unit Price * (1 - Discount)
    df["Revenue"] = (df["Quantity"] * df["Unit Price"] * (1.0 - df["Discount"])).round(2)

    # Customer-level aggregations mapped back to transactional records
    cust_stats = (
        df.groupby("Customer ID")
        .agg(
            cust_orders=("Order ID", "nunique"),
            cust_total_spend=("Revenue", "sum"),
        )
    )
    cust_stats["cust_aov"] = (cust_stats["cust_total_spend"] / cust_stats["cust_orders"]).round(2)

    df["Customer Purchase Frequency"] = df["Customer ID"].map(cust_stats["cust_orders"])
    df["Average Order Value"] = df["Customer ID"].map(cust_stats["cust_aov"])

    return df
