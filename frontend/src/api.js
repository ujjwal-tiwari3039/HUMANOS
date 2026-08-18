/**
 * API Client for HUMANOS backend.
 * Uses configurable environment variables with local fallback.
 */

const API_BASE = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

async function handleResponse(res) {
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`API Error ${res.status}: ${errText || res.statusText}`);
  }
  return res.json();
}

export const api = {
  async getState() {
    const res = await fetch(`${API_BASE}/simulation/state`);
    return handleResponse(res);
  },

  async getAgents() {
    const res = await fetch(`${API_BASE}/simulation/agents`);
    return handleResponse(res);
  },

  async getAgentDetail(agentId) {
    const res = await fetch(`${API_BASE}/simulation/agents/${agentId}`);
    return handleResponse(res);
  },

  async getMetrics(limit = 40) {
    const res = await fetch(`${API_BASE}/simulation/metrics?limit=${limit}`);
    return handleResponse(res);
  },

  async getNetwork(threshold = 0.15) {
    const res = await fetch(`${API_BASE}/simulation/network?threshold=${threshold}`);
    return handleResponse(res);
  },

  async getLogs(limit = 20) {
    const res = await fetch(`${API_BASE}/simulation/logs?limit=${limit}`);
    return handleResponse(res);
  },

  async start() {
    const res = await fetch(`${API_BASE}/simulation/start`, { method: 'POST' });
    return handleResponse(res);
  },

  async pause() {
    const res = await fetch(`${API_BASE}/simulation/pause`, { method: 'POST' });
    return handleResponse(res);
  },

  async step(days = 1) {
    const res = await fetch(`${API_BASE}/simulation/step`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ days }),
    });
    return handleResponse(res);
  },

  async reset(seed = 42) {
    const res = await fetch(`${API_BASE}/simulation/reset?seed=${seed}`, { method: 'POST' });
    return handleResponse(res);
  },

  async triggerEvent(eventType, durationDays = 3, severity = 1.0) {
    const res = await fetch(`${API_BASE}/simulation/event`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        event_type: eventType,
        duration_days: durationDays,
        severity: severity,
      }),
    });
    return handleResponse(res);
  },
};
