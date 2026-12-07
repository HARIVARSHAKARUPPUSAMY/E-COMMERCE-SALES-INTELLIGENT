import React from 'react';
import { MonthlyTrendChart } from './SvgCharts';
import type { AnalyticsPayload, CategoryMetric, MonthlyMetric, RecommendationItem } from '../types/analytics';

interface OverviewViewProps {
  kpis: {
    totalRevenue: number;
    totalOrders: number;
    totalUnits: number;
    uniqueCustomers: number;
    aov: number;
    ordersPerCustomer: number;
    top10Share: number;
    top20Share: number;
  };
  monthly: MonthlyMetric[];
  categories: CategoryMetric[];
  recommendations: RecommendationItem[];
  isFiltered: boolean;
  onResetFilters: () => void;
  onNavigateTrends: () => void;
  onNavigateCustomers: () => void;
}

const fmtCurrency = (v: number) =>
  '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export const OverviewView: React.FC<OverviewViewProps> = ({
  kpis,
  monthly,
  categories,
  recommendations,
  isFiltered,
  onResetFilters,
  onNavigateTrends,
  onNavigateCustomers,
}) => {
  if (kpis.totalOrders === 0) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">
        <h2 className="font-display text-lg font-semibold text-slate-900">No Matching Transactions</h2>
        <p className="mt-2 text-sm text-slate-600">
          The active Region, Category, and Quarter filters returned zero validated transactions.
        </p>
        <button
          type="button"
          onClick={onResetFilters}
          className="mt-5 rounded-lg bg-slate-900 px-4 py-2 text-xs font-medium text-white hover:bg-slate-800 transition-colors cursor-pointer"
        >
          Reset Filters
        </button>
      </div>
    );
  }

  const maxCatRev = Math.max(...categories.map((c) => c.revenue), 1);
  const peakMonth = monthly.reduce((a, b) => (b.revenue > a.revenue ? b : a), monthly[0]);
  const troughMonth = monthly.reduce((a, b) => (b.revenue < a.revenue ? b : a), monthly[0]);

  return (
    <div className="space-y-8">
      {/* 4-Column KPI Grid */}
      <section aria-label="Key Performance Indicators" className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="text-xs font-medium text-slate-500">Total Net Revenue</div>
          <div className="mt-2 font-mono-tabular text-2xl font-semibold tracking-tight text-slate-900">
            {fmtCurrency(kpis.totalRevenue)}
          </div>
          <div className="mt-2 text-xs text-slate-500">
            {kpis.totalUnits.toLocaleString()} units sold · 2025 {isFiltered ? 'filtered slice' : 'full year'}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="text-xs font-medium text-slate-500">Validated Orders</div>
          <div className="mt-2 font-mono-tabular text-2xl font-semibold tracking-tight text-slate-900">
            {kpis.totalOrders.toLocaleString()}
          </div>
          <div className="mt-2 text-xs text-slate-500">
            {kpis.uniqueCustomers.toLocaleString()} unique customers · {kpis.ordersPerCustomer.toFixed(2)} orders/buyer
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="text-xs font-medium text-slate-500">Average Order Value (AOV)</div>
          <div className="mt-2 font-mono-tabular text-2xl font-semibold tracking-tight text-slate-900">
            {fmtCurrency(kpis.aov)}
          </div>
          <div className="mt-2 text-xs text-slate-500">
            Peak {peakMonth?.['Month Name']} ({fmtCurrency(peakMonth?.revenue ?? 0)}) · Low {troughMonth?.['Month Name']}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <div className="text-xs font-medium text-slate-500">Top 10% Customer Share</div>
          <div className="mt-2 font-mono-tabular text-2xl font-semibold tracking-tight text-slate-900">
            {kpis.top10Share.toFixed(1)}%
          </div>
          <div className="mt-2 text-xs text-slate-500">
            Top 20% generate {kpis.top20Share.toFixed(1)}% of slice revenue
          </div>
        </div>
      </section>

      {/* Primary Chart + Category Breakdown Split */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-7">
          <div className="flex flex-wrap items-baseline justify-between gap-4 border-b border-slate-100 pb-4">
            <div>
              <h2 className="font-display text-base font-semibold text-slate-900">Monthly Revenue & Order Volume</h2>
              <p className="mt-0.5 text-xs text-slate-500">
                Hover any month for exact revenue, order count, AOV, and month-over-month change
              </p>
            </div>
            <button
              type="button"
              onClick={onNavigateTrends}
              className="text-xs font-medium text-blue-700 hover:underline whitespace-nowrap shrink-0 cursor-pointer"
            >
              View Monthly Pivot &rarr;
            </button>
          </div>
          <div className="mt-4">
            <MonthlyTrendChart data={monthly} />
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-5">
          <div className="flex flex-wrap items-baseline justify-between gap-4 border-b border-slate-100 pb-4">
            <div>
              <h2 className="font-display text-base font-semibold text-slate-900">Category Contribution</h2>
              <p className="mt-0.5 text-xs text-slate-500">Net revenue share and category AOV</p>
            </div>
            <button
              type="button"
              onClick={onNavigateCustomers}
              className="text-xs font-medium text-blue-700 hover:underline whitespace-nowrap shrink-0 cursor-pointer"
            >
              Inspect Pareto &rarr;
            </button>
          </div>

          <div className="mt-5 space-y-4">
            {categories.map((cat) => (
              <div key={cat['Product Category']} className="space-y-1.5">
                <div className="flex items-baseline justify-between text-xs">
                  <span className="font-medium text-slate-900">{cat['Product Category']}</span>
                  <span className="font-mono-tabular text-slate-700">
                    {fmtCurrency(cat.revenue)} · <span className="text-slate-500">{cat.revenue_share_pct.toFixed(1)}%</span>
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-blue-700 transition-all duration-300"
                    style={{ width: `${Math.max(3, (cat.revenue / maxCatRev) * 100)}%` }}
                  />
                </div>
                <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono-tabular">
                  <span>{cat.orders.toLocaleString()} orders</span>
                  <span>AOV {fmtCurrency(cat.aov)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Strategic Recommendations */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Evidence-Backed Business Recommendations
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Four strategic actions tied directly to verified calculations across the 2025 synthetic dataset
          </p>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-5 md:grid-cols-2">
          {recommendations.map((rec) => (
            <div key={rec.id} className="rounded-lg border border-slate-200 bg-slate-50/70 p-5">
              <div className="text-xs font-medium text-blue-700 font-mono-tabular">
                {rec.id}
              </div>
              <h3 className="mt-1 font-display text-sm font-semibold text-slate-900">{rec.title}</h3>
              <p className="mt-2.5 text-xs leading-relaxed text-slate-700">
                <strong className="font-semibold text-slate-900">Numerical Evidence: </strong>
                {rec.evidence}
              </p>
              <p className="mt-2 text-xs leading-relaxed text-slate-600">
                <strong className="font-semibold text-slate-900">Recommended Action: </strong>
                {rec.action}
              </p>
              <div className="mt-3 border-t border-slate-200 pt-2.5 text-[11px] font-medium text-teal-800">
                Target Outcome: {rec.expected_impact}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
