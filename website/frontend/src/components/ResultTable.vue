<!-- The data behind an answer. A single number is shown large; anything else as a table that
     starts with the first PREVIEW_ROWS rows, so a long result doesn't bury the conversation. -->
<script setup>
import { computed, ref } from "vue";
import { formatCell, formatColumnName, formatCount, numericColumns } from "../lib/format.js";

const PREVIEW_ROWS = 10;

const props = defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
});

const expanded = ref(false);
const numeric = computed(() => numericColumns(props.columns, props.rows));
const isSingleValue = computed(() => props.columns.length === 1 && props.rows.length === 1);
// All rows once "Show all" is clicked; until then only the first PREVIEW_ROWS
// (slice(0, n) = the rows at positions 0 up to, but not including, n).
const visibleRows = computed(() => (expanded.value ? props.rows : props.rows.slice(0, PREVIEW_ROWS)));
const rowCount = computed(() => formatCount(props.rows.length, "row"));
</script>

<template>
  <figure v-if="isSingleValue" class="figure">
    <span class="label">{{ formatColumnName(columns[0]) }}</span>
    <span class="figure__value">{{ formatCell(rows[0][0], numeric[0]) }}</span>
  </figure>

  <figure v-else class="result">
    <!-- Focusable so keyboard users can scroll a wide table sideways. -->
    <div class="result__scroll" tabindex="0" role="region" :aria-label="`Result table, ${rowCount}`">
      <table class="result__table">
        <caption class="result__caption"><span class="label">Result</span> · {{ rowCount }}</caption>
        <thead>
          <tr>
            <th v-for="(column, index) in columns" :key="index" scope="col" :class="{ 'is-numeric': numeric[index] }">
              {{ formatColumnName(column) }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rowIndex) in visibleRows" :key="rowIndex">
            <td v-for="(value, index) in row" :key="index" :class="{ 'is-numeric': numeric[index] }">
              {{ formatCell(value, numeric[index]) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <button v-if="rows.length > PREVIEW_ROWS" type="button" class="button button--quiet result__more"
      :aria-expanded="expanded ? 'true' : 'false'" @click="expanded = !expanded">
      {{ expanded ? `Show the first ${PREVIEW_ROWS} rows` : `Show all ${rowCount}` }}
    </button>
  </figure>
</template>
