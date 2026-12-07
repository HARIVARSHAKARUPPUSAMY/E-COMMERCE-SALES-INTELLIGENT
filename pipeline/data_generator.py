"""Reproducible synthetic e-commerce transaction dataset generator.

NOTE: All generated records are synthetic (fixed seed=42) and simulate 12 months
of multi-region online retail transactions for analytical demonstration only.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pipeline.config import (
    ANALYSIS_YEAR,
    DATA_DIR,
    RANDOM_SEED,
    RAW_DATA_PATH,
    TARGET_RAW_RECORDS,
)

PRODUCT_CATALOG = {
    "Electronics": [
        ("EL-101", "Noise-Canceling Wireless Headphones", 189.99),
        ("EL-102", "4K Ultra-HD Portable Monitor", 279.50),
        ("EL-103", "Smart Fitness & Sleep Watch", 219.00),
        ("EL-104", "Mechanical Wireless Keyboard", 129.99),
        ("EL-105", "USB-C GaN 100W Fast Charger", 54.99),
    ],
    "Home & Kitchen": [
        ("HK-201", "Precision Espresso Machine", 315.00),
        ("HK-202", "HEPA Smart Air Purifier", 174.99),
        ("HK-203", "Cast Iron Dutch Oven 6Qt", 98.50),
        ("HK-204", "Stainless Thermal Blender", 139.00),
        ("HK-205", "Organic Cotton Percale Sheet Set", 84.00),
    ],
    "Apparel & Footwear": [
        ("AF-301", "All-Weather Running Sneakers", 118.00),
        ("AF-302", "Merino Wool Travel Pullover", 92.00),
        ("AF-303", "Waterproof Packable Shell Jacket", 145.00),
        ("AF-304", "Stretch Chino Tailored Trousers", 68.50),
        ("AF-305", "Leather Minimalist Crossbody Bag", 112.00),
    ],
    "Beauty & Personal Care": [
        ("BP-401", "Sonic Facial Cleansing Brush", 78.00),
        ("BP-402", "Vitamin C Barrier Repair Serum", 46.50),
        ("BP-403", "Ionic Fast-Dry Hair Dryer", 124.00),
        ("BP-404", "Botanical Scalp & Hair Oil", 34.00),
        ("BP-405", "Hydrating Mineral SPF Set", 42.00),
    ],
    "Sports & Outdoors": [
        ("SO-501", "Carbon Fiber Trekking Poles", 89.99),
        ("SO-502", "Insulated 32oz Camp Flask", 36.00),
        ("SO-503", "Adjustable Dumbbell Pair 50lb", 199.00),
        ("SO-504", "Ultralight 2-Person Backpacking Tent", 229.00),
        ("SO-505", "GripPro Natural Cork Yoga Mat", 64.00),
    ],
    "Books & Office": [
        ("BO-601", "Ergonomic Laptop Riser Stand", 44.00),
        ("BO-602", "Hardcover Strategy & Analytics Compendium", 32.50),
        ("BO-603", "Refillable Fountain Pen Gift Set", 39.00),
        ("BO-604", "Desk Cable Management Organizer", 24.99),
        ("BO-605", "Dotted Leatherbound Project Journal", 22.00),
    ],
}

REGIONS = ["North America", "Europe", "Asia-Pacific", "Latin America"]
REGION_WEIGHTS = [0.42, 0.28, 0.20, 0.10]

PAYMENT_METHODS = ["Credit Card", "Digital Wallet", "Debit Card", "Bank Transfer", "Buy Now Pay Later"]
PAYMENT_WEIGHTS = [0.44, 0.27, 0.15, 0.08, 0.06]

# Monthly volume weights reflecting realistic retail seasonality (Feb trough, Nov/Dec peak)
MONTH_WEIGHTS = np.array([
    0.068,  # Jan
    0.052,  # Feb (lowest seasonal month)
    0.066,  # Mar
    0.072,  # Apr
    0.078,  # May
    0.080,  # Jun
    0.089,  # Jul (mid-year sale)
    0.082,  # Aug
    0.084,  # Sep
    0.091,  # Oct
    0.116,  # Nov (Black Friday / Cyber Monday)
    0.122,  # Dec (Holiday peak)
])
MONTH_WEIGHTS = MONTH_WEIGHTS / MONTH_WEIGHTS.sum()

CATEGORY_BASE_WEIGHTS = {
    "Electronics": 0.24,
    "Home & Kitchen": 0.20,
    "Apparel & Footwear": 0.21,
    "Beauty & Personal Care": 0.14,
    "Sports & Outdoors": 0.12,
    "Books & Office": 0.09,
}


def generate_synthetic_dataset(
    n_records: int = TARGET_RAW_RECORDS,
    seed: int = RANDOM_SEED,
    save_path=RAW_DATA_PATH,
) -> pd.DataFrame:
    """Generate a realistic synthetic e-commerce transaction dataset with controlled anomalies."""
    rng = np.random.default_rng(seed)

    # Create 420 customers across 4 behavioral cohorts for realistic spend concentration
    n_customers = 420
    customer_ids = [f"CUST-{1001 + i}" for i in range(n_customers)]
    cohort_probs = [0.08, 0.24, 0.43, 0.25]  # VIP, Loyal, Regular, Occasional/Declining
    customer_cohorts = rng.choice(
        ["VIP", "Loyal", "Regular", "Occasional"],
        size=n_customers,
        p=cohort_probs,
    )

    # Assign order propensity weights per customer
    cohort_order_weights = np.where(
        customer_cohorts == "VIP", 6.8,
        np.where(customer_cohorts == "Loyal", 2.7,
        np.where(customer_cohorts == "Regular", 1.1, 0.42))
    )
    # Add individual Pareto heterogeneity within cohorts
    cohort_order_weights *= rng.lognormal(mean=0.0, sigma=0.45, size=n_customers)
    customer_probs = cohort_order_weights / cohort_order_weights.sum()

    # Reserve 18 slots for deliberate duplicate rows so total raw rows == n_records
    n_duplicates = 18
    n_base = n_records - n_duplicates

    categories = list(PRODUCT_CATALOG.keys())
    cat_probs = np.array([CATEGORY_BASE_WEIGHTS[c] for c in categories])
    cat_probs /= cat_probs.sum()

    records = []
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    for idx in range(n_base):
        order_id = f"ORD-{ANALYSIS_YEAR}-{10001 + idx}"
        cust_idx = int(rng.choice(n_customers, p=customer_probs))
        cust_id = customer_ids[cust_idx]
        cohort = customer_cohorts[cust_idx]

        # Occasional cohort buys primarily in H1 (creates realistic declining-activity cohort)
        if cohort == "Occasional":
            occ_weights = MONTH_WEIGHTS * np.array([1.4, 1.3, 1.4, 1.3, 1.2, 1.1, 0.8, 0.7, 0.6, 0.5, 0.4, 0.4])
            occ_weights /= occ_weights.sum()
            month = int(rng.choice(np.arange(1, 13), p=occ_weights))
        else:
            month = int(rng.choice(np.arange(1, 13), p=MONTH_WEIGHTS))

        day = int(rng.integers(1, days_in_month[month - 1] + 1))
        hour = int(rng.integers(7, 23))
        minute = int(rng.integers(0, 60))
        order_date = f"{ANALYSIS_YEAR}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:00"

        # Seasonal modulation for Sports & Electronics
        m_cat_probs = cat_probs.copy()
        if month in (5, 6, 7, 8):
            m_cat_probs[categories.index("Sports & Outdoors")] *= 1.45
        if month in (11, 12):
            m_cat_probs[categories.index("Electronics")] *= 1.38
            m_cat_probs[categories.index("Home & Kitchen")] *= 1.20
        if cohort == "VIP":
            m_cat_probs[categories.index("Electronics")] *= 1.45
            m_cat_probs[categories.index("Home & Kitchen")] *= 1.30
            m_cat_probs[categories.index("Books & Office")] *= 0.45
        m_cat_probs /= m_cat_probs.sum()

        category = str(rng.choice(categories, p=m_cat_probs))
        products = PRODUCT_CATALOG[category]
        prod_id, prod_name, base_price = products[int(rng.integers(0, len(products)))]

        # Slight realistic price variation (+/- 4%)
        unit_price = round(float(base_price * rng.uniform(0.96, 1.04)), 2)

        # Quantity depends on customer tier & product price
        if cohort == "VIP":
            qty = int(rng.choice([1, 2, 3, 4, 5], p=[0.28, 0.30, 0.22, 0.12, 0.08]))
        elif cohort == "Loyal":
            qty = int(rng.choice([1, 2, 3, 4], p=[0.48, 0.32, 0.14, 0.06]))
        else:
            qty = int(rng.choice([1, 2, 3], p=[0.70, 0.22, 0.08]))

        # Discount probability higher during Jul & Nov-Dec promo events
        promo_boost = 0.15 if month in (7, 11, 12) else 0.0
        discount_options = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25]
        disc_probs = np.array([0.48 - promo_boost, 0.18, 0.16, 0.10 + promo_boost * 0.5, 0.05 + promo_boost * 0.3, 0.03 + promo_boost * 0.2])
        disc_probs = np.clip(disc_probs, 0.01, None)
        disc_probs /= disc_probs.sum()
        discount = float(rng.choice(discount_options, p=disc_probs))

        total_amount = round(qty * unit_price * (1.0 - discount), 2)
        payment = str(rng.choice(PAYMENT_METHODS, p=PAYMENT_WEIGHTS))
        region = str(rng.choice(REGIONS, p=REGION_WEIGHTS))

        records.append({
            "Order ID": order_id,
            "Order Date": order_date,
            "Customer ID": cust_id,
            "Product ID": prod_id,
            "Product Category": category,
            "Product Name": prod_name,
            "Quantity": qty,
            "Unit Price": unit_price,
            "Discount": discount,
            "Total Amount": total_amount,
            "Payment Method": payment,
            "Region": region,
        })

    df = pd.DataFrame(records)

    # Inject deterministic, realistic raw data anomalies for cleaning demonstration
    # 1. Whitespace & inconsistent casing on 20 rows
    ws_idx = rng.choice(df.index, size=20, replace=False)
    df.loc[ws_idx[:10], "Region"] = "  " + df.loc[ws_idx[:10], "Region"].str.lower() + " "
    df.loc[ws_idx[10:], "Payment Method"] = df.loc[ws_idx[10:], "Payment Method"].str.upper() + " "

    # 2. Missing categorical / discount fields (15 rows)
    miss_idx = rng.choice(df.index, size=15, replace=False)
    df.loc[miss_idx[:6], "Discount"] = np.nan
    df.loc[miss_idx[6:11], "Payment Method"] = np.nan
    df.loc[miss_idx[11:], "Region"] = np.nan

    # 3. Invalid transactions: non-positive Quantity (10 rows), invalid Unit Price (8 rows), missing Order Date (7 rows)
    avail = df.index.difference(miss_idx)
    bad_idx = rng.choice(avail, size=25, replace=False)
    df.loc[bad_idx[:5], "Quantity"] = 0
    df.loc[bad_idx[5:10], "Quantity"] = -1
    df.loc[bad_idx[10:14], "Unit Price"] = -19.99
    df.loc[bad_idx[14:18], "Unit Price"] = np.nan
    df.loc[bad_idx[18:25], "Order Date"] = np.nan

    # 4. Corrupted Total Amount on 14 valid rows (simulating upstream ETL calculation bug)
    clean_pool = df.index.difference(bad_idx).difference(miss_idx)
    corrupt_idx = rng.choice(clean_pool, size=14, replace=False)
    df.loc[corrupt_idx, "Total Amount"] = (df.loc[corrupt_idx, "Quantity"] * df.loc[corrupt_idx, "Unit Price"]).round(2) + 12.50

    # 5. Append 18 exact duplicate rows
    dup_rows = df.loc[rng.choice(clean_pool, size=n_duplicates, replace=False)].copy()
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Shuffle deterministically
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(save_path, index=False)
    return df
