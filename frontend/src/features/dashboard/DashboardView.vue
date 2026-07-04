<script setup>
import { Button } from '@/components/ui/button'
import { Card, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'

defineProps({
  stats: {
    type: Object,
    required: true,
  },
  currentUser: {
    type: Object,
    required: true,
  },
})

defineEmits(['navigate'])
</script>

<template>
  <section class="workspace">
    <header class="topbar">
      <div>
        <p class="eyebrow">Nexus</p>
        <h1>Dashboard</h1>
      </div>
    </header>

    <section class="dashboard-view" aria-label="Dashboard">
      <Card>
        <CardHeader>
          <p class="eyebrow">Signed in</p>
          <CardTitle>{{ currentUser.username }}</CardTitle>
          <CardDescription>{{ currentUser.email }}</CardDescription>
        </CardHeader>
        <CardFooter class="dashboard-actions gap-2">
          <Button variant="outline" @click="$emit('navigate', '/assets')">Assets</Button>
          <Button variant="outline" @click="$emit('navigate', '/asset-models')">Models</Button>
          <Button variant="outline" @click="$emit('navigate', '/tenants')">Tenants</Button>
          <Button variant="outline" @click="$emit('navigate', '/asset-assignments')">Assignments</Button>
          <Button variant="outline" @click="$emit('navigate', '/asset-circulations')">Circulations</Button>
          <Button variant="outline" @click="$emit('navigate', '/projects')">Projects</Button>
          <Button variant="outline" @click="$emit('navigate', '/issues')">Issues</Button>
          <Button variant="outline" @click="$emit('navigate', '/asset-repairs')">Repairs</Button>
          <Button variant="outline" @click="$emit('navigate', '/locations')">Locations</Button>
          <Button variant="outline" @click="$emit('navigate', '/persons')">Census</Button>
          <Button variant="outline" @click="$emit('navigate', '/schools')">Education</Button>
          <Button variant="outline" @click="$emit('navigate', '/users')">Users</Button>
          <Button variant="outline" @click="$emit('navigate', '/groups')">Groups</Button>
        </CardFooter>
      </Card>

      <div class="dashboard-grid">
        <Card v-for="card in stats.cards" :key="`${card.eyebrow}-${card.title}`">
          <CardHeader>
            <p class="eyebrow">{{ card.eyebrow }}</p>
            <CardTitle>{{ card.title }}</CardTitle>
            <CardDescription>{{ card.description }}</CardDescription>
          </CardHeader>
        </Card>
      </div>
    </section>
  </section>
</template>
