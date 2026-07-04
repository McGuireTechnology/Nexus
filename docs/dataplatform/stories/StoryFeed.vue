<script setup lang="ts">
import { computed } from 'vue'
import { data as stories } from './posts'

const orderedStories = computed(() => stories)

const formatDate = (value: string): string => {
  const parsed = new Date(`${value}T00:00:00Z`)
  if (Number.isNaN(parsed.getTime())) {
    return value
  }

  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    timeZone: 'UTC',
  }).format(parsed)
}
</script>

<template>
  <section class="story-feed" aria-label="Published Data Platform stories">
    <article v-for="story in orderedStories" :key="story.url" class="story-card">
      <a :href="story.url" class="story-link">
        <img v-if="story.cover" :src="story.cover" :alt="story.title" class="story-cover" loading="lazy" />
        <div class="story-meta-row">
          <time class="story-date" :datetime="story.date">{{ formatDate(story.date) }}</time>
          <span class="story-author">{{ story.author }}</span>
        </div>
        <h2 class="story-title">{{ story.title }}</h2>
        <p class="story-summary">{{ story.summary }}</p>
        <ul v-if="story.tags.length > 0" class="story-tags" aria-label="Story tags">
          <li v-for="tag in story.tags" :key="tag">{{ tag }}</li>
        </ul>
        <span class="story-cta">Read story</span>
      </a>
    </article>
  </section>
</template>

<style scoped>
.story-feed {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  margin-top: 1.25rem;
}

.story-card {
  border: 1px solid var(--vp-c-border);
  border-radius: 14px;
  background: linear-gradient(180deg, var(--vp-c-bg-elv), var(--vp-c-bg-soft));
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
  transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
}

.story-card:hover {
  transform: translateY(-2px);
  border-color: var(--vp-c-brand-1);
  box-shadow: 0 14px 28px rgba(37, 99, 235, 0.2);
}

.story-link {
  display: block;
  color: inherit;
  text-decoration: none;
  padding: 0.9rem;
}

.story-cover {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 10px;
  margin-bottom: 0.7rem;
  border: 1px solid var(--vp-c-border);
}

.story-meta-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.78rem;
  color: var(--vp-c-text-2);
}

.story-title {
  margin: 0.45rem 0;
  line-height: 1.25;
  font-size: 1.15rem;
  color: var(--vp-c-text-1);
}

.story-summary {
  margin: 0;
  color: var(--vp-c-text-2);
  line-height: 1.45;
  font-size: 0.95rem;
}

.story-tags {
  margin: 0.7rem 0 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.story-tags li {
  display: inline-flex;
  align-items: center;
  padding: 0.12rem 0.45rem;
  border-radius: 999px;
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-2);
  font-size: 0.73rem;
  font-weight: 600;
}

.story-cta {
  display: inline-block;
  margin-top: 0.8rem;
  color: var(--vp-c-brand-2);
  font-weight: 700;
  font-size: 0.88rem;
}
</style>