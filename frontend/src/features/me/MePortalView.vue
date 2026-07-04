<script setup>
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'

defineProps({
  contextCards: {
    type: Array,
    default: () => [],
  },
  currentUser: {
    type: Object,
    required: true,
  },
  currentUserPreferences: {
    type: Object,
    default: null,
  },
  currentUserSessions: {
    type: Array,
    default: () => [],
  },
  currentUserGroups: {
    type: Array,
    default: () => [],
  },
  endpointCards: {
    type: Array,
    default: () => [],
  },
  collections: {
    type: Array,
    default: () => [],
  },
  formatDate: {
    type: Function,
    required: true,
  },
  formatFieldName: {
    type: Function,
    required: true,
  },
  isLoading: {
    type: Boolean,
    default: false,
  },
  recordMeta: {
    type: Function,
    required: true,
  },
  recordTitle: {
    type: Function,
    required: true,
  },
})

defineEmits(['delete-session', 'navigate'])
</script>

<template>
  <section class="workspace workspace--wide">
    <header class="topbar">
      <div>
        <p class="eyebrow">Account</p>
        <h1>User portal</h1>
        <p class="topbar-subtitle">{{ currentUser.username }} · {{ currentUser.email }}</p>
      </div>
      <div class="topbar-actions">
        <Button variant="outline" @click="$emit('navigate', '/me/sessions')">Sessions</Button>
        <Button variant="outline" @click="$emit('navigate', '/users')">Users</Button>
      </div>
    </header>

    <section class="me-portal" aria-label="User portal">
      <Card>
        <CardHeader>
          <p class="eyebrow">Signed in</p>
          <CardTitle>{{ currentUser.username }}</CardTitle>
          <CardDescription>
            {{ currentUser.email }}
            <template v-if="currentUser.person_id"> · {{ currentUser.person_id }}</template>
          </CardDescription>
        </CardHeader>
        <CardContent class="me-portal-profile-grid">
          <div>
            <span>User ID</span>
            <strong>{{ currentUser.id }}</strong>
          </div>
          <div>
            <span>Created</span>
            <strong>{{ formatDate(currentUser.created_at) }}</strong>
          </div>
          <div>
            <span>Sessions</span>
            <strong>{{ currentUserSessions.length }}</strong>
          </div>
          <div>
            <span>Groups</span>
            <strong>{{ currentUserGroups.length }}</strong>
          </div>
        </CardContent>
      </Card>

      <div class="me-context-grid">
        <Card v-for="context in contextCards" :key="context.id" class="me-context-card">
          <CardHeader>
            <p class="eyebrow">{{ context.label }}</p>
            <CardTitle class="me-context-title">{{ context.displayLabel }}</CardTitle>
            <CardDescription>{{ context.value }}</CardDescription>
          </CardHeader>
          <CardFooter>
            <Button variant="outline" @click="$emit('navigate', context.path)">Open</Button>
          </CardFooter>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <p class="eyebrow">Endpoints</p>
          <CardTitle>/me</CardTitle>
          <CardDescription>Authenticated user endpoints and current record counts.</CardDescription>
        </CardHeader>
        <CardContent class="me-endpoint-grid">
          <div v-for="endpoint in endpointCards" :key="endpoint.path" class="me-endpoint-row">
            <span>{{ endpoint.method }}</span>
            <strong>{{ endpoint.path }}</strong>
            <small>{{ endpoint.label }}</small>
            <em>{{ endpoint.count }}</em>
          </div>
        </CardContent>
      </Card>

      <div class="me-portal-grid">
        <Card v-for="collection in collections" :key="collection.id" class="me-related-card">
          <CardHeader>
            <p class="eyebrow">{{ collection.label }}</p>
            <CardTitle>{{ collection.records.length }}</CardTitle>
          </CardHeader>
          <CardContent class="me-related-list">
            <button
              v-for="record in collection.records.slice(0, 6)"
              :key="record.id"
              class="me-related-row"
              type="button"
              @click="$emit('navigate', `${collection.path}/${record.id}`)"
            >
              <span>{{ recordTitle(record) }}</span>
              <small>{{ recordMeta(record) }}</small>
            </button>
            <span v-if="collection.records.length === 0" class="me-empty-row">
              {{ collection.empty }}
            </span>
          </CardContent>
          <CardFooter>
            <Button variant="outline" @click="$emit('navigate', collection.path)">Open all</Button>
          </CardFooter>
        </Card>
      </div>

      <div class="me-portal-grid me-portal-grid--two">
        <Card>
          <CardHeader>
            <p class="eyebrow">Preferences</p>
            <CardTitle>{{ currentUserPreferences ? 'Loaded' : 'Empty' }}</CardTitle>
          </CardHeader>
          <CardContent class="me-field-list">
            <div
              v-for="[key, value] in Object.entries(currentUserPreferences || {})"
              :key="key"
              class="me-field-row"
            >
              <span>{{ formatFieldName(key) }}</span>
              <strong>{{ value || 'Not set' }}</strong>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <p class="eyebrow">Sessions</p>
            <CardTitle>{{ currentUserSessions.length }}</CardTitle>
          </CardHeader>
          <CardContent class="me-related-list">
            <div v-for="session in currentUserSessions.slice(0, 5)" :key="session.id" class="me-session-row">
              <div>
                <span>{{ session.id }}</span>
                <small>{{ session.expires_at ? `Expires ${formatDate(session.expires_at)}` : 'Active session' }}</small>
              </div>
              <Button
                size="sm"
                variant="outline"
                :disabled="isLoading"
                @click="$emit('delete-session', session.id)"
              >
                Delete
              </Button>
            </div>
            <span v-if="currentUserSessions.length === 0" class="me-empty-row">No sessions.</span>
          </CardContent>
          <CardFooter>
            <Button variant="outline" @click="$emit('navigate', '/me/sessions')">Open sessions</Button>
          </CardFooter>
        </Card>
      </div>
    </section>
  </section>
</template>
