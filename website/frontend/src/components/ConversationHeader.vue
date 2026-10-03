<!-- Top of the conversation: which agent this is, "New conversation" and the theme switch.
     On small screens (no sidebar) it also shows the site name and an agent picker. -->
<script setup>
import { providerInfo } from "../lib/config.js";
import BrandMark from "./BrandMark.vue";

defineProps({
  agent: { type: Object, required: true },
  agents: { type: Array, required: true },
  canReset: { type: Boolean, default: false },
  theme: { type: String, required: true },
});
defineEmits(["select", "reset", "toggle-theme"]);
</script>

<template>
  <header class="header">
    <div class="column header__inner">
      <BrandMark class="header__brand" />
      <div v-if="agents.length > 1" class="header__picker">
        <label class="label" for="agent-picker">Agent</label>
        <select id="agent-picker" class="picker__select" :value="agent.id"
          @change="$emit('select', $event.target.value)">
          <option v-for="option in agents" :key="option.id" :value="option.id">{{ option.name }}</option>
        </select>
      </div>

      <div class="header__titles">
        <h1 class="header__title">{{ agent.name }}</h1>
        <p class="label header__provider">{{ providerInfo(agent.provider).label }}</p>
      </div>
      <div class="header__actions">
        <button type="button" class="button" :disabled="!canReset" @click="$emit('reset')">
          New conversation
        </button>
        <button type="button" class="button button--quiet theme-switch" :aria-pressed="theme === 'dark' ? 'true' : 'false'"
          @click="$emit('toggle-theme')">
          <span class="theme-switch__track" aria-hidden="true"></span>
          Dark mode
        </button>
      </div>
    </div>
  </header>
</template>
