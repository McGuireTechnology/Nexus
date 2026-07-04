<script setup>
import WorkspaceAuthGate from '@/components/shell/WorkspaceAuthGate.vue'
import WorkspaceRoutes from '@/components/shell/WorkspaceRoutes.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  activeSheetCount,
  addSheetRightOffset,
  contentSheetOffset,
  isAuthenticated,
} = app
</script>

<template>
  <section
    class="app-content"
    :class="{ 'app-content--sheet-stacked': activeSheetCount > 0 }"
    :style="{ '--sheet-stack-offset': contentSheetOffset, '--add-sheet-right-offset': addSheetRightOffset }"
  >
    <WorkspaceAuthGate v-if="!isAuthenticated" :app="app" />
    <WorkspaceRoutes v-else :app="app" />
  </section>
</template>
