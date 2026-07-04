<script setup>
import { BookOpen, LogOut, Moon, Sun } from '@lucide/vue'
import ContextMenuGroup from '@/components/shell/ContextMenuGroup.vue'

defineProps({
  contextMenuGroups: {
    type: Array,
    default: () => [],
  },
  contextSummary: {
    type: String,
    required: true,
  },
  currentUser: {
    type: Object,
    required: true,
  },
  isOpen: {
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

defineEmits(['open-docs', 'sign-out', 'toggle-theme'])
</script>

<template>
  <aside
    class="controls-drawer"
    :class="{ 'controls-drawer--open': isOpen }"
    aria-label="Context and user controls"
  >
    <div class="menu-popout-header-group">
      <p class="menu-popout-header">Context</p>
      <p class="menu-popout-caption">{{ contextSummary }}</p>
    </div>

    <ContextMenuGroup v-for="group in contextMenuGroups" :key="group.id" :group="group" />

    <div class="controls-drawer-section">
      <p class="menu-popout-header">User</p>
      <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
      <button class="menu-item menu-item--submenu" type="button" @click="$emit('toggle-theme')">
        <Sun v-if="isDarkMode" class="menu-icon" />
        <Moon v-else class="menu-icon" />
        <span>{{ themeToggleLabel }}</span>
      </button>
      <button class="menu-item menu-item--submenu" type="button" @click="$emit('open-docs')">
        <BookOpen class="menu-icon" />
        <span>Docs</span>
      </button>
      <button class="menu-item menu-item--submenu menu-item--danger" type="button" @click="$emit('sign-out')">
        <LogOut class="menu-icon" />
        <span>Sign out</span>
      </button>
    </div>
  </aside>
</template>
