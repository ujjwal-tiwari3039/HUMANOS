import React from 'react';
import {
  Users,
  Smile,
  Frown,
  HeartHandshake,
  Swords,
  Scale,
  Apple,
  Droplet,
  Coins,
  Share2,
} from 'lucide-react';

export default function MetricsOverview({ metrics, state }) {
  const m = metrics || {};
  const eco = state?.economy || {};

  const pop = m.population ?? 20;
  const happiness = ((m.average_happiness ?? 0.6) * 100).toFixed(0);
  const stress = ((m.average_stress ?? 0.2) * 100).toFixed(0);
  const cooperation = ((m.cooperation_rate ?? 0.5) * 100).toFixed(0);
  const conflict = ((m.conflict_rate ?? 0.1) * 100).toFixed(0);
  const gini = (m.wealth_inequality_gini ?? 0.25).toFixed(3);
  const food = (m.food_availability ?? 200).toFixed(0);
  const water = (m.water_availability ?? 300).toFixed(0);
  const friendships = m.number_of_friendships ?? 0;
  const rivalries = m.number_of_rivalries ?? 0;
  const groups = m.number_of_social_groups ?? 0;

  // Gini badge color
  let giniColor = 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30';
  if (gini > 0.4) giniColor = 'text-rose-400 bg-rose-500/10 border-rose-500/30';
  else if (gini > 0.25) giniColor = 'text-amber-400 bg-amber-500/10 border-amber-500/30';

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3.5">
      {/* 1. Population & Social Groups */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-cyan-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Population</span>
          <Users className="w-4 h-4 text-cyan-400" />
        </div>
        <div>
          <div className="text-2xl font-bold font-mono text-white tracking-tight">{pop}</div>
          <div className="text-[11px] text-slate-400 mt-1 flex items-center gap-1">
            <Share2 className="w-3 h-3 text-cyan-400" />
            <span>{groups} Social Groups</span>
          </div>
        </div>
      </div>

      {/* 2. Happiness & Well-being */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-emerald-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Avg Happiness</span>
          <Smile className="w-4 h-4 text-emerald-400" />
        </div>
        <div>
          <div className="text-2xl font-bold font-mono text-emerald-400 tracking-tight">{happiness}%</div>
          <div className="w-full bg-slate-800 rounded-full h-1.5 mt-2 overflow-hidden">
            <div
              className="bg-emerald-500 h-full rounded-full transition-all duration-500"
              style={{ width: `${happiness}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* 3. Stress Index */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-amber-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Avg Stress</span>
          <Frown className="w-4 h-4 text-amber-400" />
        </div>
        <div>
          <div className="text-2xl font-bold font-mono text-amber-400 tracking-tight">{stress}%</div>
          <div className="w-full bg-slate-800 rounded-full h-1.5 mt-2 overflow-hidden">
            <div
              className="bg-amber-500 h-full rounded-full transition-all duration-500"
              style={{ width: `${stress}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* 4. Social Dynamics (Cooperation vs Conflict) */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-indigo-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Social Dynamics</span>
          <HeartHandshake className="w-4 h-4 text-indigo-400" />
        </div>
        <div>
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-emerald-400 flex items-center gap-1">
              <HeartHandshake className="w-3 h-3" /> {cooperation}% Coop
            </span>
            <span className="text-rose-400 flex items-center gap-1">
              <Swords className="w-3 h-3" /> {conflict}% Clash
            </span>
          </div>
          <div className="text-[11px] text-slate-400 mt-2 flex justify-between">
            <span>{friendships} Friends</span>
            <span>{rivalries} Rivals</span>
          </div>
        </div>
      </div>

      {/* 5. Wealth Inequality (Gini) */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-purple-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Gini Inequality</span>
          <Scale className="w-4 h-4 text-purple-400" />
        </div>
        <div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold font-mono text-white tracking-tight">{gini}</span>
            <span className={`text-[10px] px-1.5 py-0.5 rounded border font-semibold ${giniColor}`}>
              {gini > 0.4 ? 'High' : gini > 0.25 ? 'Moderate' : 'Low'}
            </span>
          </div>
          <div className="text-[11px] text-slate-400 mt-1">
            0 = Equal, 1 = Unequal
          </div>
        </div>
      </div>

      {/* 6. Food & Water Stocks */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex flex-col justify-between hover:border-sky-500/40 transition-colors">
        <div className="flex items-center justify-between text-slate-400 mb-2">
          <span className="text-xs font-semibold tracking-wider uppercase">Resources</span>
          <Coins className="w-4 h-4 text-amber-400" />
        </div>
        <div className="space-y-1">
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-amber-300 flex items-center gap-1">
              <Apple className="w-3 h-3 text-amber-400" /> {food} Food
            </span>
            <span className="text-slate-400 text-[10px]">
              {eco.food_price ? `${eco.food_price}🪙` : '4🪙'}
            </span>
          </div>
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-sky-300 flex items-center gap-1">
              <Droplet className="w-3 h-3 text-sky-400" /> {water} Water
            </span>
            <span className="text-slate-400 text-[10px]">
              {eco.water_price ? `${eco.water_price}🪙` : '2.5🪙'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
