import React, { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { ParetoCurveChart } from './SvgCharts';
import type { AnalyticsPayload, CustomerDirectoryRow } from '../types/analytics';

interface CustomersParetoViewProps {
  customersSummary: AnalyticsPayload['summary']['customers'];
  directory: CustomerDirectoryRow[];
}

const fmtCurrency = (v: number) =>
  '$' + v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export const CustomersParetoView: React.FC<CustomersParetoViewProps> = ({
  customersSummary,
  directory,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [regionFilter, setRegionFilter] = useState('All');

  const regions = useMemo(
    () => ['All', ...Array.from(new Set(directory.map((d) => d.primary_region))).sort()],
    [directory]
  );

  const filteredDirectory = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return directory.filter((row) => {
      const matchQuery = !q || row.customer_id.toLowerCase().includes(q) || row.primary_region.toLowerCase().includes(q);
      const matchRegion = regionFilter === 'All' || row.primary_region === regionFilter;
      return matchQuery && matchRegion;
    });
  }, [directory, searchQuery, regionFilter]);

  return (
    <div className="space-y-8">
      {/* Pareto Curve + Empirical Concentration Summary */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-7">
          <div className="border-b border-slate-100 pb-4">
            <h2 className="font-display text-base font-semibold text-slate-900">
              Empirical Customer Pareto Curve
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Testing actual revenue concentration against the classic 80/20 benchmark across {customersSummary.total_customers} customers
            </p>
          </div>
          <div className="mt-4">
            <ParetoCurveChart
              curve={customersSummary.pareto_curve}
              top10Share={customersSummary.top_10_pct_share}
              top20Share={customersSummary.top_20_pct_share}
            />
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 lg:col-span-5 flex flex-col justify-between space-y-5">
          <div>
            <h2 className="font-display text-base font-semibold text-slate-900">
              Segmentation & Concentration Metrics
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Empirical validation rather than assuming an exact 80/20 split
            </p>

            <div className="mt-4 grid grid-cols-2 gap-3">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <div className="text-[11px] font-medium text-slate-500">Top 10% ({customersSummary.top_10_pct_count} buyers)</div>
                <div className="mt-1 font-mono-tabular text-lg font-semibold text-slate-900">
                  {customersSummary.top_10_pct_share.toFixed(2)}%
                </div>
                <div className="text-[11px] font-mono-tabular text-slate-600">
                  {fmtCurrency(customersSummary.top_10_pct_revenue)}
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <div className="text-[11px] font-medium text-slate-500">Top 20% ({customersSummary.top_20_pct_count} buyers)</div>
                <div className="mt-1 font-mono-tabular text-lg font-semibold text-slate-900">
                  {customersSummary.top_20_pct_share.toFixed(2)}%
                </div>
                <div className="text-[11px] font-mono-tabular text-slate-600">
                  {fmtCurrency(customersSummary.top_20_pct_revenue)}
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <div className="text-[11px] font-medium text-slate-500">Mean vs. Median Spend</div>
                <div className="mt-1 font-mono-tabular text-sm font-semibold text-slate-900">
                  {fmtCurrency(customersSummary.mean_customer_spend)}
                </div>
                <div className="text-[11px] font-mono-tabular text-slate-600">
                  Median {fmtCurrency(customersSummary.median_customer_spend)}
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3.5">
                <div className="text-[11px] font-medium text-slate-500">H2 Declining Cohort</div>
                <div className="mt-1 font-mono-tabular text-lg font-semibold text-amber-700">
                  {customersSummary.declining_h2_count} buyers
                </div>
                <div className="text-[11px] font-mono-tabular text-slate-600">
                  {fmtCurrency(customersSummary.declining_h1_at_risk_revenue)} H1 spend
                </div>
              </div>
            </div>
          </div>

          <div className="border-t border-slate-100 pt-4">
            <h3 className="text-xs font-semibold text-slate-900">Customer Value Tiers</h3>
            <table className="mt-2 w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-1.5 font-medium">Tier</th>
                  <th className="py-1.5 text-right font-medium">Buyers</th>
                  <th className="py-1.5 text-right font-medium">Rev Share</th>
                  <th className="py-1.5 text-right font-medium">Avg Spend</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono-tabular">
                {customersSummary.segments.map((seg) => (
                  <tr key={seg.segment}>
                    <td className="py-2 font-sans font-medium text-slate-900">{seg.segment}</td>
                    <td className="py-2 text-right text-slate-700">{seg.customers}</td>
                    <td className="py-2 text-right font-medium text-slate-900">{seg.revenue_share_pct.toFixed(1)}%</td>
                    <td className="py-2 text-right text-slate-700">{fmtCurrency(seg.avg_spend)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* Searchable High-Value Customer Leaderboard */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <h2 className="font-display text-base font-semibold text-slate-900">
              High-Value Customer Leaderboard (Top 60 Accounts)
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Includes H1 vs. H2 spending trajectory to spot expansion or early churn risk
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search Customer ID..."
                aria-label="Search customer ID"
                className="w-48 rounded-lg border border-slate-200 bg-white py-1.5 pl-8 pr-3 text-xs text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none"
              />
            </div>

            <select
              value={regionFilter}
              onChange={(e) => setRegionFilter(e.target.value)}
              aria-label="Filter customers by primary region"
              className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-700 focus:border-blue-600 focus:outline-none"
            >
              {regions.map((r) => (
                <option key={r} value={r}>
                  {r === 'All' ? 'All Regions' : r}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="mt-4 overflow-x-auto">
          {filteredDirectory.length === 0 ? (
            <div className="py-10 text-center text-xs text-slate-500">
              No customers match "{searchQuery}" in {regionFilter}.
            </div>
          ) : (
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2.5 pr-3 font-medium">Rank</th>
                  <th className="py-2.5 px-3 font-medium">Customer ID</th>
                  <th className="py-2.5 px-3 font-medium">Primary Region</th>
                  <th className="py-2.5 px-3 text-right font-medium">Orders</th>
                  <th className="py-2.5 px-3 text-right font-medium">AOV</th>
                  <th className="py-2.5 px-3 text-right font-medium">H1 Spend</th>
                  <th className="py-2.5 px-3 text-right font-medium">H2 Spend</th>
                  <th className="py-2.5 pl-3 text-right font-medium">Total Spend</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-mono-tabular">
                {filteredDirectory.slice(0, 25).map((c) => {
                  const delta = c.h2_spend - c.h1_spend;
                  return (
                    <tr key={c.customer_id} className="hover:bg-slate-50/80">
                      <td className="py-2.5 pr-3 text-slate-500">#{c.rank}</td>
                      <td className="py-2.5 px-3 font-semibold text-slate-900">{c.customer_id}</td>
                      <td className="py-2.5 px-3 font-sans text-slate-600">{c.primary_region}</td>
                      <td className="py-2.5 px-3 text-right text-slate-700">{c.order_count}</td>
                      <td className="py-2.5 px-3 text-right text-slate-700">{fmtCurrency(c.aov)}</td>
                      <td className="py-2.5 px-3 text-right text-slate-600">{fmtCurrency(c.h1_spend)}</td>
                      <td className={`py-2.5 px-3 text-right ${delta >= 0 ? 'text-teal-700' : 'text-amber-700'}`}>
                        {fmtCurrency(c.h2_spend)}
                      </td>
                      <td className="py-2.5 pl-3 text-right font-semibold text-slate-900">{fmtCurrency(c.total_spend)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </section>
    </div>
  );
};
