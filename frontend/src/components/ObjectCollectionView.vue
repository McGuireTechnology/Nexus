<script setup>
import { computed } from 'vue'
import { Plus } from '@lucide/vue'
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
          'master-detail-layout--open': focusedRecord,
          'master-detail-layout--resizing': isResizing,
        }"
        :style="splitStyle"
      >
        <section class="master-panel master-panel--unframed" :aria-label="`${title} records`">
          <header class="topbar master-pane-header">
            <div>
              <p v-if="eyebrow" class="eyebrow">{{ eyebrow }}</p>
              <h1>{{ title }}</h1>
              <p class="topbar-subtitle">{{ recordCountLabel }}</p>
            </div>
            <div v-if="showAdd" class="topbar-actions">
              <Button type="button" @click="emit('add')">
                <Plus class="topbar-action-icon" />
                {{ addLabel }}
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
          v-if="focusedRecord"
          class="master-detail-resizer"
          type="button"
          :aria-label="`Resize ${title} detail split`"
          title="Resize"
          @pointerdown="emit('resize-start', $event)"
        ></button>

        <aside v-if="focusedRecord" class="detail-pane detail-pane--unframed" :aria-label="`${title} detail`">
          <div class="detail-pane-header">
            <div>
              <p v-if="detailEyebrow || eyebrow" class="eyebrow">{{ detailEyebrow || title }}</p>
              <h2 class="detail-pane-title">{{ detailTitleFor(focusedRecord) }}</h2>
              <p v-if="detailMetaFor(focusedRecord)" class="detail-pane-meta">
                {{ detailMetaFor(focusedRecord) }}
              </p>
            </div>
            <div class="detail-pane-actions">
              <slot name="detail-actions" :record="focusedRecord" />
              <button class="detail-pane-close" type="button" aria-label="Close detail" @click="emit('close-detail')">
                ×
              </button>
            </div>
          </div>

          <div class="detail-pane-body">
            <dl class="detail-field-list" :aria-label="`${title} fields`">
              <div v-for="field in detailFieldsFor(focusedRecord)" :key="field.label">
                <dt>{{ field.label }}</dt>
                <dd>{{ displayValue(field.value) }}</dd>
              </div>
            </dl>

            <slot name="detail-related" :record="focusedRecord" />
          </div>
        </aside>
      </div>
    </section>
  </section>
</template>
