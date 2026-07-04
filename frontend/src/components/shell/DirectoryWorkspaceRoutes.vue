<script setup>
import ObjectCollectionView from '@/components/ObjectCollectionView.vue'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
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
    v-if="isLocationsPage"
    v-bind="locationsView"
    :focused-record="focusedObject(locations, '/locations')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/locations', record)"
    @close-detail="closeObjectDetail('/locations')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add location</CardTitle>
          <CardDescription>Create a location with an optional parent.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createLocation)">
            <Label>
              Parent
              <select v-model="locationForm.parentId" class="select-control">
                <option value="">No parent</option>
                <option v-for="location in locations" :key="location.id" :value="location.id">
                  {{ location.name }}
                </option>
              </select>
            </Label>

            <Label>
              Name
              <Input
                v-model="locationForm.name"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Label>
              Type
              <select
                v-model="locationForm.typeId"
                class="select-control"
                required
                :disabled="locationTypes.length === 0"
              >
                <option value="" disabled>Select a type</option>
                <option
                  v-for="locationType in locationTypes"
                  :key="locationType.id"
                  :value="locationType.id"
                >
                  {{ locationType.name }}
                </option>
              </select>
            </Label>

            <Button :disabled="isLoading || locationTypes.length === 0" type="submit">
              Add location
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isLocationTypesPage"
    v-bind="locationTypesView"
    :focused-record="focusedObject(locationTypes, '/location-types')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/location-types', record)"
    @close-detail="closeObjectDetail('/location-types')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add location type</CardTitle>
          <CardDescription>Create a reusable type for locations.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createLocationType)">
            <Label>
              Name
              <Input
                v-model="locationTypeForm.name"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Button :disabled="isLoading" type="submit">Add type</Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isPersonsPage"
    v-bind="personsView"
    :focused-record="focusedObject(persons, '/persons')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/persons', record)"
    @close-detail="closeObjectDetail('/persons')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add person</CardTitle>
          <CardDescription>Create a person record with an optional current identity.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardFooter>
          <Button :disabled="isLoading" @click="submitAddSheet(createPerson)">Add person</Button>
        </CardFooter>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isIdentitiesPage"
    v-bind="identitiesView"
    :focused-record="focusedObject(identities, '/identities')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/identities', record)"
    @close-detail="closeObjectDetail('/identities')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add identity</CardTitle>
          <CardDescription>Create a name record for an existing person.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createIdentity)">
            <Label>
              Person
              <select
                v-model="identityForm.personId"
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
              First name
              <Input
                v-model="identityForm.firstName"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Label>
              Middle name
              <Input v-model="identityForm.middleName" autocomplete="off" maxlength="120" />
            </Label>

            <Label>
              Last name
              <Input
                v-model="identityForm.lastName"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Button :disabled="isLoading || persons.length === 0" type="submit">
              Add identity
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolsPage"
    v-bind="schoolsView"
    :focused-record="focusedObject(schools, '/schools')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/schools', record)"
    @close-detail="closeObjectDetail('/schools')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add school</CardTitle>
          <CardDescription>Create a school record.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createSchool)">
            <Label>
              Name
              <Input v-model="schoolForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              Key
              <Input v-model="schoolForm.key" autocomplete="off" maxlength="32" />
            </Label>

            <Button :disabled="isLoading" type="submit">Add school</Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolYearsPage"
    v-bind="schoolYearsView"
    :focused-record="focusedObject(schoolYears, '/school-years')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/school-years', record)"
    @close-detail="closeObjectDetail('/school-years')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add school year</CardTitle>
          <CardDescription>Create a school year date range.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createSchoolYear)">
            <Label>
              Name
              <Input v-model="schoolYearForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              Key
              <Input v-model="schoolYearForm.key" autocomplete="off" maxlength="32" />
            </Label>

            <Label>
              Start
              <Input v-model="schoolYearForm.start" required type="date" />
            </Label>

            <Label>
              End
              <Input v-model="schoolYearForm.end" required type="date" />
            </Label>

            <Button :disabled="isLoading" type="submit">Add year</Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolCalendarsPage"
    v-bind="schoolCalendarsView"
    :focused-record="focusedObject(schoolCalendars, '/school-calendars')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/school-calendars', record)"
    @close-detail="closeObjectDetail('/school-calendars')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add school calendar</CardTitle>
          <CardDescription>Connect a school to a calendar year.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createSchoolCalendar)">
            <Label>
              School
              <select
                v-model="schoolCalendarForm.schoolId"
                class="select-control"
                required
                :disabled="schools.length === 0"
              >
                <option value="" disabled>Select a school</option>
                <option v-for="school in schools" :key="school.id" :value="school.id">
                  {{ school.name }}
                </option>
              </select>
            </Label>

            <Label>
              Calendar
              <select
                v-model="schoolCalendarForm.calendarId"
                class="select-control"
                required
                :disabled="schoolYears.length === 0"
              >
                <option value="" disabled>Select a school year</option>
                <option v-for="schoolYear in schoolYears" :key="schoolYear.id" :value="schoolYear.id">
                  {{ schoolYear.name }}
                </option>
              </select>
            </Label>

            <Label>
              Name
              <Input v-model="schoolCalendarForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              Key
              <Input v-model="schoolCalendarForm.key" autocomplete="off" maxlength="32" />
            </Label>

            <Button :disabled="isLoading || schools.length === 0 || schoolYears.length === 0" type="submit">
              Add calendar
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolEnrollmentsPage"
    v-bind="schoolEnrollmentsView"
    :focused-record="focusedObject(schoolEnrollments, '/school-enrollments')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/school-enrollments', record)"
    @close-detail="closeObjectDetail('/school-enrollments')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add enrollment</CardTitle>
          <CardDescription>Enroll a person in a school calendar.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createSchoolEnrollment)">
            <Label>
              Person
              <select
                v-model="schoolEnrollmentForm.personId"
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
              Calendar
              <select
                v-model="schoolEnrollmentForm.calendarId"
                class="select-control"
                required
                :disabled="schoolCalendars.length === 0"
              >
                <option value="" disabled>Select a calendar</option>
                <option
                  v-for="schoolCalendar in schoolCalendars"
                  :key="schoolCalendar.id"
                  :value="schoolCalendar.id"
                >
                  {{ schoolCalendar.name }}
                </option>
              </select>
            </Label>

            <Button
              :disabled="isLoading || persons.length === 0 || schoolCalendars.length === 0"
              type="submit"
            >
              Add enrollment
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolEmploymentsPage"
    v-bind="schoolEmploymentsView"
    :focused-record="focusedObject(schoolEmployments, '/school-employments')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/school-employments', record)"
    @close-detail="closeObjectDetail('/school-employments')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add school employment</CardTitle>
          <CardDescription>Make a person an employee in this tenant.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createSchoolEmployment)">
            <Label>
              Person
              <select
                v-model="schoolEmploymentForm.personId"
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
              <Input v-model="schoolEmploymentForm.startDate" required type="date" />
            </Label>

            <Label>
              End date
              <Input v-model="schoolEmploymentForm.endDate" type="date" />
            </Label>

            <Button
              :disabled="isLoading || persons.length === 0"
              type="submit"
            >
              Add employment
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>

  <ObjectCollectionView
    v-else-if="isSchoolEmploymentAssignmentsPage"
    v-bind="schoolEmploymentAssignmentsView"
    :focused-record="focusedObject(schoolEmploymentAssignments, '/school-employment-assignments')"
    :is-resizing="isDraggingObjectSplit"
    :split-style="objectDetailSplitStyle"
    @add="openAddSheet"
    @open-record="(record) => openObjectDetail('/school-employment-assignments', record)"
    @close-detail="closeObjectDetail('/school-employment-assignments')"
    @resize-start="startObjectSplitDrag"
  >
    <template #before>
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add school employment assignment</CardTitle>
          <CardDescription>Assign an employed person to a school.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--identity" @submit.prevent="submitAddSheet(createSchoolEmploymentAssignment)">
            <Label>
              Person
              <select
                v-model="schoolEmploymentAssignmentForm.personId"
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
              School
              <select
                v-model="schoolEmploymentAssignmentForm.schoolId"
                class="select-control"
                required
                :disabled="schools.length === 0"
              >
                <option value="" disabled>Select a school</option>
                <option v-for="school in schools" :key="school.id" :value="school.id">
                  {{ school.name }}
                </option>
              </select>
            </Label>

            <Label>
              Start date
              <Input v-model="schoolEmploymentAssignmentForm.startDate" required type="date" />
            </Label>

            <Label>
              End date
              <Input v-model="schoolEmploymentAssignmentForm.endDate" type="date" />
            </Label>

            <Button
              :disabled="isLoading || persons.length === 0 || schools.length === 0"
              type="submit"
            >
              Add assignment
            </Button>
          </form>
        </CardContent>
      </Card>
    </template>
  </ObjectCollectionView>
</template>
