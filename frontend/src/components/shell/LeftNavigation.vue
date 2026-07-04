<script setup>
import { ChevronRight, PanelLeftClose, PanelLeftOpen } from '@lucide/vue'
import { Input } from '@/components/ui/input'

defineProps({
  appVersion: {
    type: String,
    required: true,
  },
  flatMenuItems: {
    type: Array,
    default: () => [],
  },
  groupedMenu: {
    type: Array,
    default: () => [],
  },
  isMobileViewport: {
    type: Boolean,
    default: false,
  },
  isSidebarCollapsed: {
    type: Boolean,
    default: false,
  },
  isNavDrawerOpen: {
    type: Boolean,
    default: false,
  },
  menuAriaLabel: {
    type: Function,
    required: true,
  },
  menuFilter: {
    type: String,
    default: '',
  },
  openMenuGroupId: {
    type: String,
    default: '',
  },
  showDesktopGroupedMenu: {
    type: Boolean,
    default: false,
  },
})

defineEmits([
  'run-grouped-menu-item',
  'run-top-level-group',
  'toggle-menu-group',
  'toggle-sidebar',
  'update:menuFilter',
])
</script>

<template>
  <aside
    class="left-menu"
    :class="{
      'left-menu--collapsed': isSidebarCollapsed && !isMobileViewport,
      'left-menu--drawer-open': isNavDrawerOpen,
    }"
    aria-label="Primary navigation"
  >
    <div v-show="!isSidebarCollapsed || isMobileViewport" class="menu-search">
      <Input
        :model-value="menuFilter"
        class="menu-search-input"
        type="search"
        placeholder="Filter navigation"
        aria-label="Filter navigation"
        @update:model-value="$emit('update:menuFilter', $event)"
      />
    </div>

    <nav class="menu-nav" :class="{ 'menu-nav--grouped': showDesktopGroupedMenu }">
      <div class="menu-nav-scroll">
        <template v-if="showDesktopGroupedMenu">
          <div
            v-for="group in groupedMenu"
            :key="group.id"
            class="menu-item-group"
            :class="{
              'menu-item-group--open': openMenuGroupId === group.id,
              'menu-item-group--split': Boolean(group.path),
            }"
          >
            <button
              class="menu-item menu-item--top-level"
              :class="{ active: group.active }"
              type="button"
              :aria-label="menuAriaLabel(group.label)"
              :aria-haspopup="!group.path && group.items.length > 0 ? 'menu' : undefined"
              :aria-expanded="!group.path && group.items.length > 0 ? openMenuGroupId === group.id : undefined"
              @click="$emit('run-top-level-group', group)"
            >
              <component :is="group.icon" class="menu-icon" />
              <span>{{ group.label }}</span>
              <ChevronRight
                v-if="!group.path && group.items.filter((item) => item.type === 'item').length > 1"
                class="menu-caret-icon"
                aria-hidden="true"
              />
            </button>
            <button
              v-if="group.path && group.items.length > 0"
              class="menu-submenu-toggle"
              type="button"
              :aria-label="`${group.label} menu`"
              aria-haspopup="menu"
              :aria-expanded="openMenuGroupId === group.id"
              @click.stop.prevent="$emit('toggle-menu-group', group)"
            >
              <ChevronRight class="menu-caret-icon" aria-hidden="true" />
            </button>

            <div
              v-if="group.items.length > 0"
              class="menu-popout menu-popout--columns"
              role="menu"
              :aria-label="`${group.label} submenu`"
            >
              <div
                v-for="section in group.sections"
                :key="`${group.id}-${section.label}`"
                class="menu-popout-column"
              >
                <p class="menu-popout-header">{{ section.label }}</p>
                <button
                  v-for="item in section.items"
                  :key="`${group.id}-${section.label}-${item.path}`"
                  class="menu-item menu-item--submenu"
                  :class="{ active: item.active }"
                  type="button"
                  :aria-label="menuAriaLabel(item.label)"
                  @click.stop.prevent="$emit('run-grouped-menu-item', item)"
                >
                  <component :is="item.icon" class="menu-icon" />
                  <span>{{ item.label }}</span>
                </button>
              </div>
            </div>
          </div>
        </template>

        <template v-else>
          <button
            v-for="item in flatMenuItems"
            :key="`${item.group}-${item.label}`"
            class="menu-item"
            :class="{ active: item.active }"
            type="button"
            :aria-label="menuAriaLabel(item.label)"
            @click.stop.prevent="$emit('run-grouped-menu-item', item)"
          >
            <component :is="item.icon" class="menu-icon" />
            <span>{{ item.label }}</span>
          </button>
        </template>
      </div>
    </nav>

    <div class="menu-footer">
      <div class="menu-footer-actions">
        <span class="app-version">{{ appVersion }}</span>
        <button
          class="menu-collapse-toggle"
          type="button"
          :aria-label="isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          :title="isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          @click="$emit('toggle-sidebar')"
        >
          <PanelLeftOpen v-if="isSidebarCollapsed" class="menu-collapse-icon" />
          <PanelLeftClose v-else class="menu-collapse-icon" />
        </button>
      </div>
    </div>
  </aside>
</template>
