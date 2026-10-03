<!-- Shown before the first question: what this agent knows, and questions to start with. -->
<script setup>
import { providerInfo } from "../lib/config.js";

defineProps({
  agent: { type: Object, required: true },
});
defineEmits(["ask"]);
</script>

<template>
  <section class="empty" aria-labelledby="empty-title">
    <h2 id="empty-title" class="empty__title">Ask {{ agent.name }} a question</h2>
    <p class="empty__intro">{{ agent.description }} {{ providerInfo(agent.provider).hint }}</p>

    <template v-if="agent.starter_questions.length">
      <h3 class="label empty__label">Try one of these</h3>
      <ul class="starters">
        <li v-for="question in agent.starter_questions" :key="question">
          <button type="button" class="starters__button" @click="$emit('ask', question)">{{ question }}</button>
        </li>
      </ul>
    </template>
  </section>
</template>
