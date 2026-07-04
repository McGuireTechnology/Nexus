<script setup>
import { ref, watch } from 'vue'
import { ChevronRight, PanelLeftClose, PanelLeftOpen } from '@lucide/vue'
import { Input } from '@/components/ui/input'

const props = defineProps({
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

const openCategoryByGroup = ref({})

function sectionId(group, section) {
  const sectionSlug = section.label.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '')
  return `${group.id}-${sectionSlug}-nav-section`
}

function isSectionOpen(group, section) {
  return openCategoryByGroup.value[group.id] === section.label
}

function defaultSectionLabel(group) {
  return group.sections?.find((section) => section.items.some((item) => item.active))?.label || group.sections?.[0]?.label || ''
}

function ensureOpenCategoryForGroup() {
  const group = props.groupedMenu.find((candidate) => candidate.id === props.openMenuGroupId)

  if (!group?.sections?.length) {
    return
  }

  const currentLabel = openCategoryByGroup.value[group.id]

  if (
    Object.prototype.hasOwnProperty.call(openCategoryByGroup.value, group.id) &&
    group.sections.some((section) => section.label === currentLabel)
  ) {
    return
  }

  openCategoryByGroup.value = {
    ...openCategoryByGroup.value,
    [group.id]: defaultSectionLabel(group),
  }
}

function toggleMenuCategory(group, section) {
  openCategoryByGroup.value = {
    ...openCategoryByGroup.value,
    [group.id]: isSectionOpen(group, section) ? '' : section.label,
  }
}

watch(
  () => [props.openMenuGroupId, props.groupedMenu, props.menuFilter],
  ensureOpenCategoryForGroup,
  { deep: true, immediate: true },
)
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
              :aria-controls="!group.path && group.items.length > 0 ? `${group.id}-nav-panel` : undefined"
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
              :aria-controls="`${group.id}-nav-panel`"
              :aria-expanded="openMenuGroupId === group.id"
              @click.stop.prevent="$emit('toggle-menu-group', group)"
            >
              <ChevronRight class="menu-caret-icon" aria-hidden="true" />
            </button>

            <div
              v-if="group.items.length > 0 && openMenuGroupId === group.id"
              :id="`${group.id}-nav-panel`"
              class="menu-accordion"
              role="group"
              :aria-label="`${group.label} submenu`"
            >
              <div
                v-for="section in group.sections"
                :key="`${group.id}-${section.label}`"
                class="menu-accordion-section"
              >
                <button
                  class="menu-accordion-trigger"
                  :class="{ active: section.items.some((item) => item.active) }"
                  type="button"
                  :aria-controls="sectionId(group, section)"
                  :aria-expanded="isSectionOpen(group, section)"
                  @click.stop.prevent="toggleMenuCategory(group, section)"
                >
                  <span>{{ section.label }}</span>
                  <ChevronRight class="menu-caret-icon" aria-hidden="true" />
                </button>
                <div
                  v-if="isSectionOpen(group, section)"
                  :id="sectionId(group, section)"
                  class="menu-accordion-items"
                  role="group"
                  :aria-label="`${group.label} ${section.label}`"
                >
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
