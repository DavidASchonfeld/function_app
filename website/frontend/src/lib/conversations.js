// Keeps one conversation per agent, so switching agents doesn't lose anything.
// Plain objects and functions, no Vue (see ../../README.md). App.vue wraps the store in Vue's
// reactive(), which watches the objects for changes; because these functions change the objects
// they're given (instead of making new ones), Vue notices every change and updates the page.
//
// An "exchange" is one question plus its answer (or error):
//   { id, question, status: "waiting" | "answered" | "failed", reply, error }

export function createConversationStore() {
  return { byAgent: {} };
}

export function getConversation(store, agentId) {
  // ??= means "set it only if it isn't set yet" (like Python's dict.setdefault):
  // the first time an agent is opened it gets an empty conversation; after that, its existing one.
  store.byAgent[agentId] ??= { conversationId: null, exchanges: [] };
  return store.byAgent[agentId];
}

export function isWaiting(conversation) {
  return conversation.exchanges.some((exchange) => exchange.status === "waiting");
}

export function resetConversation(store, agentId) {
  store.byAgent[agentId] = { conversationId: null, exchanges: [] };
}

let nextExchangeId = 1;

/**
 * Ask a question in this agent's conversation and record the answer.
 * `ask(agentId, question, conversationId)` does the asking; it's the live API or the demo.
 */
export async function askQuestion(store, agentId, question, ask) {
  const conversation = getConversation(store, agentId);
  conversation.exchanges.push({ id: nextExchangeId++, question, status: "waiting", reply: null, error: null });
  // Read the exchange just added back out of the list: it's the LAST item, and .at(-1) means
  // "the last item" (negative numbers count from the end). Why not use the object above directly?
  // Vue watches the list's copy, not the original, so only changes to this one update the page.
  const exchange = conversation.exchanges.at(-1);
  await runExchange(conversation, exchange, agentId, ask);
}

/** Add a question that already has its answer (used to show the demo conversation). */
export function addAnsweredExchange(store, agentId, question, reply) {
  const conversation = getConversation(store, agentId);
  conversation.exchanges.push({ id: nextExchangeId++, question, status: "answered", reply, error: null });
  conversation.conversationId = reply.conversation_id;
}

/** Ask a failed question again, in place, so the conversation keeps its order. */
export async function retryExchange(store, agentId, exchangeId, ask) {
  const conversation = getConversation(store, agentId);
  const exchange = conversation.exchanges.find((item) => item.id === exchangeId);
  if (!exchange) return;
  exchange.status = "waiting";
  exchange.error = null;
  await runExchange(conversation, exchange, agentId, ask);
}

async function runExchange(conversation, exchange, agentId, ask) {
  try {
    exchange.reply = await ask(agentId, exchange.question, conversation.conversationId);
    exchange.status = "answered";
    conversation.conversationId = exchange.reply.conversation_id;
  } catch (error) {
    exchange.error = error.message;
    exchange.status = "failed";
  }
}
