<script setup>
import { PanelLeftClose, PanelLeftOpen } from '@lucide/vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  addSheetRightOffset,
  addSheetTitle,
  canOpenAddSheet,
  isAddSheetOpen,
  isAddSheetPinned,
  requestCloseAddSheet,
  toggleAddSheetPinned,
} = app
</script>

<template>
  <div
    v-if="isAddSheetOpen && canOpenAddSheet && !isAddSheetPinned"
    class="add-sheet-backdrop"
    :aria-label="`Close ${addSheetTitle}`"
    @click="requestCloseAddSheet"
  ></div>

  <div
    v-if="isAddSheetOpen && canOpenAddSheet"
    class="add-sheet-global-actions"
    :style="{ right: `calc(14px + ${addSheetRightOffset})` }"
  >
    <button
      class="add-sheet-pin"
      type="button"
      :aria-pressed="isAddSheetPinned ? 'true' : 'false'"
      :aria-label="isAddSheetPinned ? 'Unpin add panel' : 'Pin add panel'"
      :title="isAddSheetPinned ? 'Unpin add panel' : 'Pin add panel'"
      @click="toggleAddSheetPinned"
    >
      <PanelLeftClose v-if="isAddSheetPinned" class="add-sheet-pin-icon" />
      <PanelLeftOpen v-else class="add-sheet-pin-icon" />
    </button>
  </div>
</template>
