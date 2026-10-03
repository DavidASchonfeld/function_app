<!-- One finished answer: the text, then the data, the SQL and suggested follow-ups when there are any. -->
<script setup>
import ResultTable from "./ResultTable.vue";
import RichText from "./RichText.vue";
import SqlPanel from "./SqlPanel.vue";
import SuggestedQuestions from "./SuggestedQuestions.vue";

defineProps({
  reply: { type: Object, required: true },
  showSuggestions: { type: Boolean, default: false },
  busy: { type: Boolean, default: false },
});
defineEmits(["ask"]);
</script>

<template>
  <RichText v-if="reply.text" :text="reply.text" />
  <p v-else class="answer__text answer__text--empty">No written answer. The data is below.</p>

  <ResultTable v-if="reply.columns.length" class="answer__block" :columns="reply.columns" :rows="reply.rows" />
  <SqlPanel v-if="reply.sql" class="answer__block" :sql="reply.sql" />
  <SuggestedQuestions v-if="showSuggestions && reply.suggested_questions.length" class="answer__block"
    :questions="reply.suggested_questions" :disabled="busy" @ask="$emit('ask', $event)" />
</template>
