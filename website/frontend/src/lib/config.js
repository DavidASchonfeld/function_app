// Names and labels shown around the app, kept in one place. Renaming the site, or adding a new
// kind of agent (after adding it in backend/agents/registry.py), only means editing this file.

export const APP_NAME = "Collections Desk";

// The backend refuses longer questions (MAX_QUESTION_LENGTH in backend/api/routers/agents.py).
export const MAX_QUESTION_LENGTH = 2000;

// AgentInfo.provider (from the backend) -> how that kind of agent is described.
//   label: under the agent's name; groupLabel: sidebar heading; hint: on the empty conversation.
const PROVIDERS = {
  genie: {
    label: "Databricks Genie Agent",
    groupLabel: "Databricks Genie Agents",
    hint: "Ask in plain English. You'll get an answer, the data behind it, and the SQL query that produced it.",
  },
  foundry: {
    label: "Microsoft Foundry agent",
    groupLabel: "Microsoft Foundry agents",
    hint: "Ask in plain English.",
  },
};

const UNKNOWN_PROVIDER = { label: "Agent", groupLabel: "Other agents", hint: "Ask in plain English." };

export function providerInfo(provider) {
  return PROVIDERS[provider] ?? UNKNOWN_PROVIDER;
}
