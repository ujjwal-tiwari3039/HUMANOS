import React, { useState } from 'react';
import { ScrollText, Search, Filter } from 'lucide-react';

export default function EventLogger({ logs }) {
  const [searchTerm, setSearchTerm] = useState('');
  const logEntries = logs || [];

  const filteredLogs = logEntries
    .slice()
    .reverse()
    .map((dayLog) => ({
      ...dayLog,
      events: (dayLog.events || []).filter((evtStr) =>
        evtStr.toLowerCase().includes(searchTerm.toLowerCase())
      ),
    }))
    .filter((dayLog) => dayLog.events.length > 0);

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-3.5 shadow-xl flex flex-col h-full">
      {/* Header & Search */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <ScrollText className="w-4 h-4 text-cyan-400" />
          Simulation Observability & Event Feed
        </h2>

        <div className="relative">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Filter actions or names..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-slate-900 border border-slate-700/80 rounded-xl pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 w-48 sm:w-60"
          />
        </div>
      </div>

      {/* Logs Feed Container */}
      <div className="flex-1 overflow-y-auto space-y-3.5 pr-1 max-h-[380px]">
        {filteredLogs.length > 0 ? (
          filteredLogs.map((dayLog, dIdx) => (
            <div key={dIdx} className="bg-slate-900/60 rounded-xl p-3 border border-slate-800/80 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold font-mono text-cyan-400 tracking-wider">
                  DAY {dayLog.day}
                </span>
                {dayLog.active_disasters && dayLog.active_disasters.length > 0 && (
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 border border-rose-500/30">
                    {dayLog.active_disasters.join(', ')}
                  </span>
                )}
              </div>

              <div className="space-y-1 text-xs">
                {dayLog.events.map((evt, eIdx) => {
                  let badge = 'text-slate-300';
                  if (evt.includes('stole') || evt.includes('caught')) badge = 'text-rose-300';
                  else if (evt.includes('gave food') || evt.includes('agreed to help') || evt.includes('forged')) badge = 'text-emerald-300';
                  else if (evt.includes('bought') || evt.includes('sold') || evt.includes('earned')) badge = 'text-amber-300';

                  return (
                    <div key={eIdx} className="flex items-start gap-2 py-0.5 border-b border-slate-800/40 last:border-0">
                      <span className="text-cyan-500/80 font-mono text-[11px] select-none">•</span>
                      <span className={`${badge} leading-relaxed`}>{evt}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          ))
        ) : (
          <div className="text-center py-10 text-xs text-slate-500 italic">
            No events recorded yet. Advance simulation to generate actions.
          </div>
        )}
      </div>
    </div>
  );
}
