<!-- The sidebar's list of agents, grouped by where they run (Databricks Genie, Microsoft Foundry, ...). -->
<script setup>
import { computed } from "vue";
import { groupByProvider } from "../lib/agents.js";

const props = defineProps({
  agents: { type: Array, required: true },
  selectedId: { type: String, default: null },
});
defineEmits(["select"]);

const groups = computed(() => groupByProvider(props.agents));
</script>

<template>
  <nav aria-label="Agents">
    <section v-for="group in groups" :key="group.provider" class="agent-list__group"
      :aria-labelledby="`agents-${group.provider}`">
      <h2 :id="`agents-${group.provider}`" class="label agent-list__heading">{{ group.label }}</h2>
      <ul class="agent-list__items">
        <li v-for="agent in group.agents" :key="agent.id">
          <button type="button" class="agent-list__button" :aria-current="agent.id === selectedId ? 'true' : undefined"
            @click="$emit('select', agent.id)">
            <span class="agent-list__name">{{ agent.name }}</span>
            <span class="agent-list__description">{{ agent.description }}</span>
          </button>
        </li>
      </ul>
    </section>
  </nav>
</template>
