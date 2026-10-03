// Helpers for the agent list from the backend (GET /api/agents, or DEMO_AGENTS in demo mode).

import { providerInfo } from "./config.js";

/** Group agents by provider, keeping the backend's order: [{ provider, label, agents }]. */
export function groupByProvider(agents) {
  const groups = new Map();
  for (const agent of agents) {
    if (!groups.has(agent.provider)) {
      groups.set(agent.provider, { provider: agent.provider, label: providerInfo(agent.provider).groupLabel, agents: [] });
    }
    groups.get(agent.provider).agents.push(agent);
  }
  return [...groups.values()];
}
