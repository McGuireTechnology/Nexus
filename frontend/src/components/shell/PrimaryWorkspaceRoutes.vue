<script setup>
import DashboardView from '@/features/dashboard/DashboardView.vue'
import MePortalView from '@/features/me/MePortalView.vue'
import PackageNavigationPage from '@/features/navigation/PackageNavigationPage.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  activePackageNavigationPage,
  activePackageNavigationSections,
  currentUser,
  currentUserGroups,
  currentUserPreferences,
  currentUserSessions,
  dashboardStats,
  deleteCurrentUserSession,
  formatDate,
  formatFieldName,
  isDashboard,
  isLoading,
  isMePortalPage,
  mePortalCollections,
  mePortalContextCards,
  mePortalEndpointCards,
  portalRecordMeta,
  portalRecordTitle,
  pushPath,
} = app
</script>

<template>
  <DashboardView
    v-if="isDashboard"
    :current-user="currentUser"
    :stats="dashboardStats"
    @navigate="pushPath"
  />

  <PackageNavigationPage
    v-else-if="activePackageNavigationPage"
    :page="activePackageNavigationPage"
    :sections="activePackageNavigationSections"
    @navigate="pushPath"
  />

  <MePortalView
    v-else-if="isMePortalPage"
    :collections="mePortalCollections"
    :context-cards="mePortalContextCards"
    :current-user="currentUser"
    :current-user-groups="currentUserGroups"
    :current-user-preferences="currentUserPreferences"
    :current-user-sessions="currentUserSessions"
    :endpoint-cards="mePortalEndpointCards"
    :format-date="formatDate"
    :format-field-name="formatFieldName"
    :is-loading="isLoading"
    :record-meta="portalRecordMeta"
    :record-title="portalRecordTitle"
    @delete-session="deleteCurrentUserSession"
    @navigate="pushPath"
  />
</template>
