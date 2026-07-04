<script setup>
import ObjectCollectionView from '@/components/ObjectCollectionView.vue'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  authMode,
  token,
  currentUser,
  tenants,
  tenantScopeOptions,
  selectedTenantFilter,
  selectedProjectFilter,
  selectedSchoolFilter,
  selectedSchoolYearFilter,
  selectedSchoolCalendarFilter,
  users,
  userGroups,
  projects,
  issues,
  configurationItems,
  contacts,
  issueTypes,
  issueStatuses,
  issuePriorities,
  issueWorkflows,
  issueWorkflowStatuses,
  issueWorkflowTransitions,
  issueLinkTypes,
  issueFields,
  issueScreens,
  issueScreenFields,
  schoolGradeLevels,
  employmentAssignmentTypes,
  currentUserSessions,
  currentUserPreferences,
  currentUserGroups,
  assets,
  assetModels,
  assetManufacturers,
  assetAssignments,
  assetTypes,
  assetCirculations,
  assetRepairs,
  persons,
  identities,
  schools,
  schoolYears,
  schoolCalendars,
  schoolEnrollments,
  schoolEmployments,
  schoolEmploymentAssignments,
  locationTypes,
  locations,
  isLoading,
  currentPath,
  hasCheckedSession,
  menuFilter,
  isSidebarCollapsed,
  isNavDrawerOpen,
  isControlsDrawerOpen,
  openMenuGroupId,
  isMobileViewport,
  hasFinePointer,
  isCompactViewport,
  colorSchemeQuery,
  THEME_STORAGE_KEY,
  storedThemePreference,
  theme,
  isAddSheetOpen,
  isAddSheetPinned,
  isEditSheetOpen,
  isAssetEditSheetOpen,
  focusedAssetModel,
  focusedAsset,
  assetModelSplitPanel,
  assetSplitPanel,
  objectSplitPanel,
  assetModelDetailSplitStyle,
  assetDetailSplitStyle,
  objectDetailSplitStyle,
  isDraggingAssetModelSplit,
  isDraggingAssetSplit,
  isDraggingObjectSplit,
  startAssetModelSplitDrag,
  startAssetSplitDrag,
  startObjectSplitDrag,
  isDarkMode,
  themeToggleLabel,
  applyTheme,
  getStoredThemePreference,
  syncSystemTheme,
  toggleTheme,
  signInForm,
  signUpForm,
  tenantForm,
  assetForm,
  assetEditForm,
  assetModelForm,
  assetModelEditForm,
  assetManufacturerForm,
  assetTypeForm,
  projectForm,
  assetAssignmentForm,
  assetCirculationForm,
  assetRepairForm,
  issueForm,
  identityForm,
  locationTypeForm,
  locationForm,
  schoolForm,
  schoolYearForm,
  schoolCalendarForm,
  schoolEnrollmentForm,
  schoolEmploymentForm,
  schoolEmploymentAssignmentForm,
  userGroupForm,
  userEditForm,
  isAuthenticated,
  normalizedMenuFilter,
  sidebarLabelsHidden,
  isSignInPage,
  isDashboard,
  isMePortalPage,
  optionalObjectRouteParts,
  isTenantsPage,
  isAssetManufacturersPage,
  isAssetTypesPage,
  isProjectsPage,
  isIssuesPage,
  isServiceRequestsPage,
  isKnownProblemsPage,
  isIncidentsPage,
  isChangesPage,
  isPostIncidentAnalysisPage,
  usersRoute,
  isUsersPage,
  isUserDetailEditing,
  isUserDetailCreating,
  isUserGroupsPage,
  assetsRouteParts,
  assetsRoute,
  isAssetsPage,
  assetModelsRouteParts,
  assetModelsRoute,
  isAssetModelsPage,
  isAssetAssignmentsPage,
  isAssetCirculationsPage,
  isAssetRepairsPage,
  isPersonsPage,
  isIdentitiesPage,
  isSchoolsPage,
  isSchoolYearsPage,
  isSchoolCalendarsPage,
  isSchoolEnrollmentsPage,
  isSchoolEmploymentsPage,
  isSchoolEmploymentAssignmentsPage,
  isLocationsPage,
  isLocationTypesPage,
  moduleSupportPages,
  activeModuleSupportPage,
  selectedAssetModel,
  selectedAssetModelIsCountable,
  protectedRouteActive,
  menuMatches,
  moduleSupportMenuItems,
  groupedPackageNavigationItems,
  packageNavigationPages,
  activePackageNavigationPage,
  activePackageNavigationSections,
  showDesktopGroupedMenu,
  groupedMenu,
  flatMenuItems,
  issueRouteContext,
  addSheetTitle,
  activeSheetCount,
  contentSheetOffset,
  addSheetRightOffset,
  canOpenAddSheet,
  menuAriaLabel,
  runGroupedMenuItem,
  runTopLevelGroup,
  toggleMenuGroup,
  toggleSidebar,
  toggleNavDrawer,
  toggleControlsDrawer,
  closeShellDrawers,
  openAddSheet,
  closeAddSheet,
  closeEditSheet,
  closeAssetEditSheet,
  handleEditSheetOpenChange,
  requestCloseAddSheet,
  toggleAddSheetPinned,
  syncViewport,
  handleWindowKeydown,
  replacePath,
  pushPath,
  syncPath,
  redirectToDocs,
  openDocs,
  redirectFromRoot,
  setMessage,
  clearSessionState,
  handleAuthFailure,
  request,
  authHeaders,
  scopedAuthHeaders,
  api,
  tenantFilterOptions,
  selectedTenantFilterLabel,
  contextRecordKey,
  selectedTenantRecord,
  selectedTenantFilterDisplay,
  projectFilterOptions,
  selectedProjectFilterLabel,
  selectedProjectRecord,
  selectedProjectFilterDisplay,
  schoolFilterOptions,
  selectedSchoolFilterLabel,
  selectedSchoolRecord,
  selectedSchoolFilterKey,
  schoolYearFilterOptions,
  selectedSchoolYearFilterLabel,
  selectedSchoolYearRecord,
  selectedSchoolYearFilterKey,
  schoolCalendarFilterOptions,
  selectedSchoolCalendarFilterLabel,
  selectedSchoolCalendarRecord,
  selectedSchoolCalendarFilterKey,
  contextSummary,
  tenantContextSections,
  projectContextSections,
  schoolContextSections,
  schoolYearContextSections,
  schoolCalendarContextSections,
  contextMenuGroups,
  topBarContextMenus,
  mePortalContextCards,
  mePortalEndpointCards,
  mePortalCollections,
  portalRecordTitle,
  portalRecordMeta,
  assetModelName,
  assetModelById,
  assetManufacturerName,
  focusedAssetManufacturer,
  focusedAssetManufacturerModels,
  focusedAssetModelAssets,
  syncObjectFocusFromPath,
  openAssetModelDetail,
  navigateToAssetModel,
  clearAssetModelFocus,
  closeAssetModelDetail,
  openAssetModelRelatedAssetDetail,
  openAssetDetail,
  clearAssetFocus,
  closeAssetDetail,
  focusedObject,
  openObjectDetail,
  closeObjectDetail,
  startEditingUser,
  startCreatingUser,
  syncUserEditFormFromRoute,
  cancelEditingUser,
  canManageAsset,
  activeWriteTenantId,
  canManageAssetManufacturer,
  canManageAssetModel,
  assetTypeName,
  assetTypeEndOfSupportLabel,
  assetModelEndOfSupportLabel,
  assetModelEndOfSupportValue,
  assetCardEndOfSupportLabel,
  assetCardEndOfSupportValue,
  selectedAssetEditModelIsCountable,
  assetName,
  userName,
  userGroupName,
  personName,
  schoolName,
  schoolYearName,
  schoolCalendarName,
  locationTypeName,
  locationName,
  projectName,
  tenantName,
  storeSession,
  canManageTenantRecord,
  startEditingAsset,
  startEditingAssetModel,
  objectCollectionViews,
  genericRecordTitle,
  genericRecordMeta,
  genericRecordFields,
  activeModuleSupportView,
  assetTypesView,
  assetManufacturersView,
  assetAssignmentsView,
  assetCirculationsView,
  assetRepairsView,
  projectsView,
  issuesView,
  serviceRequestsView,
  knownProblemsView,
  incidentsView,
  changesView,
  postIncidentAnalysisView,
  activeIssueView,
  locationsView,
  locationTypesView,
  personsView,
  identitiesView,
  schoolsView,
  schoolYearsView,
  schoolCalendarsView,
  schoolEnrollmentsView,
  schoolEmploymentsView,
  schoolEmploymentAssignmentsView,
  tenantsView,
  usersView,
  userGroupsView,
  dashboardStats,
  APP_VERSION,
  formatDate,
  formatFieldName,
} = app
</script>

