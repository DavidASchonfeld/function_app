<!-- One question and its answer, numbered like a catalogue entry ("No. 01"). The question is a
     heading, so screen-reader users can jump from question to question. -->
<script setup>
import { computed } from "vue";
import AgentAnswer from "./AgentAnswer.vue";
import WaitingNotice from "./WaitingNotice.vue";

const props = defineProps({
  exchange: { type: Object, required: true },
  number: { type: Number, required: true },
  agentName: { type: String, required: true },
  isLatest: { type: Boolean, default: false },
  busy: { type: Boolean, default: false },
});
defineEmits(["ask", "retry"]);

// The catalogue number shown above each question: "No. 01", "No. 02", ... "No. 10".
// padStart(2, "0") adds "0"s to the FRONT of the text until it's at least 2 characters long:
// "1" becomes "01", but "12" stays "12". 2 digits, so numbers line up neatly up to 99 questions.
const NUMBER_DIGITS = 2;
const label = computed(() => `No. ${String(props.number).padStart(NUMBER_DIGITS, "0")}`);
</script>

<template>
  <article :id="`exchange-${exchange.id}`" class="exchange" :aria-labelledby="`question-${exchange.id}`">
    <div class="exchange__meta">
      <span class="exchange__number">{{ label }}</span>
      <span class="label">You asked</span>
    </div>
    <h2 :id="`question-${exchange.id}`" class="exchange__question">{{ exchange.question }}</h2>

    <div class="answer">
      <p class="label answer__by">{{ agentName }}</p>
      <WaitingNotice v-if="exchange.status === 'waiting'" :agent-name="agentName" />
      <div v-else-if="exchange.status === 'failed'" class="failure">
        <p class="failure__title">No answer this time</p>
        <p>{{ exchange.error }}</p>
        <div class="failure__actions">
          <button type="button" class="button" :disabled="busy" @click="$emit('retry', exchange.id)">Try again</button>
        </div>
      </div>
      <!-- Only the latest answer offers follow-ups, so older ones don't compete for attention. -->
      <AgentAnswer v-else :reply="exchange.reply" :show-suggestions="isLatest" :busy="busy"
        @ask="$emit('ask', $event)" />
    </div>
  </article>
</template>
