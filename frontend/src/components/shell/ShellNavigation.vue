<script setup>
import ControlsDrawer from '@/components/shell/ControlsDrawer.vue'
import LeftNavigation from '@/components/shell/LeftNavigation.vue'
import TopMenu from '@/components/shell/TopMenu.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  APP_VERSION,
  contextMenuGroups,
  contextSummary,
  currentUser,
  flatMenuItems,
  groupedMenu,
  isAuthenticated,
  isControlsDrawerOpen,
  isDarkMode,
  isLoading,
  isMobileViewport,
  isNavDrawerOpen,
  isSidebarCollapsed,
  menuAriaLabel,
  menuFilter,
  openDocs,
  openMenuGroupId,
  runGroupedMenuItem,
  runTopLevelGroup,
  showDesktopGroupedMenu,
  signOut,
  themeToggleLabel,
  toggleControlsDrawer,
  toggleMenuGroup,
  toggleNavDrawer,
  toggleSidebar,
  toggleTheme,
  topBarContextMenus,
} = app
</script>

<template>
  <TopMenu
    v-if="isAuthenticated"
    :current-user="currentUser"
    :is-controls-drawer-open="isControlsDrawerOpen"
    :is-loading="isLoading"
    :is-mobile-viewport="isMobileViewport"
    :is-nav-drawer-open="isNavDrawerOpen"
    :is-dark-mode="isDarkMode"
    :theme-toggle-label="themeToggleLabel"
    :top-bar-context-menus="topBarContextMenus"
    @open-docs="openDocs"
    @sign-out="signOut"
    @toggle-theme="toggleTheme"
    @toggle-controls="toggleControlsDrawer"
    @toggle-nav="toggleNavDrawer"
  />

  <LeftNavigation
    v-if="isAuthenticated"
    v-model:menu-filter="menuFilter"
    :app-version="APP_VERSION"
    :flat-menu-items="flatMenuItems"
    :grouped-menu="groupedMenu"
    :is-mobile-viewport="isMobileViewport"
    :is-nav-drawer-open="isNavDrawerOpen"
    :is-sidebar-collapsed="isSidebarCollapsed"
    :menu-aria-label="menuAriaLabel"
    :open-menu-group-id="openMenuGroupId"
    :show-desktop-grouped-menu="showDesktopGroupedMenu"
    @run-grouped-menu-item="runGroupedMenuItem"
    @run-top-level-group="runTopLevelGroup"
    @toggle-menu-group="toggleMenuGroup"
    @toggle-sidebar="toggleSidebar"
  />

  <ControlsDrawer
    v-if="isAuthenticated && isMobileViewport"
    :context-menu-groups="contextMenuGroups"
    :context-summary="contextSummary"
    :current-user="currentUser"
    :is-dark-mode="isDarkMode"
    :is-open="isControlsDrawerOpen"
    :theme-toggle-label="themeToggleLabel"
    @open-docs="openDocs"
    @sign-out="signOut"
    @toggle-theme="toggleTheme"
  />
</template>
