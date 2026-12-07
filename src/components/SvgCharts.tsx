import React, { useState } from 'react';
import type { MonthlyMetric, ParetoPoint } from '../types/analytics';

interface MonthlyTrendChartProps {
  data: MonthlyMetric[];
}

export const MonthlyTrendChart: React.FC<MonthlyTrendChartProps> = ({ data }) => {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);

  if (!data.length) return null;

  const width = 760;
  const height = 275;
  const pad = { top: 26, right: 24, bottom: 36, left: 64 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const maxRev = Math.max(...data.map((d) => d.revenue), 1) * 1.15;
  const maxOrders = Math.max(...data.map((d) => d.orders), 1) * 1.35;

  const xFor = (i: number) =>
    data.length === 1 ? pad.left + plotW / 2 : pad.left + (i / (data.length - 1)) * plotW;
  const yForRev = (v: number) => pad.top + plotH - (v / maxRev) * plotH;
  const yForOrd = (v: number) => pad.top + plotH - (v / maxOrders) * plotH;

  const linePath = data
    .map((d, i) => `${i === 0 ? 'M' : 'L'} ${xFor(i).toFixed(1)} ${yForRev(d.revenue).toFixed(1)}`)
    .join(' ');
  const areaPath = `${linePath} L ${xFor(data.length - 1).toFixed(1)} ${(pad.top + plotH).toFixed(1)} L ${xFor(0).toFixed(1)} ${(pad.top + plotH).toFixed(1)} Z`;

  const yTicks = [0, 0.25, 0.5, 0.75, 1].map((t) => Math.round(maxRev * t));

  const maxIdx = data.reduce((best, cur, idx, arr) => (cur.revenue > arr[best].revenue ? idx : best), 0);
  const minIdx = data.reduce((best, cur, idx, arr) => (cur.revenue < arr[best].revenue ? idx : best), 0);

  return (
    <div className="relative w-full">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto overflow-visible" role="img" aria-label="Monthly Revenue Trend Line Chart">
        <defs>
          <linearGradient id="revAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#1D4ED8" stopOpacity="0.14" />
            <stop offset="100%" stopColor="#1D4ED8" stopOpacity="0.01" />
          </linearGradient>
        </defs>

        {yTicks.map((tick) => {
          const y = yForRev(tick);
          return (
            <g key={tick}>
              <line x1={pad.left} x2={width - pad.right} y1={y} y2={y} stroke="#E2E8F0" strokeDasharray="3 3" />
              <text x={pad.left - 10} y={y + 3.5} textAnchor="end" className="fill-slate-500 text-[10px] font-mono-tabular">
                ${Math.round(tick / 1000)}k
              </text>
            </g>
          );
        })}

        {data.map((d, i) => {
          const barW = Math.min(26, (plotW / data.length) * 0.45);
          const barX = xFor(i) - barW / 2;
          const barY = yForOrd(d.orders);
          const barH = pad.top + plotH - barY;
          return (
            <rect
              key={d['Month Name']}
              x={barX}
              y={barY}
              width={barW}
              height={Math.max(0, barH)}
              rx={3}
              fill="#E2E8F0"
              opacity={hoverIdx === i ? 0.95 : 0.6}
            />
          );
        })}

        <path d={areaPath} fill="url(#revAreaGrad)" />
        <path d={linePath} fill="none" stroke="#1D4ED8" strokeWidth="2.5" strokeLinejoin="round" />

        {data.map((d, i) => {
          const cx = xFor(i);
          const cy = yForRev(d.revenue);
          const isPeak = i === maxIdx && data.length > 1;
          const isTrough = i === minIdx && data.length > 1;
          const fill = isPeak ? '#0D9488' : isTrough ? '#DC2626' : '#1D4ED8';
          return (
            <g
              key={d['Order Month']}
              onMouseEnter={() => setHoverIdx(i)}
              onMouseLeave={() => setHoverIdx(null)}
              className="cursor-pointer"
            >
              <circle cx={cx} cy={cy} r={hoverIdx === i ? 6 : isPeak || isTrough ? 5.5 : 4} fill={fill} stroke="#FFFFFF" strokeWidth="2" />
              <text x={cx} y={pad.top + plotH + 18} textAnchor="middle" className="fill-slate-600 text-[11px] font-medium">
                {d['Month Name']}
              </text>
              <rect x={cx - 24} y={pad.top} width={48} height={plotH + 22} fill="transparent" />
            </g>
          );
        })}
      </svg>

      {hoverIdx !== null && data[hoverIdx] && (
        <div className="mt-2 flex flex-wrap items-center justify-between gap-4 rounded-lg border border-slate-200 bg-slate-50 px-4 py-2 text-xs text-slate-700">
          <div className="font-semibold text-slate-900">
            {data[hoverIdx]['Month Name']} ({data[hoverIdx]['Order Month']})
          </div>
          <div className="flex items-center gap-5 font-mono-tabular">
            <span>Revenue: <strong className="text-slate-900">${data[hoverIdx].revenue.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</strong></span>
            <span>Orders: <strong className="text-slate-900">{data[hoverIdx].orders}</strong></span>
            <span>AOV: <strong className="text-slate-900">${data[hoverIdx].aov.toFixed(2)}</strong></span>
            {hoverIdx > 0 && (
              <span className={data[hoverIdx].mom_growth_pct >= 0 ? 'text-teal-700 font-semibold' : 'text-red-600 font-semibold'}>
                MoM: {data[hoverIdx].mom_growth_pct >= 0 ? '+' : ''}{data[hoverIdx].mom_growth_pct.toFixed(1)}%
              </span>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

interface ParetoCurveChartProps {
  curve: ParetoPoint[];
  top10Share: number;
  top20Share: number;
}

export const ParetoCurveChart: React.FC<ParetoCurveChartProps> = ({ curve, top10Share, top20Share }) => {
  const [hoverPt, setHoverPt] = useState<ParetoPoint | null>(null);

  const width = 720;
  const height = 270;
  const pad = { top: 22, right: 24, bottom: 38, left: 54 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const xFor = (pct: number) => pad.left + (pct / 100) * plotW;
  const yFor = (pct: number) => pad.top + plotH - (pct / 100) * plotH;

  const path = ['M', xFor(0).toFixed(1), yFor(0).toFixed(1)]
    .concat(curve.map((p) => `L ${xFor(p.customer_pct).toFixed(1)} ${yFor(p.cum_revenue_pct).toFixed(1)}`))
    .join(' ');

  const area = `${path} L ${xFor(100).toFixed(1)} ${yFor(0).toFixed(1)} Z`;

  return (
    <div className="w-full">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto" role="img" aria-label="Customer Pareto Cumulative Revenue Curve">
        <defs>
          <linearGradient id="paretoGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#0D9488" stopOpacity="0.16" />
            <stop offset="100%" stopColor="#0D9488" stopOpacity="0.02" />
          </linearGradient>
        </defs>

        {[0, 20, 40, 60, 80, 100].map((v) => (
          <g key={v}>
            <line x1={pad.left} x2={width - pad.right} y1={yFor(v)} y2={yFor(v)} stroke={v === 80 ? '#D97706' : '#E2E8F0'} strokeDasharray={v === 80 ? '5 4' : '3 3'} strokeWidth={v === 80 ? 1.4 : 1} />
            <text x={pad.left - 8} y={yFor(v) + 3.5} textAnchor="end" className="fill-slate-500 text-[10px] font-mono-tabular">
              {v}%
            </text>
          </g>
        ))}

        {/* Equality diagonal */}
        <line x1={xFor(0)} y1={yFor(0)} x2={xFor(100)} y2={yFor(100)} stroke="#CBD5E1" strokeDasharray="4 4" />
        {/* 20% threshold vertical line */}
        <line x1={xFor(20)} y1={pad.top} x2={xFor(20)} y2={pad.top + plotH} stroke="#94A3B8" strokeDasharray="3 3" />

        <path d={area} fill="url(#paretoGrad)" />
        <path d={path} fill="none" stroke="#0F172A" strokeWidth="2.5" />

        {/* Highlight Top 10% and Top 20% empirical points */}
        <circle cx={xFor(10)} cy={yFor(top10Share)} r="5.5" fill="#DC2626" stroke="#FFFFFF" strokeWidth="2" />
        <text x={xFor(10) + 8} y={yFor(top10Share) + 4} className="fill-red-700 text-[10.5px] font-semibold">
          Top 10%: {top10Share.toFixed(1)}% rev
        </text>

        <circle cx={xFor(20)} cy={yFor(top20Share)} r="5.5" fill="#1D4ED8" stroke="#FFFFFF" strokeWidth="2" />
        <text x={xFor(20) + 8} y={yFor(top20Share) + 4} className="fill-blue-700 text-[10.5px] font-semibold">
          Top 20%: {top20Share.toFixed(1)}% rev
        </text>

        <text x={width - pad.right} y={yFor(80) - 6} textAnchor="end" className="fill-amber-700 text-[10px] font-medium">
          80% Pareto Benchmark
        </text>

        {[0, 10, 20, 40, 60, 80, 100].map((x) => (
          <text key={x} x={xFor(x)} y={pad.top + plotH + 18} textAnchor="middle" className="fill-slate-600 text-[10.5px] font-mono-tabular">
            {x}%
          </text>
        ))}
        <text x={pad.left + plotW / 2} y={height - 4} textAnchor="middle" className="fill-slate-500 text-[10.5px]">
          Cumulative Share of Customers (Ranked Highest to Lowest Spend)
        </text>

        {curve.map((pt) => (
          <circle
            key={pt.customer_pct}
            cx={xFor(pt.customer_pct)}
            cy={yFor(pt.cum_revenue_pct)}
            r="6"
            fill="transparent"
            className="cursor-pointer"
            onMouseEnter={() => setHoverPt(pt)}
            onMouseLeave={() => setHoverPt(null)}
          />
        ))}
      </svg>

      {hoverPt && (
        <div className="mt-2 flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-4 py-2 text-xs text-slate-700 font-mono-tabular">
          <span>Top <strong>{hoverPt.customer_pct}%</strong> of Customer Base</span>
          <span>Cumulative Revenue Contribution: <strong className="text-slate-900">{hoverPt.cum_revenue_pct.toFixed(2)}%</strong></span>
        </div>
      )}
    </div>
  );
};
