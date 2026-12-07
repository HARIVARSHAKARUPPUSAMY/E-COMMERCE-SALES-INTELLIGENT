# E-Commerce Sales Intelligence: Customer Segmentation, Revenue Trend Analysis & Business Insights

> **Synthetic Dataset Disclosure:** All transactional records in this project (`data/raw_ecommerce_transactions.csv` and `data/clean_ecommerce_transactions.csv`) are reproducibly generated synthetic data (`RANDOM_SEED = 42`) simulating 12 months of multi-region online retail transactions in 2025. Simulated outcomes illustrate analytical methodology and must not be interpreted as actual company performance.

---

## Project Overview

An end-to-end, industry-standard Business Intelligence and Data Analytics case study built with Python (`Pandas`, `NumPy`, `Matplotlib`, `Seaborn`, `ReportLab`, `python-pptx`, `nbformat`/`nbclient`) alongside an interactive executive web console.

### Business Questions Answered
1. **Monthly Peaks & Troughs:** Which months generate the highest and lowest revenue?
2. **Category Drivers:** Which product categories contribute the most to total revenue?
3. **VIP Identification:** Who are the most valuable customers?
4. **Pareto Concentration:** What percentage of revenue comes from the top 10% (and top 20%) of customers?
5. **Momentum & Velocity:** How does revenue change month over month (`pct_change()`)?
6. **Underperforming Lines:** Which categories require merchandising or cross-sell improvement?
7. **Retention Strategy:** What quantified actions can improve customer retention and revenue?

---

## Project Structure

```text
├── data/
│   ├── raw_ecommerce_transactions.csv         # 2,520 raw synthetic rows (with controlled anomalies)
│   └── clean_ecommerce_transactions.csv       # Validated & feature-engineered dataset
├── notebooks/
│   └── ecommerce_sales_intelligence.ipynb     # Executed Jupyter Notebook with full outputs & plots
├── pipeline/
│   ├── config.py                              # Seed, color palette, paths & cleaning assumptions
│   ├── data_generator.py                      # Reproducible synthetic transaction generator
│   ├── data_cleaning.py                       # Quality audit, deduplication & validation engine
│   ├── feature_engineering.py                 # Temporal dimensions, Revenue, Frequency & AOV
│   ├── analytics.py                           # Monthly trends, category pivots, Pareto test & recs
│   ├── visualizations.py                      # 9 publication-grade 300-DPI PNG charts
│   ├── report_generator.py                    # 1-page PDF brief, multi-page PDF report & PPTX deck
│   ├── build_notebook.py                      # Notebook generator & nbclient executor
│   └── run_all.py                             # Master end-to-end orchestrator
├── charts/                                    # 9 exported 300-DPI PNG visualizations
├── deliverables/
│   ├── Executive_Business_Brief.pdf           # 1-page C-suite executive brief
│   ├── Ecommerce_Sales_Intelligence_Report.pdf# Complete multi-page analytical report
│   └── Ecommerce_Sales_Intelligence_Deck.pptx # 10-slide widescreen executive presentation
├── src/                                       # Interactive React + Vite BI Dashboard
├── requirements.txt                           # Python dependencies
└── README.md
```

---

## Setup & Execution

### 1. Python Analytics Pipeline

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the complete end-to-end analytics pipeline
python3 pipeline/run_all.py
```

Running `python3 pipeline/run_all.py` deterministically regenerates the raw and clean datasets, runs the data cleaning audit, computes all statistical aggregations, exports all 9 charts (`charts/*.png`), builds and executes `notebooks/ecommerce_sales_intelligence.ipynb`, and generates the PDF brief, full PDF report, and PPTX presentation in `deliverables/`.

### 2. Interactive Web Dashboard

```bash
npm install
npm run dev
```

Open `http://localhost:3000` to explore interactive revenue trends, category pivot matrices, empirical Pareto customer curves, and download any project deliverable directly.

---

## Analytical Methodology & Assumptions

- **Standardized Revenue Formula:** `Revenue = Quantity * Unit Price * (1 - Discount)` rounded to 2 decimal places. Any upstream `Total Amount` discrepancies > `$0.05` are reconciled during cleaning.
- **Deduplication & Validity:** Exact duplicates on `(Order ID, Product ID)` are dropped keeping the first entry; records with missing dates or non-positive `Quantity` / `Unit Price` are excluded.
- **Missing Field Handling:** Missing `Discount` values default to `0.00`; missing `Region` or `Payment Method` values on financially valid rows are labeled `'Unknown'`.
- **Empirical Pareto Testing:** Rather than assuming an exact 80/20 distribution, customer revenue concentration is computed directly from ranked cumulative spending at the top 10% and top 20% thresholds.
