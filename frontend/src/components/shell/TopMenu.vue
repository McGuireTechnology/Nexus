<script setup>
import { BookOpen, LogOut, Moon, PanelLeftOpen, Search, Sun, UserRound } from '@lucide/vue'
import ContextMenuGroup from '@/components/shell/ContextMenuGroup.vue'
import { Input } from '@/components/ui/input'

defineProps({
  currentUser: {
    type: Object,
    required: true,
  },
  topBarContextMenus: {
    type: Array,
    default: () => [],
  },
  isMobileViewport: {
    type: Boolean,
    default: false,
  },
  isNavDrawerOpen: {
    type: Boolean,
    default: false,
  },
  isControlsDrawerOpen: {
    type: Boolean,
    default: false,
  },
  isLoading: {
    type: Boolean,
    default: false,
  },
  isDarkMode: {
    type: Boolean,
    default: false,
  },
  themeToggleLabel: {
    type: String,
    required: true,
  },
})

defineEmits(['toggle-nav', 'toggle-controls', 'open-docs', 'sign-out', 'toggle-theme'])
</script>

<template>
  <header class="top-menu" aria-label="Application controls">
    <button
      v-if="isMobileViewport"
      class="menu-item top-menu-action top-menu-edge-action"
      type="button"
      aria-label="Open navigation"
      :aria-expanded="isNavDrawerOpen"
      @click="$emit('toggle-nav')"
    >
      <PanelLeftOpen class="menu-icon" />
    </button>

    <div class="top-menu-brand">
      <span class="menu-logo">N</span>
      <div>
        <strong>Nexus</strong>
        <span>by McGuire Technology</span>
      </div>
    </div>

    <div v-if="!isMobileViewport" class="top-menu-search">
      <Search class="toolbar-search-icon" aria-hidden="true" />
      <Input
        class="toolbar-search-input toolbar-search-input--dark"
        type="search"
        placeholder="Search Nexus"
        aria-label="Search Nexus"
      />
    </div>

    <div v-if="!isMobileViewport" class="top-menu-actions">
      <div v-for="group in topBarContextMenus" :key="group.id" class="menu-item-group top-menu-group">
        <button
          class="menu-item top-menu-action top-menu-context-action"
          :class="[`top-menu-context-action--${group.tone}`, { 'top-menu-context-action--empty': !group.isSelected }]"
          type="button"
          :disabled="isLoading"
          :title="`${group.shortLabel}: ${group.currentLabel}`"
        >
          <component :is="group.icon" class="menu-icon" />
          <span class="top-menu-context-copy">
            <span>{{ group.shortLabel }}</span>
            <strong>{{ group.currentDisplay }}</strong>
          </span>
        </button>
        <div
          class="menu-popout top-menu-popout top-menu-popout--right menu-popout--context"
          role="menu"
          :aria-label="`${group.label} filter menu`"
        >
          <div class="menu-popout-header-group">
            <p class="menu-popout-header">{{ group.label }}</p>
            <p class="menu-popout-caption">{{ group.currentLabel }}</p>
          </div>
          <ContextMenuGroup :group="group" />
        </div>
      </div>

      <button
        class="menu-item top-menu-action top-menu-icon-action"
        type="button"
        :aria-label="themeToggleLabel"
        :title="themeToggleLabel"
        @click="$emit('toggle-theme')"
      >
        <Sun v-if="isDarkMode" class="menu-icon" />
        <Moon v-else class="menu-icon" />
      </button>

      <div class="menu-item-group top-menu-group">
        <button class="menu-item top-menu-action top-menu-user-action" type="button" :title="currentUser.email">
          <UserRound class="menu-icon" />
          <span>{{ currentUser.username }}</span>
        </button>
        <div class="menu-popout top-menu-popout top-menu-popout--right" role="menu" aria-label="User menu">
          <div class="menu-popout-header-group">
            <p class="menu-popout-header">User</p>
            <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
          </div>
          <button class="menu-item menu-item--submenu menu-item--danger" type="button" @click="$emit('sign-out')">
            <LogOut class="menu-icon" />
            <span>Sign out</span>
          </button>
        </div>
      </div>

      <button
        class="menu-item top-menu-action top-menu-docs-action"
        type="button"
        aria-label="Open docs"
        title="Docs"
        @click="$emit('open-docs')"
      >
        <BookOpen class="menu-icon" />
        <span>Docs</span>
      </button>
    </div>

    <button
      v-else
      class="menu-item top-menu-action top-menu-edge-action"
      type="button"
      aria-label="Open context and user controls"
      :aria-expanded="isControlsDrawerOpen"
      @click="$emit('toggle-controls')"
    >
      <UserRound class="menu-icon" />
    </button>
  </header>
</template>
