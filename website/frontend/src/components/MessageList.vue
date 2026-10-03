<!-- The conversation so far. Also tells screen-reader users when an answer arrives, through a
     hidden live region (the visible answer is too long and changes too much to announce itself). -->
<script setup>
import { computed } from "vue";
import ExchangeItem from "./ExchangeItem.vue";

const props = defineProps({
  exchanges: { type: Array, required: true },
  agentName: { type: String, required: true },
  busy: { type: Boolean, default: false },
});
defineEmits(["ask", "retry"]);

const announcement = computed(() => {
  // Only the newest exchange needs announcing. It's the LAST one in the list: .at(-1) means
  // "the last item" (negative numbers count from the end, so -1 is the last). None yet = undefined.
  const latest = props.exchanges.at(-1);
  if (!latest) return "";
  if (latest.status === "waiting") return `${props.agentName} is working on your question.`;
  if (latest.status === "failed") return `${props.agentName} couldn't answer. ${latest.error}`;
  // Read the answer out without the ** marks Genie uses for bold (a screen reader would say "star star").
  return `${props.agentName} answered. ${latest.reply.text.replaceAll("**", "")}`;
});
</script>

<template>
  <div>
    <ExchangeItem v-for="(exchange, index) in exchanges" :key="exchange.id" :exchange="exchange"
      :number="index + 1" :agent-name="agentName" :is-latest="index === exchanges.length - 1" :busy="busy"
      @ask="$emit('ask', $event)" @retry="$emit('retry', $event)" />
    <p class="visually-hidden" aria-live="polite">{{ announcement }}</p>
  </div>
</template>
