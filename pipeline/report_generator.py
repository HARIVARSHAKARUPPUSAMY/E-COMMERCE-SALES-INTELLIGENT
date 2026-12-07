"""Executive PDF Brief (1-page), Comprehensive PDF Report, and PowerPoint (.pptx) generator."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from pipeline.config import DELIVERABLES_DIR, SYNTHETIC_DATA_DISCLOSURE


NAVY_HEX = colors.HexColor("#0F172A")
SLATE_HEX = colors.HexColor("#334155")
MUTED_HEX = colors.HexColor("#64748B")
COBALT_HEX = colors.HexColor("#1D4ED8")
TEAL_HEX = colors.HexColor("#0D9488")
SURFACE_HEX = colors.HexColor("#F8FAFC")
BORDER_HEX = colors.HexColor("#CBD5E1")
AMBER_BG = colors.HexColor("#FEF3C7")
AMBER_TEXT = colors.HexColor("#92400E")


def _pdf_styles():
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle("Kicker", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=COBALT_HEX, spaceAfter=3),
        "title": ParagraphStyle("TitleExec", parent=base["Title"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=NAVY_HEX, alignment=0, spaceAfter=4),
        "cover_title": ParagraphStyle("CoverTitle", parent=base["Title"], fontName="Helvetica-Bold", fontSize=24, leading=29, textColor=NAVY_HEX, alignment=0, spaceAfter=10),
        "subtitle": ParagraphStyle("SubExec", parent=base["Normal"], fontName="Helvetica", fontSize=10, leading=14, textColor=SLATE_HEX, spaceAfter=8),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=13.5, leading=17, textColor=NAVY_HEX, spaceBefore=10, spaceAfter=5),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=COBALT_HEX, spaceBefore=7, spaceAfter=3),
        "body": ParagraphStyle("BodyExec", parent=base["Normal"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=SLATE_HEX, spaceAfter=5),
        "small": ParagraphStyle("SmallExec", parent=base["Normal"], fontName="Helvetica", fontSize=8, leading=11, textColor=MUTED_HEX, spaceAfter=3),
        "disclaimer": ParagraphStyle("Disclaimer", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=7.8, leading=10.5, textColor=AMBER_TEXT),
    }


def generate_executive_brief_pdf(summary: Dict, audit: Dict, chart_paths: Dict[str, Path], out_path: Path) -> Path:
    """Create a tight, single-page Executive Business Brief PDF."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    styles = _pdf_styles()
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=0.52 * inch,
        rightMargin=0.52 * inch,
        topMargin=0.42 * inch,
        bottomMargin=0.38 * inch,
    )

    k = summary["kpis"]
    m = summary["monthly"]
    c = summary["categories"]
    cu = summary["customers"]

    story = []
    story.append(Paragraph("EXECUTIVE BUSINESS BRIEF  |  2025 SYNTHETIC TRANSACTIONAL STUDY", styles["kicker"]))
    story.append(Paragraph("E-Commerce Sales Intelligence: Revenue Trends & Customer Pareto Findings", styles["title"]))

    # Disclosure banner
    disc_tbl = Table([[Paragraph(SYNTHETIC_DATA_DISCLOSURE, styles["disclaimer"])]], colWidths=[7.46 * inch])
    disc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#F59E0B")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(disc_tbl)
    story.append(Spacer(1, 7))

    # 4-KPI summary strip
    kpi_data = [
        ["TOTAL REVENUE", "VALIDATED ORDERS", "AVG ORDER VALUE", "TOP 10% CUST. SHARE"],
        [f"${k['total_revenue']:,.2f}", f"{k['total_orders']:,}", f"${k['average_order_value']:,.2f}", f"{cu['top_10_pct_share']:.1f}%"],
        [f"{k['unique_customers']} unique buyers", f"{audit['clean_rows']:,} clean / {audit['raw_rows']:,} raw", f"{k['orders_per_customer']:.2f} orders/cust", f"Top 20% = {cu['top_20_pct_share']:.1f}% rev"],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[1.865 * inch] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SURFACE_HEX),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER_HEX),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_HEX),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 7.2),
        ("TEXTCOLOR", (0, 0), (-1, 0), MUTED_HEX),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 13),
        ("TEXTCOLOR", (0, 1), (-1, 1), NAVY_HEX),
        ("FONTNAME", (0, 2), (-1, 2), "Helvetica"),
        ("FONTSIZE", (0, 2), (-1, 2), 7.5),
        ("TEXTCOLOR", (0, 2), (-1, 2), SLATE_HEX),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 7))

    # Two side-by-side mini charts
    img1 = RLImage(str(chart_paths["monthly_trend"]), width=3.68 * inch, height=1.86 * inch)
    img2 = RLImage(str(chart_paths["pareto"]), width=3.68 * inch, height=1.96 * inch)
    charts_tbl = Table([[img1, img2]], colWidths=[3.73 * inch, 3.73 * inch])
    charts_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(charts_tbl)
    story.append(Spacer(1, 6))

    # Core Analytical Findings
    story.append(Paragraph("Key Analytical Findings", styles["h2"]))
    findings_text = (
        f"• <b>Seasonality & MoM Velocity:</b> Peak revenue occurred in <b>{m['highest_month']['month_name']}</b> "
        f"(${m['highest_month']['revenue']:,.2f}) vs. the trough in <b>{m['lowest_month']['month_name']}</b> "
        f"(${m['lowest_month']['revenue']:,.2f}), a {m['peak_to_trough_ratio']:.2f}x swing. Sharpest expansion was "
        f"{m['best_mom_growth']['month_name']} (+{m['best_mom_growth']['pct']:.1f}% MoM).<br/>"
        f"• <b>Category Concentration:</b> <b>{c['top_category']['name']}</b> leads (${c['top_category']['revenue']:,.2f}, "
        f"{c['top_category']['share_pct']:.1f}% share), while <b>{c['bottom_category']['name']}</b> lags at "
        f"${c['bottom_category']['revenue']:,.2f} ({c['bottom_category']['share_pct']:.1f}% share).<br/>"
        f"• <b>Empirical Pareto Test:</b> Top 10% of customers ({cu['top_10_pct_count']} accounts) generate "
        f"<b>{cu['top_10_pct_share']:.1f}%</b> of revenue; top 20% generate <b>{cu['top_20_pct_share']:.1f}%</b> "
        f"(a {cu['pareto_delta_from_80']:+.1f} pp variance vs. the theoretical 80/20 rule)."
    )
    story.append(Paragraph(findings_text, styles["body"]))

    # Quantified Recommendations Table
    story.append(Paragraph("Actionable Recommendations", styles["h2"]))
    rec_rows = [["Initiative", "Data Evidence", "Recommended Action"]]
    for rec in summary["recommendations"]:
        rec_rows.append([
            Paragraph(f"<b>{rec['id']}: {rec['title']}</b>", styles["small"]),
            Paragraph(rec["evidence"], styles["small"]),
            Paragraph(rec["action"], styles["small"]),
        ])
    rec_tbl = Table(rec_rows, colWidths=[1.85 * inch, 2.80 * inch, 2.81 * inch])
    rec_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY_HEX),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER_HEX),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER_HEX),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEX]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(rec_tbl)

    doc.build(story)
    return out_path


