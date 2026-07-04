<script setup>
import { Trash2 } from '@lucide/vue'
import AssetModelsWorkspace from '@/features/assets/AssetModelsWorkspace.vue'
import AssetsWorkspace from '@/features/assets/AssetsWorkspace.vue'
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'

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
  <AssetModelsWorkspace
    v-if="isAssetModelsPage"
    :asset-manufacturers="assetManufacturers"
    :asset-model-detail-split-style="assetModelDetailSplitStyle"
    :asset-model-end-of-support-label="assetModelEndOfSupportLabel"
    :asset-model-end-of-support-value="assetModelEndOfSupportValue"
    :asset-model-form="assetModelForm"
    :asset-models="assetModels"
    :asset-manufacturer-name="assetManufacturerName"
    :asset-types="assetTypes"
    :asset-type-name="assetTypeName"
    :can-manage-asset-model="canManageAssetModel"
    :close-add-sheet="closeAddSheet"
    :close-asset-model-detail="closeAssetModelDetail"
    :create-asset-model="createAssetModel"
    :focused-asset-model="focusedAssetModel"
    :focused-asset-model-assets="focusedAssetModelAssets"
    :format-field-name="formatFieldName"
    :is-add-sheet-open="isAddSheetOpen"
    :is-dragging-asset-model-split="isDraggingAssetModelSplit"
    :is-loading="isLoading"
    :open-add-sheet="openAddSheet"
    :open-asset-model-detail="openAssetModelDetail"
    :open-asset-model-related-asset-detail="openAssetModelRelatedAssetDetail"
    :start-asset-model-split-drag="startAssetModelSplitDrag"
    :start-editing-asset-model="startEditingAssetModel"
    :submit-add-sheet="submitAddSheet"
  />
  <ObjectCollectionView
    v-else-if="isAssetTypesPage"
    v-bind="assetTypesView"
    :focused-record="focusedObject(assetTypes, '/asset-types')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/asset-types', record)"
    @close-detail="closeObjectDetail('/asset-types')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add asset type</CardTitle>
          <CardDescription>
            Define a category for asset models and an EOS label such as AUE for Chromebooks.
          </CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createAssetType)">
            <Label>
              Name
              <Input v-model="assetTypeForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              End of support label
              <Input
                v-model="assetTypeForm.endOfSupportLabel"
                autocomplete="off"
                maxlength="120"
                placeholder="AUE"
              />
            </Label>

            <Button :disabled="isLoading" type="submit">Add type</Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isAssetManufacturersPage"
    v-bind="assetManufacturersView"
    :focused-record="focusedAssetManufacturer"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/asset-manufacturers', record)"
    @close-detail="closeObjectDetail('/asset-manufacturers')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add asset manufacturer</CardTitle>
          <CardDescription>Create a reusable manufacturer for asset models.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createAssetManufacturer)">
            <Label>
              Name
              <Input
                v-model="assetManufacturerForm.name"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Button :disabled="isLoading" type="submit">Add manufacturer</Button>
          </form>
        </CardContent>
      </Card>
    </template>

    <template #record-actions="{ record }">
      <button
        v-if="canManageAssetManufacturer(record)"
        class="object-edit-button"
        type="button"
        aria-label="Delete manufacturer"
        title="Delete"
        :disabled="isLoading"
        @click.stop="deleteAssetManufacturer(record.id)"
      >
        <Trash2 class="object-edit-button__icon" />
      </button>
    </template>

    <template #detail-actions="{ record }">
      <button
        v-if="canManageAssetManufacturer(record)"
        class="detail-pane-action"
        type="button"
        aria-label="Delete manufacturer"
        title="Delete"
        :disabled="isLoading"
        @click="deleteAssetManufacturer(record.id)"
      >
        <Trash2 class="detail-pane-action-icon" />
      </button>
    </template>

    <template #detail-related>
      <section>
        <h3 class="detail-pane-section-title">Asset models</h3>
        <p class="detail-pane-section-count">{{ focusedAssetManufacturerModels.length }} model{{ focusedAssetManufacturerModels.length === 1 ? '' : 's' }}</p>
        <div v-if="focusedAssetManufacturerModels.length === 0" class="record-empty-state">
          No asset models reference this manufacturer.
        </div>
        <Table v-else>
          <TableHeader>
            <TableRow>
              <TableHead>Name</TableHead>
              <TableHead>Type</TableHead>
              <TableHead>Tracking</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            <TableRow
              v-for="model in focusedAssetManufacturerModels"
              :key="model.id"
              class="detail-pane-row"
              @click="navigateToAssetModel(model)"
            >
              <TableCell>{{ model.name }}</TableCell>
              <TableCell>{{ assetTypeName(model.asset_type_id) }}</TableCell>
              <TableCell>{{ formatFieldName(model.tracking_type) }}</TableCell>
            </TableRow>
          </TableBody>
        </Table>
      </section>
    </template>
  </ObjectCollectionView>

  <AssetsWorkspace
    v-else-if="isAssetsPage"
    :asset-card-end-of-support-label="assetCardEndOfSupportLabel"
    :asset-card-end-of-support-value="assetCardEndOfSupportValue"
    :asset-detail-split-style="assetDetailSplitStyle"
    :asset-form="assetForm"
    :asset-model-by-id="assetModelById"
    :asset-model-name="assetModelName"
    :asset-models="assetModels"
    :assets="assets"
    :can-manage-asset="canManageAsset"
    :close-add-sheet="closeAddSheet"
    :close-asset-detail="closeAssetDetail"
    :create-asset="createAsset"
    :focused-asset="focusedAsset"
    :format-date="formatDate"
    :is-add-sheet-open="isAddSheetOpen"
    :is-dragging-asset-split="isDraggingAssetSplit"
    :is-loading="isLoading"
    :open-add-sheet="openAddSheet"
    :open-asset-detail="openAssetDetail"
    :project-name="projectName"
    :projects="projects"
    :selected-asset-model-is-countable="selectedAssetModelIsCountable"
    :start-asset-split-drag="startAssetSplitDrag"
    :start-editing-asset="startEditingAsset"
    :submit-add-sheet="submitAddSheet"
  />
  <ObjectCollectionView
    v-else-if="isAssetAssignmentsPage"
    v-bind="assetAssignmentsView"
    :focused-record="focusedObject(assetAssignments, '/asset-assignments')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/asset-assignments', record)"
    @close-detail="closeObjectDetail('/asset-assignments')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add assignment</CardTitle>
          <CardDescription>Assign an asset to a person or location for a date range.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createAssetAssignment)">
            <Label>
              Asset
              <select
                v-model="assetAssignmentForm.assetId"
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
              Owner
              <select v-model="assetAssignmentForm.ownerType" class="select-control" required>
                <option value="location">Location</option>
                <option value="person">Person</option>
              </select>
            </Label>

            <Label v-if="assetAssignmentForm.ownerType === 'location'">
              Location
              <select
                v-model="assetAssignmentForm.locationId"
                class="select-control"
                required
                :disabled="locations.length === 0"
              >
                <option value="" disabled>Select a location</option>
                <option v-for="location in locations" :key="location.id" :value="location.id">
                  {{ location.name }}
                </option>
              </select>
            </Label>

            <Label v-else>
              Person
              <select
                v-model="assetAssignmentForm.personId"
                class="select-control"
                required
                :disabled="persons.length === 0"
              >
                <option value="" disabled>Select a person</option>
                <option v-for="person in persons" :key="person.id" :value="person.id">
                  {{ person.id }}
                </option>
              </select>
            </Label>

            <Label>
              Start date
              <Input v-model="assetAssignmentForm.startDate" required type="date" />
            </Label>

            <Label>
              End date
              <Input v-model="assetAssignmentForm.endDate" type="date" />
            </Label>

            <Button
              :disabled="
                isLoading ||
                assets.length === 0 ||
                (assetAssignmentForm.ownerType === 'location' && locations.length === 0) ||
                (assetAssignmentForm.ownerType === 'person' && persons.length === 0)
              "
              type="submit"
            >
              Add assignment
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isAssetCirculationsPage"
    v-bind="assetCirculationsView"
    :focused-record="focusedObject(assetCirculations, '/asset-circulations')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/asset-circulations', record)"
    @close-detail="closeObjectDetail('/asset-circulations')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add circulation</CardTitle>
          <CardDescription>
            Track movement and custody circulation for each asset.
          </CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createAssetCirculation)">
            <Label>
              Asset
              <select
                v-model="assetCirculationForm.assetId"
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
              Type
              <select
                v-model="assetCirculationForm.circulationType"
                class="select-control"
                required
              >
                <option value="issued_to_person">Issued to person</option>
                <option value="returned_from_person">Returned from person</option>
                <option value="moved_to_location">Moved to location</option>
                <option value="received_at_location">Received at location</option>
                <option value="location_confirmation">Location confirmation</option>
              </select>
            </Label>

            <Label
              v-if="
                ['issued_to_person', 'returned_from_person'].includes(
                  assetCirculationForm.circulationType,
                )
              "
            >
              Person
              <select
                v-model="assetCirculationForm.personId"
                class="select-control"
                required
                :disabled="persons.length === 0"
              >
                <option value="" disabled>Select a person</option>
                <option v-for="person in persons" :key="person.id" :value="person.id">
                  {{ person.id }}
                </option>
              </select>
            </Label>

            <Label
              v-if="
                [
                  'moved_to_location',
                  'received_at_location',
                  'location_confirmation',
                ].includes(assetCirculationForm.circulationType)
              "
            >
              Location
              <select
                v-model="assetCirculationForm.locationId"
                class="select-control"
                required
                :disabled="locations.length === 0"
              >
                <option value="" disabled>Select a location</option>
                <option v-for="location in locations" :key="location.id" :value="location.id">
                  {{ location.name }}
                </option>
              </select>
            </Label>

            <Label>
              Occurred
              <Input v-model="assetCirculationForm.occurredAt" type="datetime-local" />
            </Label>

            <Label>
              Notes
              <Input v-model="assetCirculationForm.notes" autocomplete="off" maxlength="2000" />
            </Label>

            <Button
              :disabled="
                isLoading ||
                assets.length === 0 ||
                (['issued_to_person', 'returned_from_person'].includes(
                  assetCirculationForm.circulationType,
                ) &&
                  persons.length === 0) ||
                ([
                  'moved_to_location',
                  'received_at_location',
                  'location_confirmation',
                ].includes(assetCirculationForm.circulationType) &&
                  locations.length === 0)
              "
              type="submit"
            >
              Add circulation
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>
</template>
