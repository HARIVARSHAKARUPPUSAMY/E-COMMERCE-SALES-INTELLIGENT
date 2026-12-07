import React from 'react';
import type { CategoryMetric, MonthlyMetric, PaymentMetric, RegionMetric } from '../types/analytics';

interface TrendsCategoriesViewProps {
  monthly: MonthlyMetric[];
  categories: CategoryMetric[];
  pivotMonths: string[];
  pivotCategories: string[];
  pivotMatrix: Record<string, Record<string, number>>;
  regions: RegionMetric[];
  payments: PaymentMetric[];
}

const fmtCurrency = (v: number) =>
  '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export const TrendsCategoriesView: React.FC<TrendsCategoriesViewProps> = ({
  monthly,
  categories,
  pivotMonths,
  pivotCategories,
  pivotMatrix,
  regions,
  payments,
}) => {
  const allPivotVals = pivotMonths.flatMap((m) =>
    pivotCategories.map((c) => pivotMatrix[m]?.[c] ?? 0)
  );
  const maxPivot = Math.max(...allPivotVals, 1);

  return (
    <div className="space-y-8">
      {/* Monthly Revenue & MoM Growth Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Monthly Time-Series & Month-over-Month Growth
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Aggregated using Pandas groupby with month-over-month pct_change() velocity
          </p>
        </div>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2.5 pr-4 font-medium">Order Month</th>
                <th className="py-2.5 px-4 text-right font-medium">Net Revenue</th>
                <th className="py-2.5 px-4 text-right font-medium">Orders</th>
                <th className="py-2.5 px-4 text-right font-medium">Units</th>
                <th className="py-2.5 px-4 text-right font-medium">Unique Buyers</th>
                <th className="py-2.5 px-4 text-right font-medium">AOV</th>
                <th className="py-2.5 pl-4 text-right font-medium">MoM Change</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono-tabular">
              {monthly.map((row, idx) => (
                <tr key={row['Order Month']} className="hover:bg-slate-50/80">
                  <td className="py-2.5 pr-4 font-sans font-medium text-slate-900">
                    {row['Month Name']} · <span className="text-slate-500 font-normal">{row['Order Month']}</span>
                  </td>
                  <td className="py-2.5 px-4 text-right font-medium text-slate-900">{fmtCurrency(row.revenue)}</td>
                  <td className="py-2.5 px-4 text-right text-slate-700">{row.orders.toLocaleString()}</td>
                  <td className="py-2.5 px-4 text-right text-slate-700">{row.units.toLocaleString()}</td>
                  <td className="py-2.5 px-4 text-right text-slate-700">{row.unique_customers.toLocaleString()}</td>
                  <td className="py-2.5 px-4 text-right text-slate-700">{fmtCurrency(row.aov)}</td>
                  <td className={`py-2.5 pl-4 text-right font-semibold ${
                    idx === 0 ? 'text-slate-400' : row.mom_growth_pct >= 0 ? 'text-teal-700' : 'text-red-600'
                  }`}>
                    {idx === 0 ? '—' : `${row.mom_growth_pct >= 0 ? '+' : ''}${row.mom_growth_pct.toFixed(2)}%`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Monthly x Category Pivot Heatmap Table */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Monthly Product Category Pivot Matrix
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Cell shading intensity reflects relative monthly category revenue volume (USD)
          </p>
        </div>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2.5 pr-3 text-left font-medium">Month</th>
                {pivotCategories.map((cat) => (
                  <th key={cat} className="py-2.5 px-2.5 text-right font-medium whitespace-nowrap">
                    {cat}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono-tabular">
              {pivotMonths.map((month) => (
                <tr key={month}>
                  <td className="py-2 pr-3 font-sans font-medium text-slate-900">{month}</td>
                  {pivotCategories.map((cat) => {
                    const val = pivotMatrix[month]?.[cat] ?? 0;
                    const ratio = val / maxPivot;
                    const bgOpacity = (0.04 + ratio * 0.24).toFixed(2);
                    return (
                      <td
                        key={cat}
                        className="py-2 px-2.5 text-right text-slate-900 border border-white"
                        style={{ backgroundColor: `rgba(29, 78, 216, ${bgOpacity})` }}
                      >
                        ${val.toLocaleString('en-US', { maximumFractionDigits: 0 })}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Category Table + Regional & Payment Split */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-6">
          <h2 className="font-display text-base font-semibold text-slate-900">Category Performance Matrix</h2>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-3 font-medium">Category</th>
                  <th className="py-2 px-3 text-right font-medium">Revenue</th>
                  <th className="py-2 px-3 text-right font-medium">Share</th>
                  <th className="py-2 px-3 text-right font-medium">AOV</th>
                  <th className="py-2 pl-3 text-right font-medium">Avg Disc</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono-tabular">
                {categories.map((c) => (
                  <tr key={c['Product Category']} className="hover:bg-slate-50/80">
                    <td className="py-2.5 pr-3 font-sans font-medium text-slate-900">{c['Product Category']}</td>
                    <td className="py-2.5 px-3 text-right font-medium text-slate-900">{fmtCurrency(c.revenue)}</td>
                    <td className="py-2.5 px-3 text-right text-slate-700">{c.revenue_share_pct.toFixed(1)}%</td>
                    <td className="py-2.5 px-3 text-right text-slate-700">{fmtCurrency(c.aov)}</td>
                    <td className="py-2.5 pl-3 text-right text-slate-500">{c.avg_discount_pct.toFixed(1)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-6 space-y-6">
          <div>
            <h2 className="font-display text-base font-semibold text-slate-900">Regional Sales Comparison</h2>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3 font-medium">Region</th>
                    <th className="py-2 px-3 text-right font-medium">Revenue</th>
                    <th className="py-2 px-3 text-right font-medium">Share</th>
                    <th className="py-2 px-3 text-right font-medium">Orders</th>
                    <th className="py-2 pl-3 text-right font-medium">AOV</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono-tabular">
                  {regions.map((r) => (
                    <tr key={r.Region}>
                      <td className="py-2 pr-3 font-sans font-medium text-slate-900">{r.Region}</td>
                      <td className="py-2 px-3 text-right font-medium text-slate-900">{fmtCurrency(r.revenue)}</td>
                      <td className="py-2 px-3 text-right text-slate-700">{r.revenue_share_pct.toFixed(1)}%</td>
                      <td className="py-2 px-3 text-right text-slate-700">{r.orders.toLocaleString()}</td>
                      <td className="py-2 pl-3 text-right text-slate-700">{fmtCurrency(r.aov)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="border-t border-slate-100 pt-5">
            <h2 className="font-display text-base font-semibold text-slate-900">Payment Method Distribution</h2>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-3 font-medium">Method</th>
                    <th className="py-2 px-3 text-right font-medium">Revenue</th>
                    <th className="py-2 px-3 text-right font-medium">Order Share</th>
                    <th className="py-2 pl-3 text-right font-medium">AOV</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 font-mono-tabular">
                  {payments.map((p) => (
                    <tr key={p['Payment Method']}>
                      <td className="py-2 pr-3 font-sans font-medium text-slate-900">{p['Payment Method']}</td>
                      <td className="py-2 px-3 text-right font-medium text-slate-900">{fmtCurrency(p.revenue)}</td>
                      <td className="py-2 px-3 text-right text-slate-700">{p.order_share_pct.toFixed(1)}%</td>
                      <td className="py-2 pl-3 text-right text-slate-700">{fmtCurrency(p.aov)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
