import React from 'react';
import { Activity, Globe, Zap, AlertTriangle, ShieldCheck, Sun, RefreshCw } from 'lucide-react';

export default function Header({ state, metrics, isOnline, onRefresh }) {
  const day = state?.day ?? 1;
  const isRunning = state?.is_running ?? false;
  const activeEvents = state?.active_events ?? [];
  const population = metrics?.population ?? state?.population_count ?? 20;

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-700/60 px-6 py-3.5 flex flex-wrap items-center justify-between gap-4">
      {/* Brand & Project Title */}
      <div className="flex items-center gap-3.5">
        <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-600 to-indigo-600 shadow-lg shadow-cyan-500/20 text-white font-bold font-mono text-xl tracking-wider">
          H
          {isRunning && (
            <span className="absolute -top-1 -right-1 flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </span>
          )}
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-lg font-extrabold tracking-tight text-white font-mono flex items-center gap-2">
              HUMANOS
              <span className="text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">
                Phase 1 MVP
              </span>
            </h1>
          </div>
          <p className="text-xs text-slate-400 font-sans">
            Artificial Civilization & Emergent Social Simulation
          </p>
        </div>
      </div>

      {/* Center Status Indicators */}
      <div className="flex items-center gap-3">
        {/* Simulation Day Badge */}
        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/80 text-sm">
          <Sun className="w-4 h-4 text-amber-400" />
          <span className="text-slate-400 text-xs font-medium uppercase tracking-wider">Day</span>
          <span className="text-white font-mono font-bold text-base">{day}</span>
        </div>

        {/* Population Badge */}
        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/80 text-sm">
          <Globe className="w-4 h-4 text-cyan-400" />
          <span className="text-slate-400 text-xs font-medium uppercase tracking-wider">Pop</span>
          <span className="text-white font-mono font-bold text-base">{population}</span>
        </div>

        {/* Running State */}
        <div className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border ${
          isRunning
            ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
            : 'bg-slate-800 text-slate-300 border-slate-700'
        }`}>
          <Activity className={`w-3.5 h-3.5 ${isRunning ? 'animate-spin text-emerald-400' : 'text-slate-400'}`} />
          <span>{isRunning ? 'RUNNING' : 'PAUSED'}</span>
        </div>
      </div>

      {/* Active Events & Server Status */}
      <div className="flex items-center gap-3">
        {activeEvents.length > 0 ? (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-rose-500/15 border border-rose-500/40 text-rose-300 text-xs font-medium animate-pulse">
            <AlertTriangle className="w-4 h-4 text-rose-400" />
            <span>{activeEvents[0].name} ({activeEvents[0].remaining_days}d left)</span>
          </div>
        ) : (
          <div className="hidden md:flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800/50 text-slate-400 text-xs border border-slate-700/50">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Tranquil Village</span>
          </div>
        )}

        <button
          onClick={onRefresh}
          title="Refresh state"
          className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors border border-slate-700"
        >
          <RefreshCw className="w-4 h-4" />
        </button>

        {/* Backend Connectivity Status */}
        <div className="flex items-center gap-1.5 text-xs">
          <span className={`w-2 h-2 rounded-full ${isOnline ? 'bg-emerald-400 shadow-emerald-400/50 shadow-sm' : 'bg-rose-500'}`}></span>
          <span className="text-slate-400 hidden sm:inline">{isOnline ? 'API Connected' : 'Disconnected'}</span>
        </div>
      </div>
    </header>
  );
}
