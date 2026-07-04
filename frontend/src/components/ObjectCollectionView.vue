<script setup>
import { computed } from 'vue'
import { Plus, Search } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardHeader,
} from '@/components/ui/card'

const props = defineProps({
  ariaLabel: {
    type: String,
    required: true,
  },
  title: {
    type: String,
    required: true,
  },
  eyebrow: {
    type: String,
    default: '',
  },
  detailEyebrow: {
    type: String,
    default: '',
  },
  records: {
    type: Array,
    default: () => [],
  },
  focusedRecord: {
    type: Object,
    default: null,
  },
  isDetailEditing: {
    type: Boolean,
    default: false,
  },
  isCreating: {
    type: Boolean,
    default: false,
  },
  emptyMessage: {
    type: String,
    default: 'No records yet.',
  },
  showAdd: {
    type: Boolean,
    default: true,
  },
  addLabel: {
    type: String,
    default: 'Add',
  },
  iconOnlyAdd: {
    type: Boolean,
    default: false,
  },
  isResizing: {
    type: Boolean,
    default: false,
  },
  splitStyle: {
    type: Object,
    default: () => ({}),
  },
  recordTitle: {
    type: Function,
    required: true,
  },
  recordMeta: {
    type: Function,
    default: () => '',
  },
  recordFields: {
    type: Function,
    default: () => [],
  },
  recordBadge: {
    type: Function,
    default: () => '',
  },
  detailTitle: {
    type: Function,
    default: null,
  },
  detailMeta: {
    type: Function,
    default: null,
  },
  detailFields: {
    type: Function,
    default: null,
  },
})

const emit = defineEmits(['add', 'open-record', 'close-detail', 'resize-start'])

const recordCountLabel = computed(() => {
  const count = props.records.length
  return `${count} tracked record${count === 1 ? '' : 's'}`
})

const detailOpen = computed(() => Boolean(props.focusedRecord) || props.isCreating)
const moduleLabel = computed(() => props.eyebrow.replace(/\s+module$/i, '').trim())

function titleFor(record) {
  return props.recordTitle(record)
}

function metaFor(record) {
  return props.recordMeta(record)
}

function badgeFor(record) {
  return props.recordBadge(record)
}

function cardFieldsFor(record) {
  return props.recordFields(record).filter((field) => field && field.label)
}

function detailTitleFor(record) {
  return props.detailTitle ? props.detailTitle(record) : titleFor(record)
}

function detailMetaFor(record) {
  return props.detailMeta ? props.detailMeta(record) : metaFor(record)
}

function detailFieldsFor(record) {
  const fields = props.detailFields ? props.detailFields(record) : props.recordFields(record)
  return fields.filter((field) => field && field.label)
}

function displayValue(value) {
  return value === null || value === undefined || value === '' ? '-' : value
}
</script>

<template>
  <section class="workspace workspace--wide">
    <section class="management-view" :aria-label="ariaLabel">
      <slot name="before" />

      <div
        class="master-detail-layout master-detail-layout--unframed"
        :class="{
          'master-detail-layout--open': detailOpen,
          'master-detail-layout--resizing': isResizing,
        }"
        :style="splitStyle"
      >
        <section class="master-panel master-panel--unframed" :aria-label="`${title} records`">
          <header class="topbar master-pane-header">
            <div class="master-pane-title-group">
              <p v-if="moduleLabel" class="eyebrow">{{ moduleLabel }}</p>
              <div class="master-pane-title-row">
                <h1 class="master-pane-title">{{ title }}</h1>
              </div>
            </div>
            <div class="master-pane-search">
              <Search class="toolbar-search-icon" aria-hidden="true" />
              <input
                class="toolbar-search-input"
                type="search"
                :placeholder="`Search ${title}`"
                :aria-label="`Search ${title}`"
              />
            </div>
            <div v-if="showAdd || $slots['header-actions']" class="topbar-actions">
              <slot name="header-actions" />
              <Button
                v-if="showAdd"
                type="button"
                :size="iconOnlyAdd ? 'icon' : 'default'"
                :aria-label="iconOnlyAdd ? addLabel : undefined"
                :title="iconOnlyAdd ? addLabel : undefined"
                @click="emit('add')"
              >
                <Plus class="topbar-action-icon" />
                <span v-if="!iconOnlyAdd">{{ addLabel }}</span>
              </Button>
            </div>
          </header>

          <div v-if="records.length === 0" class="record-empty-state">{{ emptyMessage }}</div>

          <div v-else class="object-cards-grid" role="list" :aria-label="`${title} records`">
            <Card
              v-for="record in records"
              :key="record.id"
              class="object-record-card object-record-card--clickable"
              :class="{ 'object-record-card--selected': focusedRecord?.id === record.id }"
              role="listitem"
              @click="emit('open-record', record)"
            >
              <CardHeader class="object-record-card__header">
                <div class="object-record-card__title-row">
                  <h3 class="object-record-card__title">{{ titleFor(record) }}</h3>
                  <span v-if="badgeFor(record)" class="object-record-card__badge">
                    {{ badgeFor(record) }}
                  </span>
                  <slot name="record-actions" :record="record" />
                </div>
                <p v-if="metaFor(record)" class="object-record-card__meta">{{ metaFor(record) }}</p>
              </CardHeader>

              <CardContent class="object-record-card__body">
                <dl class="object-record-card__details">
                  <div v-for="field in cardFieldsFor(record)" :key="field.label" class="object-record-card__detail">
                    <dt>{{ field.label }}</dt>
                    <dd>{{ displayValue(field.value) }}</dd>
                  </div>
                </dl>
              </CardContent>
            </Card>
          </div>
        </section>

        <button
          v-if="detailOpen"
          class="master-detail-resizer"
          type="button"
          :aria-label="`Resize ${title} detail split`"
          title="Resize"
          @pointerdown="emit('resize-start', $event)"
        ></button>

        <aside v-if="detailOpen" class="detail-pane detail-pane--unframed" :aria-label="`${title} detail`">
          <template v-if="isCreating">
            <div class="detail-pane-header">
              <div class="detail-pane-title-group">
                <p v-if="detailEyebrow || eyebrow" class="eyebrow">{{ detailEyebrow || title }}</p>
                <h2 class="detail-pane-title">Create {{ detailEyebrow || title }}</h2>
              </div>
            </div>

            <div class="detail-pane-body">
              <slot name="detail-create" />
            </div>
          </template>

          <template v-else>
          <div class="detail-pane-header">
            <div class="detail-pane-title-group">
              <p v-if="detailEyebrow || eyebrow" class="eyebrow">{{ detailEyebrow || title }}</p>
              <h2 class="detail-pane-title">{{ detailTitleFor(focusedRecord) }}</h2>
            </div>
            <div class="detail-pane-actions">
              <slot name="detail-actions" :record="focusedRecord" />
            </div>
          </div>

          <div v-if="isDetailEditing" class="detail-pane-body">
            <slot name="detail-edit" :record="focusedRecord" />
          </div>

          <div v-else class="detail-pane-body">
            <p v-if="detailMetaFor(focusedRecord)" class="detail-pane-meta detail-pane-meta--body">
              {{ detailMetaFor(focusedRecord) }}
            </p>
            <dl class="detail-field-list" :aria-label="`${title} fields`">
              <div v-for="field in detailFieldsFor(focusedRecord)" :key="field.label">
                <dt>{{ field.label }}</dt>
                <dd>{{ displayValue(field.value) }}</dd>
              </div>
            </dl>

            <slot name="detail-related" :record="focusedRecord" />
          </div>
          </template>
        </aside>
      </div>
    </section>
  </section>
</template>
