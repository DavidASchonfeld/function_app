<!-- A calm, page-level message (e.g. "this is a sample conversation"). Not for per-answer errors. -->
<script setup>
defineProps({
  title: { type: String, required: true },
});
</script>

<template>
  <div class="notice" role="note">
    <div>
      <p class="notice__title">{{ title }}</p>
      <p><slot /></p>
    </div>
  </div>
</template>
