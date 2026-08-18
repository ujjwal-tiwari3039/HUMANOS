import React, { useState } from 'react';
import {
  User,
  Brain,
  Activity,
  Heart,
  Target,
  Coins,
  Share2,
  BookOpen,
  Apple,
  Droplet,
  Zap,
  Shield,
  Smile,
  Frown,
  Flame,
  X,
} from 'lucide-react';

export default function AgentInspector({ agentDetail, onClose, onSelectOtherAgent }) {
  const [activeTab, setActiveTab] = useState('overview'); // 'overview', 'psychology', 'relationships', 'memories'

  if (!agentDetail) {
    return (
      <div className="glass-panel rounded-2xl p-6 border border-slate-800 flex flex-col items-center justify-center text-center text-slate-400 h-full min-h-[420px]">
        <User className="w-12 h-12 text-slate-600 mb-3" />
        <h3 className="text-sm font-semibold text-slate-300">No Agent Selected</h3>
        <p className="text-xs text-slate-500 mt-1 max-w-xs">
          Click any agent node on the Social Graph or Village Map to inspect their cognitive state, memories, personality, and relationships.
        </p>
      </div>
    );
  }

  const { identity, personality, needs, emotions, goals, resources, beliefs, relationships, recent_memories } = agentDetail;

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 space-y-4 shadow-2xl flex flex-col h-full">
      {/* Inspector Header */}
      <div className="flex items-start justify-between border-b border-slate-800 pb-3.5">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-cyan-600 to-indigo-600 flex items-center justify-center text-white font-bold font-mono text-lg shadow-lg">
            {identity.name.split(' ').map((n) => n[0]).join('')}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-white">{identity.name}</h3>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">
                {identity.occupation}
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              {identity.age} yrs • {identity.gender} • At <span className="text-slate-200 capitalize">{agentDetail.current_location}</span>
            </p>
          </div>
        </div>

        <button
          onClick={onClose}
          className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1.5 border-b border-slate-800 pb-2 text-xs">
        {[
          { id: 'overview', label: 'Needs & Status', icon: Activity },
          { id: 'psychology', label: 'Personality & Goals', icon: Brain },
          { id: 'relationships', label: 'Social Ties', icon: Share2 },
          { id: 'memories', label: 'Episodic Memory', icon: BookOpen },
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg font-medium transition-all ${
                activeTab === t.id
                  ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/40'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{t.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-y-auto space-y-4 pr-1 max-h-[460px]">
        {/* TAB 1: OVERVIEW & NEEDS */}
        {activeTab === 'overview' && (
          <div className="space-y-4">
            {/* Resources Section */}
            <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                Personal Resources
              </span>
              <div className="grid grid-cols-3 gap-2 text-center">
                <div className="bg-slate-800/80 p-2 rounded-lg">
                  <Coins className="w-4 h-4 text-amber-400 mx-auto mb-1" />
                  <div className="text-sm font-mono font-bold text-amber-300">{resources.money}🪙</div>
                  <div className="text-[10px] text-slate-400">Coins</div>
                </div>
                <div className="bg-slate-800/80 p-2 rounded-lg">
                  <Apple className="w-4 h-4 text-emerald-400 mx-auto mb-1" />
                  <div className="text-sm font-mono font-bold text-emerald-300">{resources.food}</div>
                  <div className="text-[10px] text-slate-400">Food Rations</div>
                </div>
                <div className="bg-slate-800/80 p-2 rounded-lg">
                  <Droplet className="w-4 h-4 text-sky-400 mx-auto mb-1" />
                  <div className="text-sm font-mono font-bold text-sky-300">{resources.water}</div>
                  <div className="text-[10px] text-slate-400">Water Flasks</div>
                </div>
              </div>
            </div>

            {/* Needs Meters */}
            <div className="space-y-2.5 bg-slate-900/60 rounded-xl p-3 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Biological & Psychological Needs
              </span>
              {[
                { label: 'Hunger', val: needs.hunger, color: 'bg-amber-500', isBad: true },
                { label: 'Thirst', val: needs.thirst, color: 'bg-sky-500', isBad: true },
                { label: 'Energy', val: needs.energy, color: 'bg-emerald-500', isBad: false },
                { label: 'Health', val: needs.health, color: 'bg-rose-500', isBad: false },
                { label: 'Stress', val: needs.stress, color: 'bg-purple-500', isBad: true },
                { label: 'Ambition', val: needs.ambition, color: 'bg-cyan-500', isBad: false },
              ].map((item) => (
                <div key={item.label}>
                  <div className="flex justify-between text-xs font-mono mb-1">
                    <span className="text-slate-300">{item.label}</span>
                    <span className="text-slate-400">{Math.round(item.val * 100)}%</span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${item.color} transition-all duration-300`}
                      style={{ width: `${Math.min(100, Math.max(0, item.val * 100))}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>

            {/* Emotional Profile */}
            <div className="bg-slate-900/60 rounded-xl p-3 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                Current Emotional State
              </span>
              <div className="grid grid-cols-3 gap-2 text-center text-xs font-mono">
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Happiness</div>
                  <div className="text-emerald-400 font-bold">{Math.round(emotions.happiness * 100)}%</div>
                </div>
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Sadness</div>
                  <div className="text-indigo-400 font-bold">{Math.round(emotions.sadness * 100)}%</div>
                </div>
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Anger</div>
                  <div className="text-rose-400 font-bold">{Math.round(emotions.anger * 100)}%</div>
                </div>
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Fear</div>
                  <div className="text-amber-400 font-bold">{Math.round(emotions.fear * 100)}%</div>
                </div>
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Stress</div>
                  <div className="text-purple-400 font-bold">{Math.round(emotions.stress * 100)}%</div>
                </div>
                <div className="bg-slate-800/60 p-1.5 rounded">
                  <div className="text-slate-400 text-[10px]">Gratitude</div>
                  <div className="text-cyan-400 font-bold">{Math.round(emotions.gratitude * 100)}%</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: PSYCHOLOGY & GOALS */}
        {activeTab === 'psychology' && (
          <div className="space-y-4">
            {/* Big Five Personality */}
            <div className="space-y-2.5 bg-slate-900/60 rounded-xl p-3 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Big Five Personality Traits & Risk Tolerance
              </span>
              {[
                { label: 'Openness to Experience', val: personality.openness },
                { label: 'Conscientiousness', val: personality.conscientiousness },
                { label: 'Extraversion', val: personality.extraversion },
                { label: 'Agreeableness / Altruism', val: personality.agreeableness },
                { label: 'Neuroticism', val: personality.neuroticism },
                { label: 'Risk Tolerance', val: personality.risk_tolerance },
              ].map((p) => (
                <div key={p.label}>
                  <div className="flex justify-between text-xs font-mono mb-1">
                    <span className="text-slate-300">{p.label}</span>
                    <span className="text-cyan-400 font-bold">{p.val}</span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                    <div
                      className="bg-cyan-500 h-full rounded-full transition-all duration-300"
                      style={{ width: `${p.val * 100}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>

            {/* Dynamic Goal Hierarchy */}
            <div className="space-y-2.5 bg-slate-900/60 rounded-xl p-3 border border-slate-800">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                Dynamic Goal Hierarchy
              </span>
              {[
                { label: 'Survival', val: goals.survival, color: 'bg-emerald-500' },
                { label: 'Wealth', val: goals.wealth, color: 'bg-amber-500' },
                { label: 'Social Connection', val: goals.social_connection, color: 'bg-indigo-500' },
                { label: 'Social Status', val: goals.status, color: 'bg-purple-500' },
                { label: 'Knowledge & Exploration', val: goals.knowledge, color: 'bg-cyan-500' },
                { label: 'Security', val: goals.security, color: 'bg-sky-500' },
              ].map((g) => (
                <div key={g.label}>
                  <div className="flex justify-between text-xs font-mono mb-1">
                    <span className="text-slate-300">{g.label}</span>
                    <span className="text-slate-400 font-bold">{g.val}</span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                    <div
                      className={`${g.color} h-full rounded-full transition-all duration-300`}
                      style={{ width: `${g.val * 100}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* TAB 3: RELATIONSHIPS */}
        {activeTab === 'relationships' && (
          <div className="space-y-2.5">
            {relationships && relationships.length > 0 ? (
              relationships.map((rel) => (
                <div
                  key={rel.target_id}
                  className="bg-slate-900/70 rounded-xl p-3 border border-slate-800 hover:border-cyan-500/40 transition-colors flex items-center justify-between gap-3"
                >
                  <div>
                    <div className="text-xs font-bold text-white flex items-center gap-2">
                      <span>{rel.target_id}</span>
                      <span className="text-[10px] text-slate-400 font-mono">
                        ({rel.interaction_count} interactions)
                      </span>
                    </div>
                    <div className="flex items-center gap-3 text-[11px] font-mono mt-1 text-slate-300">
                      <span className={rel.trust >= 0 ? 'text-emerald-400' : 'text-rose-400'}>
                        Trust: {rel.trust > 0 ? `+${rel.trust}` : rel.trust}
                      </span>
                      <span className={rel.friendship >= 0 ? 'text-emerald-400' : 'text-rose-400'}>
                        Friendship: {rel.friendship > 0 ? `+${rel.friendship}` : rel.friendship}
                      </span>
                      {rel.rivalry > 0.1 && (
                        <span className="text-rose-400">Rivalry: {rel.rivalry}</span>
                      )}
                    </div>
                  </div>

                  <button
                    onClick={() => onSelectOtherAgent && onSelectOtherAgent(rel.target_id)}
                    className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-cyan-400 text-[10px] font-mono border border-slate-700"
                  >
                    Inspect
                  </button>
                </div>
              ))
            ) : (
              <div className="text-center py-6 text-xs text-slate-500 italic">
                No active interpersonal ties formed yet.
              </div>
            )}
          </div>
        )}

        {/* TAB 4: EPISODIC MEMORIES */}
        {activeTab === 'memories' && (
          <div className="space-y-2.5">
            {recent_memories && recent_memories.length > 0 ? (
              recent_memories.map((mem, idx) => (
                <div
                  key={idx}
                  className="bg-slate-900/70 rounded-xl p-3 border border-slate-800 space-y-1.5"
                >
                  <div className="flex items-center justify-between text-[10px] font-mono">
                    <span className="text-cyan-400 font-bold">DAY {mem.day}</span>
                    <span className={`px-1.5 py-0.5 rounded ${
                      mem.emotional_value > 0.2
                        ? 'bg-emerald-500/10 text-emerald-400'
                        : mem.emotional_value < -0.2
                        ? 'bg-rose-500/10 text-rose-400'
                        : 'bg-slate-800 text-slate-400'
                    }`}>
                      {mem.event_type}
                    </span>
                  </div>
                  <p className="text-xs text-slate-200">{mem.description}</p>
                  <div className="flex items-center gap-3 text-[10px] text-slate-400 font-mono pt-1 border-t border-slate-800/60">
                    <span>Importance: {mem.importance}</span>
                    <span>Emotion Valence: {mem.emotional_value}</span>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-6 text-xs text-slate-500 italic">
                No episodic memories recorded yet.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
