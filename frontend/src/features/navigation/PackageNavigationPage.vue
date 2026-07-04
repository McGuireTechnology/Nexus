<script setup>
defineProps({
  page: {
    type: Object,
    required: true,
  },
  sections: {
    type: Array,
    default: () => [],
  },
})

defineEmits(['navigate'])
</script>

<template>
  <section class="workspace workspace--wide">
    <header class="topbar">
      <div>
        <p class="eyebrow">Navigation</p>
        <h1>{{ page.label }}</h1>
        <p class="topbar-subtitle">Package tools and related user views.</p>
      </div>
    </header>

    <section class="package-nav-grid" :aria-label="`${page.label} navigation`">
      <div
        v-for="section in sections"
        :key="`${page.id}-${section.label}`"
        class="package-nav-section"
      >
        <p class="package-nav-section-title">{{ section.label }}</p>
        <div class="package-nav-section-items">
          <button
            v-for="item in section.items"
            :key="`${page.id}-${item.path}`"
            class="package-nav-card"
            :class="{ active: item.active }"
            type="button"
            @click="$emit('navigate', item.path)"
          >
            <component :is="item.icon || page.icon" class="package-nav-card-icon" />
            <span>{{ item.label }}</span>
          </button>
        </div>
      </div>
    </section>
  </section>
</template>
