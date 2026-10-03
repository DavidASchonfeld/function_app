<!-- The question box. Enter asks, Shift+Enter adds a line, and the box grows with the text.
     While an answer is on its way you can keep typing, but not send. App.vue calls focus(). -->
<script setup>
import { nextTick, ref } from "vue";
import { MAX_QUESTION_LENGTH } from "../lib/config.js";

const props = defineProps({
  agentName: { type: String, required: true },
  busy: { type: Boolean, default: false },
});
const emit = defineEmits(["ask"]);

const draft = ref("");
const input = ref(null);

// Grow the box to fit its text (CSS max-height caps it, then it scrolls).
function fitHeight() {
  input.value.style.height = "auto";
  input.value.style.height = `${input.value.scrollHeight}px`;
}

function submit() {
  const question = draft.value.trim();
  if (!question || props.busy) return;
  emit("ask", question);
  draft.value = "";
  nextTick(fitHeight);
}

function onKeydown(event) {
  // Enter sends the question, unless Shift is held (then it adds a new line).
  // isComposing is true while someone is typing with a "composition" keyboard, used for Chinese,
  // Japanese and Korean: they type sounds, then press Enter to pick the right characters. Without
  // this check, that Enter would send a half-written question. It costs nothing for everyone else.
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    submit();
  }
}

defineExpose({ focus: () => input.value.focus() });
</script>

<template>
  <form class="composer" @submit.prevent="submit">
    <label class="label composer__label" for="question">Ask {{ agentName }}</label>
    <div class="composer__box">
      <textarea id="question" ref="input" v-model="draft" class="composer__input" rows="1"
        :maxlength="MAX_QUESTION_LENGTH" placeholder="Type your question"
        aria-describedby="question-hint" @input="fitHeight" @keydown="onKeydown"></textarea>
      <button type="submit" class="button button--primary" :disabled="busy || !draft.trim()">Ask</button>
    </div>
    <p id="question-hint" class="composer__hint">
      <template v-if="busy">You can type your next question while {{ agentName }} answers.</template>
      <template v-else>Press Enter to ask. Shift + Enter starts a new line.</template>
    </p>
  </form>
</template>
