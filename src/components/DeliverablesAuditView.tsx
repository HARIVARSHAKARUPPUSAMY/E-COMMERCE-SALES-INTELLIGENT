import React, { useState } from 'react';
import { Download, FileSpreadsheet, FileText, Presentation, BookOpen, X } from 'lucide-react';
import type { AnalyticsPayload } from '../types/analytics';

interface DeliverablesAuditViewProps {
  audit: AnalyticsPayload['audit'];
  artifacts: AnalyticsPayload['artifacts'];
}

export const DeliverablesAuditView: React.FC<DeliverablesAuditViewProps> = ({ audit, artifacts }) => {
  const [selectedChart, setSelectedChart] = useState<string | null>(null);

  const deliverableCards = [
    {
      title: 'Executed Jupyter Notebook',
      file: 'ecommerce_sales_intelligence.ipynb',
      desc: '21-cell end-to-end Python notebook with executed Pandas outputs and embedded plots.',
      href: artifacts.notebook,
      icon: BookOpen,
    },
    {
      title: 'One-Page Executive Brief',
      file: 'Executive_Business_Brief.pdf',
      desc: 'Single-page C-suite brief with KPI strip, trend & Pareto charts, and 4 recommendations.',
      href: artifacts.brief_pdf,
      icon: FileText,
    },
    {
      title: 'Complete Project Report',
      file: 'Ecommerce_Sales_Intelligence_Report.pdf',
      desc: 'Comprehensive multi-page analytics report with audit tables, heatmaps, and strategy.',
      href: artifacts.report_pdf,
      icon: FileText,
    },
    {
      title: 'Executive PowerPoint Deck',
      file: 'Ecommerce_Sales_Intelligence_Deck.pptx',
      desc: '10-slide widescreen 16:9 stakeholder presentation with high-resolution chart embeds.',
      href: artifacts.pptx_deck,
      icon: Presentation,
    },
    {
      title: 'Clean Featured Dataset',
      file: 'clean_ecommerce_transactions.csv',
      desc: `${audit.clean_rows.toLocaleString()} validated & feature-engineered records ready for BI tools.`,
      href: artifacts.clean_csv,
      icon: FileSpreadsheet,
    },
    {
      title: 'Raw Synthetic Dataset',
      file: 'raw_ecommerce_transactions.csv',
      desc: `${audit.raw_rows.toLocaleString()} raw synthetic rows (seed=42) prior to quality remediation.`,
      href: artifacts.raw_csv,
      icon: FileSpreadsheet,
    },
  ];

  const auditRows = [
    { check: 'Raw Synthetic Records Ingested', count: audit.raw_rows.toLocaleString(), action: `${audit.raw_columns} columns across 12 months of 2025` },
    { check: 'Exact Duplicates Removed', count: audit.duplicates_removed.toString(), action: 'Deduplicated on (Order ID, Product ID) keeping first entry' },
    { check: 'Invalid Order Dates Removed', count: audit.invalid_order_date_removed.toString(), action: 'Excluded records unparseable as valid calendar dates' },
    { check: 'Non-Positive Quantity Excluded', count: audit.invalid_quantity_removed.toString(), action: 'Removed zero or negative quantity anomalies' },
    { check: 'Invalid Unit Price Excluded', count: audit.invalid_unit_price_removed.toString(), action: 'Removed missing or <= $0.00 unit price rows' },
    { check: 'Missing Discount Imputed', count: audit.missing_discount_imputed.toString(), action: 'Imputed missing Discount to 0.00 (no promo applied)' },
    { check: 'Missing Region / Payment Imputed', count: audit.missing_categorical_imputed.toString(), action: "Standardized missing categorical labels to 'Unknown'" },
    { check: 'Whitespace & Casing Normalized', count: audit.whitespace_standardized.toString(), action: 'Trimmed padding & applied consistent title case' },
    { check: 'Total Amount Discrepancies Reconciled', count: audit.total_amount_reconciled.toString(), action: 'Enforced Revenue = Quantity * Unit Price * (1 - Discount)' },
    { check: 'Final Validated Transactions', count: `${audit.clean_rows.toLocaleString()} (${audit.retention_rate_pct.toFixed(2)}%)`, action: 'Exported to clean_ecommerce_transactions.csv' },
  ];

  return (
    <div className="space-y-8">
      {/* Downloadable Deliverables */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Final Project Deliverables
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            All files generated directly by the Python pipeline (pipeline/run_all.py) and synchronized with dashboard figures
          </p>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {deliverableCards.map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.file} className="flex flex-col justify-between rounded-lg border border-slate-200 bg-slate-50/70 p-4">
                <div>
                  <div className="flex items-center gap-2 text-xs font-medium text-slate-500 font-mono-tabular">
                    <Icon className="h-3.5 w-3.5 text-blue-700 shrink-0" />
                    <span className="truncate">{item.file}</span>
                  </div>
                  <h3 className="mt-2 font-display text-sm font-semibold text-slate-900">{item.title}</h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{item.desc}</p>
                </div>
                <div className="mt-4">
                  <a
                    href={item.href}
                    download={item.file}
                    className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-900 hover:bg-slate-100 transition-colors"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Download File
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Exported 300-DPI Python Charts Gallery */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Exported Matplotlib & Seaborn Visualizations (300 DPI PNG)
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Click any chart to inspect full resolution or download individual PNG assets
          </p>
        </div>

        <div className="mt-5 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {artifacts.charts.map((chartUrl) => {
            const fileName = chartUrl.split('/').pop() || 'chart.png';
            const cleanTitle = fileName
              .replace(/^\d+_/, '')
              .replace('.png', '')
              .replace(/_/g, ' ')
              .replace(/\b\w/g, (c) => c.toUpperCase());

            return (
              <div key={chartUrl} className="overflow-hidden rounded-lg border border-slate-200 bg-white">
                <button
                  type="button"
                  onClick={() => setSelectedChart(chartUrl)}
                  className="block w-full bg-slate-50 p-2 hover:bg-slate-100 transition-colors cursor-pointer"
                >
                  <img
                    src={chartUrl}
                    alt={cleanTitle}
                    referrerPolicy="no-referrer"
                    className="h-44 w-full object-contain"
                  />
                </button>
                <div className="flex items-center justify-between border-t border-slate-100 px-3.5 py-2.5">
                  <span className="truncate text-xs font-medium text-slate-900">{cleanTitle}</span>
                  <a
                    href={chartUrl}
                    download={fileName}
                    className="text-xs font-medium text-blue-700 hover:underline whitespace-nowrap shrink-0 ml-2"
                  >
                    PNG
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Data Quality Audit & Cleaning Assumptions */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="border-b border-slate-100 pb-4">
          <h2 className="font-display text-base font-semibold text-slate-900">
            Data Quality Audit & Preprocessing Log
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Automated validation checkpoints executed in pipeline/data_cleaning.py
          </p>
        </div>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2.5 pr-4 font-medium">Audit Check</th>
                <th className="py-2.5 px-4 text-right font-medium">Observed Count</th>
                <th className="py-2.5 pl-4 font-medium">Resolution & Rule</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {auditRows.map((row) => (
                <tr key={row.check} className="hover:bg-slate-50/80">
                  <td className="py-2.5 pr-4 font-medium text-slate-900">{row.check}</td>
                  <td className="py-2.5 px-4 text-right font-mono-tabular text-slate-900">{row.count}</td>
                  <td className="py-2.5 pl-4 text-slate-600">{row.action}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Fullscreen Chart Preview Modal */}
      {selectedChart && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/70 p-6"
          onClick={() => setSelectedChart(null)}
        >
          <div
            className="relative max-h-[90vh] max-w-5xl overflow-auto rounded-xl bg-white p-4"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-3 flex items-center justify-between border-b border-slate-100 pb-2">
              <span className="text-xs font-medium text-slate-700 font-mono-tabular">
                {selectedChart.split('/').pop()}
              </span>
              <button
                type="button"
                onClick={() => setSelectedChart(null)}
                aria-label="Close chart preview"
                className="rounded-md p-1 text-slate-500 hover:bg-slate-100 hover:text-slate-900 cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <img
              src={selectedChart}
              alt="Full resolution analytics chart"
              referrerPolicy="no-referrer"
              className="max-h-[78vh] w-auto object-contain"
            />
          </div>
        </div>
      )}
    </div>
  );
};