def generate_full_report_pdf(summary: Dict, audit: Dict, chart_paths: Dict[str, Path], out_path: Path) -> Path:
    """Create a comprehensive multi-page professional BI Project Report PDF."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    styles = _pdf_styles()

    def _header_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED_HEX)
        canvas.drawString(0.6 * inch, 0.35 * inch, "E-Commerce Sales Intelligence  |  Synthetic Dataset Study (Seed=42)")
        canvas.drawRightString(LETTER[0] - 0.6 * inch, 0.35 * inch, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=0.60 * inch,
        rightMargin=0.60 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )

    k = summary["kpis"]
    m = summary["monthly"]
    c = summary["categories"]
    cu = summary["customers"]

    story = []

    # Cover / Page 1
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("BUSINESS INTELLIGENCE & ANALYTICS CASE STUDY", styles["kicker"]))
    story.append(Paragraph(
        "E-Commerce Sales Intelligence:<br/>Customer Segmentation, Revenue Trend Analysis &amp; Business Insights",
        styles["cover_title"],
    ))
    story.append(Paragraph(
        "End-to-end transactional audit, time-series revenue decomposition, product category pivot analysis, "
        "empirical customer Pareto testing, and strategic recommendations.",
        styles["subtitle"],
    ))
    story.append(Spacer(1, 0.12 * inch))

    disc_tbl = Table([[Paragraph(SYNTHETIC_DATA_DISCLOSURE, styles["disclaimer"])]], colWidths=[7.3 * inch])
    disc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#F59E0B")),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(disc_tbl)
    story.append(Spacer(1, 0.18 * inch))

    # Executive Summary Metrics Table
    story.append(Paragraph("1. Executive Performance Snapshot", styles["h1"]))
    exec_tbl_data = [
        ["Metric", "Calculated Value", "Analytical Context"],
        ["Total Net Revenue", f"${k['total_revenue']:,.2f}", "Standardized as Quantity * Unit Price * (1 - Discount)"],
        ["Validated Orders", f"{k['total_orders']:,}", f"Across {k['total_units']:,} total units sold in 2025"],
        ["Unique Customers", f"{k['unique_customers']:,}", f"Average {k['orders_per_customer']:.2f} orders and ${k['revenue_per_customer']:,.2f} per customer"],
        ["Average Order Value (AOV)", f"${k['average_order_value']:,.2f}", f"Mean discount depth: {k['avg_discount_pct']:.2f}%"],
        ["Peak / Trough Months", f"{m['highest_month']['month_name']} / {m['lowest_month']['month_name']}", f"${m['highest_month']['revenue']:,.2f} vs ${m['lowest_month']['revenue']:,.2f} ({m['peak_to_trough_ratio']:.2f}x ratio)"],
        ["Top Product Category", c["top_category"]["name"], f"${c['top_category']['revenue']:,.2f} ({c['top_category']['share_pct']:.1f}% of revenue)"],
        ["Top 10% / Top 20% Share", f"{cu['top_10_pct_share']:.1f}% / {cu['top_20_pct_share']:.1f}%", f"Pareto test delta vs 80% rule: {cu['pareto_delta_from_80']:+.1f} pp"],
    ]
    t_exec = Table(exec_tbl_data, colWidths=[1.95 * inch, 1.75 * inch, 3.60 * inch])
    t_exec.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY_HEX),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEX]),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER_HEX),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER_HEX),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(t_exec)
    story.append(Spacer(1, 0.18 * inch))

    # Data Cleaning Audit Section
    story.append(Paragraph("2. Data Quality Audit & Cleaning Methodology", styles["h1"]))
    story.append(Paragraph(
        f"The synthetic raw dataset contained <b>{audit['raw_rows']:,}</b> rows across <b>{audit['raw_columns']}</b> fields. "
        f"Deterministic validation checks removed duplicate and invalid records and reconciled upstream calculation discrepancies, "
        f"retaining <b>{audit['clean_rows']:,}</b> verified transactions ({audit['retention_rate_pct']:.2f}% retention).",
        styles["body"],
    ))
    audit_rows = [
        ["Quality Control Check", "Count Resolved", "Action & Assumption"],
        ["Duplicate Order+Product Rows", str(audit["duplicates_removed"]), "Removed duplicates keeping first occurrence"],
        ["Invalid / Missing Order Date", str(audit["invalid_order_date_removed"]), "Excluded records unparseable as calendar dates"],
        ["Non-Positive Quantity (<= 0)", str(audit["invalid_quantity_removed"]), "Excluded invalid zero/negative quantity entries"],
        ["Invalid / Missing Unit Price", str(audit["invalid_unit_price_removed"]), "Excluded records with missing or <= $0 unit price"],
        ["Missing Discount Imputed", str(audit["missing_discount_imputed"]), "Imputed as 0.00 (no promo discount applied)"],
        ["Missing Region / Payment", str(audit["missing_categorical_imputed"]), "Imputed as 'Unknown' to retain financial integrity"],
        ["Whitespace / Casing Standardized", str(audit["whitespace_standardized"]), "Stripped padding & normalized title casing"],
        ["Total Amount Reconciled", str(audit["total_amount_reconciled"]), "Recomputed Quantity * Unit Price * (1 - Discount)"],
    ]
    t_audit = Table(audit_rows, colWidths=[2.3 * inch, 1.2 * inch, 3.8 * inch])
    t_audit.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SLATE_HEX),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEX]),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER_HEX),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER_HEX),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_audit)
    story.append(PageBreak())

    # Page 2: Monthly Trend Analysis
    story.append(Paragraph("3. Monthly Revenue Trend & Month-over-Month Dynamics", styles["h1"]))
    story.append(Paragraph(
        f"Monthly revenue displays pronounced retail seasonality. Revenue peaked in <b>{m['highest_month']['month_name']}</b> "
        f"at <b>${m['highest_month']['revenue']:,.2f}</b> ({m['highest_month']['orders']} orders) and reached its annual low in "
        f"<b>{m['lowest_month']['month_name']}</b> at <b>${m['lowest_month']['revenue']:,.2f}</b> ({m['lowest_month']['orders']} orders). "
        f"Using Pandas <code>pct_change()</code>, the strongest month-over-month expansion occurred in <b>{m['best_mom_growth']['month_name']}</b> "
        f"(+{m['best_mom_growth']['pct']:.2f}%), while the sharpest contraction occurred in <b>{m['worst_mom_decline']['month_name']}</b> "
        f"({m['worst_mom_decline']['pct']:.2f}%).",
        styles["body"],
    ))
    story.append(RLImage(str(chart_paths["monthly_trend"]), width=7.1 * inch, height=3.58 * inch))
    story.append(Spacer(1, 0.1 * inch))

    m_rows = [["Month", "Revenue ($)", "Orders", "Units", "AOV ($)", "MoM Growth (%)"]]
    for row in m["records"]:
        mom_str = "—" if row["Month"] == 1 else f"{row['mom_growth_pct']:+.2f}%"
        m_rows.append([
            row["Order Month"], f"${row['revenue']:,.2f}", str(row["orders"]),
            str(row["units"]), f"${row['aov']:,.2f}", mom_str,
        ])
    t_month = Table(m_rows, colWidths=[1.1 * inch, 1.45 * inch, 0.95 * inch, 0.95 * inch, 1.25 * inch, 1.4 * inch])
    t_month.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY_HEX),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SURFACE_HEX]),
        ("BOX", (0, 0), (-1, -1), 0.6, BORDER_HEX),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER_HEX),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_month)
    story.append(PageBreak())

    # Page 3: Product Category Analysis & Heatmap
    story.append(Paragraph("4. Product Category Performance & Seasonal Matrix", styles["h1"]))
    story.append(Paragraph(
        f"Revenue is anchored by <b>{c['top_category']['name']}</b> (${c['top_category']['revenue']:,.2f}, "
        f"{c['top_category']['share_pct']:.1f}% share) and the top two categories combined account for "
        f"<b>{c['top_two_share_pct']:.1f}%</b> of company sales. Conversely, <b>{c['bottom_category']['name']}</b> "
        f"contributes <b>{c['bottom_category']['share_pct']:.1f}%</b> (${c['bottom_category']['revenue']:,.2f}) "
        f"with an AOV of ${c['bottom_category']['aov']:,.2f}, highlighting clear cross-sell and bundling headroom.",
        styles["body"],
    ))
    story.append(RLImage(str(chart_paths["category_bar"]), width=6.9 * inch, height=3.55 * inch))
    story.append(Spacer(1, 0.1 * inch))
    story.append(RLImage(str(chart_paths["monthly_category_heatmap"]), width=7.1 * inch, height=3.58 * inch))
    story.append(PageBreak())

    # Page 4: Customer Segmentation & Pareto Analysis
    story.append(Paragraph("5. Customer Segmentation & Empirical Pareto Test", styles["h1"]))
    story.append(Paragraph(
        f"Evaluating the Pareto hypothesis empirically across all {cu['total_customers']} active customers reveals that "
        f"the <b>top 10% of customers ({cu['top_10_pct_count']} accounts)</b> contribute <b>${cu['top_10_pct_revenue']:,.2f} "
        f"({cu['top_10_pct_share']:.2f}%)</b> of total revenue, while the <b>top 20% ({cu['top_20_pct_count']} accounts)</b> "
        f"contribute <b>${cu['top_20_pct_revenue']:,.2f} ({cu['top_20_pct_share']:.2f}%)</b>. This confirms substantial "
        f"value concentration without assuming an exact 80/20 split ({cu['pareto_delta_from_80']:+.2f} pp vs. 80%).",
        styles["body"],
    ))
    story.append(RLImage(str(chart_paths["pareto"]), width=7.0 * inch, height=3.75 * inch))
    story.append(Spacer(1, 0.12 * inch))
    story.append(RLImage(str(chart_paths["top10_customers"]), width=6.9 * inch, height=3.65 * inch))
    story.append(PageBreak())

    # Page 5: Regional, Payment & Order Distribution + Recommendations
    story.append(Paragraph("6. Regional Performance, Payment Mix & Order Distribution", styles["h1"]))
    story.append(RLImage(str(chart_paths["region_comparison"]), width=7.1 * inch, height=3.08 * inch))
    story.append(Spacer(1, 0.08 * inch))
    story.append(RLImage(str(chart_paths["order_dist_payment"]), width=7.1 * inch, height=3.00 * inch))
    story.append(Spacer(1, 0.12 * inch))

    story.append(Paragraph("7. Strategic Business Recommendations", styles["h1"]))
    for rec in summary["recommendations"]:
        story.append(Paragraph(f"<b>{rec['id']} — {rec['title']}</b>", styles["h2"]))
        story.append(Paragraph(f"<b>Numerical Evidence:</b> {rec['evidence']}", styles["body"]))
        story.append(Paragraph(f"<b>Action Plan:</b> {rec['action']} <i>Expected Impact: {rec['expected_impact']}</i>", styles["body"]))

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return out_path


def generate_presentation_pptx(summary: Dict, audit: Dict, chart_paths: Dict[str, Path], out_path: Path) -> Path:
    """Create a 10-slide widescreen (16:9) Executive PowerPoint Presentation."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    C_NAVY = RGBColor(15, 23, 42)
    C_SLATE = RGBColor(51, 65, 85)
    C_MUTED = RGBColor(100, 116, 139)
    C_COBALT = RGBColor(29, 78, 216)
    C_TEAL = RGBColor(13, 148, 136)
    C_WHITE = RGBColor(255, 255, 255)
    C_SURFACE = RGBColor(248, 250, 252)
    C_BORDER = RGBColor(203, 213, 225)
    C_AMBER_BG = RGBColor(254, 243, 199)
    C_AMBER_TXT = RGBColor(146, 64, 14)

    k = summary["kpis"]
    m = summary["monthly"]
    c = summary["categories"]
    cu = summary["customers"]

    def _add_header(slide, kicker: str, title: str, page_num: int):
        # Top subtle accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_COBALT
        bar.line.fill.background()

        tb_k = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(10), Inches(0.3))
        tf_k = tb_k.text_frame
        p_k = tf_k.paragraphs[0]
        p_k.text = kicker
        p_k.font.size = Pt(10)
        p_k.font.bold = True
        p_k.font.color.rgb = C_COBALT

        tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.54), Inches(11.8), Inches(0.55))
        tf_t = tb_t.text_frame
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.size = Pt(24)
        p_t.font.bold = True
        p_t.font.color.rgb = C_NAVY

        # Footer
        tb_f = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10), Inches(0.3))
        p_f = tb_f.text_frame.paragraphs[0]
        p_f.text = "E-Commerce Sales Intelligence  |  Synthetic Transaction Study (Seed=42)"
        p_f.font.size = Pt(9)
        p_f.font.color.rgb = C_MUTED

        tb_p = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(0.9), Inches(0.3))
        p_p = tb_p.text_frame.paragraphs[0]
        p_p.alignment = PP_ALIGN.RIGHT
        p_p.text = f"{page_num} / 10"
        p_p.font.size = Pt(9)
        p_p.font.color.rgb = C_MUTED

    # Slide 1: Cover Slide
    s1 = prs.slides.add_slide(blank_layout)
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY
    bg.line.fill.background()

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.55), Inches(1.1), Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_TEAL
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(1.85), Inches(11.2), Inches(2.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "E-COMMERCE SALES INTELLIGENCE"
    p1.font.size = Pt(38)
    p1.font.bold = True
    p1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = "Customer Segmentation, Revenue Trend Analysis & Business Insights"
    p2.font.size = Pt(22)
    p2.font.color.rgb = RGBColor(148, 163, 184)
    p2.space_before = Pt(10)

    disc_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(5.35), Inches(11.6), Inches(0.95))
    disc_box.fill.solid()
    disc_box.fill.fore_color.rgb = RGBColor(30, 41, 59)
    disc_box.line.color.rgb = RGBColor(71, 85, 105)
    tf_d = disc_box.text_frame
    tf_d.word_wrap = True
    tf_d.vertical_anchor = MSO_ANCHOR.MIDDLE
    pd_txt = tf_d.paragraphs[0]
    pd_txt.text = SYNTHETIC_DATA_DISCLOSURE
    pd_txt.font.size = Pt(11)
    pd_txt.font.color.rgb = RGBColor(253, 230, 138)

    # Slide 2: Executive KPI Summary
    s2 = prs.slides.add_slide(blank_layout)
    _add_header(s2, "EXECUTIVE SUMMARY", "Annual Performance Snapshot (FY 2025)", 2)
    kpi_cards = [
        ("TOTAL NET REVENUE", f"${k['total_revenue']:,.2f}", f"{k['total_units']:,} units across 6 categories"),
        ("VALIDATED ORDERS", f"{k['total_orders']:,}", f"{k['unique_customers']:,} active unique customers"),
        ("AVERAGE ORDER VALUE", f"${k['average_order_value']:,.2f}", f"Avg {k['orders_per_customer']:.2f} orders per customer"),
        ("TOP 10% CUST. SHARE", f"{cu['top_10_pct_share']:.1f}%", f"Top 20% generate {cu['top_20_pct_share']:.1f}% of revenue"),
    ]
    for i, (lbl, val, sub) in enumerate(kpi_cards):
        left = Inches(0.65 + i * 3.05)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, Inches(1.45), Inches(2.85), Inches(1.9))
        card.fill.solid()
        card.fill.fore_color.rgb = C_SURFACE
        card.line.color.rgb = C_BORDER
        ctf = card.text_frame
        ctf.word_wrap = True
        ctf.margin_left = Inches(0.22)
        ctf.margin_top = Inches(0.24)
        cp0 = ctf.paragraphs[0]
        cp0.text = lbl
        cp0.font.size = Pt(10)
        cp0.font.bold = True
        cp0.font.color.rgb = C_MUTED
        cp1 = ctf.add_paragraph()
        cp1.text = val
        cp1.font.size = Pt(28)
        cp1.font.bold = True
        cp1.font.color.rgb = C_NAVY
        cp1.space_before = Pt(8)
        cp2 = ctf.add_paragraph()
        cp2.text = sub
        cp2.font.size = Pt(10.5)
        cp2.font.color.rgb = C_SLATE
        cp2.space_before = Pt(8)

    # Summary questions answered box
    q_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(3.75), Inches(12.0), Inches(3.0))
    q_box.fill.solid()
    q_box.fill.fore_color.rgb = C_WHITE
    q_box.line.color.rgb = C_BORDER
    qtf = q_box.text_frame
    qtf.word_wrap = True
    qtf.margin_left = Inches(0.3)
    qtf.margin_top = Inches(0.25)
    qp0 = qtf.paragraphs[0]
    qp0.text = "Core Business Questions Answered"
    qp0.font.size = Pt(15)
    qp0.font.bold = True
    qp0.font.color.rgb = C_NAVY
    bullets = [
        f"• Peak & Trough Months: {m['highest_month']['month_name']} (${m['highest_month']['revenue']:,.2f}) vs. {m['lowest_month']['month_name']} (${m['lowest_month']['revenue']:,.2f}) — {m['peak_to_trough_ratio']:.2f}x swing.",
        f"• Category Leader vs. Laggard: {c['top_category']['name']} (${c['top_category']['revenue']:,.2f}, {c['top_category']['share_pct']:.1f}%) vs. {c['bottom_category']['name']} ({c['bottom_category']['share_pct']:.1f}%).",
        f"• Top Customer Concentration: Top 10% ({cu['top_10_pct_count']} buyers) drive {cu['top_10_pct_share']:.1f}% of revenue; #1 buyer {cu['top_10_customers'][0]['customer_id']} spent ${cu['top_10_customers'][0]['total_spend']:,.2f}.",
        f"• Retention Risk Identified: {cu['declining_h2_count']} high-intent H1 buyers dropped >50% in H2 spend (${cu['declining_h1_at_risk_revenue']:,.2f} prior H1 volume).",
    ]
    for b in bullets:
        bp = qtf.add_paragraph()
        bp.text = b
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = C_SLATE
        bp.space_before = Pt(10)

    # Slide 3: Data Cleaning & Methodology
    s3 = prs.slides.add_slide(blank_layout)
    _add_header(s3, "METHODOLOGY & DATA HYGIENE", "Data Audit, Validation & Feature Engineering", 3)
    rows_s3 = [
        ["Pipeline Stage", "Observed Count", "Engineering Rule Applied"],
        ["Raw Synthetic Dataset", f"{audit['raw_rows']:,} rows", "12-month transactional simulation (fixed seed=42)"],
        ["Duplicates Removed", f"{audit['duplicates_removed']}", "Deduplicated on Order ID + Product ID (keep first)"],
        ["Invalid Dates / Qty / Price", f"{audit['invalid_order_date_removed'] + audit['invalid_quantity_removed'] + audit['invalid_unit_price_removed']}", "Removed unparseable dates & non-positive Qty/Price"],
        ["Imputed Missing Fields", f"{audit['missing_discount_imputed'] + audit['missing_categorical_imputed']}", "Discount -> 0.00; missing Region/Payment -> 'Unknown'"],
        ["Revenue Reconciled", f"{audit['total_amount_reconciled']}", "Enforced Quantity * Unit Price * (1 - Discount)"],
        ["Final Validated Dataset", f"{audit['clean_rows']:,} rows ({audit['retention_rate_pct']:.1f}%)", "Enriched with temporal dims, Purchase Freq & AOV"],
    ]
    tbl_s3 = s3.shapes.add_table(len(rows_s3), 3, Inches(0.65), Inches(1.4), Inches(12.0), Inches(4.8)).table
    tbl_s3.columns[0].width = Inches(3.2)
    tbl_s3.columns[1].width = Inches(2.2)
    tbl_s3.columns[2].width = Inches(6.6)
    for r_i, row in enumerate(rows_s3):
        for c_i, val in enumerate(row):
            cell = tbl_s3.cell(r_i, c_i)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(12)
            if r_i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_NAVY
                p.font.bold = True
                p.font.color.rgb = C_WHITE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_SURFACE if r_i % 2 == 0 else C_WHITE
                p.font.color.rgb = C_NAVY if c_i == 0 else C_SLATE

    # Slide 4-9: Visual Chart Slides with Analytical Callouts
    chart_slides = [
        ("MONTHLY REVENUE TRENDS", f"Peak in {m['highest_month']['month_name']} (${m['highest_month']['revenue']:,.0f}) vs. {m['lowest_month']['month_name']} Trough", chart_paths["monthly_trend"],
         f"Strongest MoM gain: {m['best_mom_growth']['month_name']} (+{m['best_mom_growth']['pct']:.1f}%). Sharpest contraction: {m['worst_mom_decline']['month_name']} ({m['worst_mom_decline']['pct']:.1f}%)."),
        ("CATEGORY PERFORMANCE", f"{c['top_category']['name']} Anchors Revenue at {c['top_category']['share_pct']:.1f}% Share", chart_paths["category_bar"],
         f"Top 2 categories generate {c['top_two_share_pct']:.1f}% of revenue, while {c['bottom_category']['name']} contributes {c['bottom_category']['share_pct']:.1f}% (AOV ${c['bottom_category']['aov']:,.2f})."),
        ("CATEGORY SEASONALITY MATRIX", "Monthly-Category Pivot Heatmap Reveals Seasonal Shifts", chart_paths["monthly_category_heatmap"],
         "Electronics and Home & Kitchen surge in Q4 (Nov-Dec), while Sports & Outdoors peaks across May-August."),
        ("CUSTOMER PARETO ANALYSIS", f"Top 10% Drive {cu['top_10_pct_share']:.1f}% of Revenue; Top 20% Drive {cu['top_20_pct_share']:.1f}%", chart_paths["pareto"],
         f"Empirical Pareto test shows a {cu['pareto_delta_from_80']:+.1f} pp difference from the classic 80/20 rule across {cu['total_customers']} active buyers."),
        ("HIGH-VALUE CUSTOMERS", f"Top 10 Customers Led by {cu['top_10_customers'][0]['customer_id']} (${cu['top_10_customers'][0]['total_spend']:,.2f})", chart_paths["top10_customers"],
         f"Average spend per top-10 buyer far exceeds the storewide customer mean (${cu['mean_customer_spend']:,.2f}) and median (${cu['median_customer_spend']:,.2f})."),
        ("REGIONAL & ORDER INSIGHTS", "Regional Revenue Concentration & Payment Preferences", chart_paths["region_comparison"],
         f"{summary['regions'][0]['Region']} leads regional share at {summary['regions'][0]['revenue_share_pct']:.1f}% (${summary['regions'][0]['revenue']:,.0f}); order distribution exhibits right-tail VIP skew."),
    ]

    for idx, (kicker, title, img_p, insight) in enumerate(chart_slides, start=4):
        sl = prs.slides.add_slide(blank_layout)
        _add_header(sl, kicker, title, idx)
        sl.shapes.add_picture(str(img_p), Inches(0.65), Inches(1.25), width=Inches(12.0))
        note = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(6.28), Inches(12.0), Inches(0.62))
        note.fill.solid()
        note.fill.fore_color.rgb = C_SURFACE
        note.line.color.rgb = C_BORDER
        ntf = note.text_frame
        ntf.word_wrap = True
        ntf.vertical_anchor = MSO_ANCHOR.MIDDLE
        np_p = ntf.paragraphs[0]
        np_p.text = f"Analytical Takeaway: {insight}"
        np_p.font.size = Pt(11.5)
        np_p.font.bold = True
        np_p.font.color.rgb = C_NAVY

    # Slide 10: Strategic Recommendations
    s10 = prs.slides.add_slide(blank_layout)
    _add_header(s10, "STRATEGIC ROADMAP", "Quantified Business Recommendations", 10)
    for i, rec in enumerate(summary["recommendations"]):
        col = i % 2
        row = i // 2
        left = Inches(0.65 + col * 6.15)
        top = Inches(1.35 + row * 2.75)
        card = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(5.85), Inches(2.5))
        card.fill.solid()
        card.fill.fore_color.rgb = C_SURFACE
        card.line.color.rgb = C_BORDER
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.22)
        tf.margin_right = Inches(0.22)
        tf.margin_top = Inches(0.18)
        p0 = tf.paragraphs[0]
        p0.text = f"{rec['id']}  |  {rec['title']}"
        p0.font.size = Pt(13)
        p0.font.bold = True
        p0.font.color.rgb = C_COBALT
        p1 = tf.add_paragraph()
        p1.text = f"Evidence: {rec['evidence']}"
        p1.font.size = Pt(10)
        p1.font.color.rgb = C_NAVY
        p1.space_before = Pt(6)
        p2 = tf.add_paragraph()
        p2.text = f"Action: {rec['action']}"
        p2.font.size = Pt(10)
        p2.font.color.rgb = C_SLATE
        p2.space_before = Pt(5)

    prs.save(str(out_path))
    return out_path
