// Talks to the backend's /api/agents endpoints (backend/api/routers/agents.py).
// Framework-free on purpose (see ../../README.md), so it works with or without Vue.

const API_BASE = "/api";

// Genie Agents often take 10-60 seconds and the backend gives up after 2 minutes,
// so wait a little longer than that before giving up here.
const REQUEST_TIMEOUT_MS = 150_000;

// How long to wait for the agent list. Short, because if it fails the page switches to demo mode.
const AGENT_LIST_TIMEOUT_MS = 8_000;

/** An error whose message is written for the person using the site. */
export class ApiError extends Error {}

// In Azure the Function App requires a function key (?code=...). If the page was opened with
// one, pass it on to every API call, so the same link works for the page and the API.
function withFunctionKey(path) {
  const code = new URLSearchParams(window.location.search).get("code");
  return code ? `${path}?code=${encodeURIComponent(code)}` : path;
}

// FastAPI puts a message in "detail": a string for the errors the backend raises itself, a list for validation errors.
function describeError(body, status) {
  const detail = body?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return `The question couldn't be sent: ${detail[0].msg}.`;
  return `The server answered with an error (${status}). Please try again.`;
}

async function request(path, { timeoutMs, ...options }) {
  let response;
  try {
    response = await fetch(withFunctionKey(`${API_BASE}${path}`), {
      ...options,
      signal: AbortSignal.timeout(timeoutMs),
    });
  } catch (error) {
    if (error.name === "TimeoutError") {
      throw new ApiError("The answer is taking too long. Please try again in a moment.");
    }
    throw new ApiError("Couldn't reach the server. Check your connection and try again.");
  }

  const body = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(describeError(body, response.status));
  return body;
}

/** Every agent the site offers: [{ id, name, provider, description, starter_questions }]. */
export function fetchAgents() {
  return request("/agents", { timeoutMs: AGENT_LIST_TIMEOUT_MS });
}

/** Ask an agent a question. Pass the last reply's conversation_id to ask a follow-up. */
export function askAgent(agentId, question, conversationId) {
  return request(`/agents/${encodeURIComponent(agentId)}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, conversation_id: conversationId }),
    timeoutMs: REQUEST_TIMEOUT_MS,
  });
}
