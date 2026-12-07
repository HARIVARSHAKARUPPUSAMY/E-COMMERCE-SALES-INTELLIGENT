"""Data cleaning, validation, and quality auditing pipeline."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List

import numpy as np
import pandas as pd

from pipeline.config import CLEANING_ASSUMPTIONS


@dataclass
class CleaningAuditReport:
    raw_rows: int
    raw_columns: int
    missing_values_before: Dict[str, int]
    duplicates_removed: int
    invalid_order_date_removed: int
    invalid_quantity_removed: int
    invalid_unit_price_removed: int
    missing_discount_imputed: int
    missing_categorical_imputed: int
    whitespace_standardized: int
    total_amount_reconciled: int
    clean_rows: int
    retention_rate_pct: float
    assumptions: List[str]

    def to_dict(self) -> dict:
        return asdict(self)


def clean_ecommerce_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningAuditReport]:
    """Validate, clean, and standardize raw transactional e-commerce data."""
    df = raw_df.copy()
    raw_rows, raw_cols = df.shape

    missing_before = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}

    # 1. Standardize string whitespace & casing before deduplication
    str_cols = ["Order ID", "Customer ID", "Product ID", "Product Category", "Product Name", "Payment Method", "Region"]
    ws_count = 0
    for col in ["Payment Method", "Region"]:
        non_null = df[col].notna()
        orig = df.loc[non_null, col].astype(str)
        cleaned = orig.str.strip().str.title()
        # Preserve exact acronym 'Buy Now Pay Later'
        cleaned = cleaned.replace({"Buy Now Pay Later": "Buy Now Pay Later"})
        ws_count += int((orig != cleaned).sum())
        df.loc[non_null, col] = cleaned

    for col in ["Order ID", "Customer ID", "Product ID", "Product Category", "Product Name"]:
        non_null = df[col].notna()
        df.loc[non_null, col] = df.loc[non_null, col].astype(str).str.strip()

    # 2. Remove exact duplicate transactions
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["Order ID", "Product ID"], keep="first").copy()
    duplicates_removed = before_dedup - len(df)

    # 3. Date conversion & invalid Order Date removal
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    invalid_date_mask = df["Order Date"].isna()
    invalid_order_date_removed = int(invalid_date_mask.sum())
    df = df[~invalid_date_mask].copy()

    # 4. Numeric coercion & invalid Quantity / Unit Price checks
    for num_col in ["Quantity", "Unit Price", "Discount", "Total Amount"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    invalid_qty_mask = df["Quantity"].isna() | (df["Quantity"] <= 0)
    invalid_quantity_removed = int(invalid_qty_mask.sum())
    df = df[~invalid_qty_mask].copy()
    df["Quantity"] = df["Quantity"].astype(int)

    invalid_price_mask = df["Unit Price"].isna() | (df["Unit Price"] <= 0)
    invalid_unit_price_removed = int(invalid_price_mask.sum())
    df = df[~invalid_price_mask].copy()

    # 5. Impute missing Discount (0.0) & clip to valid [0.0, 0.70]
    missing_discount_imputed = int(df["Discount"].isna().sum())
    df["Discount"] = df["Discount"].fillna(0.0).clip(0.0, 0.70)

    # 6. Impute missing Payment Method / Region with 'Unknown'
    missing_cat_imputed = int(df["Payment Method"].isna().sum() + df["Region"].isna().sum())
    df["Payment Method"] = df["Payment Method"].fillna("Unknown")
    df["Region"] = df["Region"].fillna("Unknown")

    # 7. Revenue calculation validation: Quantity * Unit Price * (1 - Discount)
    expected_total = (df["Quantity"] * df["Unit Price"] * (1.0 - df["Discount"])).round(2)
    mismatch_mask = df["Total Amount"].isna() | ((df["Total Amount"] - expected_total).abs() > 0.05)
    total_amount_reconciled = int(mismatch_mask.sum())
    df["Total Amount"] = expected_total

    # Sort chronologically for clean time-series analysis
    df = df.sort_values("Order Date").reset_index(drop=True)

    clean_rows = len(df)
    retention_pct = round((clean_rows / raw_rows) * 100.0, 2)

    audit = CleaningAuditReport(
        raw_rows=raw_rows,
        raw_columns=raw_cols,
        missing_values_before=missing_before,
        duplicates_removed=duplicates_removed,
        invalid_order_date_removed=invalid_order_date_removed,
        invalid_quantity_removed=invalid_quantity_removed,
        invalid_unit_price_removed=invalid_unit_price_removed,
        missing_discount_imputed=missing_discount_imputed,
        missing_categorical_imputed=missing_cat_imputed,
        whitespace_standardized=ws_count,
        total_amount_reconciled=total_amount_reconciled,
        clean_rows=clean_rows,
        retention_rate_pct=retention_pct,
        assumptions=CLEANING_ASSUMPTIONS,
    )

    return df, audit
