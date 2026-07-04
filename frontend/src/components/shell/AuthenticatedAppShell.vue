<script setup>
import AddSheetControls from '@/components/shell/AddSheetControls.vue'
import EditorSheets from '@/components/shell/EditorSheets.vue'
import ShellNavigation from '@/components/shell/ShellNavigation.vue'
import AuthenticatedWorkspace from '@/components/shell/AuthenticatedWorkspace.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  closeShellDrawers,
  isControlsDrawerOpen,
  isMobileViewport,
  isNavDrawerOpen,
  isSidebarCollapsed,
} = app
</script>

<template>
  <section
    class="app-frame"
    :class="{
      'app-frame--sidebar-collapsed': isSidebarCollapsed && !isMobileViewport,
      'app-frame--nav-open': isNavDrawerOpen,
      'app-frame--controls-open': isControlsDrawerOpen,
    }"
  >
    <button
      v-if="isMobileViewport && (isNavDrawerOpen || isControlsDrawerOpen)"
      class="shell-drawer-backdrop"
      type="button"
      aria-label="Close menu"
      @click="closeShellDrawers"
    ></button>

    <ShellNavigation :app="app" />

    <AddSheetControls :app="app" />

    <EditorSheets :app="app" />

    <AuthenticatedWorkspace :app="app" />
  </section>
</template>
