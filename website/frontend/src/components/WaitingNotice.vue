<!-- Shown while an agent works. Counts the seconds, because Genie Agents often take a minute
     and a frozen-looking page makes people think something broke. -->
<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";

const TICK_MS = 1000;

defineProps({
  agentName: { type: String, required: true },
});

// How many seconds this answer has been waiting, starting at 0. ref() makes it a value Vue watches:
// the timer below adds 1 every second, and the "12s" on the page updates by itself.
const seconds = ref(0);
let timer;
// Start counting when this notice appears; stop when it disappears (the answer arrived).
onMounted(() => (timer = setInterval(() => seconds.value++, TICK_MS)));
onBeforeUnmount(() => clearInterval(timer));
</script>

<template>
  <div class="waiting">
    <span class="waiting__dot" aria-hidden="true"></span>
    <p>{{ agentName }} is working on it. This can take up to a minute.</p>
    <!-- Hidden from screen readers: a count that changes every second would be read out constantly. -->
    <span class="waiting__elapsed" aria-hidden="true">{{ seconds }}s</span>
  </div>
</template>