<template>
  <ObjectCollectionView
    v-if="isProjectsPage"
    v-bind="projectsView"
    :focused-record="focusedObject(projects, '/projects')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/projects', record)"
    @close-detail="closeObjectDetail('/projects')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add project</CardTitle>
          <CardDescription>Create a project to organize related issue work.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createProject)">
            <Label>
              Name
              <Input v-model="projectForm.name" autocomplete="off" maxlength="160" required />
            </Label>

            <Label>
              Description
              <Input v-model="projectForm.description" autocomplete="off" maxlength="2000" />
            </Label>

            <Button :disabled="isLoading || !projectForm.name.trim()" type="submit">
              Add project
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="issueRouteContext"
    v-bind="activeIssueView"
    :focused-record="focusedObject(activeIssueView.records, issueRouteContext.path)"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail(issueRouteContext.path, record)"
    @close-detail="closeObjectDetail(issueRouteContext.path)"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>{{ issueRouteContext.title }}</CardTitle>
          <CardDescription>{{ issueRouteContext.description }}</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createIssue)">
            <Label>
              Project
              <select v-model="issueForm.projectId" class="select-control">
                <option value="">No project</option>
                <option v-for="project in projects" :key="project.id" :value="project.id">
                  {{ project.name }}
                </option>
              </select>
            </Label>

            <Label v-if="!issueRouteContext.fixedType">
              Type
              <select v-model="issueForm.issueType" class="select-control" required>
                <option value="service_request">Service request</option>
                <option value="known_problem">Known problem</option>
                <option value="incident">Incident</option>
                <option value="change">Change</option>
                <option value="post_incident_analysis">Post-incident analysis</option>
              </select>
            </Label>

            <Label>
              Title
              <Input v-model="issueForm.title" autocomplete="off" maxlength="160" required />
            </Label>

            <Label>
              Priority
              <select v-model="issueForm.priority" class="select-control" required>
                <option value="low">Low</option>
                <option value="normal">Normal</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </Label>

            <Label>
              Status
              <select v-model="issueForm.status" class="select-control" required>
                <option value="open">Open</option>
                <option value="in_progress">In progress</option>
                <option value="resolved">Resolved</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </Label>

            <Label>
              Opened
              <Input v-model="issueForm.openedAt" type="datetime-local" />
            </Label>

            <Label>
              Closed
              <Input
                v-model="issueForm.closedAt"
                type="datetime-local"
                :disabled="issueForm.status !== 'resolved'"
              />
            </Label>

            <Label>
              Description
              <Input v-model="issueForm.description" autocomplete="off" maxlength="2000" />
            </Label>

            <Button :disabled="isLoading || !issueForm.title.trim()" type="submit">
              {{ issueRouteContext.buttonLabel }}
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isAssetRepairsPage"
    v-bind="assetRepairsView"
    :focused-record="focusedObject(assetRepairs, '/asset-repairs')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/asset-repairs', record)"
    @close-detail="closeObjectDetail('/asset-repairs')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add repair</CardTitle>
          <CardDescription>
            Create and track dedicated asset repair records.
          </CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createAssetRepair)">
            <Label>
              Asset
              <select
                v-model="assetRepairForm.assetId"
                class="select-control"
                required
                :disabled="assets.length === 0"
              >
                <option value="" disabled>Select an asset</option>
                <option v-for="asset in assets" :key="asset.id" :value="asset.id">
                  {{ asset.name }}
                </option>
              </select>
            </Label>

            <Label>
              Title
              <Input v-model="assetRepairForm.title" autocomplete="off" maxlength="160" required />
            </Label>

            <Label>
              Priority
              <select v-model="assetRepairForm.priority" class="select-control" required>
                <option value="low">Low</option>
                <option value="normal">Normal</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </Label>

            <Label>
              Status
              <select v-model="assetRepairForm.status" class="select-control" required>
                <option value="open">Open</option>
                <option value="in_progress">In progress</option>
                <option value="resolved">Resolved</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </Label>

            <Label>
              Location
              <select v-model="assetRepairForm.locationId" class="select-control">
                <option value="">No location</option>
                <option v-for="location in locations" :key="location.id" :value="location.id">
                  {{ location.name }}
                </option>
              </select>
            </Label>

            <Label>
              Reported
              <Input v-model="assetRepairForm.reportedAt" type="datetime-local" />
            </Label>

            <Label>
              Resolved
              <Input
                v-model="assetRepairForm.resolvedAt"
                type="datetime-local"
                :disabled="assetRepairForm.status !== 'resolved'"
              />
            </Label>

            <Label>
              Description
              <Input v-model="assetRepairForm.description" autocomplete="off" maxlength="2000" />
            </Label>

            <Button
              :disabled="
                isLoading ||
                assets.length === 0 ||
                !assetRepairForm.title.trim()
              "
              type="submit"
            >
              Add repair
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>
</template>
