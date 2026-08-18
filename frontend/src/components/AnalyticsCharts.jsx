import React from 'react';
import { LineChart, TrendingUp, BarChart2 } from 'lucide-react';

export default function AnalyticsCharts({ metricsHistory }) {
  const history = metricsHistory || [];

  if (history.length < 2) {
    return (
      <div className="glass-panel rounded-2xl p-5 border border-slate-800 flex flex-col items-center justify-center text-center text-slate-500 py-12">
        <LineChart className="w-8 h-8 mb-2 opacity-50 text-cyan-400" />
        <p className="text-xs">Run the simulation for at least 2 days to generate time-series trend analytics.</p>
      </div>
    );
  }

  const days = history.map((h) => h.day);
  const maxDay = Math.max(...days, 1);
  const minDay = Math.min(...days, 1);

  // SVG dimensions
  const width = 600;
  const height = 150;
  const padding = 25;

  const getPoints = (accessor, minVal = 0, maxVal = 1) => {
    return history
      .map((h, i) => {
        const x = padding + ((h.day - minDay) / Math.max(1, maxDay - minDay)) * (width - 2 * padding);
        const y = height - padding - ((accessor(h) - minVal) / Math.max(0.001, maxVal - minVal)) * (height - 2 * padding);
        return `${x},${y}`;
      })
      .join(' ');
  };

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4 shadow-xl">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-cyan-400" />
          Civilization Emergence Analytics
        </h2>
        <span className="text-xs text-slate-400 font-mono">
          Last {history.length} Days Recorded
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* CHART 1: HAPPINESS vs STRESS */}
        <div className="bg-slate-900/70 rounded-xl p-3.5 border border-slate-800 space-y-2">
          <div className="flex items-center justify-between text-xs font-semibold">
            <span className="text-slate-300">Emotional Well-being Index</span>
            <div className="flex items-center gap-3 text-[11px] font-mono">
              <span className="text-emerald-400 flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-emerald-400"></span> Happiness
              </span>
              <span className="text-amber-400 flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-amber-400"></span> Stress
              </span>
            </div>
          </div>

          <div className="w-full overflow-hidden">
            <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-28 overflow-visible">
              {/* Grid lines */}
              <line x1={padding} y1={padding} x2={width - padding} y2={padding} stroke="#334155" strokeDasharray="3" strokeWidth="0.5" />
              <line x1={padding} y1={height / 2} x2={width - padding} y2={height / 2} stroke="#334155" strokeDasharray="3" strokeWidth="0.5" />
              <line x1={padding} y1={height - padding} x2={width - padding} y2={height - padding} stroke="#334155" strokeWidth="1" />

              {/* Happiness line */}
              <polyline
                fill="none"
                stroke="#34d399"
                strokeWidth="2.5"
                points={getPoints((h) => h.average_happiness, 0, 1)}
              />

              {/* Stress line */}
              <polyline
                fill="none"
                stroke="#fbbf24"
                strokeWidth="2.5"
                points={getPoints((h) => h.average_stress, 0, 1)}
              />
            </svg>
          </div>
        </div>

        {/* CHART 2: WEALTH INEQUALITY GINI */}
        <div className="bg-slate-900/70 rounded-xl p-3.5 border border-slate-800 space-y-2">
          <div className="flex items-center justify-between text-xs font-semibold">
            <span className="text-slate-300">Gini Wealth Inequality Trend</span>
            <span className="text-purple-400 font-mono text-[11px]">
              Latest: {history[history.length - 1]?.wealth_inequality_gini}
            </span>
          </div>

          <div className="w-full overflow-hidden">
            <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-28 overflow-visible">
              {/* Grid lines */}
              <line x1={padding} y1={padding} x2={width - padding} y2={padding} stroke="#334155" strokeDasharray="3" strokeWidth="0.5" />
              <line x1={padding} y1={height / 2} x2={width - padding} y2={height / 2} stroke="#334155" strokeDasharray="3" strokeWidth="0.5" />
              <line x1={padding} y1={height - padding} x2={width - padding} y2={height - padding} stroke="#334155" strokeWidth="1" />

              {/* Gini line */}
              <polyline
                fill="none"
                stroke="#a855f7"
                strokeWidth="2.5"
                points={getPoints((h) => h.wealth_inequality_gini, 0, 0.8)}
              />
            </svg>
          </div>
        </div>
      </div>
    </div>
  );
}
