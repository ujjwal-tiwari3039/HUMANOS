import React, { useState, useEffect, useCallback } from 'react';
import Header from './components/Header';
import ControlPanel from './components/ControlPanel';
import MetricsOverview from './components/MetricsOverview';
import VillageView from './components/VillageView';
import SocialNetworkGraph from './components/SocialNetworkGraph';
import AgentInspector from './components/AgentInspector';
import EventLogger from './components/EventLogger';
import AnalyticsCharts from './components/AnalyticsCharts';
import { api } from './api';
import { MapPin, Share2, Users, AlertCircle } from 'lucide-react';

export default function App() {
  const [state, setState] = useState(null);
  const [agents, setAgents] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [metricsHistory, setMetricsHistory] = useState([]);
  const [networkData, setNetworkData] = useState(null);
  const [logs, setLogs] = useState([]);
  const [selectedAgentId, setSelectedAgentId] = useState(null);
  const [agentDetail, setAgentDetail] = useState(null);
  const [isOnline, setIsOnline] = useState(true);
  const [isLoading, setIsLoading] = useState(false);
  const [activeView, setActiveView] = useState('graph'); // 'graph' or 'village'
  const [stepSpeed, setStepSpeed] = useState(1000);
  const [errorMessage, setErrorMessage] = useState(null);

  // Fetch all simulation state
  const refreshAll = useCallback(async () => {
    try {
      const [stateRes, agentsRes, metricsRes, networkRes, logsRes] = await Promise.all([
        api.getState(),
        api.getAgents(),
        api.getMetrics(50),
        api.getNetwork(0.15),
        api.getLogs(20),
      ]);

      setState(stateRes);
      setAgents(agentsRes.agents || []);
      setMetrics(metricsRes.latest);
      setMetricsHistory(metricsRes.history || []);
      setNetworkData(networkRes);
      setLogs(logsRes.logs || []);
      setIsOnline(true);
      setErrorMessage(null);
    } catch (err) {
      console.error('Error refreshing simulation state:', err);
      setIsOnline(false);
      setErrorMessage('Could not connect to HUMANOS FastAPI backend at http://127.0.0.1:8000');
    }
  }, []);

  // Fetch single agent detail when selected
  useEffect(() => {
    if (!selectedAgentId) {
      setAgentDetail(null);
      return;
    }
    api
      .getAgentDetail(selectedAgentId)
      .then(setAgentDetail)
      .catch((err) => console.error('Failed to load agent detail:', err));
  }, [selectedAgentId, state?.day]);

  // Initial load
  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  // Polling loop for real-time state updates when running
  useEffect(() => {
    let interval = null;
    if (state?.is_running) {
      interval = setInterval(() => {
        refreshAll();
      }, stepSpeed);
    } else {
      interval = setInterval(() => {
        refreshAll();
      }, 3000);
    }
    return () => clearInterval(interval);
  }, [state?.is_running, stepSpeed, refreshAll]);

  // Actions
  const handleStart = async () => {
    setIsLoading(true);
    try {
      await api.start();
      await refreshAll();
    } catch (err) {
      setErrorMessage(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handlePause = async () => {
    setIsLoading(true);
    try {
      await api.pause();
      await refreshAll();
    } catch (err) {
      setErrorMessage(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStep = async (days = 1) => {
    setIsLoading(true);
    try {
      await api.step(days);
      await refreshAll();
    } catch (err) {
      setErrorMessage(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = async () => {
    setIsLoading(true);
    try {
      await api.reset(42);
      setSelectedAgentId(null);
      await refreshAll();
    } catch (err) {
      setErrorMessage(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleTriggerEvent = async (eventType, duration = 3, severity = 1.0) => {
    setIsLoading(true);
    try {
      await api.triggerEvent(eventType, duration, severity);
      await refreshAll();
    } catch (err) {
      setErrorMessage(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#090d16] text-slate-100 flex flex-col selection:bg-cyan-500 selection:text-black">
      {/* Top Navigation Header */}
      <Header
        state={state}
        metrics={metrics}
        isOnline={isOnline}
        onRefresh={refreshAll}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-[1600px] w-full mx-auto p-4 sm:p-6 space-y-5">
        {/* Error notification banner */}
        {errorMessage && (
          <div className="p-3.5 rounded-xl bg-rose-500/15 border border-rose-500/40 text-rose-300 text-xs flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
              <span>{errorMessage}</span>
            </div>
            <button
              onClick={() => setErrorMessage(null)}
              className="text-rose-400 hover:text-white font-bold"
            >
              ✕
            </button>
          </div>
        )}

        {/* Global Control Panel */}
        <ControlPanel
          isRunning={state?.is_running || false}
          onStart={handleStart}
          onPause={handlePause}
          onStep={handleStep}
          onReset={handleReset}
          onTriggerEvent={handleTriggerEvent}
          stepSpeed={stepSpeed}
          setStepSpeed={setStepSpeed}
          isLoading={isLoading}
        />

        {/* Metrics KPI Overview */}
        <MetricsOverview metrics={metrics} state={state} />

        {/* Core Simulation Visualization Area */}
        <div className="grid grid-cols-1 xl:grid-cols-12 gap-5">
          {/* Main Visualizer (8 cols) */}
          <div className="xl:col-span-8 space-y-5">
            {/* View Switcher Bar */}
            <div className="flex items-center justify-between glass-panel px-4 py-2 rounded-xl border border-slate-800">
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setActiveView('graph')}
                  className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    activeView === 'graph'
                      ? 'bg-cyan-500 text-slate-950 shadow-md shadow-cyan-500/20'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
                  }`}
                >
                  <Share2 className="w-3.5 h-3.5" />
                  <span>Social Network Graph</span>
                </button>

                <button
                  onClick={() => setActiveView('village')}
                  className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    activeView === 'village'
                      ? 'bg-cyan-500 text-slate-950 shadow-md shadow-cyan-500/20'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'
                  }`}
                >
                  <MapPin className="w-3.5 h-3.5" />
                  <span>Village Spatial Layout</span>
                </button>
              </div>

              <div className="text-[11px] text-slate-400 font-mono hidden sm:block">
                Interactive Multi-Agent Canvas
              </div>
            </div>

            {/* Visualizer Canvas Component */}
            {activeView === 'graph' ? (
              <SocialNetworkGraph
                networkData={networkData}
                selectedAgentId={selectedAgentId}
                onSelectAgent={setSelectedAgentId}
              />
            ) : (
              <VillageView
                locations={state?.locations}
                agents={agents}
                selectedAgentId={selectedAgentId}
                onSelectAgent={setSelectedAgentId}
              />
            )}

            {/* Time-series Analytics Trends */}
            <AnalyticsCharts metricsHistory={metricsHistory} />

            {/* Event Logs Feed */}
            <EventLogger logs={logs} />
          </div>

          {/* Right Inspector & Citizen Directory (4 cols) */}
          <div className="xl:col-span-4 space-y-5">
            {/* Agent Inspector */}
            <AgentInspector
              agentDetail={agentDetail}
              onClose={() => setSelectedAgentId(null)}
              onSelectOtherAgent={setSelectedAgentId}
            />

            {/* Citizens Directory */}
            <div className="glass-panel rounded-2xl p-4 border border-slate-800 space-y-3 shadow-xl">
              <div className="flex items-center justify-between border-b border-slate-800 pb-2.5">
                <h3 className="text-xs font-bold text-white flex items-center gap-2 uppercase tracking-wider">
                  <Users className="w-3.5 h-3.5 text-cyan-400" />
                  Village Citizens ({agents.length})
                </h3>
              </div>

              <div className="space-y-1.5 max-h-80 overflow-y-auto pr-1">
                {agents.map((ag) => {
                  const isSelected = ag.identity.id === selectedAgentId;
                  return (
                    <button
                      key={ag.identity.id}
                      onClick={() => setSelectedAgentId(ag.identity.id)}
                      className={`w-full flex items-center justify-between p-2.5 rounded-xl text-left transition-all ${
                        isSelected
                          ? 'bg-cyan-500/15 border border-cyan-500/40 text-white'
                          : 'bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800/80 text-slate-300'
                      }`}
                    >
                      <div className="flex items-center gap-2.5 overflow-hidden">
                        <div className="w-7 h-7 rounded-lg bg-slate-800 flex items-center justify-center text-[10px] font-bold font-mono text-cyan-400">
                          {ag.identity.name.split(' ').map((n) => n[0]).join('')}
                        </div>
                        <div className="truncate">
                          <div className="text-xs font-bold truncate text-white">{ag.identity.name}</div>
                          <div className="text-[10px] text-slate-400 font-mono truncate">
                            {ag.identity.occupation} • {ag.current_location}
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400 shrink-0">
                        <span>{Math.round(ag.emotions.happiness * 100)}% 😊</span>
                        <span>{Math.round(ag.resources.money)}🪙</span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
