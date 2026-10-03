<!-- Follow-up questions the agent suggests. Clicking one asks it in the same conversation. -->
<script setup>
defineProps({
  questions: { type: Array, required: true },
  disabled: { type: Boolean, default: false },
});
defineEmits(["ask"]);
</script>

<template>
  <div class="suggestions">
    <p class="label">Ask next</p>
    <ul class="suggestions__list">
      <li v-for="question in questions" :key="question">
        <button type="button" class="suggestions__button" :disabled="disabled" @click="$emit('ask', question)">
          {{ question }}
        </button>
      </li>
    </ul>
  </div>
</template>
