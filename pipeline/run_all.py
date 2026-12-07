"""Master end-to-end orchestrator for E-Commerce Sales Intelligence deliverables."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from pipeline.analytics import run_comprehensive_analysis
from pipeline.build_notebook import build_and_execute_notebook
from pipeline.config import (
    CHARTS_DIR,
    CLEAN_DATA_PATH,
    DELIVERABLES_DIR,
    NOTEBOOKS_DIR,
    PUBLIC_ARTIFACTS_DIR,
    RAW_DATA_PATH,
    SUMMARY_JSON_PATH,
    SYNTHETIC_DATA_DISCLOSURE,
)
from pipeline.data_cleaning import clean_ecommerce_data
from pipeline.data_generator import generate_synthetic_dataset
from pipeline.feature_engineering import engineer_features
from pipeline.report_generator import (
    generate_executive_brief_pdf,
    generate_full_report_pdf,
    generate_presentation_pptx,
)
from pipeline.visualizations import generate_all_charts


def main() -> None:
    print("1/6 Generating reproducible synthetic transactional dataset...")
    raw_df = generate_synthetic_dataset()

    print("2/6 Executing data cleaning & quality audit...")
    clean_df, audit = clean_ecommerce_data(raw_df)

    print("3/6 Engineering temporal & customer behavioral features...")
    featured_df = engineer_features(clean_df)
    featured_df.to_csv(CLEAN_DATA_PATH, index=False)

    print("4/6 Computing statistical & BI aggregations...")
    summary = run_comprehensive_analysis(featured_df)
    audit_dict = audit.to_dict()

    print("5/6 Rendering 300-DPI Matplotlib & Seaborn visualizations...")
    chart_paths = generate_all_charts(featured_df, summary, CHARTS_DIR)

    print("6/6 Generating PDF Executive Brief, Full PDF Report, PPTX Deck & Executed Notebook...")
    brief_pdf = generate_executive_brief_pdf(
        summary, audit_dict, chart_paths, DELIVERABLES_DIR / "Executive_Business_Brief.pdf"
    )
    full_pdf = generate_full_report_pdf(
        summary, audit_dict, chart_paths, DELIVERABLES_DIR / "Ecommerce_Sales_Intelligence_Report.pdf"
    )
    pptx_deck = generate_presentation_pptx(
        summary, audit_dict, chart_paths, DELIVERABLES_DIR / "Ecommerce_Sales_Intelligence_Deck.pptx"
    )
    nb_path = build_and_execute_notebook(NOTEBOOKS_DIR / "ecommerce_sales_intelligence.ipynb")

    # Save structured JSON for the interactive web dashboard (single source of truth)
    SUMMARY_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Include all 420 customer aggregates + top 50 sample transactions for interactive web filtering
    cust_table = (
        featured_df.groupby("Customer ID", as_index=False)
        .agg(
            total_spend=("Revenue", "sum"),
            order_count=("Order ID", "nunique"),
            units=("Quantity", "sum"),
            primary_region=("Region", lambda s: s.mode().iloc[0] if len(s) else "Unknown"),
            h1_spend=("Revenue", lambda s: float(s[featured_df.loc[s.index, "Month"] <= 6].sum())),
            h2_spend=("Revenue", lambda s: float(s[featured_df.loc[s.index, "Month"] >= 7].sum())),
        )
        .sort_values("total_spend", ascending=False)
        .reset_index(drop=True)
    )
    cust_table["aov"] = (cust_table["total_spend"] / cust_table["order_count"]).round(2)
    cust_table["total_spend"] = cust_table["total_spend"].round(2)
    cust_table["h1_spend"] = cust_table["h1_spend"].round(2)
    cust_table["h2_spend"] = cust_table["h2_spend"].round(2)
    cust_table["rank"] = cust_table.index + 1

    # Compact transactional payload for dynamic client-side category/region/month slicing
    tx_records = featured_df[
        ["Order ID", "Order Month", "Month", "Month Name", "Customer ID", "Product Category", "Product Name", "Quantity", "Unit Price", "Discount", "Revenue", "Payment Method", "Region"]
    ].copy()

    payload = {
        "disclosure": SYNTHETIC_DATA_DISCLOSURE,
        "audit": audit_dict,
        "summary": summary,
        "customer_directory": cust_table.head(60).rename(columns={"Customer ID": "customer_id"}).to_dict(orient="records"),
        "transactions": tx_records.to_dict(orient="records"),
        "artifacts": {
            "notebook": "/artifacts/ecommerce_sales_intelligence.ipynb",
            "clean_csv": "/artifacts/clean_ecommerce_transactions.csv",
            "raw_csv": "/artifacts/raw_ecommerce_transactions.csv",
            "brief_pdf": "/artifacts/Executive_Business_Brief.pdf",
            "report_pdf": "/artifacts/Ecommerce_Sales_Intelligence_Report.pdf",
            "pptx_deck": "/artifacts/Ecommerce_Sales_Intelligence_Deck.pptx",
            "charts": [f"/artifacts/charts/{p.name}" for p in sorted(CHARTS_DIR.glob("*.png"))],
        },
    }
    with open(SUMMARY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    # Mirror deliverables into public/artifacts for instant browser download & PNG inspection
    PUBLIC_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (PUBLIC_ARTIFACTS_DIR / "charts").mkdir(parents=True, exist_ok=True)
    for src_file in [RAW_DATA_PATH, CLEAN_DATA_PATH, brief_pdf, full_pdf, pptx_deck, nb_path]:
        shutil.copy2(src_file, PUBLIC_ARTIFACTS_DIR / src_file.name)
    for chart_file in CHARTS_DIR.glob("*.png"):
        shutil.copy2(chart_file, PUBLIC_ARTIFACTS_DIR / "charts" / chart_file.name)

    print("\nPipeline complete! Verified summary:")
    print(f"  Clean Rows:     {audit.clean_rows:,} / {audit.raw_rows:,}")
    print(f"  Total Revenue:  ${summary['kpis']['total_revenue']:,.2f}")
    print(f"  Total Orders:   {summary['kpis']['total_orders']:,}")
    print(f"  Top 10% Share:  {summary['customers']['top_10_pct_share']:.2f}%")
    print(f"  Top 20% Share:  {summary['customers']['top_20_pct_share']:.2f}%")


if __name__ == "__main__":
    main()
