import React from 'react';
import {
  ShoppingBag,
  Wheat,
  Droplets,
  Users,
  Home,
  MapPin,
} from 'lucide-react';

export default function VillageView({ locations, agents, selectedAgentId, onSelectAgent }) {
  const locs = locations || {};
  const agentList = agents || [];

  const locationConfig = {
    market: {
      name: 'Village Market & Bazaars',
      icon: ShoppingBag,
      color: 'from-amber-600/30 to-amber-950/40 border-amber-500/40 text-amber-300',
      iconBg: 'bg-amber-500/20 text-amber-400',
      pos: 'top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2',
      desc: 'Commerce, Trades & Employment',
    },
    farm: {
      name: 'Community Agrarian Fields',
      icon: Wheat,
      color: 'from-emerald-600/30 to-emerald-950/40 border-emerald-500/40 text-emerald-300',
      iconBg: 'bg-emerald-500/20 text-emerald-400',
      pos: 'top-8 left-8',
      desc: 'Crop Harvest & Agricultural Labor',
    },
    water_source: {
      name: 'Crystal Spring & Well',
      icon: Droplets,
      color: 'from-sky-600/30 to-sky-950/40 border-sky-500/40 text-sky-300',
      iconBg: 'bg-sky-500/20 text-sky-400',
      pos: 'top-8 right-8',
      desc: 'Natural Freshwater Collection',
    },
    community_area: {
      name: 'Town Square & Amphitheater',
      icon: Users,
      color: 'from-indigo-600/30 to-indigo-950/40 border-indigo-500/40 text-indigo-300',
      iconBg: 'bg-indigo-500/20 text-indigo-400',
      pos: 'bottom-8 left-1/2 -translate-x-1/2',
      desc: 'Socialization, Assemblies & Bonding',
    },
    homes: {
      name: 'Residential Quarters',
      icon: Home,
      color: 'from-purple-600/30 to-purple-950/40 border-purple-500/40 text-purple-300',
      iconBg: 'bg-purple-500/20 text-purple-400',
      pos: 'top-8 left-1/2 -translate-x-1/2',
      desc: 'Rest, Sleep & Private Storage',
    },
  };

  // Group agents by their current location
  const occupantsByLoc = {};
  Object.keys(locationConfig).forEach((k) => {
    occupantsByLoc[k] = [];
  });

  agentList.forEach((agent) => {
    const locId = agent.current_location || 'homes';
    if (!occupantsByLoc[locId]) occupantsByLoc[locId] = [];
    occupantsByLoc[locId].push(agent);
  });

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4 shadow-xl">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <MapPin className="w-4 h-4 text-cyan-400" />
          Spatial Village Layout & Occupancy
        </h2>
        <span className="text-xs text-slate-400 font-mono">
          {agentList.length} Citizens Active
        </span>
      </div>

      {/* 2D Interactive Map Canvas Container */}
      <div className="relative w-full h-[480px] bg-slate-950/90 rounded-xl border border-slate-800 overflow-hidden p-4">
        {/* Subtle grid background */}
        <div
          className="absolute inset-0 opacity-15 pointer-events-none"
          style={{
            backgroundImage: `radial-gradient(circle at 1px 1px, rgba(255,255,255,0.2) 1px, transparent 0)`,
            backgroundSize: '24px 24px',
          }}
        ></div>

        {/* Ambient pathways / road visual lines */}
        <svg className="absolute inset-0 w-full h-full pointer-events-none stroke-slate-800/80 stroke-2 stroke-dasharray-4">
          <line x1="20%" y1="20%" x2="50%" y2="50%" />
          <line x1="80%" y1="20%" x2="50%" y2="50%" />
          <line x1="50%" y1="18%" x2="50%" y2="50%" />
          <line x1="50%" y1="80%" x2="50%" y2="50%" />
        </svg>

        {/* Render Locations */}
        {Object.entries(locationConfig).map(([locId, cfg]) => {
          const Icon = cfg.icon;
          const occupants = occupantsByLoc[locId] || [];
          const locData = locs[locId] || {};

          return (
            <div
              key={locId}
              className={`absolute ${cfg.pos} z-10 w-52 bg-gradient-to-b ${cfg.color} backdrop-blur-md rounded-xl p-3 border shadow-lg transition-all duration-300 hover:scale-105`}
            >
              {/* Header */}
              <div className="flex items-center gap-2 mb-1.5">
                <div className={`p-1.5 rounded-lg ${cfg.iconBg}`}>
                  <Icon className="w-4 h-4" />
                </div>
                <div className="overflow-hidden">
                  <h4 className="text-xs font-bold text-white truncate">{cfg.name}</h4>
                  <p className="text-[10px] text-slate-400 truncate">{cfg.desc}</p>
                </div>
              </div>

              {/* Resource node values */}
              {(locData.available_food !== undefined || locData.available_water !== undefined) && (
                <div className="flex items-center gap-2 text-[10px] font-mono text-slate-300 mb-2 bg-slate-900/60 px-2 py-0.5 rounded">
                  {locData.available_food > 0 && <span>🌾 {locData.available_food} food</span>}
                  {locData.available_water > 0 && <span>💧 {locData.available_water} water</span>}
                </div>
              )}

              {/* Occupants Avatars List */}
              <div className="mt-2 pt-2 border-t border-slate-700/50">
                <div className="flex items-center justify-between text-[10px] text-slate-400 mb-1">
                  <span>Occupants</span>
                  <span className="font-mono font-bold text-cyan-400">{occupants.length}</span>
                </div>

                <div className="flex flex-wrap gap-1 max-h-20 overflow-y-auto pr-1">
                  {occupants.map((ag) => {
                    const isSelected = ag.identity.id === selectedAgentId;
                    return (
                      <button
                        key={ag.identity.id}
                        onClick={() => onSelectAgent(ag.identity.id)}
                        className={`group relative flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-mono transition-all ${
                          isSelected
                            ? 'bg-cyan-500 text-slate-950 font-bold ring-2 ring-cyan-300'
                            : 'bg-slate-800/90 text-slate-200 hover:bg-slate-700 border border-slate-700'
                        }`}
                        title={`${ag.identity.name} (${ag.identity.occupation})`}
                      >
                        <span className="truncate max-w-[70px]">{ag.identity.name.split(' ')[0]}</span>
                        <span className={`w-1.5 h-1.5 rounded-full ${
                          ag.needs.health > 0.7 ? 'bg-emerald-400' : ag.needs.health > 0.4 ? 'bg-amber-400' : 'bg-rose-500'
                        }`}></span>
                      </button>
                    );
                  })}
                  {occupants.length === 0 && (
                    <span className="text-[10px] text-slate-500 italic">Empty</span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
