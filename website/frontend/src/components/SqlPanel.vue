<!-- The SQL query an agent ran, folded away by default (most people only need the answer),
     with a copy button for people who want to check or reuse it. -->
<script setup>
import { ref } from "vue";

// How long "Copied" stays visible after copying.
const COPIED_MESSAGE_MS = 2500;

const props = defineProps({
  sql: { type: String, required: true },
});

const copyStatus = ref("");

async function copySql() {
  try {
    await navigator.clipboard.writeText(props.sql);
    copyStatus.value = "Copied";
  } catch {
    copyStatus.value = "Couldn't copy. Select the text instead.";
  }
  setTimeout(() => (copyStatus.value = ""), COPIED_MESSAGE_MS);
}
</script>

<template>
  <details class="sql">
    <summary class="sql__summary">Show the SQL query</summary>
    <div class="sql__body">
      <pre class="sql__code"><code>{{ sql }}</code></pre>
      <button type="button" class="button" @click="copySql">Copy SQL</button>
      <span class="sql__copied" aria-live="polite">{{ copyStatus }}</span>
    </div>
  </details>
</template>
