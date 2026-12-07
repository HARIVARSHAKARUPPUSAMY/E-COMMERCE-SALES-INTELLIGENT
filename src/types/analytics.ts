export interface TransactionRecord {
  'Order ID': string;
  'Order Month': string;
  Month: number;
  'Month Name': string;
  'Customer ID': string;
  'Product Category': string;
  'Product Name': string;
  Quantity: number;
  'Unit Price': number;
  Discount: number;
  Revenue: number;
  'Payment Method': string;
  Region: string;
}

export interface MonthlyMetric {
  'Order Month': string;
  Month: number;
  'Month Name': string;
  revenue: number;
  orders: number;
  units: number;
  unique_customers: number;
  aov: number;
  mom_growth_pct: number;
}

export interface CategoryMetric {
  'Product Category': string;
  revenue: number;
  orders: number;
  units: number;
  aov: number;
  revenue_share_pct: number;
  avg_discount_pct: number;
}

export interface RegionMetric {
  Region: string;
  revenue: number;
  orders: number;
  customers: number;
  aov: number;
  revenue_share_pct: number;
}

export interface PaymentMetric {
  'Payment Method': string;
  revenue: number;
  orders: number;
  aov: number;
  order_share_pct: number;
  revenue_share_pct: number;
}

export interface TopCustomerMetric {
  rank: number;
  customer_id: string;
  total_spend: number;
  order_count: number;
  avg_spend_per_order: number;
  segment: string;
}

export interface CustomerDirectoryRow {
  rank: number;
  customer_id: string;
  total_spend: number;
  order_count: number;
  units: number;
  primary_region: string;
  h1_spend: number;
  h2_spend: number;
  aov: number;
}

export interface ParetoPoint {
  customer_pct: number;
  cum_revenue_pct: number;
}

export interface RecommendationItem {
  id: string;
  title: string;
  evidence: string;
  action: string;
  expected_impact: string;
}

export interface AnalyticsPayload {
  disclosure: string;
  audit: {
    raw_rows: number;
    raw_columns: number;
    missing_values_before: Record<string, number>;
    duplicates_removed: number;
    invalid_order_date_removed: number;
    invalid_quantity_removed: number;
    invalid_unit_price_removed: number;
    missing_discount_imputed: number;
    missing_categorical_imputed: number;
    whitespace_standardized: number;
    total_amount_reconciled: number;
    clean_rows: number;
    retention_rate_pct: number;
    assumptions: string[];
  };
  summary: {
    kpis: {
      total_revenue: number;
      total_orders: number;
      total_units: number;
      unique_customers: number;
      average_order_value: number;
      avg_discount_pct: number;
      orders_per_customer: number;
      revenue_per_customer: number;
    };
    monthly: {
      records: MonthlyMetric[];
      highest_month: { order_month: string; month_name: string; revenue: number; orders: number };
      lowest_month: { order_month: string; month_name: string; revenue: number; orders: number };
      best_mom_growth: { month_name: string; pct: number };
      worst_mom_decline: { month_name: string; pct: number };
      peak_to_trough_ratio: number;
    };
    categories: {
      records: CategoryMetric[];
      pivot_months: string[];
      pivot_categories: string[];
      pivot_matrix: Record<string, Record<string, number>>;
      top_category: { name: string; revenue: number; share_pct: number; aov: number };
      bottom_category: { name: string; revenue: number; share_pct: number; aov: number };
      top_two_share_pct: number;
    };
    regions: RegionMetric[];
    payments: PaymentMetric[];
    customers: {
      total_customers: number;
      top_10_pct_count: number;
      top_10_pct_revenue: number;
      top_10_pct_share: number;
      top_20_pct_count: number;
      top_20_pct_revenue: number;
      top_20_pct_share: number;
      pareto_delta_from_80: number;
      top_10_customers: TopCustomerMetric[];
      segments: Array<{
        segment: string;
        customers: number;
        revenue: number;
        avg_orders: number;
        avg_spend: number;
        revenue_share_pct: number;
      }>;
      pareto_curve: ParetoPoint[];
      declining_h2_count: number;
      declining_h1_at_risk_revenue: number;
      median_customer_spend: number;
      mean_customer_spend: number;
    };
    recommendations: RecommendationItem[];
  };
  customer_directory: CustomerDirectoryRow[];
  transactions: TransactionRecord[];
  artifacts: {
    notebook: string;
    clean_csv: string;
    raw_csv: string;
    brief_pdf: string;
    report_pdf: string;
    pptx_deck: string;
    charts: string[];
  };
}
