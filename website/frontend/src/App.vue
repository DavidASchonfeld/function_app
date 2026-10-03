<!-- The whole page: agent sidebar, conversation and question box.
     Loads the agents from the backend; if that fails, switches to demo mode (lib/demo.js) so the
     site still shows a real, saved conversation. All state changes go through lib/conversations.js. -->
<script setup>
import { computed, nextTick, onMounted, reactive, ref } from "vue";
import { askAgent, fetchAgents } from "./lib/api.js";
import {
  addAnsweredExchange,
  askQuestion,
  createConversationStore,
  getConversation,
  isWaiting,
  resetConversation,
  retryExchange,
} from "./lib/conversations.js";
import { DEMO_AGENTS, DEMO_PRELOADED_QUESTIONS, askDemoAgent, demoReplyFor } from "./lib/demo.js";
import { applyTheme, currentTheme } from "./lib/theme.js";
import AgentList from "./components/AgentList.vue";
import BrandMark from "./components/BrandMark.vue";
import ConversationHeader from "./components/ConversationHeader.vue";
import EmptyState from "./components/EmptyState.vue";
import MessageList from "./components/MessageList.vue";
import QuestionComposer from "./components/QuestionComposer.vue";
import StatusNotice from "./components/StatusNotice.vue";

// ref(x) holds a value that, when changed, makes Vue update the page. Read or change it as
// name.value in this <script>; in the <template> below it's just name.
const agents = ref([]);
const mode = ref("loading"); // "loading" | "live" | "demo"
const selectedId = ref(null);
const store = reactive(createConversationStore());
const theme = ref(currentTheme());
const composer = ref(null);

// computed(() => ...) is a value worked out from other values, like a formula cell in a spreadsheet:
// Vue re-runs the formula by itself whenever a value it uses changes, and the page updates.
// (Similar to a Python @property that is only recalculated when its inputs change.)
// E.g. when selectedId changes, selectedAgent, conversation and busy all update on their own.

// The agent picked in the sidebar (null until the agents have loaded).
const selectedAgent = computed(() => agents.value.find((agent) => agent.id === selectedId.value) ?? null);
// That agent's questions and answers.
const conversation = computed(() => store.byAgent[selectedId.value]);
// True while a question is waiting for its answer (the Ask button is disabled then).
const busy = computed(() => (conversation.value ? isWaiting(conversation.value) : false));
// Which function sends questions: the real API, or the saved demo answers.
const ask = computed(() => (mode.value === "demo" ? askDemoAgent : askAgent));

function selectAgent(agentId) {
  selectedId.value = agentId;
  getConversation(store, agentId);
}

function loadDemo() {
  agents.value = DEMO_AGENTS;
  mode.value = "demo";
  for (const [agentId, questions] of Object.entries(DEMO_PRELOADED_QUESTIONS)) {
    for (const question of questions) addAnsweredExchange(store, agentId, question, demoReplyFor(question));
  }
}

onMounted(async () => {
  try {
    agents.value = await fetchAgents();
    mode.value = "live";
  } catch {
    loadDemo();
  }
  if (agents.value.length) selectAgent(agents.value[0].id);
});

// Scroll so the new question sits at the top, with its answer appearing right below it.
function scrollToExchange(exchangeId) {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.getElementById(`exchange-${exchangeId}`)?.scrollIntoView({
    behavior: reduceMotion ? "auto" : "smooth",
    block: "start",
  });
}

async function onAsk(question) {
  if (busy.value) return;
  const agentId = selectedId.value;
  const answered = askQuestion(store, agentId, question, ask.value);
  // askQuestion() adds the question to the conversation straight away (before the answer arrives).
  // nextTick() waits until Vue has drawn it on the page, so there's something to scroll to.
  await nextTick();
  // Scroll to the question just asked. It's the newest exchange, which is the LAST one in the list:
  // .at(-1) means "the last item" (negative numbers count from the end, so -1 is the last,
  // -2 the one before it). .id is that exchange's ID, which scrollToExchange() looks up on the page.
  const conversationExchanges = getConversation(store, agentId).exchanges;
  const newestExchange = conversationExchanges.at(-1);
  scrollToExchange(newestExchange.id);
  // Clicked starter and follow-up buttons disappear, so put the keyboard back in the question box.
  composer.value?.focus();
  await answered;
}

function onRetry(exchangeId) {
  retryExchange(store, selectedId.value, exchangeId, ask.value);
}

function onReset() {
  resetConversation(store, selectedId.value);
  composer.value?.focus();
}

function onToggleTheme() {
  theme.value = theme.value === "dark" ? "light" : "dark";
  applyTheme(theme.value);
}
</script>

<template>
  <!-- A "skip link": a standard accessibility feature, not a name I made up. It's invisible until
       someone presses Tab on a fresh page, then it appears first, so keyboard and screen-reader users
       can jump straight to the question box instead of tabbing through the whole sidebar.
       href="#question" points at the question box's id; the styling is .skip-link in base.css. -->
  <a class="skip-link" href="#question">Skip to the question box</a>
  <div class="app">
    <aside class="sidebar">
      <BrandMark />
      <AgentList :agents="agents" :selected-id="selectedId" @select="selectAgent" />
      <p class="sidebar__note">
        Answers are written from live data. For anything important, open the SQL query and check what was counted.
      </p>
    </aside>

    <main class="main">
      <template v-if="selectedAgent">
        <ConversationHeader :agent="selectedAgent" :agents="agents" :can-reset="conversation.exchanges.length > 0 && !busy"
          :theme="theme" @select="selectAgent" @reset="onReset" @toggle-theme="onToggleTheme" />

        <div class="column conversation">
          <StatusNotice v-if="mode === 'demo'" title="This is a sample conversation" class="conversation__notice">
            The server isn't connected, so these are saved answers from the {{ selectedAgent.name }} agent.
            Reload the page once the server is running to ask your own questions.
          </StatusNotice>

          <EmptyState v-if="!conversation.exchanges.length" :agent="selectedAgent" @ask="onAsk" />
          <MessageList v-else :exchanges="conversation.exchanges" :agent-name="selectedAgent.name" :busy="busy"
            @ask="onAsk" @retry="onRetry" />
        </div>

        <div class="composer-dock">
          <div class="column">
            <QuestionComposer ref="composer" :agent-name="selectedAgent.name" :busy="busy" @ask="onAsk" />
          </div>
        </div>
      </template>

      <div v-else class="column conversation">
        <p v-if="mode === 'loading'" role="status">Loading the agents…</p>
        <StatusNotice v-else title="No agents are set up yet">
          Add an agent in backend/agents/registry.py, then reload this page.
        </StatusNotice>
      </div>
    </main>
  </div>
</template>
