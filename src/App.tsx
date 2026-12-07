import React, { useMemo, useState } from 'react';
import rawAnalyticsData from './data/analytics_summary.json';
import { TopBar, type DashboardView } from './components/TopBar';
import { OverviewView } from './components/OverviewView';
import { TrendsCategoriesView } from './components/TrendsCategoriesView';
import { CustomersParetoView } from './components/CustomersParetoView';
import { DeliverablesAuditView } from './components/DeliverablesAuditView';
import type { AnalyticsPayload, CategoryMetric, MonthlyMetric } from './types/analytics';

const payload = rawAnalyticsData as AnalyticsPayload;

const MONTH_NAMES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export default function App() {
  const [activeView, setActiveView] = useState<DashboardView>('overview');
  const [regionFilter, setRegionFilter] = useState<string>('All');
  const [categoryFilter, setCategoryFilter] = useState<string>('All');
  const [quarterFilter, setQuarterFilter] = useState<string>('All');

  const regionOptions = useMemo(
    () => ['All', ...payload.summary.regions.map((r) => r.Region)],
    []
  );
  const categoryOptions = useMemo(
    () => ['All', ...payload.summary.categories.records.map((c) => c['Product Category'])],
    []
  );

  const isFiltered = regionFilter !== 'All' || categoryFilter !== 'All' || quarterFilter !== 'All';

  const resetFilters = () => {
    setRegionFilter('All');
    setCategoryFilter('All');
    setQuarterFilter('All');
  };

  // Recompute Overview metrics dynamically when user slices by Region, Category, or Quarter
  const filteredOverview = useMemo(() => {
    if (!isFiltered) {
      const k = payload.summary.kpis;
      return {
        kpis: {
          totalRevenue: k.total_revenue,
          totalOrders: k.total_orders,
          totalUnits: k.total_units,
          uniqueCustomers: k.unique_customers,
          aov: k.average_order_value,
          ordersPerCustomer: k.orders_per_customer,
          top10Share: payload.summary.customers.top_10_pct_share,
          top20Share: payload.summary.customers.top_20_pct_share,
        },
        monthly: payload.summary.monthly.records,
        categories: payload.summary.categories.records,
      };
    }

    const qBounds: Record<string, [number, number]> = {
      Q1: [1, 3],
      Q2: [4, 6],
      Q3: [7, 9],
      Q4: [10, 12],
    };

    const rows = payload.transactions.filter((t) => {
      if (regionFilter !== 'All' && t.Region !== regionFilter) return false;
      if (categoryFilter !== 'All' && t['Product Category'] !== categoryFilter) return false;
      if (quarterFilter !== 'All') {
        const [minM, maxM] = qBounds[quarterFilter];
        if (t.Month < minM || t.Month > maxM) return false;
      }
      return true;
    });

    const totalRevenue = rows.reduce((acc, r) => acc + r.Revenue, 0);
    const totalOrders = rows.length;
    const totalUnits = rows.reduce((acc, r) => acc + r.Quantity, 0);
    const custMap = new Map<string, number>();
    for (const r of rows) {
      custMap.set(r['Customer ID'], (custMap.get(r['Customer ID']) ?? 0) + r.Revenue);
    }
    const uniqueCustomers = custMap.size;
    const sortedCust = Array.from(custMap.values()).sort((a, b) => b - a);
    const top10Count = Math.max(1, Math.ceil(0.1 * sortedCust.length));
    const top20Count = Math.max(1, Math.ceil(0.2 * sortedCust.length));
    const top10Share = totalRevenue > 0 ? (sortedCust.slice(0, top10Count).reduce((a, b) => a + b, 0) / totalRevenue) * 100 : 0;
    const top20Share = totalRevenue > 0 ? (sortedCust.slice(0, top20Count).reduce((a, b) => a + b, 0) / totalRevenue) * 100 : 0;

    // Monthly slice
    const monthBuckets = new Map<number, { revenue: number; orders: number; units: number; customers: Set<string> }>();
    for (const r of rows) {
      const b = monthBuckets.get(r.Month) ?? { revenue: 0, orders: 0, units: 0, customers: new Set<string>() };
      b.revenue += r.Revenue;
      b.orders += 1;
      b.units += r.Quantity;
      b.customers.add(r['Customer ID']);
      monthBuckets.set(r.Month, b);
    }

    const monthlyArr: MonthlyMetric[] = [];
    const sortedMonths = Array.from(monthBuckets.keys()).sort((a, b) => a - b);
    sortedMonths.forEach((m, idx) => {
      const b = monthBuckets.get(m)!;
      const prevRev = idx > 0 ? monthlyArr[idx - 1].revenue : 0;
      const mom = idx > 0 && prevRev > 0 ? ((b.revenue - prevRev) / prevRev) * 100 : 0;
      monthlyArr.push({
        'Order Month': `2025-${String(m).padStart(2, '0')}`,
        Month: m,
        'Month Name': MONTH_NAMES[m - 1],
        revenue: Number(b.revenue.toFixed(2)),
        orders: b.orders,
        units: b.units,
        unique_customers: b.customers.size,
        aov: b.orders > 0 ? Number((b.revenue / b.orders).toFixed(2)) : 0,
        mom_growth_pct: Number(mom.toFixed(2)),
      });
    });

    // Category slice
    const catBuckets = new Map<string, { revenue: number; orders: number; units: number; discSum: number }>();
    for (const r of rows) {
      const b = catBuckets.get(r['Product Category']) ?? { revenue: 0, orders: 0, units: 0, discSum: 0 };
      b.revenue += r.Revenue;
      b.orders += 1;
      b.units += r.Quantity;
      b.discSum += r.Discount;
      catBuckets.set(r['Product Category'], b);
    }
    const catArr: CategoryMetric[] = Array.from(catBuckets.entries())
      .map(([name, b]) => ({
        'Product Category': name,
        revenue: Number(b.revenue.toFixed(2)),
        orders: b.orders,
        units: b.units,
        aov: b.orders > 0 ? Number((b.revenue / b.orders).toFixed(2)) : 0,
        revenue_share_pct: totalRevenue > 0 ? Number(((b.revenue / totalRevenue) * 100).toFixed(2)) : 0,
        avg_discount_pct: b.orders > 0 ? Number(((b.discSum / b.orders) * 100).toFixed(2)) : 0,
      }))
      .sort((a, b) => b.revenue - a.revenue);

    return {
      kpis: {
        totalRevenue: Number(totalRevenue.toFixed(2)),
        totalOrders,
        totalUnits,
        uniqueCustomers,
        aov: totalOrders > 0 ? Number((totalRevenue / totalOrders).toFixed(2)) : 0,
        ordersPerCustomer: uniqueCustomers > 0 ? Number((totalOrders / uniqueCustomers).toFixed(2)) : 0,
        top10Share: Number(top10Share.toFixed(2)),
        top20Share: Number(top20Share.toFixed(2)),
      },
      monthly: monthlyArr,
      categories: catArr,
    };
  }, [isFiltered, regionFilter, categoryFilter, quarterFilter]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
      <TopBar
        activeView={activeView}
        onSelectView={setActiveView}
        reportPdfUrl={payload.artifacts.report_pdf}
      />

      <main className="mx-auto w-full max-w-[1360px] flex-1 px-6 py-8">
        {/* Hero Context & Synthetic Data Disclosure */}
        <div className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-3xl">
            <div className="text-xs font-medium text-slate-500">
              FY 2025 Analytics Case Study · Python 3.11 &amp; Pandas · Seed 42 Synthetic Dataset
            </div>
            <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl text-balance">
              Customer Segmentation, Revenue Trends &amp; Category Intelligence
            </h1>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <a
              href={payload.artifacts.brief_pdf}
              download="Executive_Business_Brief.pdf"
              className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-800 hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              1-Page Brief PDF
            </a>
            <a
              href={payload.artifacts.pptx_deck}
              download="Ecommerce_Sales_Intelligence_Deck.pptx"
              className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-800 hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              PowerPoint Deck (.pptx)
            </a>
            <a
              href={payload.artifacts.notebook}
              download="ecommerce_sales_intelligence.ipynb"
              className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-800 hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              Notebook (.ipynb)
            </a>
          </div>
        </div>

        {/* Synthetic Disclosure Strip */}
        <div className="mb-6 rounded-lg border border-amber-300/80 bg-amber-50/90 px-4 py-2.5 text-xs text-amber-950">
          {payload.disclosure}
        </div>

        {/* Interactive Slice Toolbar on Overview */}
        {activeView === 'overview' && (
          <div className="mb-6 flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white px-5 py-3.5">
            <div className="flex flex-wrap items-center gap-3">
              <label className="flex items-center gap-2 text-xs font-medium text-slate-600">
                Region
                <select
                  value={regionFilter}
                  onChange={(e) => setRegionFilter(e.target.value)}
                  className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-900 focus:border-blue-600 focus:outline-none"
                >
                  {regionOptions.map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </label>

              <label className="flex items-center gap-2 text-xs font-medium text-slate-600">
                Category
                <select
                  value={categoryFilter}
                  onChange={(e) => setCategoryFilter(e.target.value)}
                  className="rounded-md border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-900 focus:border-blue-600 focus:outline-none"
                >
                  {categoryOptions.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </label>

              <div className="flex items-center gap-1 rounded-lg bg-slate-100 p-1" role="group" aria-label="Quarter filter">
                {['All', 'Q1', 'Q2', 'Q3', 'Q4'].map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => setQuarterFilter(q)}
                    className={`rounded-md px-2.5 py-1 text-xs font-medium transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                      quarterFilter === q
                        ? 'bg-white text-slate-900 shadow-xs'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {q === 'All' ? 'Full Year' : q}
                  </button>
                ))}
              </div>
            </div>

            {isFiltered && (
              <button
                type="button"
                onClick={resetFilters}
                className="text-xs font-medium text-blue-700 hover:underline cursor-pointer"
              >
                Reset Filters
              </button>
            )}
          </div>
        )}

        {/* Active View Content */}
        {activeView === 'overview' && (
          <OverviewView
            kpis={filteredOverview.kpis}
            monthly={filteredOverview.monthly}
            categories={filteredOverview.categories}
            recommendations={payload.summary.recommendations}
            isFiltered={isFiltered}
            onResetFilters={resetFilters}
            onNavigateTrends={() => setActiveView('trends')}
            onNavigateCustomers={() => setActiveView('customers')}
          />
        )}

        {activeView === 'trends' && (
          <TrendsCategoriesView
            monthly={payload.summary.monthly.records}
            categories={payload.summary.categories.records}
            pivotMonths={payload.summary.categories.pivot_months}
            pivotCategories={payload.summary.categories.pivot_categories}
            pivotMatrix={payload.summary.categories.pivot_matrix}
            regions={payload.summary.regions}
            payments={payload.summary.payments}
          />
        )}

        {activeView === 'customers' && (
          <CustomersParetoView
            customersSummary={payload.summary.customers}
            directory={payload.customer_directory}
          />
        )}

        {activeView === 'deliverables' && (
          <DeliverablesAuditView
            audit={payload.audit}
            artifacts={payload.artifacts}
          />
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-[1360px] flex-wrap items-center justify-between gap-4 px-6 py-4 text-xs text-slate-500">
          <span>E-Commerce Sales Intelligence · Reproducible Python &amp; BI Portfolio Case Study</span>
          <span>Synthetic Data (Seed 42) · {payload.audit.clean_rows.toLocaleString()} Validated Orders</span>
        </div>
      </footer>
    </div>
  );
}
