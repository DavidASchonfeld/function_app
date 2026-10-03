<!-- Shows an agent's reply text: paragraphs, bullet lists and bold (parsed by lib/richtext.js). -->
<script setup>
import { computed } from "vue";
import { parseRichText } from "../lib/richtext.js";

const props = defineProps({
  text: { type: String, required: true },
});
const blocks = computed(() => parseRichText(props.text));
</script>

<template>
  <div class="rich-text">
    <template v-for="(block, blockIndex) in blocks" :key="blockIndex">
      <p v-if="block.type === 'paragraph'" class="answer__text">
        <template v-for="(span, index) in block.spans" :key="index">
          <strong v-if="span.bold">{{ span.text }}</strong><template v-else>{{ span.text }}</template>
        </template>
      </p>
      <ul v-else class="rich-text__list">
        <li v-for="(item, itemIndex) in block.items" :key="itemIndex">
          <template v-for="(span, index) in item" :key="index">
            <strong v-if="span.bold">{{ span.text }}</strong><template v-else>{{ span.text }}</template>
          </template>
        </li>
      </ul>
    </template>
  </div>
</template>
