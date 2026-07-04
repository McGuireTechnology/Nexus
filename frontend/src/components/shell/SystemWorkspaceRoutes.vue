<script setup>
import { Pencil, RefreshCw, Trash2 } from '@lucide/vue'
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
    v-if="activeModuleSupportView"
    v-bind="activeModuleSupportView"
    :focused-record="focusedObject(activeModuleSupportPage.records, activeModuleSupportPage.path)"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @open-record="(record) => openObjectDetail(activeModuleSupportPage.path, record)"
    @close-detail="closeObjectDetail(activeModuleSupportPage.path)"
    @resize-start="startObjectSplitDrag"
  />

  <ObjectCollectionView
    v-else-if="isTenantsPage"
    v-bind="tenantsView"
    :focused-record="focusedObject(tenants, '/tenants')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/tenants', record)"
    @close-detail="closeObjectDetail('/tenants')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add tenant</CardTitle>
          <CardDescription>
            Create a tenant security boundary and switch your session into that tenant.
          </CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createTenant)">
            <Label>
              Name
              <Input v-model="tenantForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Button :disabled="isLoading" type="submit">Add tenant</Button>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Tenant boundary</CardTitle>
          <CardDescription>
            Tenants are first-class security boundaries. Data in this workspace session is
            scoped to your current tenant.
          </CardDescription>
        </CardHeader>
      </Card>
    </template>

    <template #record-actions="{ record }">
      <button
        v-if="canManageTenantRecord(record)"
        class="object-edit-button"
        type="button"
        aria-label="Edit tenant"
        title="Edit"
        :disabled="isLoading"
        @click.stop="updateTenant(record)"
      >
        <Pencil class="object-edit-button__icon" />
      </button>
      <button
        v-if="canManageTenantRecord(record)"
        class="object-edit-button"
        type="button"
        aria-label="Delete tenant"
        title="Delete"
        :disabled="isLoading"
        @click.stop="deleteTenant(record)"
      >
        <Trash2 class="object-edit-button__icon" />
      </button>
    </template>

    <template #detail-actions="{ record }">
      <button
        v-if="canManageTenantRecord(record)"
        class="detail-pane-action"
        type="button"
        aria-label="Edit tenant"
        title="Edit"
        :disabled="isLoading"
        @click="updateTenant(record)"
      >
        <Pencil class="detail-pane-action-icon" />
      </button>
      <button
        v-if="canManageTenantRecord(record)"
        class="detail-pane-action"
        type="button"
        aria-label="Delete tenant"
        title="Delete"
        :disabled="isLoading"
        @click="deleteTenant(record)"
      >
        <Trash2 class="detail-pane-action-icon" />
      </button>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isUsersPage"
    v-bind="usersView"
    :focused-record="focusedObject(users, '/users')"
    :is-detail-editing="isUserDetailEditing"
    :is-creating="isUserDetailCreating"
    :icon-only-add="true"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="startCreatingUser"
    @open-record="(record) => openObjectDetail('/users', record)"
    @close-detail="closeObjectDetail('/users')"
    @resize-start="startObjectSplitDrag"
  >
    <template #header-actions>
      <Button
        :disabled="isLoading"
        variant="outline"
        size="icon"
        aria-label="Refresh users"
        title="Refresh users"
        @click="loadUsers"
      >
        <RefreshCw class="topbar-action-icon" />
      </Button>
    </template>
    <template #detail-actions="{ record }">
      <button
        v-if="!isUserDetailEditing"
        class="detail-pane-action"
        type="button"
        aria-label="Edit user"
        title="Edit"
        :disabled="isLoading"
        @click="startEditingUser(record)"
      >
        <Pencil class="detail-pane-action-icon" />
      </button>
    </template>
    <template #detail-edit="{ record }">
      <form class="object-editor-form object-editor-form--inline" @submit.prevent="updateUser">
        <Label>
          Username
          <Input v-model="userEditForm.username" autocomplete="off" maxlength="50" required />
        </Label>

        <Label>
          Email
          <Input v-model="userEditForm.email" autocomplete="off" maxlength="255" required type="email" />
        </Label>

        <Label>
          Person ID
          <Input v-model="userEditForm.personId" autocomplete="off" maxlength="26" />
        </Label>

        <Label>
          Password
          <Input v-model="userEditForm.password" autocomplete="new-password" maxlength="128" type="password" />
        </Label>

        <div class="detail-edit-actions">
          <Button type="button" variant="outline" :disabled="isLoading" @click="cancelEditingUser">
            Cancel
          </Button>
          <Button
            type="submit"
            :disabled="isLoading || !userEditForm.username.trim() || !userEditForm.email.trim()"
          >
            Save user
          </Button>
        </div>
      </form>
    </template>
    <template #detail-create>
      <form class="object-editor-form object-editor-form--inline" @submit.prevent="createUser">
        <Label>
          Username
          <Input v-model="userEditForm.username" autocomplete="off" maxlength="50" required />
        </Label>

        <Label>
          Email
          <Input v-model="userEditForm.email" autocomplete="off" maxlength="255" required type="email" />
        </Label>

        <Label>
          Person ID
          <Input v-model="userEditForm.personId" autocomplete="off" maxlength="26" />
        </Label>

        <Label>
          Password
          <Input v-model="userEditForm.password" autocomplete="new-password" maxlength="128" required type="password" />
        </Label>

        <div class="detail-edit-actions">
          <Button type="button" variant="outline" :disabled="isLoading" @click="cancelEditingUser">
            Cancel
          </Button>
          <Button
            type="submit"
            :disabled="
              isLoading ||
              !userEditForm.username.trim() ||
              !userEditForm.email.trim() ||
              userEditForm.password.length < 8
            "
          >
            Create user
          </Button>
        </div>
      </form>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isUserGroupsPage"
    v-bind="userGroupsView"
    :focused-record="focusedObject(userGroups, '/groups')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/groups', record)"
    @close-detail="closeObjectDetail('/groups')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add group</CardTitle>
          <CardDescription>Create a reusable group object.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createUserGroup)">
            <Label>
              Name
              <Input v-model="userGroupForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Button :disabled="isLoading" type="submit">Add group</Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>
</template>
