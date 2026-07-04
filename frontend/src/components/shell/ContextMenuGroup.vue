<script setup>
defineProps({
  group: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <div
    class="context-menu-group"
    :class="[`context-menu-group--${group.tone}`, { 'context-menu-group--selected': group.isSelected }]"
  >
    <div class="context-menu-group-header">
      <span class="context-menu-dot" aria-hidden="true"></span>
      <div>
        <strong>{{ group.label }}</strong>
        <span>{{ group.currentLabel }}</span>
      </div>
    </div>
    <div v-for="section in group.sections" :key="section.id" class="context-menu-section">
      <div class="context-menu-section-header">
        <span>{{ section.label }}</span>
        <small>{{ section.selectedValue ? section.selectedLabel : 'Not selected' }}</small>
      </div>
      <div class="context-menu-options">
        <button
          v-for="option in section.options"
          :key="option.value"
          class="context-menu-option"
          :class="{ active: option.value === section.selectedValue }"
          type="button"
          @click="section.onSelect(option.value)"
        >
          {{ option.label }}
        </button>
        <span v-if="section.options.length === 0" class="context-menu-empty">No records</span>
      </div>
    </div>
  </div>
</template>
