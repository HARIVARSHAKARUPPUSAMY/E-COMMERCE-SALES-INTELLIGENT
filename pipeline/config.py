"""Central configuration, palette, paths, and analytical assumptions."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
DELIVERABLES_DIR = BASE_DIR / "deliverables"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
PUBLIC_ARTIFACTS_DIR = BASE_DIR / "public" / "artifacts"

RAW_DATA_PATH = DATA_DIR / "raw_ecommerce_transactions.csv"
CLEAN_DATA_PATH = DATA_DIR / "clean_ecommerce_transactions.csv"
SUMMARY_JSON_PATH = BASE_DIR / "src" / "data" / "analytics_summary.json"

RANDOM_SEED = 42
TARGET_RAW_RECORDS = 2520
ANALYSIS_YEAR = 2025

# Corporate Executive Color Palette (consistent across Matplotlib, Seaborn, PDF, PPTX, and Web UI)
PALETTE = {
    "navy": "#0F172A",       # Primary anchor / dark headings
    "slate": "#334155",      # Secondary structural text
    "muted": "#64748B",      # Muted labels & axes
    "border": "#CBD5E1",     # Gridlines & hairline dividers
    "surface": "#F8FAFC",    # Light canvas surface
    "cobalt": "#1D4ED8",     # Primary data accent
    "teal": "#0D9488",       # Secondary positive/growth accent
    "amber": "#D97706",      # Warning / highlight accent
    "crimson": "#DC2626",    # Decline / underperformance alert
    "indigo": "#4338CA",     # Categorical 4
    "sky": "#0284C7",        # Categorical 5
    "emerald": "#059669",    # Categorical 6
}

CATEGORY_COLORS = [
    PALETTE["cobalt"],
    PALETTE["teal"],
    PALETTE["indigo"],
    PALETTE["amber"],
    PALETTE["sky"],
    PALETTE["slate"],
]

SYNTHETIC_DATA_DISCLOSURE = (
    "SYNTHETIC DATASET DISCLOSURE: All transactional records in this study are "
    "reproducibly generated synthetic data (seed=42) simulating a 12-month multi-region "
    "online retail operation in 2025. Findings reflect analytical patterns embedded in "
    "the simulation and must not be represented as actual company financial performance."
)

CLEANING_ASSUMPTIONS = [
    "Exact duplicate Order ID + Product ID rows are deduplicated keeping the first occurrence.",
    "Transactions with missing Order Date, non-positive Quantity (<= 0), or non-positive Unit Price (<= 0) are invalid and excluded.",
    "Discount rates outside [0.00, 0.70] are clipped or flagged; missing Discount defaults to 0.00 (no promotion applied).",
    "Missing Payment Method or Region values are imputed as 'Unknown' when transactional financials are valid, or standardized if whitespace/casing varies.",
    "Revenue is strictly standardized as Quantity * Unit Price * (1 - Discount), rounded to 2 decimal places; raw Total Amount mismatches > $0.05 are corrected.",
]
