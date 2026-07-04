<script setup>
import AssetWorkspaceRoutes from '@/components/shell/AssetWorkspaceRoutes.vue'
import DirectoryWorkspaceRoutes from '@/components/shell/DirectoryWorkspaceRoutes.vue'
import OperationsWorkspaceRoutes from '@/components/shell/OperationsWorkspaceRoutes.vue'
import PrimaryWorkspaceRoutes from '@/components/shell/PrimaryWorkspaceRoutes.vue'
import SystemWorkspaceRoutes from '@/components/shell/SystemWorkspaceRoutes.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  activeModuleSupportView,
  activePackageNavigationPage,
  isAssetAssignmentsPage,
  isAssetCirculationsPage,
  isAssetManufacturersPage,
  isAssetModelsPage,
  isAssetRepairsPage,
  isAssetTypesPage,
  isAssetsPage,
  isDashboard,
  isIdentitiesPage,
  isLocationTypesPage,
  isLocationsPage,
  isMePortalPage,
  isPersonsPage,
  isProjectsPage,
  isSchoolCalendarsPage,
  isSchoolEmploymentAssignmentsPage,
  isSchoolEmploymentsPage,
  isSchoolEnrollmentsPage,
  isSchoolYearsPage,
  isSchoolsPage,
  isTenantsPage,
  isUserGroupsPage,
  isUsersPage,
  issueRouteContext,
} = app
</script>

<template>
  <PrimaryWorkspaceRoutes
    v-if="isDashboard || activePackageNavigationPage || isMePortalPage"
    :app="app"
  />

  <AssetWorkspaceRoutes
    v-else-if="isAssetModelsPage || isAssetTypesPage || isAssetManufacturersPage || isAssetsPage || isAssetAssignmentsPage || isAssetCirculationsPage"
    :app="app"
  />

  <OperationsWorkspaceRoutes
    v-else-if="isProjectsPage || issueRouteContext || isAssetRepairsPage"
    :app="app"
  />

  <DirectoryWorkspaceRoutes
    v-else-if="isLocationsPage || isLocationTypesPage || isPersonsPage || isIdentitiesPage || isSchoolsPage || isSchoolYearsPage || isSchoolCalendarsPage || isSchoolEnrollmentsPage || isSchoolEmploymentsPage || isSchoolEmploymentAssignmentsPage"
    :app="app"
  />

  <SystemWorkspaceRoutes
    v-else-if="activeModuleSupportView || isTenantsPage || isUsersPage || isUserGroupsPage"
    :app="app"
  />
</template>
