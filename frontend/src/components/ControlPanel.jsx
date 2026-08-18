import React, { useState } from 'react';
import {
  Play,
  Pause,
  SkipForward,
  RotateCcw,
  Flame,
  Droplets,
  TrendingUp,
  TrendingDown,
  Biohazard,
  Sparkles,
  PartyPopper,
  Sliders,
  Settings2,
} from 'lucide-react';

export default function ControlPanel({
  isRunning,
  onStart,
  onPause,
  onStep,
  onReset,
  onTriggerEvent,
  stepSpeed,
  setStepSpeed,
  isLoading,
}) {
  const [showEventModal, setShowEventModal] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState('food_shortage');
  const [eventDuration, setEventDuration] = useState(3);
  const [eventSeverity, setEventSeverity] = useState(1.0);

  const eventPresets = [
    { type: 'food_shortage', label: 'Food Shortage', icon: Flame, color: 'text-amber-400 border-amber-500/30 hover:bg-amber-500/10' },
    { type: 'drought', label: 'Drought', icon: Droplets, color: 'text-sky-400 border-sky-500/30 hover:bg-sky-500/10' },
    { type: 'economic_boom', label: 'Economic Boom', icon: TrendingUp, color: 'text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/10' },
    { type: 'economic_crash', label: 'Economic Crash', icon: TrendingDown, color: 'text-rose-400 border-rose-500/30 hover:bg-rose-500/10' },
    { type: 'disease_outbreak', label: 'Epidemic', icon: Biohazard, color: 'text-purple-400 border-purple-500/30 hover:bg-purple-500/10' },
    { type: 'resource_discovery', label: 'Resource Discovery', icon: Sparkles, color: 'text-cyan-400 border-cyan-500/30 hover:bg-cyan-500/10' },
    { type: 'festival', label: 'Festival', icon: PartyPopper, color: 'text-pink-400 border-pink-500/30 hover:bg-pink-500/10' },
  ];

  return (
    <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-wrap items-center justify-between gap-4 shadow-xl">
      {/* Simulation Stepping & Playback Controls */}
      <div className="flex items-center flex-wrap gap-2.5">
        {!isRunning ? (
          <button
            onClick={onStart}
            disabled={isLoading}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-semibold text-sm shadow-lg shadow-emerald-600/20 transition-all active:scale-95 disabled:opacity-50"
          >
            <Play className="w-4 h-4 fill-white" />
            <span>START</span>
          </button>
        ) : (
          <button
            onClick={onPause}
            disabled={isLoading}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-amber-600 to-orange-600 hover:from-amber-500 hover:to-orange-500 text-white font-semibold text-sm shadow-lg shadow-amber-600/20 transition-all active:scale-95 disabled:opacity-50"
          >
            <Pause className="w-4 h-4 fill-white" />
            <span>PAUSE</span>
          </button>
        )}

        <button
          onClick={() => onStep(1)}
          disabled={isRunning || isLoading}
          className="flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-100 text-sm font-medium border border-slate-700 transition-all active:scale-95 disabled:opacity-40"
          title="Advance 1 simulation day"
        >
          <SkipForward className="w-4 h-4 text-cyan-400" />
          <span>Step 1 Day</span>
        </button>

        <button
          onClick={() => onStep(5)}
          disabled={isRunning || isLoading}
          className="flex items-center gap-1 px-3 py-2.5 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-300 text-xs font-medium border border-slate-700/80 transition-all active:scale-95 disabled:opacity-40"
          title="Fast-forward 5 simulation days"
        >
          <span>+5 Days</span>
        </button>

        <button
          onClick={onReset}
          disabled={isLoading}
          className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-xl bg-slate-900/90 hover:bg-rose-950/40 text-slate-400 hover:text-rose-300 text-xs font-medium border border-slate-800 hover:border-rose-800/40 transition-all active:scale-95"
          title="Reset simulation to initial Day 1"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Reset</span>
        </button>
      </div>

      {/* Speed Slider & Quick Event Triggers */}
      <div className="flex items-center flex-wrap gap-3">
        {/* Speed selection */}
        <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900/80 border border-slate-800 text-xs">
          <Sliders className="w-3.5 h-3.5 text-slate-400" />
          <span className="text-slate-400">Speed:</span>
          {[
            { label: '1x', val: 1000 },
            { label: '2x', val: 500 },
            { label: '5x', val: 200 },
          ].map((sp) => (
            <button
              key={sp.label}
              onClick={() => setStepSpeed(sp.val)}
              className={`px-2 py-0.5 rounded-md font-mono text-xs transition-colors ${
                stepSpeed === sp.val
                  ? 'bg-cyan-500 text-slate-950 font-bold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {sp.label}
            </button>
          ))}
        </div>

        {/* Quick Disaster / Shock Buttons */}
        <div className="flex items-center gap-1.5 overflow-x-auto pb-1 sm:pb-0">
          {eventPresets.slice(0, 4).map((evt) => {
            const Icon = evt.icon;
            return (
              <button
                key={evt.type}
                onClick={() => onTriggerEvent(evt.type, 3, 1.0)}
                className={`flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium border bg-slate-900/60 transition-all active:scale-95 ${evt.color}`}
                title={`Trigger ${evt.label}`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span className="hidden lg:inline">{evt.label}</span>
              </button>
            );
          })}

          <button
            onClick={() => setShowEventModal(true)}
            className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium border border-slate-700 bg-slate-800 text-slate-300 hover:bg-slate-700 transition-all"
          >
            <Settings2 className="w-3.5 h-3.5 text-cyan-400" />
            <span>More Events...</span>
          </button>
        </div>
      </div>

      {/* Advanced Event Injection Modal */}
      {showEventModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="glass-panel max-w-md w-full rounded-2xl p-6 border border-slate-700 shadow-2xl space-y-4 animate-in fade-in zoom-in duration-150">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-cyan-400" />
                Inject Environmental Shock
              </h3>
              <button
                onClick={() => setShowEventModal(false)}
                className="text-slate-400 hover:text-white text-lg font-bold"
              >
                ✕
              </button>
            </div>

            <p className="text-xs text-slate-400">
              Apply macro-environmental or socioeconomic events to test agent adaptation and emergent resilience.
            </p>

            <div className="space-y-3">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1.5">Event Type</label>
                <select
                  value={selectedEvent}
                  onChange={(e) => setSelectedEvent(e.target.value)}
                  className="w-full bg-slate-800 border border-slate-700 rounded-xl px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-cyan-500"
                >
                  {eventPresets.map((e) => (
                    <option key={e.type} value={e.type}>
                      {e.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <div className="flex justify-between text-xs text-slate-300 mb-1">
                  <span>Duration:</span>
                  <span className="font-mono font-semibold text-cyan-400">{eventDuration} Days</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="14"
                  value={eventDuration}
                  onChange={(e) => setEventDuration(Number(e.target.value))}
                  className="w-full accent-cyan-500"
                />
              </div>

              <div>
                <div className="flex justify-between text-xs text-slate-300 mb-1">
                  <span>Severity Multiplier:</span>
                  <span className="font-mono font-semibold text-cyan-400">{eventSeverity.toFixed(1)}x</span>
                </div>
                <input
                  type="range"
                  min="0.5"
                  max="2.5"
                  step="0.1"
                  value={eventSeverity}
                  onChange={(e) => setEventSeverity(Number(e.target.value))}
                  className="w-full accent-cyan-500"
                />
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setShowEventModal(false)}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  onTriggerEvent(selectedEvent, eventDuration, eventSeverity);
                  setShowEventModal(false);
                }}
                className="px-5 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-indigo-600 hover:from-cyan-500 hover:to-indigo-500 text-white text-xs font-bold shadow-lg shadow-cyan-600/30"
              >
                Trigger Event
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
