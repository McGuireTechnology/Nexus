import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { toast } from 'vue-sonner'
import {
  BookOpen,
  Boxes,
  ClipboardList,
  IdCard,
  Layers,
  LayoutDashboard,
  MapPin,
  Tags,
  ArrowRightLeft,
  Building2,
  CalendarDays,
  CalendarRange,
  UserPlus,
  UserRound,
  Users,
  Wrench,
} from '@lucide/vue'
import { useNexusForms } from '@/application/useNexusForms'
import { useNexusRecords } from '@/application/useNexusRecords'
import { useSplitPanel } from '@/application/useSplitPanel'
import { useThemePreference } from '@/application/useThemePreference'
import { createApiSuite } from '@/infrastructure/apiSuite'
import { APP_VERSION, DOCS_URL, IS_LOCAL_DEV, createHttpClient } from '@/infrastructure/http'
import { buildObjectCollectionViews } from '@/features/objectCollections/viewConfigs'
import { formatDate, formatFieldName } from '@/shared/formatters'
import {
  assetModelsRouteParts as parseAssetModelsRouteParts,
  assetsRouteParts as parseAssetsRouteParts,
  isAssetModelsPath,
  isAssetsPath,
  isOptionalObjectPath,
  optionalObjectRouteParts as parseOptionalObjectRouteParts,
} from '@/shared/routes'

export function useNexusApp() {
  const authMode = ref('signin')
  const token = ref('')
  const currentUser = ref(null)
  const {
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
  } = useNexusRecords()
  const isLoading = ref(false)
  const currentPath = ref(window.location.pathname)
  const hasCheckedSession = ref(false)
  const menuFilter = ref('')
  const isSidebarCollapsed = ref(false)
  const isNavDrawerOpen = ref(false)
  const isControlsDrawerOpen = ref(false)
  const openMenuGroupId = ref('')
  const isMobileViewport = ref(window.matchMedia('(max-width: 720px)').matches)
  const hasFinePointer = ref(window.matchMedia('(hover: hover) and (pointer: fine)').matches)
  const isCompactViewport = ref(window.matchMedia('(max-width: 1080px)').matches)
  const {
    THEME_STORAGE_KEY,
    applyTheme,
    colorSchemeQuery,
    getStoredThemePreference,
    isDarkMode,
    storedThemePreference,
    syncSystemTheme,
    theme,
    themeToggleLabel,
    toggleTheme,
  } = useThemePreference()
  const isAddSheetOpen = ref(false)
  const isAddSheetPinned = ref(false)
  const isEditSheetOpen = ref(false)
  const isAssetEditSheetOpen = ref(false)
  const focusedAssetModel = ref(null)
  const focusedAsset = ref(null)
  const assetModelSplitPanel = useSplitPanel({
    isEnabled: () => Boolean(focusedAssetModel.value),
    isMobile: () => isMobileViewport.value,
  })
  const assetSplitPanel = useSplitPanel({
    isEnabled: () => Boolean(focusedAsset.value),
    isMobile: () => isMobileViewport.value,
  })
  const objectSplitPanel = useSplitPanel({
    isMobile: () => isMobileViewport.value,
  })
  const assetModelDetailSplitStyle = assetModelSplitPanel.style
  const assetDetailSplitStyle = assetSplitPanel.style
  const objectDetailSplitStyle = objectSplitPanel.style
  const isDraggingAssetModelSplit = assetModelSplitPanel.isDragging
  const isDraggingAssetSplit = assetSplitPanel.isDragging
  const isDraggingObjectSplit = objectSplitPanel.isDragging
  const startAssetModelSplitDrag = assetModelSplitPanel.startDrag
  const startAssetSplitDrag = assetSplitPanel.startDrag
  const startObjectSplitDrag = objectSplitPanel.startDrag
  const {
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
  } = useNexusForms()
  
  const isAuthenticated = computed(() => Boolean(currentUser.value))
  const normalizedMenuFilter = computed(() => menuFilter.value.trim().toLowerCase())
  const sidebarLabelsHidden = computed(() => isMobileViewport.value || isSidebarCollapsed.value)
  const isSignInPage = computed(() => currentPath.value === '/signin')
  const isDashboard = computed(() => currentPath.value === '/dashboard')
  const isMePortalPage = computed(() => currentPath.value === '/me')
  function optionalObjectRouteParts(basePath, path = currentPath.value) {
    return parseOptionalObjectRouteParts(basePath, path)
  }
  
  const isTenantsPage = computed(() => isOptionalObjectPath('/tenants', currentPath.value))
  const isAssetManufacturersPage = computed(() => isOptionalObjectPath('/asset-manufacturers', currentPath.value))
  const isAssetTypesPage = computed(() => isOptionalObjectPath('/asset-types', currentPath.value))
  const isProjectsPage = computed(() => isOptionalObjectPath('/projects', currentPath.value))
  const isIssuesPage = computed(() => isOptionalObjectPath('/issues', currentPath.value))
  const isServiceRequestsPage = computed(() => isOptionalObjectPath('/service-requests', currentPath.value))
  const isKnownProblemsPage = computed(() => isOptionalObjectPath('/known-problems', currentPath.value))
  const isIncidentsPage = computed(() => isOptionalObjectPath('/incidents', currentPath.value))
  const isChangesPage = computed(() => isOptionalObjectPath('/changes', currentPath.value))
  const isPostIncidentAnalysisPage = computed(() => isOptionalObjectPath('/post-incident-analysis', currentPath.value))
  const usersRoute = computed(() => optionalObjectRouteParts('/users'))
  const isUsersPage = computed(() => usersRoute.value.matches)
  const isUserDetailEditing = computed(() => isUsersPage.value && usersRoute.value.action === 'edit')
  const isUserDetailCreating = computed(() => isUsersPage.value && usersRoute.value.action === 'create')
  const isUserGroupsPage = computed(() => isOptionalObjectPath('/groups', currentPath.value))
  function assetsRouteParts(path = currentPath.value) {
    return parseAssetsRouteParts(path)
  }
  
  const assetsRoute = computed(() => assetsRouteParts())
  const isAssetsPage = computed(() => assetsRoute.value.matches)
  function assetModelsRouteParts(path = currentPath.value) {
    return parseAssetModelsRouteParts(path)
  }
  
  const assetModelsRoute = computed(() => assetModelsRouteParts())
  const isAssetModelsPage = computed(() => assetModelsRoute.value.matches)
  const isAssetAssignmentsPage = computed(() => isOptionalObjectPath('/asset-assignments', currentPath.value))
  const isAssetCirculationsPage = computed(() => isOptionalObjectPath('/asset-circulations', currentPath.value))
  const isAssetRepairsPage = computed(() => isOptionalObjectPath('/asset-repairs', currentPath.value))
  const isPersonsPage = computed(() => isOptionalObjectPath('/persons', currentPath.value))
  const isIdentitiesPage = computed(() => isOptionalObjectPath('/identities', currentPath.value))
  const isSchoolsPage = computed(() => isOptionalObjectPath('/schools', currentPath.value))
  const isSchoolYearsPage = computed(() => isOptionalObjectPath('/school-years', currentPath.value))
  const isSchoolCalendarsPage = computed(() => isOptionalObjectPath('/school-calendars', currentPath.value))
  const isSchoolEnrollmentsPage = computed(() => isOptionalObjectPath('/school-enrollments', currentPath.value))
  const isSchoolEmploymentsPage = computed(() => isOptionalObjectPath('/school-employments', currentPath.value))
  const isSchoolEmploymentAssignmentsPage = computed(() => isOptionalObjectPath('/school-employment-assignments', currentPath.value))
  const isLocationsPage = computed(() => isOptionalObjectPath('/locations', currentPath.value))
  const isLocationTypesPage = computed(() => isOptionalObjectPath('/location-types', currentPath.value))
  const moduleSupportPages = computed(() => [
    {
      path: '/configuration-items',
      title: 'Configuration Items',
      label: 'Configuration Items',
      records: configurationItems.value,
      module: 'Configurations',
    },
    {
      path: '/contacts',
      title: 'Contacts',
      label: 'Contacts',
      records: contacts.value,
      module: 'Census',
      category: 'People',
    },
    { path: '/issue-types', title: 'Issue Types', label: 'Issue Types', records: issueTypes.value, module: 'Service' },
    { path: '/issue-statuses', title: 'Issue Statuses', label: 'Issue Statuses', records: issueStatuses.value, module: 'Service' },
    { path: '/issue-priorities', title: 'Issue Priorities', label: 'Issue Priorities', records: issuePriorities.value, module: 'Service' },
    { path: '/issue-workflows', title: 'Issue Workflows', label: 'Issue Workflows', records: issueWorkflows.value, module: 'Service' },
    {
      path: '/issue-workflow-statuses',
      title: 'Workflow Statuses',
      label: 'Workflow Statuses',
      records: issueWorkflowStatuses.value,
      module: 'Service',
    },
    {
      path: '/issue-workflow-transitions',
      title: 'Workflow Transitions',
      label: 'Workflow Transitions',
      records: issueWorkflowTransitions.value,
      module: 'Service',
    },
    { path: '/issue-link-types', title: 'Issue Link Types', label: 'Link Types', records: issueLinkTypes.value, module: 'Service' },
    { path: '/issue-fields', title: 'Issue Fields', label: 'Fields', records: issueFields.value, module: 'Service' },
    { path: '/issue-screens', title: 'Issue Screens', label: 'Screens', records: issueScreens.value, module: 'Service' },
    { path: '/issue-screen-fields', title: 'Issue Screen Fields', label: 'Screen Fields', records: issueScreenFields.value, module: 'Service' },
    {
      path: '/school-grade-levels',
      title: 'School Grade Levels',
      label: 'Grade Levels',
      records: schoolGradeLevels.value,
      module: 'Education',
    },
    {
      path: '/employment-assignment-types',
      title: 'Employment Assignment Types',
      label: 'Assignment Types',
      records: employmentAssignmentTypes.value,
      module: 'Education',
    },
    {
      path: '/me',
      title: 'My User',
      label: 'My User',
      records: currentUser.value ? [currentUser.value] : [],
      module: 'System',
      includeTenantFilter: false,
    },
    {
      path: '/me/preferences',
      title: 'My Preferences',
      label: 'My Preferences',
      records: currentUserPreferences.value ? [currentUserPreferences.value] : [],
      module: 'System',
      includeTenantFilter: false,
    },
    {
      path: '/me/sessions',
      title: 'My Sessions',
      label: 'My Sessions',
      records: currentUserSessions.value,
      module: 'System',
      includeTenantFilter: false,
    },
    {
      path: '/me/tenants',
      title: 'My Tenants',
      label: 'My Tenants',
      records: tenantScopeOptions.value,
      module: 'System',
      includeTenantFilter: false,
    },
    {
      path: '/me/projects',
      title: 'My Projects',
      label: 'My Projects',
      records: projects.value,
      module: 'Projects',
    },
    {
      path: '/me/groups',
      title: 'My Groups',
      label: 'My Groups',
      records: currentUserGroups.value,
      module: 'System',
    },
    {
      path: '/me/issues',
      title: 'My Issues',
      label: 'My Issues',
      records: issues.value,
      module: 'Projects',
    },
    {
      path: '/me/schools',
      title: 'My Schools',
      label: 'My Schools',
      records: schools.value,
      module: 'Schools',
    },
    {
      path: '/me/school-years',
      title: 'My School Years',
      label: 'My School Years',
      records: schoolYears.value,
      module: 'Schools',
    },
    {
      path: '/me/school-calendars',
      title: 'My School Calendars',
      label: 'My School Calendars',
      records: schoolCalendars.value,
      module: 'Schools',
    },
  ])
  const activeModuleSupportPage = computed(() => {
    const exactPage = moduleSupportPages.value.find((page) => currentPath.value === page.path)
    if (exactPage) return exactPage
  
    return [...moduleSupportPages.value]
      .sort((left, right) => right.path.length - left.path.length)
      .find((page) => isOptionalObjectPath(page.path, currentPath.value))
  })
  const selectedAssetModel = computed(() =>
    assetModels.value.find((assetModel) => assetModel.id === assetForm.modelId),
  )
  const selectedAssetModelIsCountable = computed(
    () => selectedAssetModel.value?.tracking_type === 'countable',
  )
  const protectedRouteActive = computed(
    () =>
      isDashboard.value ||
      isMePortalPage.value ||
      isTenantsPage.value ||
      isAssetTypesPage.value ||
      isAssetManufacturersPage.value ||
      isProjectsPage.value ||
      isIssuesPage.value ||
      isServiceRequestsPage.value ||
      isKnownProblemsPage.value ||
      isIncidentsPage.value ||
      isChangesPage.value ||
      isPostIncidentAnalysisPage.value ||
      isUsersPage.value ||
      isUserGroupsPage.value ||
      isAssetsPage.value ||
      isAssetModelsPage.value ||
      isAssetAssignmentsPage.value ||
      isAssetCirculationsPage.value ||
      isAssetRepairsPage.value ||
      isPersonsPage.value ||
      isIdentitiesPage.value ||
      isSchoolsPage.value ||
      isSchoolYearsPage.value ||
      isSchoolCalendarsPage.value ||
      isSchoolEnrollmentsPage.value ||
      isSchoolEmploymentsPage.value ||
      isSchoolEmploymentAssignmentsPage.value ||
      isLocationsPage.value ||
      isLocationTypesPage.value ||
      Boolean(activePackageNavigationPage.value) ||
      Boolean(activeModuleSupportPage.value),
  )
  
  function menuMatches(label) {
    if (!normalizedMenuFilter.value) {
      return true
    }
  
    return label.toLowerCase().includes(normalizedMenuFilter.value)
  }
  
  function moduleSupportMenuItems(module, icon = ClipboardList) {
    return moduleSupportPages.value
      .filter((page) => page.module === module)
      .map((page) => ({
        type: 'item',
        label: page.label,
        icon,
        active: activeModuleSupportPage.value?.path === page.path,
        path: page.path,
        category: page.category || (page.label.startsWith('My ') ? 'Portal' : 'Management'),
      }))
  }
  
  function groupedPackageNavigationItems(items) {
    const groups = []
  
    items.forEach((item) => {
      const category = item.category || (item.label.startsWith('My ') ? 'Portal' : 'Management')
      let group = groups.find((candidate) => candidate.label === category)
  
      if (!group) {
        group = { label: category, items: [] }
        groups.push(group)
      }
  
      group.items.push(item)
    })
  
    return groups
  }
  
  const packageNavigationPages = computed(() => [
    {
      id: 'assets',
      label: 'Assets',
      icon: Boxes,
      path: '/assets/nav',
      active: isAssetsPage.value ||
        isAssetModelsPage.value ||
        isAssetAssignmentsPage.value ||
        isAssetCirculationsPage.value ||
        isAssetRepairsPage.value ||
        isAssetTypesPage.value ||
        isAssetManufacturersPage.value,
      items: [
        { label: 'Assets', path: '/assets', icon: Boxes, active: isAssetsPage.value, category: 'Assets' },
        { label: 'Models', path: '/asset-models', icon: Layers, active: isAssetModelsPage.value, category: 'Management' },
        { label: 'Manufacturers', path: '/asset-manufacturers', icon: Building2, active: isAssetManufacturersPage.value, category: 'Management' },
        { label: 'Types', path: '/asset-types', icon: Tags, active: isAssetTypesPage.value, category: 'Management' },
        { label: 'Assignments', path: '/asset-assignments', icon: ClipboardList, active: isAssetAssignmentsPage.value, category: 'Management' },
        { label: 'Circulations', path: '/asset-circulations', icon: ArrowRightLeft, active: isAssetCirculationsPage.value, category: 'Management' },
        { label: 'Repairs', path: '/asset-repairs', icon: Wrench, active: isAssetRepairsPage.value, category: 'Management' },
      ],
    },
    {
      id: 'configurations',
      label: 'Configurations',
      icon: Layers,
      path: '/configurations/nav',
      active: Boolean(activeModuleSupportPage.value?.module === 'Configurations'),
      items: moduleSupportMenuItems('Configurations', Layers),
    },
    {
      id: 'locations',
      label: 'Locations',
      icon: MapPin,
      path: '/locations/nav',
      active: isLocationsPage.value || isLocationTypesPage.value,
      items: [
        { label: 'Locations', path: '/locations', icon: MapPin, active: isLocationsPage.value, category: 'Management' },
        { label: 'Types', path: '/location-types', icon: Tags, active: isLocationTypesPage.value, category: 'Management' },
      ],
    },
    {
      id: 'census',
      label: 'Census',
      icon: UserRound,
      path: '/census/nav',
      active: isPersonsPage.value ||
        isIdentitiesPage.value ||
        isSchoolEnrollmentsPage.value ||
        isSchoolEmploymentsPage.value ||
        isSchoolEmploymentAssignmentsPage.value ||
        activeModuleSupportPage.value?.module === 'Census',
      items: [
        { label: 'People', path: '/persons', icon: UserRound, active: isPersonsPage.value, category: 'People' },
        { label: 'Identities', path: '/identities', icon: IdCard, active: isIdentitiesPage.value, category: 'People' },
        { label: 'School Enrollments', path: '/school-enrollments', icon: UserPlus, active: isSchoolEnrollmentsPage.value, category: 'Schools' },
        { label: 'School Employments', path: '/school-employments', icon: UserPlus, active: isSchoolEmploymentsPage.value, category: 'Schools' },
        { label: 'School Employment Assignments', path: '/school-employment-assignments', icon: ClipboardList, active: isSchoolEmploymentAssignmentsPage.value, category: 'Schools' },
        ...moduleSupportMenuItems('Census', IdCard),
      ],
    },
    {
      id: 'schools',
      label: 'Schools',
      icon: BookOpen,
      path: '/schools/nav',
      active: isSchoolsPage.value ||
        isSchoolYearsPage.value ||
        isSchoolCalendarsPage.value ||
        isSchoolEnrollmentsPage.value ||
        isSchoolEmploymentsPage.value ||
        isSchoolEmploymentAssignmentsPage.value ||
        activeModuleSupportPage.value?.module === 'Schools' ||
        activeModuleSupportPage.value?.module === 'Education',
      items: [
        { label: 'Schools', path: '/schools', icon: Building2, active: isSchoolsPage.value, category: 'Structure' },
        { label: 'School Years', path: '/school-years', icon: CalendarDays, active: isSchoolYearsPage.value, category: 'Structure' },
        { label: 'School Calendars', path: '/school-calendars', icon: CalendarDays, active: isSchoolCalendarsPage.value, category: 'Structure' },
        { label: 'School Enrollments', path: '/school-enrollments', icon: UserPlus, active: isSchoolEnrollmentsPage.value, category: 'Census' },
        { label: 'School Employments', path: '/school-employments', icon: UserPlus, active: isSchoolEmploymentsPage.value, category: 'Census' },
        { label: 'School Employment Assignments', path: '/school-employment-assignments', icon: ClipboardList, active: isSchoolEmploymentAssignmentsPage.value, category: 'Census' },
        ...moduleSupportMenuItems('Schools', UserRound),
        ...moduleSupportMenuItems('Education', BookOpen),
      ],
    },
    {
      id: 'projects',
      label: 'Projects',
      icon: Layers,
      path: '/projects/nav',
      active: isProjectsPage.value ||
        isIssuesPage.value ||
        isServiceRequestsPage.value ||
        isKnownProblemsPage.value ||
        isIncidentsPage.value ||
        isChangesPage.value ||
        isPostIncidentAnalysisPage.value ||
        isAssetRepairsPage.value ||
        activeModuleSupportPage.value?.module === 'Projects' ||
        activeModuleSupportPage.value?.module === 'Service',
      items: [
        { label: 'Projects', path: '/projects', icon: Layers, active: isProjectsPage.value, category: 'Management' },
        { label: 'Issues', path: '/issues', icon: ClipboardList, active: isIssuesPage.value, category: 'Issues' },
        { label: 'Service Requests', path: '/service-requests', icon: ClipboardList, active: isServiceRequestsPage.value, category: 'Issues' },
        { label: 'Known Problems', path: '/known-problems', icon: Tags, active: isKnownProblemsPage.value, category: 'Issues' },
        { label: 'Incidents', path: '/incidents', icon: Wrench, active: isIncidentsPage.value, category: 'Issues' },
        { label: 'Changes', path: '/changes', icon: ArrowRightLeft, active: isChangesPage.value, category: 'Issues' },
        { label: 'Post-Incident Analysis', path: '/post-incident-analysis', icon: ClipboardList, active: isPostIncidentAnalysisPage.value, category: 'Issues' },
        { label: 'Repairs', path: '/asset-repairs', icon: Wrench, active: isAssetRepairsPage.value, category: 'Issues' },
        ...moduleSupportMenuItems('Projects', UserRound),
        ...moduleSupportMenuItems('Service', ClipboardList),
      ],
    },
    {
      id: 'system',
      label: 'System',
      icon: Users,
      path: '/system/nav',
      active: isTenantsPage.value ||
        isUsersPage.value ||
        isUserGroupsPage.value ||
        isMePortalPage.value ||
        activeModuleSupportPage.value?.module === 'System',
      items: [
        ...moduleSupportMenuItems('System', UserRound),
        { label: 'Tenants', path: '/tenants', icon: Building2, active: isTenantsPage.value, category: 'System' },
        { label: 'Users', path: '/users', icon: Users, active: isUsersPage.value, category: 'System' },
        { label: 'Groups', path: '/groups', icon: Tags, active: isUserGroupsPage.value, category: 'System' },
      ],
    },
  ])
  
  const activePackageNavigationPage = computed(() =>
    packageNavigationPages.value.find((page) => currentPath.value === page.path),
  )
  const activePackageNavigationSections = computed(() =>
    activePackageNavigationPage.value
      ? groupedPackageNavigationItems(activePackageNavigationPage.value.items)
      : [],
  )
  
  const showDesktopGroupedMenu = computed(
    () => !isMobileViewport.value && hasFinePointer.value && !isCompactViewport.value,
  )
  const groupedMenu = computed(() => {
    const groups = [
      {
        id: 'dashboard',
        label: 'Dashboard',
        icon: LayoutDashboard,
        direct: {
          type: 'item',
          label: 'Dashboard',
          icon: LayoutDashboard,
          active: isDashboard.value,
          path: '/dashboard',
        },
        items: [],
      },
      ...packageNavigationPages.value.map((page) => ({
        id: page.id,
        label: page.label,
        icon: page.icon,
        path: page.path,
        homeActive: currentPath.value === page.path,
        items: page.items.map((item) => ({
          type: 'item',
          label: item.label,
          icon: item.icon || page.icon,
          active: item.active,
          path: item.path,
          category: item.category,
          groupId: page.id,
        })),
      })),
    ]
  
    return groups
      .map((group) => {
        if (group.direct) {
          const visible = menuMatches(group.label) || menuMatches(group.direct.label)
  
          return {
            ...group,
            items: [],
            active: group.direct.active,
            hidden: !visible,
          }
        }
  
        const groupMatches = menuMatches(group.label)
        const visibleItems =
          groupMatches || !normalizedMenuFilter.value
            ? group.items
            : group.items.filter((item) => menuMatches(item.label) || menuMatches(item.path))
  
        return {
          ...group,
          items: visibleItems,
          sections: groupedPackageNavigationItems(visibleItems),
          active: Boolean(group.homeActive) || visibleItems.some((item) => item.active),
          hidden: !groupMatches && visibleItems.length === 0,
        }
      })
      .filter((group) => !group.hidden)
  })
  const flatMenuItems = computed(() =>
    groupedMenu.value.flatMap((group) => {
      if (group.direct) {
        return [{ ...group.direct, group: group.label }]
      }
  
      const groupHome = group.path
        ? [
            {
              type: 'item',
              label: group.label,
              icon: group.icon,
              active: Boolean(group.homeActive),
              path: group.path,
              group: group.label,
            },
          ]
        : []
  
      if (group.path) {
        return groupHome
      }
  
      return group.items
        .filter((item) => item.type === 'item')
        .map((item) => ({ ...item, group: group.label }))
    }),
  )
  
  const issueRouteContext = computed(() => {
    if (isKnownProblemsPage.value) {
      return {
        path: '/known-problems',
        type: 'known_problem',
        title: 'Add known problem',
        buttonLabel: 'Add known problem',
        description: 'Track a recurring or understood issue for service work.',
        fixedType: true,
      }
    }
  
    if (isIncidentsPage.value) {
      return {
        path: '/incidents',
        type: 'incident',
        title: 'Add incident',
        buttonLabel: 'Add incident',
        description: 'Capture an active or recently resolved service incident.',
        fixedType: true,
      }
    }
  
    if (isChangesPage.value) {
      return {
        path: '/changes',
        type: 'change',
        title: 'Add change',
        buttonLabel: 'Add change',
        description: 'Plan or track a service change request.',
        fixedType: true,
      }
    }
  
    if (isPostIncidentAnalysisPage.value) {
      return {
        path: '/post-incident-analysis',
        type: 'post_incident_analysis',
        title: 'Add post-incident analysis',
        buttonLabel: 'Add analysis',
        description: 'Record analysis work following an incident.',
        fixedType: true,
      }
    }
  
    if (isServiceRequestsPage.value) {
      return {
        path: '/service-requests',
        type: 'service_request',
        title: 'Add service request',
        buttonLabel: 'Add service request',
        description: 'Create a service request issue.',
        fixedType: true,
      }
    }
  
    if (isIssuesPage.value) {
      return {
        path: '/issues',
        type: issueForm.issueType,
        title: 'Add issue',
        buttonLabel: 'Add issue',
        description: 'Create an issue for the service workflow.',
        fixedType: false,
      }
    }
  
    return null
  })
  
  const addSheetTitle = computed(() => {
    if (isAssetManufacturersPage.value) return 'Add asset manufacturer'
    if (isAssetTypesPage.value) return 'Add asset type'
    if (isProjectsPage.value) return 'Add project'
    if (issueRouteContext.value) return issueRouteContext.value.title
    if (isTenantsPage.value) return 'Add tenant'
    if (isAssetModelsPage.value) return 'Add asset model'
    if (isAssetsPage.value) return 'Add asset'
    if (isAssetAssignmentsPage.value) return 'Add assignment'
    if (isAssetCirculationsPage.value) return 'Add circulation'
    if (isAssetRepairsPage.value) return 'Add repair'
    if (isLocationsPage.value) return 'Add location'
    if (isLocationTypesPage.value) return 'Add location type'
    if (isPersonsPage.value) return 'Add person'
    if (isIdentitiesPage.value) return 'Add identity'
    if (isSchoolsPage.value) return 'Add school'
    if (isSchoolYearsPage.value) return 'Add school year'
    if (isSchoolCalendarsPage.value) return 'Add school calendar'
    if (isSchoolEnrollmentsPage.value) return 'Add enrollment'
    if (isSchoolEmploymentsPage.value) return 'Add school employment'
    if (isSchoolEmploymentAssignmentsPage.value) return 'Add school employment assignment'
    if (isUserGroupsPage.value) return 'Add group'
    return ''
  })
  
  const activeSheetCount = computed(() => {
    if (isMobileViewport.value) return 0
  
    let count = 0
  
    if (isAddSheetOpen.value && canOpenAddSheet.value) {
      count += 1
    }
  
    return count
  })
  
  const contentSheetOffset = computed(() => {
    if (activeSheetCount.value === 0) return '0px'
  
    const sheetWidth = Math.min(460, Math.max(320, window.innerWidth * 0.34))
    const gap = 14
    return `${activeSheetCount.value * sheetWidth + Math.max(0, activeSheetCount.value - 1) * gap}px`
  })
  
  const addSheetRightOffset = computed(() => {
    return '0px'
  })
  
  const canOpenAddSheet = computed(() => Boolean(addSheetTitle.value))
  
  function menuAriaLabel(label) {
    return sidebarLabelsHidden.value ? label : undefined
  }
  
  function runGroupedMenuItem(item) {
    if (item.action === 'docs') {
      openMenuGroupId.value = ''
      closeShellDrawers()
      openDocs()
      return
    }

    if (item.path) {
      if (item.groupId) {
        openMenuGroupId.value = item.groupId
      }
      closeShellDrawers()
      pushPath(item.path)
    }
  }
  
  function runTopLevelGroup(group) {
    if (group.direct) {
      runGroupedMenuItem(group.direct)
      return
    }
  
    if (group.path) {
      runGroupedMenuItem({
        type: 'item',
        label: group.label,
        icon: group.icon,
        active: Boolean(group.homeActive),
        path: group.path,
        groupId: group.id,
      })
      return
    }
  
    toggleMenuGroup(group)
  }
  
  function toggleMenuGroup(group) {
    openMenuGroupId.value = openMenuGroupId.value === group.id ? '' : group.id
  }
  
  function toggleSidebar() {
    if (isMobileViewport.value) {
      return
    }
  
    isSidebarCollapsed.value = !isSidebarCollapsed.value
    openMenuGroupId.value = ''
  }
  
  function toggleNavDrawer() {
    isNavDrawerOpen.value = !isNavDrawerOpen.value
    if (isNavDrawerOpen.value) {
      isControlsDrawerOpen.value = false
    }
    openMenuGroupId.value = ''
  }
  
  function toggleControlsDrawer() {
    isControlsDrawerOpen.value = !isControlsDrawerOpen.value
    if (isControlsDrawerOpen.value) {
      isNavDrawerOpen.value = false
    }
    openMenuGroupId.value = ''
  }
  
  function closeShellDrawers() {
    isNavDrawerOpen.value = false
    isControlsDrawerOpen.value = false
  }
  
  function openAddSheet() {
    if (!canOpenAddSheet.value) {
      return
    }
  
    isAddSheetOpen.value = true
  }
  
  function closeAddSheet() {
    isAddSheetOpen.value = false
    isAddSheetPinned.value = false
  }
  
  function closeEditSheet() {
    isEditSheetOpen.value = false
    assetModelEditForm.id = ''
    assetModelEditForm.name = ''
    assetModelEditForm.trackingType = 'serialized'
    assetModelEditForm.assetTypeId = ''
    assetModelEditForm.manufacturerId = ''
    assetModelEditForm.endOfSupport = ''
  }
  
  function closeAssetEditSheet() {
    isAssetEditSheetOpen.value = false
    assetEditForm.id = ''
    assetEditForm.modelId = ''
    assetEditForm.projectId = ''
    assetEditForm.name = ''
    assetEditForm.serialNumber = ''
    assetEditForm.quantity = 1
  }
  
  function handleEditSheetOpenChange(open) {
    if (open) {
      isEditSheetOpen.value = true
      return
    }
  
    closeEditSheet()
  }
  
  function requestCloseAddSheet() {
    if (isAddSheetPinned.value) {
      return
    }
  
    closeAddSheet()
  }
  
  function toggleAddSheetPinned() {
    isAddSheetPinned.value = !isAddSheetPinned.value
  }
  
  async function submitAddSheet(action) {
    await action()
  
    if (!isAddSheetPinned.value) {
      closeAddSheet()
    }
  }
  
  function syncViewport() {
    isMobileViewport.value = window.matchMedia('(max-width: 720px)').matches
    hasFinePointer.value = window.matchMedia('(hover: hover) and (pointer: fine)').matches
    isCompactViewport.value = window.matchMedia('(max-width: 1080px)').matches
  
    if (isMobileViewport.value) {
      isSidebarCollapsed.value = false
    } else {
      closeShellDrawers()
    }
  }
  
  function handleWindowKeydown(event) {
    if (event.key === 'Escape') {
      if (isEditSheetOpen.value) {
        closeEditSheet()
      } else if (focusedAssetModel.value) {
        closeAssetModelDetail()
      } else if (isAddSheetOpen.value) {
        requestCloseAddSheet()
      } else if (isNavDrawerOpen.value || isControlsDrawerOpen.value) {
        closeShellDrawers()
      }
    }
  }
  
  function replacePath(path) {
    window.history.replaceState({}, '', path)
    currentPath.value = path
    openMenuGroupId.value = ''
    closeShellDrawers()
    closeAddSheet()
    closeEditSheet()
    closeAssetEditSheet()
    if (!isAssetModelsPath(path)) {
      clearAssetModelFocus()
    }
    if (!isAssetsPath(path)) {
      clearAssetFocus()
    }
    syncObjectFocusFromPath()
  }
  
  function pushPath(path) {
    window.history.pushState({}, '', path)
    currentPath.value = path
    openMenuGroupId.value = ''
    closeShellDrawers()
    closeAddSheet()
    closeEditSheet()
    closeAssetEditSheet()
    if (!isAssetModelsPath(path)) {
      clearAssetModelFocus()
    }
    if (!isAssetsPath(path)) {
      clearAssetFocus()
    }
    syncObjectFocusFromPath()
  }
  
  function syncPath() {
    currentPath.value = window.location.pathname
    openMenuGroupId.value = ''
    closeShellDrawers()
    closeAddSheet()
    closeEditSheet()
    closeAssetEditSheet()
    if (!isAssetModelsPage.value) {
      clearAssetModelFocus()
    }
    if (!isAssetsPage.value) {
      clearAssetFocus()
    }
    syncObjectFocusFromPath()
  }
  
  function redirectToDocs() {
    window.location.replace(DOCS_URL)
  }
  
  function openDocs() {
    closeShellDrawers()
    window.location.href = DOCS_URL
  }
  
  function redirectFromRoot() {
    if (currentPath.value !== '/') return
  
    if (currentUser.value) {
      replacePath('/dashboard')
      return
    }
  
    if (IS_LOCAL_DEV) {
      replacePath('/signin')
      return
    }
  
    redirectToDocs()
  }
  
  function setMessage(value) {
    if (!value) return
  
    const lc = value.toLowerCase()
  
    if (
      /(incorrect|invalid|failed|not exist|cannot|required|expired|unauthorized|error|conflict)/.test(
        lc,
      )
    ) {
      toast.error(value)
    } else if (/(warning|caution|threshold|review)/.test(lc)) {
      toast.warning(value)
    } else if (/(success|created|updated|deleted|saved)/.test(lc)) {
      toast.success(value)
    } else {
      toast(value)
    }
  }
  
  function clearSessionState() {
    token.value = ''
    currentUser.value = null
    tenants.value = []
    tenantScopeOptions.value = []
    selectedTenantFilter.value = ''
    selectedProjectFilter.value = ''
    selectedSchoolFilter.value = ''
    selectedSchoolYearFilter.value = ''
    selectedSchoolCalendarFilter.value = ''
    users.value = []
    userGroups.value = []
    projects.value = []
    issues.value = []
    configurationItems.value = []
    contacts.value = []
    issueTypes.value = []
    issueStatuses.value = []
    issuePriorities.value = []
    issueWorkflows.value = []
    issueWorkflowStatuses.value = []
    issueWorkflowTransitions.value = []
    issueLinkTypes.value = []
    issueFields.value = []
    issueScreens.value = []
    issueScreenFields.value = []
    schoolGradeLevels.value = []
    employmentAssignmentTypes.value = []
    currentUserSessions.value = []
    currentUserPreferences.value = null
    currentUserGroups.value = []
    assets.value = []
    assetModels.value = []
    assetManufacturers.value = []
    assetTypes.value = []
    assetAssignments.value = []
    assetCirculations.value = []
    assetRepairs.value = []
    persons.value = []
    identities.value = []
    schools.value = []
    schoolYears.value = []
    schoolCalendars.value = []
    schoolEnrollments.value = []
    schoolEmployments.value = []
    schoolEmploymentAssignments.value = []
    locationTypes.value = []
    locations.value = []
    assetModelForm.assetTypeId = ''
    assetModelForm.manufacturerId = ''
    assetModelForm.endOfSupport = ''
    assetTypeForm.name = ''
    assetTypeForm.endOfSupportLabel = ''
    assetManufacturerForm.name = ''
    userGroupForm.name = ''
  }
  
  function handleAuthFailure(detail, { suppressMessage = false } = {}) {
    clearSessionState()
  
    if (!suppressMessage) {
      if (/expired|invalid|signed out|unauthorized|not authenticated/i.test(detail || '')) {
        setMessage('Session expired. Please sign in again.')
      } else {
        setMessage(detail || 'Session expired. Please sign in again.')
      }
    }
  
    if (protectedRouteActive.value) {
      replacePath('/signin')
    }
  }
  
  const request = createHttpClient({
    onUnauthorized: handleAuthFailure,
  })
  
  function authHeaders() {
    if (!token.value) {
      return {}
    }
  
    return {
      Authorization: `Bearer ${token.value}`,
    }
  }
  
  function scopedAuthHeaders({ includeTenantFilter = true } = {}) {
    const headers = {
      ...authHeaders(),
    }
  
    if (includeTenantFilter && selectedTenantFilter.value) {
      headers['X-Tenant-Filter'] = selectedTenantFilter.value
    }
  
    return headers
  }
  
  const api = createApiSuite(request, {
    authHeaders,
    scopedAuthHeaders,
  })
  
  const tenantFilterOptions = computed(() => {
    return tenantScopeOptions.value.map((tenant) => ({
      value: tenant.id,
      label: tenant.name,
    }))
  })
  
  const selectedTenantFilterLabel = computed(() => {
    return tenantFilterOptions.value.find((option) => option.value === selectedTenantFilter.value)?.label || 'Tenant scope'
  })
  
  function contextRecordKey(record, fallback = '') {
    return (
      record?.key ||
      record?.code ||
      record?.slug ||
      record?.short_key ||
      record?.shortName ||
      record?.name ||
      fallback
    )
  }
  
  const selectedTenantRecord = computed(() =>
    tenantScopeOptions.value.find((tenant) => tenant.id === selectedTenantFilter.value) ||
    tenants.value.find((tenant) => tenant.id === selectedTenantFilter.value) ||
    null,
  )
  
  const selectedTenantFilterDisplay = computed(() =>
    selectedTenantRecord.value?.name || selectedTenantFilterLabel.value,
  )
  
  const projectFilterOptions = computed(() =>
    projects.value.map((project) => ({
      value: project.id,
      label: project.name,
    })),
  )
  
  const selectedProjectFilterLabel = computed(() => {
    return projectFilterOptions.value.find((option) => option.value === selectedProjectFilter.value)?.label || 'Project'
  })
  
  const selectedProjectRecord = computed(() =>
    projects.value.find((project) => project.id === selectedProjectFilter.value) || null,
  )
  
  const selectedProjectFilterDisplay = computed(() =>
    selectedProjectFilter.value
      ? selectedProjectRecord.value?.name || selectedProjectFilterLabel.value
      : 'Project',
  )
  
  const schoolFilterOptions = computed(() =>
    schools.value.map((school) => ({
      value: school.id,
      label: school.name,
    })),
  )
  
  const selectedSchoolFilterLabel = computed(() => {
    return schoolFilterOptions.value.find((option) => option.value === selectedSchoolFilter.value)?.label || 'School'
  })
  
  const selectedSchoolRecord = computed(() =>
    schools.value.find((school) => school.id === selectedSchoolFilter.value) || null,
  )
  
  const selectedSchoolFilterKey = computed(() =>
    selectedSchoolFilter.value
      ? contextRecordKey(selectedSchoolRecord.value, selectedSchoolFilterLabel.value)
      : 'School',
  )
  
  const schoolYearFilterOptions = computed(() =>
    schoolYears.value.map((schoolYear) => ({
      value: schoolYear.id,
      label: schoolYear.name,
    })),
  )
  
  const selectedSchoolYearFilterLabel = computed(() => {
    return schoolYearFilterOptions.value.find((option) => option.value === selectedSchoolYearFilter.value)?.label || 'School year'
  })
  
  const selectedSchoolYearRecord = computed(() =>
    schoolYears.value.find((schoolYear) => schoolYear.id === selectedSchoolYearFilter.value) || null,
  )
  
  const selectedSchoolYearFilterKey = computed(() =>
    selectedSchoolYearFilter.value
      ? contextRecordKey(selectedSchoolYearRecord.value, selectedSchoolYearFilterLabel.value)
      : 'Year',
  )
  
  const schoolCalendarFilterOptions = computed(() =>
    schoolCalendars.value.map((schoolCalendar) => ({
      value: schoolCalendar.id,
      label: schoolCalendar.name,
    })),
  )
  
  const selectedSchoolCalendarFilterLabel = computed(() => {
    return (
      schoolCalendarFilterOptions.value.find((option) => option.value === selectedSchoolCalendarFilter.value)?.label ||
      'Calendar'
    )
  })
  
  const selectedSchoolCalendarRecord = computed(() =>
    schoolCalendars.value.find((schoolCalendar) => schoolCalendar.id === selectedSchoolCalendarFilter.value) || null,
  )
  
  const selectedSchoolCalendarFilterKey = computed(() =>
    selectedSchoolCalendarFilter.value
      ? contextRecordKey(selectedSchoolCalendarRecord.value, selectedSchoolCalendarFilterLabel.value)
      : 'Calendar',
  )
  
  const contextSummary = computed(() => {
    const values = [
      selectedTenantFilterLabel.value,
      selectedProjectFilter.value ? selectedProjectFilterLabel.value : '',
      selectedSchoolFilter.value ? selectedSchoolFilterLabel.value : '',
    ].filter(Boolean)
  
    return values.length > 0 ? values.join(' / ') : 'Choose scope'
  })
  
  const tenantContextSections = computed(() => [
    {
      id: 'tenants',
      label: 'Tenant',
      options: tenantFilterOptions.value,
      selectedValue: selectedTenantFilter.value,
      selectedLabel: selectedTenantFilterLabel.value,
      onSelect: handleTenantFilterChange,
    },
  ])
  
  const projectContextSections = computed(() => [
    {
      id: 'projects',
      label: 'Project',
      options: projectFilterOptions.value,
      selectedValue: selectedProjectFilter.value,
      selectedLabel: selectedProjectFilterLabel.value,
      onSelect: handleProjectFilterChange,
    },
  ])
  
  const schoolContextSections = computed(() => [
    {
      id: 'schools',
      label: 'School',
      options: schoolFilterOptions.value,
      selectedValue: selectedSchoolFilter.value,
      selectedLabel: selectedSchoolFilterLabel.value,
      onSelect: handleSchoolFilterChange,
    },
  ])
  
  const schoolYearContextSections = computed(() => [
    {
      id: 'school-years',
      label: 'School Year',
      options: schoolYearFilterOptions.value,
      selectedValue: selectedSchoolYearFilter.value,
      selectedLabel: selectedSchoolYearFilterLabel.value,
      onSelect: handleSchoolYearFilterChange,
    },
  ])
  
  const schoolCalendarContextSections = computed(() => [
    {
      id: 'school-calendars',
      label: 'Calendar',
      options: schoolCalendarFilterOptions.value,
      selectedValue: selectedSchoolCalendarFilter.value,
      selectedLabel: selectedSchoolCalendarFilterLabel.value,
      onSelect: handleSchoolCalendarFilterChange,
    },
  ])
  
  const contextMenuGroups = computed(() => [
    {
      id: 'tenant',
      label: 'Tenant Context',
      shortLabel: 'Tenant',
      tone: 'tenant',
      currentLabel: selectedTenantFilterLabel.value,
      currentDisplay: selectedTenantFilterDisplay.value,
      isSelected: Boolean(selectedTenantFilter.value),
      sections: tenantContextSections.value,
    },
    {
      id: 'project',
      label: 'Project Context',
      shortLabel: 'Project',
      tone: 'project',
      currentLabel: selectedProjectFilter.value ? selectedProjectFilterLabel.value : 'No project selected',
      currentDisplay: selectedProjectFilterDisplay.value,
      isSelected: Boolean(selectedProjectFilter.value),
      sections: projectContextSections.value,
    },
    {
      id: 'school',
      label: 'School Context',
      shortLabel: 'School',
      tone: 'school',
      currentLabel: selectedSchoolFilter.value ? selectedSchoolFilterLabel.value : 'No school selected',
      currentDisplay: selectedSchoolFilterKey.value,
      isSelected: Boolean(selectedSchoolFilter.value),
      sections: schoolContextSections.value,
    },
    {
      id: 'school-year',
      label: 'School Year Context',
      shortLabel: 'School Year',
      tone: 'school-year',
      currentLabel: selectedSchoolYearFilter.value ? selectedSchoolYearFilterLabel.value : 'No school year selected',
      currentDisplay: selectedSchoolYearFilterKey.value,
      isSelected: Boolean(selectedSchoolYearFilter.value),
      sections: schoolYearContextSections.value,
    },
    {
      id: 'school-calendar',
      label: 'School Calendar Context',
      shortLabel: 'School Calendar',
      tone: 'school-calendar',
      currentLabel: selectedSchoolCalendarFilter.value ? selectedSchoolCalendarFilterLabel.value : 'No calendar selected',
      currentDisplay: selectedSchoolCalendarFilterKey.value,
      isSelected: Boolean(selectedSchoolCalendarFilter.value),
      sections: schoolCalendarContextSections.value,
    },
  ])
  
  const topBarContextMenus = computed(() => [
    {
      ...contextMenuGroups.value.find((group) => group.id === 'school-calendar'),
      icon: CalendarDays,
    },
    {
      ...contextMenuGroups.value.find((group) => group.id === 'school-year'),
      icon: CalendarRange,
    },
    {
      ...contextMenuGroups.value.find((group) => group.id === 'school'),
      icon: Building2,
    },
    {
      ...contextMenuGroups.value.find((group) => group.id === 'project'),
      icon: Layers,
    },
    {
      ...contextMenuGroups.value.find((group) => group.id === 'tenant'),
      icon: Building2,
    },
  ])
  
  const mePortalContextCards = computed(() => [
    {
      id: 'tenant',
      label: 'Current tenant',
      value: selectedTenantFilterLabel.value,
      displayLabel: selectedTenantFilterDisplay.value,
      path: '/tenants',
    },
    {
      id: 'project',
      label: 'Current project',
      value: selectedProjectFilter.value ? selectedProjectFilterLabel.value : 'Not selected',
      displayLabel: selectedProjectFilterDisplay.value,
      path: '/projects',
    },
    {
      id: 'school',
      label: 'Current school',
      value: selectedSchoolFilter.value ? selectedSchoolFilterLabel.value : 'Not selected',
      displayLabel: selectedSchoolFilterKey.value,
      path: '/schools',
    },
    {
      id: 'school-year',
      label: 'Current school year',
      value: selectedSchoolYearFilter.value ? selectedSchoolYearFilterLabel.value : 'Not selected',
      displayLabel: selectedSchoolYearFilterKey.value,
      path: '/school-years',
    },
    {
      id: 'calendar',
      label: 'Current calendar',
      value: selectedSchoolCalendarFilter.value ? selectedSchoolCalendarFilterLabel.value : 'Not selected',
      displayLabel: selectedSchoolCalendarFilterKey.value,
      path: '/school-calendars',
    },
  ])
  
  const mePortalEndpointCards = computed(() => [
    { path: '/me', method: 'GET', label: 'Profile', count: currentUser.value ? 1 : 0 },
    { path: '/me/preferences', method: 'GET/PATCH', label: 'Preferences', count: currentUserPreferences.value ? 1 : 0 },
    { path: '/me/sessions', method: 'GET/DELETE', label: 'Sessions', count: currentUserSessions.value.length },
    { path: '/me/tenants', method: 'GET', label: 'Tenants', count: tenantScopeOptions.value.length },
    { path: '/me/current-tenant', method: 'GET/POST', label: 'Current tenant', count: selectedTenantFilter.value ? 1 : 0 },
    { path: '/me/projects', method: 'GET', label: 'Projects', count: projects.value.length },
    { path: '/me/current-project', method: 'GET/POST', label: 'Current project', count: selectedProjectFilter.value ? 1 : 0 },
    { path: '/me/groups', method: 'GET', label: 'Groups', count: currentUserGroups.value.length },
    { path: '/me/issues', method: 'GET', label: 'Issues', count: issues.value.length },
    { path: '/me/schools', method: 'GET', label: 'Schools', count: schools.value.length },
    { path: '/me/current-school', method: 'GET/POST', label: 'Current school', count: selectedSchoolFilter.value ? 1 : 0 },
    { path: '/me/school-years', method: 'GET', label: 'School years', count: schoolYears.value.length },
    { path: '/me/current-school-year', method: 'GET/POST', label: 'Current school year', count: selectedSchoolYearFilter.value ? 1 : 0 },
    { path: '/me/school-calendars', method: 'GET', label: 'Calendars', count: schoolCalendars.value.length },
    {
      path: '/me/current-school-calendar',
      method: 'GET/POST',
      label: 'Current calendar',
      count: selectedSchoolCalendarFilter.value ? 1 : 0,
    },
    { path: '/me/signout', method: 'POST', label: 'Sign out', count: 1 },
  ])
  
  const mePortalCollections = computed(() => [
    {
      id: 'tenants',
      label: 'Tenants',
      path: '/tenants',
      records: tenantScopeOptions.value,
      empty: 'No tenant access.',
    },
    {
      id: 'projects',
      label: 'Projects',
      path: '/projects',
      records: projects.value,
      empty: 'No projects available.',
    },
    {
      id: 'groups',
      label: 'Groups',
      path: '/groups',
      records: currentUserGroups.value,
      empty: 'No group memberships.',
    },
    {
      id: 'issues',
      label: 'Issues',
      path: '/issues',
      records: issues.value,
      empty: 'No issues in the current project.',
    },
  ])
  
  function portalRecordTitle(record) {
    return record?.name || record?.title || record?.username || record?.key || record?.id || 'Untitled'
  }
  
  function portalRecordMeta(record) {
    if (!record) return ''
    if (record.key) return record.key
    if (record.status) return formatFieldName(record.status)
    if (record.email) return record.email
    if (record.created_at) return formatDate(record.created_at)
    return record.id || ''
  }
  
  function assetModelName(modelId) {
    return assetModels.value.find((assetModel) => assetModel.id === modelId)?.name || modelId
  }
  
  function assetModelById(modelId) {
    return assetModels.value.find((assetModel) => assetModel.id === modelId) || null
  }
  
  function assetManufacturerName(manufacturerId) {
    return assetManufacturers.value.find((manufacturer) => manufacturer.id === manufacturerId)?.name || manufacturerId
  }
  
  const focusedAssetManufacturer = computed(() => focusedObject(assetManufacturers.value, '/asset-manufacturers'))
  const focusedAssetManufacturerModels = computed(() => {
    if (!focusedAssetManufacturer.value) return []
    return assetModels.value.filter((model) => model.manufacturer_id === focusedAssetManufacturer.value.id)
  })
  
  const focusedAssetModelAssets = computed(() => {
    if (!focusedAssetModel.value) return []
    return assets.value.filter((asset) => asset.model_id === focusedAssetModel.value.id)
  })
  
  function syncObjectFocusFromPath() {
    if (isAssetsPage.value) {
      const { assetId } = assetsRoute.value
      focusedAsset.value = assetId ? assets.value.find((asset) => asset.id === assetId) || null : null
    }
  
    if (!isAssetModelsPage.value) return
  
    const { modelId } = assetModelsRoute.value
    if (!modelId) {
      focusedAssetModel.value = null
      return
    }
  
    const model = assetModels.value.find((assetModel) => assetModel.id === modelId)
    if (!model) {
      focusedAssetModel.value = null
      return
    }
  
    focusedAssetModel.value = model
  }
  
  function openAssetModelDetail(model) {
    pushPath(`/asset-models/${model.id}`)
  }
  
  function navigateToAssetModel(model) {
    pushPath(`/asset-models/${model.id}`)
  }
  
  function clearAssetModelFocus() {
    focusedAssetModel.value = null
  }
  
  function closeAssetModelDetail() {
    pushPath('/asset-models')
  }
  
  function openAssetModelRelatedAssetDetail(asset) {
    pushPath(`/assets/${asset.id}`)
  }
  
  function openAssetDetail(asset) {
    pushPath(`/assets/${asset.id}`)
  }
  
  function clearAssetFocus() {
    focusedAsset.value = null
  }
  
  function closeAssetDetail() {
    pushPath('/assets')
  }
  
  function focusedObject(records, basePath) {
    const { objectId } = optionalObjectRouteParts(basePath)
    if (!objectId) return null
  
    return records.find((record) => record.id === objectId) || null
  }
  
  function openObjectDetail(basePath, record) {
    if (!record?.id) return
  
    pushPath(`${basePath}/${record.id}`)
  }
  
  function closeObjectDetail(basePath) {
    pushPath(basePath)
  }
  
  function startEditingUser(user) {
    if (!user?.id) return
  
    userEditForm.id = user.id
    userEditForm.username = user.username || ''
    userEditForm.email = user.email || ''
    userEditForm.personId = user.person_id || ''
    userEditForm.password = ''
    pushPath(`/users/${user.id}/edit`)
  }
  
  function startCreatingUser() {
    userEditForm.id = ''
    userEditForm.username = ''
    userEditForm.email = ''
    userEditForm.personId = ''
    userEditForm.password = ''
    pushPath('/users/create')
  }
  
  function syncUserEditFormFromRoute() {
    if (isUserDetailCreating.value) {
      if (!userEditForm.id && !userEditForm.username && !userEditForm.email && !userEditForm.personId && !userEditForm.password) return
  
      userEditForm.id = ''
      userEditForm.username = ''
      userEditForm.email = ''
      userEditForm.personId = ''
      userEditForm.password = ''
      return
    }
    if (!isUserDetailEditing.value) return
    const user = focusedObject(users.value, '/users')
    if (!user || userEditForm.id === user.id) return
  
    userEditForm.id = user.id
    userEditForm.username = user.username || ''
    userEditForm.email = user.email || ''
    userEditForm.personId = user.person_id || ''
    userEditForm.password = ''
  }
  
  function cancelEditingUser() {
    if (isUserDetailCreating.value) {
      pushPath('/users')
      return
    }
    if (userEditForm.id) {
      pushPath(`/users/${userEditForm.id}`)
      return
    }
  
    pushPath('/users')
  }
  
  function canManageAsset(asset) {
    if (!currentUser.value || !selectedTenantFilter.value) {
      return false
    }
  
    return asset.tenant_id === activeWriteTenantId()
  }
  
  function activeWriteTenantId() {
    if (!currentUser.value) return ''
    if (!selectedTenantFilter.value) {
      return ''
    }
  
    return selectedTenantFilter.value
  }
  
  function canManageAssetManufacturer(manufacturer) {
    if (!currentUser.value || !selectedTenantFilter.value) {
      return false
    }
  
    return manufacturer.tenant_id === activeWriteTenantId()
  }
  
  function canManageAssetModel(assetModel) {
    if (!currentUser.value || !selectedTenantFilter.value) {
      return false
    }
  
    return assetModel.tenant_id === activeWriteTenantId()
  }
  
  function assetTypeName(assetTypeId) {
    return assetTypes.value.find((assetType) => assetType.id === assetTypeId)?.name || assetTypeId
  }
  
  function assetTypeEndOfSupportLabel(assetTypeId) {
    return assetTypes.value.find((assetType) => assetType.id === assetTypeId)?.end_of_support_label || ''
  }
  
  function assetModelEndOfSupportLabel(assetModel) {
    return assetTypeEndOfSupportLabel(assetModel.asset_type_id) || 'End of support'
  }
  
  function assetModelEndOfSupportValue(assetModel) {
    return assetModel.end_of_support || '-'
  }
  
  function assetCardEndOfSupportLabel(modelId) {
    const assetModel = assetModelById(modelId)
    if (!assetModel) return 'End of support'
  
    return assetTypeEndOfSupportLabel(assetModel.asset_type_id) || 'End of support'
  }
  
  function assetCardEndOfSupportValue(modelId) {
    const assetModel = assetModelById(modelId)
    if (!assetModel) return 'Not set'
  
    return assetModel.end_of_support || 'Not set'
  }
  
  function selectedAssetEditModelIsCountable() {
    return assetModelById(assetEditForm.modelId)?.tracking_type === 'countable'
  }
  
  function assetName(assetId) {
    return assets.value.find((asset) => asset.id === assetId)?.name || assetId
  }
  
  function userName(userId) {
    return users.value.find((user) => user.id === userId)?.username || userId
  }
  
  function userGroupName(userGroupId) {
    return userGroups.value.find((userGroup) => userGroup.id === userGroupId)?.name || userGroupId
  }
  
  function personName(personId) {
    return personId || ''
  }
  
  function schoolName(schoolId) {
    return schools.value.find((school) => school.id === schoolId)?.name || schoolId
  }
  
  function schoolYearName(schoolYearId) {
    return schoolYears.value.find((schoolYear) => schoolYear.id === schoolYearId)?.name || schoolYearId
  }
  
  function schoolCalendarName(schoolCalendarId) {
    return (
      schoolCalendars.value.find((schoolCalendar) => schoolCalendar.id === schoolCalendarId)?.name ||
      schoolCalendarId
    )
  }
  
  function locationTypeName(typeId) {
    return locationTypes.value.find((locationType) => locationType.id === typeId)?.name || typeId
  }
  
  function locationName(locationId) {
    return locations.value.find((location) => location.id === locationId)?.name || locationId
  }
  
  function projectName(projectId) {
    return projects.value.find((project) => project.id === projectId)?.name || projectId
  }
  
  function tenantName(tenantId) {
    return tenants.value.find((tenant) => tenant.id === tenantId)?.name || tenantId
  }
  
  function storeSession(data) {
    token.value = data.access_token
    currentUser.value = data.user
    replacePath('/dashboard')
  }
  
  async function loadCurrentUser() {
    try {
      currentUser.value = await api.me.read()
      await loadTenantScopeOptions()
      await loadTenants()
      await loadAssetTypes()
      await loadAssetManufacturers()
      await loadUsers()
      await loadUserGroups()
      await loadScopeFilterOptions()
      await loadIssues()
      await loadApiSuiteCollections()
      await loadAssetModels()
      await loadAssets()
      await loadAssetAssignments()
      await loadAssetCirculations()
      await loadAssetRepairs()
      await loadPersons()
      await loadIdentities()
      await loadSchoolEnrollments()
      await loadSchoolEmployments()
      await loadSchoolEmploymentAssignments()
      await loadLocationTypes()
      await loadLocations()
  
      if (isSignInPage.value) {
        replacePath('/dashboard')
      }
    } catch (error) {
      if (error.message !== 'Not authenticated.') {
        setMessage(error.message)
      }
    } finally {
      hasCheckedSession.value = true
    }
  }
  
  async function loadTenantScopeOptions() {
    if (!currentUser.value) return
  
    const currentTenant = await api.me.currentTenant()
    const data = await api.me.tenants()
  
    tenantScopeOptions.value = data || []
  
    const tenantIds = new Set(tenantScopeOptions.value.map((tenant) => tenant.id))
  
    if (!selectedTenantFilter.value) {
      if (tenantIds.has(currentTenant.id)) {
        selectedTenantFilter.value = currentTenant.id
      } else if (tenantScopeOptions.value.length > 0) {
        selectedTenantFilter.value = tenantScopeOptions.value[0].id
      }
    }
  
    if (selectedTenantFilter.value && !tenantIds.has(selectedTenantFilter.value)) {
      selectedTenantFilter.value = ''
    }
  }
  
  async function readOptionalCurrent(loader) {
    try {
      return await loader()
    } catch (error) {
      if (/not found/i.test(error.message || '')) return null
      throw error
    }
  }
  
  async function loadProjectFilterOptions() {
    if (!currentUser.value) return
  
    projects.value = await api.me.projects()
    const currentProject = await readOptionalCurrent(api.me.currentProject)
    const projectIds = new Set(projects.value.map((project) => project.id))
  
    selectedProjectFilter.value = currentProject?.id && projectIds.has(currentProject.id)
      ? currentProject.id
      : projects.value[0]?.id || ''
    if (!issueForm.projectId) {
      issueForm.projectId = selectedProjectFilter.value
    }
    if (!assetForm.projectId) {
      assetForm.projectId = selectedProjectFilter.value
    }
  }
  
  async function loadSchoolFilterOptions() {
    if (!currentUser.value) return
  
    schools.value = await api.me.schools()
    const currentSchool = await readOptionalCurrent(api.me.currentSchool)
    const schoolIds = new Set(schools.value.map((school) => school.id))
  
    selectedSchoolFilter.value = currentSchool?.id && schoolIds.has(currentSchool.id)
      ? currentSchool.id
      : schools.value[0]?.id || ''
    if (!schoolCalendarForm.schoolId) {
      schoolCalendarForm.schoolId = selectedSchoolFilter.value
    }
    if (!schoolEmploymentAssignmentForm.schoolId) {
      schoolEmploymentAssignmentForm.schoolId = selectedSchoolFilter.value
    }
  }
  
  async function loadSchoolYearFilterOptions() {
    if (!currentUser.value) return
  
    schoolYears.value = await api.me.schoolYears()
    const currentSchoolYear = await readOptionalCurrent(api.me.currentSchoolYear)
    const schoolYearIds = new Set(schoolYears.value.map((schoolYear) => schoolYear.id))
  
    selectedSchoolYearFilter.value = currentSchoolYear?.id && schoolYearIds.has(currentSchoolYear.id)
      ? currentSchoolYear.id
      : schoolYears.value[0]?.id || ''
    if (!schoolCalendarForm.calendarId) {
      schoolCalendarForm.calendarId = selectedSchoolYearFilter.value
    }
  }
  
  async function loadSchoolCalendarFilterOptions() {
    if (!currentUser.value) return
  
    schoolCalendars.value = await api.me.schoolCalendars()
    const currentSchoolCalendar = await readOptionalCurrent(api.me.currentSchoolCalendar)
    const schoolCalendarIds = new Set(schoolCalendars.value.map((schoolCalendar) => schoolCalendar.id))
  
    selectedSchoolCalendarFilter.value =
      currentSchoolCalendar?.id && schoolCalendarIds.has(currentSchoolCalendar.id)
        ? currentSchoolCalendar.id
        : schoolCalendars.value[0]?.id || ''
    if (!schoolEnrollmentForm.calendarId || !schoolCalendarIds.has(schoolEnrollmentForm.calendarId)) {
      schoolEnrollmentForm.calendarId = selectedSchoolCalendarFilter.value
    }
  }
  
  async function loadScopeFilterOptions() {
    await loadProjectFilterOptions()
    await loadSchoolFilterOptions()
    await loadSchoolYearFilterOptions()
    await loadSchoolCalendarFilterOptions()
  }
  
  async function handleTenantFilterChange(nextTenantFilter = selectedTenantFilter.value) {
    if (!currentUser.value) return
  
    selectedTenantFilter.value = nextTenantFilter
  
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.setCurrentTenant({ tenant_id: nextTenantFilter })
      await loadTenants()
      await loadScopeFilterOptions()
      await loadAssetTypes()
      await loadAssetManufacturers()
      await loadUsers()
      await loadUserGroups()
      await loadIssues()
      await loadApiSuiteCollections()
      await loadAssetModels()
      await loadAssets()
      await loadAssetAssignments()
      await loadAssetCirculations()
      await loadAssetRepairs()
      await loadPersons()
      await loadIdentities()
      await loadSchoolEnrollments()
      await loadSchoolEmployments()
      await loadSchoolEmploymentAssignments()
      await loadLocationTypes()
      await loadLocations()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function handleProjectFilterChange(nextProjectFilter = selectedProjectFilter.value) {
    if (!currentUser.value || !nextProjectFilter) return
  
    selectedProjectFilter.value = nextProjectFilter
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.setCurrentProject({ project_id: nextProjectFilter })
      issueForm.projectId = nextProjectFilter
      assetForm.projectId = nextProjectFilter
      await loadIssues()
      await loadApiSuiteCollections()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function handleSchoolFilterChange(nextSchoolFilter = selectedSchoolFilter.value) {
    if (!currentUser.value || !nextSchoolFilter) return
  
    selectedSchoolFilter.value = nextSchoolFilter
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.setCurrentSchool({ school_id: nextSchoolFilter })
      schoolCalendarForm.schoolId = nextSchoolFilter
      schoolEmploymentAssignmentForm.schoolId = nextSchoolFilter
      await loadSchoolCalendarFilterOptions()
      await loadSchoolEnrollments()
      await loadSchoolEmploymentAssignments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function handleSchoolYearFilterChange(nextSchoolYearFilter = selectedSchoolYearFilter.value) {
    if (!currentUser.value || !nextSchoolYearFilter) return
  
    selectedSchoolYearFilter.value = nextSchoolYearFilter
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.setCurrentSchoolYear({ school_year_id: nextSchoolYearFilter })
      schoolCalendarForm.calendarId = nextSchoolYearFilter
      await loadSchoolCalendarFilterOptions()
      await loadSchoolEnrollments()
      await loadSchoolEmploymentAssignments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function handleSchoolCalendarFilterChange(nextSchoolCalendarFilter = selectedSchoolCalendarFilter.value) {
    if (!currentUser.value || !nextSchoolCalendarFilter) return
  
    selectedSchoolCalendarFilter.value = nextSchoolCalendarFilter
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.setCurrentSchoolCalendar({ school_calendar_id: nextSchoolCalendarFilter })
      schoolEnrollmentForm.calendarId = nextSchoolCalendarFilter
      await loadSchoolEnrollments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function loadUsers() {
    if (!currentUser.value) return
  
    users.value = await api.system.users.list()
  }
  
  async function updateUser() {
    if (!userEditForm.id) return
  
    isLoading.value = true
    setMessage('')
  
    try {
      const body = {
        username: userEditForm.username.trim() || undefined,
        email: userEditForm.email.trim() || undefined,
        person_id: userEditForm.personId.trim() || null,
        password: userEditForm.password || undefined,
      }
      const updatedUser = await api.system.users.update(userEditForm.id, body)
  
      users.value = users.value.map((user) => (user.id === updatedUser.id ? updatedUser : user))
      if (currentUser.value?.id === updatedUser.id) {
        currentUser.value = {
          ...currentUser.value,
          username: updatedUser.username,
          email: updatedUser.email,
          person_id: updatedUser.person_id,
        }
      }
      userEditForm.password = ''
      setMessage('User updated.')
      pushPath(`/users/${updatedUser.id}`)
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createUser() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdUser = await api.system.users.create({
        username: userEditForm.username.trim(),
        email: userEditForm.email.trim(),
        password: userEditForm.password,
        person_id: userEditForm.personId.trim() || null,
      })
  
      users.value = [createdUser, ...users.value]
      userEditForm.password = ''
      setMessage('User created.')
      pushPath(`/users/${createdUser.id}`)
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function loadUserGroups() {
    if (!currentUser.value) return
  
    userGroups.value = await api.system.groups.list()
  }
  
  async function loadProjects() {
    if (!currentUser.value) return
  
    projects.value = await api.me.projects()
  }
  
  async function loadIssues() {
    if (!currentUser.value) return
  
    issues.value = selectedProjectFilter.value ? await api.me.issues() : await api.issues.list()
  }
  
  async function loadApiSuiteCollections() {
    if (!currentUser.value) return
  
    const [
      nextConfigurationItems,
      nextContacts,
      nextIssueTypes,
      nextIssueStatuses,
      nextIssuePriorities,
      nextIssueWorkflows,
      nextIssueWorkflowStatuses,
      nextIssueWorkflowTransitions,
      nextIssueLinkTypes,
      nextIssueFields,
      nextIssueScreens,
      nextIssueScreenFields,
      nextSchoolGradeLevels,
      nextEmploymentAssignmentTypes,
      nextCurrentUserSessions,
      nextCurrentUserPreferences,
      nextCurrentUserGroups,
    ] = await Promise.all([
      api.configurationItems.list(),
      api.contacts.list(),
      api.issueTypes.list(),
      api.issueStatuses.list(),
      api.issuePriorities.list(),
      api.issueWorkflows.list(),
      api.issueWorkflowStatuses.list(),
      api.issueWorkflowTransitions.list(),
      api.issueLinkTypes.list(),
      api.issueFields.list(),
      api.issueScreens.list(),
      api.issueScreenFields.list(),
      api.schoolGradeLevels.list(),
      api.employmentAssignmentTypes.list(),
      api.me.sessions(),
      api.me.preferences(),
      api.me.groups(),
    ])
  
    configurationItems.value = nextConfigurationItems
    contacts.value = nextContacts
    issueTypes.value = nextIssueTypes
    issueStatuses.value = nextIssueStatuses
    issuePriorities.value = nextIssuePriorities
    issueWorkflows.value = nextIssueWorkflows
    issueWorkflowStatuses.value = nextIssueWorkflowStatuses
    issueWorkflowTransitions.value = nextIssueWorkflowTransitions
    issueLinkTypes.value = nextIssueLinkTypes
    issueFields.value = nextIssueFields
    issueScreens.value = nextIssueScreens
    issueScreenFields.value = nextIssueScreenFields
    schoolGradeLevels.value = nextSchoolGradeLevels
    employmentAssignmentTypes.value = nextEmploymentAssignmentTypes
    currentUserSessions.value = nextCurrentUserSessions
    currentUserPreferences.value = nextCurrentUserPreferences
    currentUserGroups.value = nextCurrentUserGroups
  }
  
  async function deleteCurrentUserSession(sessionId) {
    if (!sessionId) return
  
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.deleteSession(sessionId)
      currentUserSessions.value = await api.me.sessions()
      setMessage('Session deleted.')
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function loadAssetManufacturers() {
    if (!currentUser.value) return
  
    assetManufacturers.value = await api.assetManufacturers.list()
  
    if (
      assetModelForm.manufacturerId &&
      !assetManufacturers.value.some((manufacturer) => manufacturer.id === assetModelForm.manufacturerId)
    ) {
      assetModelForm.manufacturerId = ''
    }
  
    if (!assetModelForm.manufacturerId && assetManufacturers.value.length > 0) {
      assetModelForm.manufacturerId = assetManufacturers.value[0].id
    }
  }
  
  async function loadAssetTypes() {
    if (!currentUser.value) return
  
    assetTypes.value = await api.assetTypes.list()
  
    if (!assetModelForm.assetTypeId && assetTypes.value.length > 0) {
      assetModelForm.assetTypeId = assetTypes.value[0].id
    }
  }
  
  async function loadTenants() {
    if (!currentUser.value) return
  
    tenants.value = await api.system.tenants.list()
  }
  
  async function loadAssets() {
    if (!currentUser.value) return
  
    assets.value = await api.assets.list()
  
    if (!assetAssignmentForm.assetId && assets.value.length > 0) {
      assetAssignmentForm.assetId = assets.value[0].id
    }
  
    if (!assetCirculationForm.assetId && assets.value.length > 0) {
      assetCirculationForm.assetId = assets.value[0].id
    }
  
    if (!assetRepairForm.assetId && assets.value.length > 0) {
      assetRepairForm.assetId = assets.value[0].id
    }
  
    syncObjectFocusFromPath()
  }
  
  async function loadAssetModels() {
    if (!currentUser.value) return
  
    assetModels.value = await api.assetModels.list()
  
    if (!assetForm.modelId && assetModels.value.length > 0) {
      assetForm.modelId = assetModels.value[0].id
    }
  
    if (!assetModelForm.assetTypeId && assetTypes.value.length > 0) {
      assetModelForm.assetTypeId = assetTypes.value[0].id
    }
  
    if (!assetModelForm.manufacturerId && assetManufacturers.value.length > 0) {
      assetModelForm.manufacturerId = assetManufacturers.value[0].id
    }
  
    syncObjectFocusFromPath()
  }
  
  async function loadPersons() {
    if (!currentUser.value) return
  
    persons.value = await api.persons.list()
  
    if (!identityForm.personId && persons.value.length > 0) {
      identityForm.personId = persons.value[0].id
    }
  
    if (!schoolEnrollmentForm.personId && persons.value.length > 0) {
      schoolEnrollmentForm.personId = persons.value[0].id
    }
  
    if (!schoolEmploymentForm.personId && persons.value.length > 0) {
      schoolEmploymentForm.personId = persons.value[0].id
    }
  
    if (!schoolEmploymentAssignmentForm.personId && persons.value.length > 0) {
      schoolEmploymentAssignmentForm.personId = persons.value[0].id
    }
  
    if (!assetAssignmentForm.personId && persons.value.length > 0) {
      assetAssignmentForm.personId = persons.value[0].id
    }
  
    if (!assetCirculationForm.personId && persons.value.length > 0) {
      assetCirculationForm.personId = persons.value[0].id
    }
  }
  
  async function loadIdentities() {
    if (!currentUser.value) return
  
    identities.value = await api.identities.list()
  }
  
  async function loadSchools() {
    if (!currentUser.value) return
  
    schools.value = await api.schools.list()
  
    if (!schoolCalendarForm.schoolId && schools.value.length > 0) {
      schoolCalendarForm.schoolId = schools.value[0].id
    }
  
    if (!schoolEmploymentAssignmentForm.schoolId && schools.value.length > 0) {
      schoolEmploymentAssignmentForm.schoolId = schools.value[0].id
    }
  }
  
  async function loadSchoolYears() {
    if (!currentUser.value) return
  
    schoolYears.value = await api.schoolYears.list()
  
    if (!schoolCalendarForm.calendarId && schoolYears.value.length > 0) {
      schoolCalendarForm.calendarId = schoolYears.value[0].id
    }
  }
  
  async function loadSchoolCalendars() {
    if (!currentUser.value) return
  
    schoolCalendars.value = await api.schoolCalendars.list()
  
    if (!schoolEnrollmentForm.calendarId && schoolCalendars.value.length > 0) {
      schoolEnrollmentForm.calendarId = schoolCalendars.value[0].id
    }
  }
  
  async function loadSchoolEnrollments() {
    if (!currentUser.value) return
  
    if (selectedSchoolCalendarFilter.value) {
      schoolEnrollments.value = await api.schoolCalendars.enrollments(selectedSchoolCalendarFilter.value)
      return
    }
    if (selectedSchoolFilter.value) {
      schoolEnrollments.value = await api.schools.enrollments(selectedSchoolFilter.value)
      return
    }
    if (selectedSchoolYearFilter.value) {
      schoolEnrollments.value = await api.schoolYears.enrollments(selectedSchoolYearFilter.value)
      return
    }
  
    schoolEnrollments.value = await api.schoolEnrollments.list()
  }
  
  async function loadSchoolEmployments() {
    if (!currentUser.value) return
  
    schoolEmployments.value = await api.schoolEmployments.list()
  }
  
  async function loadSchoolEmploymentAssignments() {
    if (!currentUser.value) return
  
    if (selectedSchoolCalendarFilter.value) {
      schoolEmploymentAssignments.value = await api.schoolCalendars.employmentAssignments(selectedSchoolCalendarFilter.value)
      return
    }
    if (selectedSchoolFilter.value) {
      schoolEmploymentAssignments.value = await api.schools.employmentAssignments(selectedSchoolFilter.value)
      return
    }
  
    schoolEmploymentAssignments.value = await api.schoolEmploymentAssignments.list()
  }
  
  async function loadLocationTypes() {
    if (!currentUser.value) return
  
    locationTypes.value = await api.locationTypes.list()
  
    if (!locationForm.typeId && locationTypes.value.length > 0) {
      locationForm.typeId = locationTypes.value[0].id
    }
  }
  
  async function loadLocations() {
    if (!currentUser.value) return
  
    locations.value = await api.locations.list()
  
    if (!assetAssignmentForm.locationId && locations.value.length > 0) {
      assetAssignmentForm.locationId = locations.value[0].id
    }
  
    if (!assetCirculationForm.locationId && locations.value.length > 0) {
      assetCirculationForm.locationId = locations.value[0].id
    }
  }
  
  async function loadAssetAssignments() {
    if (!currentUser.value) return
  
    assetAssignments.value = await api.assetAssignments.list()
  }
  
  async function loadAssetCirculations() {
    if (!currentUser.value) return
  
    assetCirculations.value = await api.assetCirculations.list()
  }
  
  async function loadAssetRepairs() {
    if (!currentUser.value) return
  
    assetRepairs.value = await api.assetRepairs.list()
  }
  
  async function signIn() {
    isLoading.value = true
    setMessage('')
  
    try {
      const formData = new URLSearchParams()
      formData.set('username', signInForm.identifier)
      formData.set('password', signInForm.password)
  
      const data = await api.me.signin(formData)
  
      storeSession(data)
      signInForm.password = ''
      await loadTenantScopeOptions()
      await loadTenants()
      await loadUsers()
      await loadAssetTypes()
      await loadAssetManufacturers()
      await loadScopeFilterOptions()
      await loadIssues()
      await loadApiSuiteCollections()
      await loadAssetModels()
      await loadAssets()
      await loadUserGroups()
      await loadAssetAssignments()
      await loadAssetCirculations()
      await loadAssetRepairs()
      await loadPersons()
      await loadIdentities()
      await loadSchoolEnrollments()
      await loadSchoolEmployments()
      await loadSchoolEmploymentAssignments()
      await loadLocationTypes()
      await loadLocations()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function signUp() {
    isLoading.value = true
    setMessage('')
  
    try {
      const data = await api.me.signup(signUpForm)
  
      storeSession(data)
      signUpForm.password = ''
      await loadTenantScopeOptions()
      await loadTenants()
      await loadAssetTypes()
      await loadAssetManufacturers()
      await loadUsers()
      await loadUserGroups()
      await loadScopeFilterOptions()
      await loadIssues()
      await loadApiSuiteCollections()
      await loadAssetModels()
      await loadAssets()
      await loadAssetAssignments()
      await loadAssetCirculations()
      await loadAssetRepairs()
      await loadPersons()
      await loadIdentities()
      await loadSchoolEnrollments()
      await loadSchoolEmployments()
      await loadSchoolEmploymentAssignments()
      await loadLocationTypes()
      await loadLocations()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function signOut() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.me.signout()
    } catch (error) {
      setMessage(error.message)
    } finally {
      clearSessionState()
      isLoading.value = false
      redirectToDocs()
    }
  }
  
  async function createTenant() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.system.tenants.create(
        {
          name: tenantForm.name,
        },
        { scoped: false },
      )
  
      tenantForm.name = ''
      await loadCurrentUser()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  function canManageTenantRecord(tenant) {
    if (!currentUser.value || !selectedTenantFilter.value) {
      return false
    }
  
    return tenant.id === activeWriteTenantId()
  }
  
  async function updateTenant(tenant) {
    if (!tenant || !canManageTenantRecord(tenant)) {
      setMessage('Select a specific tenant filter for the tenant you want to edit.')
      return
    }
  
    const nextName = window.prompt('Tenant name', tenant.name)
    if (nextName === null) return
    const trimmedName = nextName.trim()
    if (!trimmedName) {
      setMessage('Tenant name is required.')
      return
    }
  
    isLoading.value = true
    setMessage('')
  
    try {
      const updatedTenant = await api.system.tenants.update(tenant.id, { name: trimmedName })
  
      tenants.value = tenants.value.map((item) => (item.id === updatedTenant.id ? updatedTenant : item))
      await loadTenantScopeOptions()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function deleteTenant(tenant) {
    if (!tenant || !canManageTenantRecord(tenant)) {
      setMessage('Select a specific tenant filter for the tenant you want to delete.')
      return
    }
  
    if (!window.confirm(`Delete ${tenant.name}?`)) {
      return
    }
  
    isLoading.value = true
    setMessage('')
  
    try {
      await api.system.tenants.delete(tenant.id)
  
      await loadCurrentUser()
      if (isTenantsPage.value) {
        pushPath('/tenants')
      }
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAsset() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.assets.create({
        model_id: assetForm.modelId,
        project_id: assetForm.projectId || null,
        name: assetForm.name,
        serial_number: selectedAssetModelIsCountable.value ? null : assetForm.serialNumber,
        quantity: selectedAssetModelIsCountable.value ? Number(assetForm.quantity) : 1,
      })
  
      assetForm.name = ''
      assetForm.serialNumber = ''
      assetForm.quantity = 1
      assetForm.projectId = selectedProjectFilter.value
      await loadAssets()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  function startEditingAsset(asset) {
    if (!canManageAsset(asset)) {
      setMessage('You can only edit assets owned by your tenant.')
      return
    }
  
    assetEditForm.id = asset.id
    assetEditForm.modelId = asset.model_id
    assetEditForm.projectId = asset.project_id || ''
    assetEditForm.name = asset.name
    assetEditForm.serialNumber = asset.serial_number || ''
    assetEditForm.quantity = asset.quantity
    isAssetEditSheetOpen.value = true
  }
  
  async function updateAsset() {
    if (!assetEditForm.id) return
  
    isLoading.value = true
    setMessage('')
  
    try {
      const updatedAsset = await api.assets.update(assetEditForm.id, {
        model_id: assetEditForm.modelId,
        project_id: assetEditForm.projectId || null,
        name: assetEditForm.name,
        serial_number: selectedAssetEditModelIsCountable() ? null : assetEditForm.serialNumber,
        quantity: selectedAssetEditModelIsCountable() ? Number(assetEditForm.quantity) : 1,
      })
  
      await loadAssets()
      if (focusedAsset.value?.id === updatedAsset.id) {
        focusedAsset.value = assets.value.find((asset) => asset.id === updatedAsset.id) || updatedAsset
      }
      closeAssetEditSheet()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetModel() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdAssetModel = await api.assetModels.create({
        name: assetModelForm.name,
        tracking_type: assetModelForm.trackingType,
        asset_type_id: assetModelForm.assetTypeId,
        manufacturer_id: assetModelForm.manufacturerId,
        end_of_support: assetModelForm.endOfSupport || null,
      })
  
      assetModelForm.name = ''
      assetModelForm.trackingType = 'serialized'
      assetModelForm.endOfSupport = ''
      await loadAssetModels()
      assetForm.modelId = createdAssetModel.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  function startEditingAssetModel(assetModel) {
    if (!canManageAssetModel(assetModel)) {
      setMessage('You can only edit asset models owned by your tenant.')
      return
    }
  
    assetModelEditForm.id = assetModel.id
    assetModelEditForm.name = assetModel.name
    assetModelEditForm.trackingType = assetModel.tracking_type
    assetModelEditForm.assetTypeId = assetModel.asset_type_id
    assetModelEditForm.manufacturerId = assetModel.manufacturer_id
    assetModelEditForm.endOfSupport = assetModel.end_of_support || ''
    isEditSheetOpen.value = true
  }
  
  async function updateAssetModel() {
    if (!assetModelEditForm.id) return
  
    isLoading.value = true
    setMessage('')
  
    try {
      const updatedAssetModel = await api.assetModels.update(assetModelEditForm.id, {
        name: assetModelEditForm.name,
        tracking_type: assetModelEditForm.trackingType,
        asset_type_id: assetModelEditForm.assetTypeId,
        manufacturer_id: assetModelEditForm.manufacturerId,
        end_of_support: assetModelEditForm.endOfSupport || null,
      })
  
      await loadAssetModels()
      if (focusedAssetModel.value?.id === updatedAssetModel.id) {
        focusedAssetModel.value = assetModels.value.find((assetModel) => assetModel.id === updatedAssetModel.id) || updatedAssetModel
      }
      closeEditSheet()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetManufacturer() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdAssetManufacturer = await api.assetManufacturers.create({ name: assetManufacturerForm.name })
  
      assetManufacturerForm.name = ''
      await loadAssetManufacturers()
      assetModelForm.manufacturerId = createdAssetManufacturer.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function deleteAssetManufacturer(manufacturerId) {
    const manufacturer = assetManufacturers.value.find((item) => item.id === manufacturerId)
    if (!manufacturer || !canManageAssetManufacturer(manufacturer)) {
      setMessage('You can only delete manufacturers owned by your tenant.')
      return
    }
  
    const manufacturerName = assetManufacturers.value.find((manufacturer) => manufacturer.id === manufacturerId)?.name || 'this manufacturer'
    if (!window.confirm(`Delete ${manufacturerName}?`)) {
      return
    }
  
    isLoading.value = true
    setMessage('')
  
    try {
      await api.assetManufacturers.delete(manufacturerId)
  
      await loadAssetManufacturers()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createProject() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdProject = await api.projects.create({
        name: projectForm.name,
        description: projectForm.description || null,
      })
  
      projectForm.name = ''
      projectForm.description = ''
      await api.me.setCurrentProject({ project_id: createdProject.id })
      await loadProjectFilterOptions()
      issueForm.projectId = createdProject.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetType() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdAssetType = await api.assetTypes.create({
        name: assetTypeForm.name,
        end_of_support_label: assetTypeForm.endOfSupportLabel || null,
      })
  
      assetTypeForm.name = ''
      assetTypeForm.endOfSupportLabel = ''
      await loadAssetTypes()
      assetModelForm.assetTypeId = createdAssetType.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetAssignment() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.assetAssignments.create({
        asset_id: assetAssignmentForm.assetId,
        person_id: assetAssignmentForm.ownerType === 'person' ? assetAssignmentForm.personId : null,
        location_id:
          assetAssignmentForm.ownerType === 'location' ? assetAssignmentForm.locationId : null,
        start_date: assetAssignmentForm.startDate,
        end_date: assetAssignmentForm.endDate || null,
      })
  
      assetAssignmentForm.endDate = ''
      await loadAssetAssignments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetCirculation() {
    isLoading.value = true
    setMessage('')
  
    try {
      const requiresPerson = ['issued_to_person', 'returned_from_person'].includes(
        assetCirculationForm.circulationType,
      )
      const requiresLocation = [
        'moved_to_location',
        'received_at_location',
        'location_confirmation',
      ].includes(assetCirculationForm.circulationType)
  
      await api.assetCirculations.create({
        asset_id: assetCirculationForm.assetId,
        circulation_type: assetCirculationForm.circulationType,
        person_id: requiresPerson ? assetCirculationForm.personId : null,
        location_id: requiresLocation ? assetCirculationForm.locationId : null,
        occurred_at: assetCirculationForm.occurredAt || null,
        notes: assetCirculationForm.notes || null,
      })
  
      assetCirculationForm.occurredAt = ''
      assetCirculationForm.notes = ''
      await loadAssetCirculations()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createAssetRepair() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.assetRepairs.create({
        asset_id: assetRepairForm.assetId,
        title: assetRepairForm.title,
        description: assetRepairForm.description || null,
        location_id: assetRepairForm.locationId || null,
        status: assetRepairForm.status,
        priority: assetRepairForm.priority,
        reported_at: assetRepairForm.reportedAt || null,
        resolved_at: assetRepairForm.resolvedAt || null,
      })
  
      assetRepairForm.title = ''
      assetRepairForm.description = ''
      assetRepairForm.locationId = ''
      assetRepairForm.status = 'open'
      assetRepairForm.priority = 'normal'
      assetRepairForm.reportedAt = ''
      assetRepairForm.resolvedAt = ''
      await loadAssetRepairs()
      await loadIssues()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createIssue() {
    isLoading.value = true
    setMessage('')
  
    try {
      const context = issueRouteContext.value
      if (!context) return
  
      await api.issues.create({
        project_id: issueForm.projectId || null,
        issue_type: context.type,
        title: issueForm.title,
        description: issueForm.description || null,
        status: issueForm.status,
        priority: issueForm.priority,
        opened_at: issueForm.openedAt || null,
        closed_at: issueForm.closedAt || null,
      })
  
      issueForm.title = ''
      issueForm.description = ''
      issueForm.projectId = ''
      issueForm.status = 'open'
      issueForm.priority = 'normal'
      issueForm.openedAt = ''
      issueForm.closedAt = ''
      if (!context.fixedType) {
        issueForm.issueType = 'service_request'
      }
      await loadIssues()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createPerson() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdPerson = await api.persons.create({})
  
      await loadPersons()
      identityForm.personId = createdPerson.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createIdentity() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.persons.createIdentity(identityForm.personId, {
        last_name: identityForm.lastName,
        first_name: identityForm.firstName,
        middle_name: identityForm.middleName || null,
      })
  
      identityForm.lastName = ''
      identityForm.firstName = ''
      identityForm.middleName = ''
      await loadIdentities()
      await loadPersons()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchool() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdSchool = await api.schools.create({
        name: schoolForm.name,
        key: schoolForm.key.trim() || undefined,
      })
  
      schoolForm.name = ''
      schoolForm.key = ''
      await api.me.setCurrentSchool({ school_id: createdSchool.id })
      await loadSchoolFilterOptions()
      await loadSchoolCalendarFilterOptions()
      schoolCalendarForm.schoolId = createdSchool.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchoolYear() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdSchoolYear = await api.schoolYears.create({
        name: schoolYearForm.name,
        key: schoolYearForm.key.trim() || undefined,
        start: schoolYearForm.start,
        end: schoolYearForm.end,
      })
  
      schoolYearForm.name = ''
      schoolYearForm.key = ''
      schoolYearForm.start = ''
      schoolYearForm.end = ''
      await api.me.setCurrentSchoolYear({ school_year_id: createdSchoolYear.id })
      await loadSchoolYearFilterOptions()
      await loadSchoolCalendarFilterOptions()
      schoolCalendarForm.calendarId = createdSchoolYear.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchoolCalendar() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdSchoolCalendar = await api.schoolCalendars.create({
        school_id: schoolCalendarForm.schoolId,
        calendar_id: schoolCalendarForm.calendarId,
        name: schoolCalendarForm.name,
        key: schoolCalendarForm.key.trim() || undefined,
      })
  
      schoolCalendarForm.name = ''
      schoolCalendarForm.key = ''
      await api.me.setCurrentSchoolCalendar({ school_calendar_id: createdSchoolCalendar.id })
      await loadSchoolCalendarFilterOptions()
      schoolEnrollmentForm.calendarId = createdSchoolCalendar.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchoolEnrollment() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.schoolEnrollments.create({
        person_id: schoolEnrollmentForm.personId,
        calendar_id: schoolEnrollmentForm.calendarId,
      })
  
      await loadSchoolEnrollments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchoolEmployment() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.schoolEmployments.create({
        person_id: schoolEmploymentForm.personId,
        start_date: schoolEmploymentForm.startDate,
        end_date: schoolEmploymentForm.endDate || null,
      })
  
      schoolEmploymentForm.startDate = ''
      schoolEmploymentForm.endDate = ''
      await loadSchoolEmployments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createSchoolEmploymentAssignment() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.schoolEmploymentAssignments.create({
        person_id: schoolEmploymentAssignmentForm.personId,
        school_id: schoolEmploymentAssignmentForm.schoolId,
        start_date: schoolEmploymentAssignmentForm.startDate,
        end_date: schoolEmploymentAssignmentForm.endDate || null,
      })
  
      schoolEmploymentAssignmentForm.startDate = ''
      schoolEmploymentAssignmentForm.endDate = ''
      await loadSchoolEmploymentAssignments()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createLocationType() {
    isLoading.value = true
    setMessage('')
  
    try {
      const createdLocationType = await api.locationTypes.create({ name: locationTypeForm.name })
  
      locationTypeForm.name = ''
      await loadLocationTypes()
      locationForm.typeId = createdLocationType.id
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createUserGroup() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.system.groups.create({ name: userGroupForm.name })
  
      userGroupForm.name = ''
      await loadUserGroups()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  async function createLocation() {
    isLoading.value = true
    setMessage('')
  
    try {
      await api.locations.create({
        parent_id: locationForm.parentId || null,
        name: locationForm.name,
        type_id: locationForm.typeId,
      })
  
      locationForm.parentId = ''
      locationForm.name = ''
      await loadLocations()
    } catch (error) {
      setMessage(error.message)
    } finally {
      isLoading.value = false
    }
  }
  
  const objectCollectionViews = computed(() => buildObjectCollectionViews({
    records: {
      assetTypes: assetTypes.value,
      assetManufacturers: assetManufacturers.value,
      assetAssignments: assetAssignments.value,
      assetCirculations: assetCirculations.value,
      assetRepairs: assetRepairs.value,
      projects: projects.value,
      issues: issues.value,
      locations: locations.value,
      locationTypes: locationTypes.value,
      persons: persons.value,
      identities: identities.value,
      schools: schools.value,
      schoolYears: schoolYears.value,
      schoolCalendars: schoolCalendars.value,
      schoolEnrollments: schoolEnrollments.value,
      schoolEmployments: schoolEmployments.value,
      schoolEmploymentAssignments: schoolEmploymentAssignments.value,
      tenants: tenants.value,
      users: users.value,
      userGroups: userGroups.value,
    },
    names: {
      assetName,
      locationName,
      personName,
      locationTypeName,
      schoolName,
      schoolYearName,
      schoolCalendarName,
      projectName,
      tenantName,
      userName,
      userGroupName,
    },
    canManageAssetManufacturer,
  }))
  
  function genericRecordTitle(record) {
    return record.name || record.title || record.username || record.email || record.id
  }
  
  function genericRecordMeta(record) {
    if (record.created_at) return formatDate(record.created_at)
    if (record.status) return formatFieldName(record.status)
    if (record.type) return formatFieldName(record.type)
    if (record.id) return record.id
    return ''
  }
  
  function genericRecordFields(record) {
    return Object.entries(record)
      .filter(([key]) => key !== 'id')
      .slice(0, 8)
      .map(([key, value]) => ({
        label: formatFieldName(key),
        value: Array.isArray(value) ? value.join(', ') : value,
      }))
  }
  
  const activeModuleSupportView = computed(() => {
    const page = activeModuleSupportPage.value
    if (!page) return null
  
    return {
      ariaLabel: page.title,
      title: page.title,
      eyebrow: page.module,
      detailEyebrow: page.title.replace(/s$/, ''),
      records: page.records,
      emptyMessage: `No ${page.title.toLowerCase()} yet.`,
      showAdd: false,
      recordTitle: genericRecordTitle,
      recordMeta: genericRecordMeta,
      recordFields: genericRecordFields,
      detailFields: genericRecordFields,
    }
  })
  
  const assetTypesView = computed(() => objectCollectionViews.value.assetTypesView)
  const assetManufacturersView = computed(() => objectCollectionViews.value.assetManufacturersView)
  const assetAssignmentsView = computed(() => objectCollectionViews.value.assetAssignmentsView)
  const assetCirculationsView = computed(() => objectCollectionViews.value.assetCirculationsView)
  const assetRepairsView = computed(() => objectCollectionViews.value.assetRepairsView)
  const projectsView = computed(() => objectCollectionViews.value.projectsView)
  const issuesView = computed(() => objectCollectionViews.value.issuesView)
  const serviceRequestsView = computed(() => objectCollectionViews.value.serviceRequestsView)
  const knownProblemsView = computed(() => objectCollectionViews.value.knownProblemsView)
  const incidentsView = computed(() => objectCollectionViews.value.incidentsView)
  const changesView = computed(() => objectCollectionViews.value.changesView)
  const postIncidentAnalysisView = computed(() => objectCollectionViews.value.postIncidentAnalysisView)
  const activeIssueView = computed(() => {
    if (isServiceRequestsPage.value) return serviceRequestsView.value
    if (isKnownProblemsPage.value) return knownProblemsView.value
    if (isIncidentsPage.value) return incidentsView.value
    if (isChangesPage.value) return changesView.value
    if (isPostIncidentAnalysisPage.value) return postIncidentAnalysisView.value
    return issuesView.value
  })
  const locationsView = computed(() => objectCollectionViews.value.locationsView)
  const locationTypesView = computed(() => objectCollectionViews.value.locationTypesView)
  const personsView = computed(() => objectCollectionViews.value.personsView)
  const identitiesView = computed(() => objectCollectionViews.value.identitiesView)
  const schoolsView = computed(() => objectCollectionViews.value.schoolsView)
  const schoolYearsView = computed(() => objectCollectionViews.value.schoolYearsView)
  const schoolCalendarsView = computed(() => objectCollectionViews.value.schoolCalendarsView)
  const schoolEnrollmentsView = computed(() => objectCollectionViews.value.schoolEnrollmentsView)
  const schoolEmploymentsView = computed(() => objectCollectionViews.value.schoolEmploymentsView)
  const schoolEmploymentAssignmentsView = computed(() => objectCollectionViews.value.schoolEmploymentAssignmentsView)
  const tenantsView = computed(() => objectCollectionViews.value.tenantsView)
  const usersView = computed(() => objectCollectionViews.value.usersView)
  const userGroupsView = computed(() => objectCollectionViews.value.userGroupsView)
  
  const dashboardStats = computed(() => ({
    cards: [
      {
        eyebrow: 'Assets module',
        title: assets.value.length,
        description: 'Tracked assets with names and serial numbers.',
      },
      {
        eyebrow: 'Assets module',
        title: assetModels.value.length,
        description: 'Asset models available for tracked assets.',
      },
      {
        eyebrow: 'System module',
        title: users.value.length,
        description: 'Registered accounts available from the user management page.',
      },
      {
        eyebrow: 'System module',
        title: userGroups.value.length,
        description: 'Reusable groups available from the groups page.',
      },
      {
        eyebrow: 'Platform',
        title: tenants.value.length,
        description: 'Tenant boundaries available to this user session.',
      },
      {
        eyebrow: 'Assets module',
        title: assetAssignments.value.length,
        description: 'Asset ownership assignments with date ranges.',
      },
      {
        eyebrow: 'Assets module',
        title: assetCirculations.value.length,
        description: 'Circulation records tracked across assets.',
      },
      {
        eyebrow: 'Projects module',
        title: projects.value.length,
        description: 'Projects organizing issue work.',
      },
      {
        eyebrow: 'Service module',
        title: issues.value.length,
        description: 'Issues tracked across service workflows.',
      },
      {
        eyebrow: 'Service module',
        title: assetRepairs.value.length,
        description: 'Repair requests tied to tracked assets.',
      },
      {
        eyebrow: 'Locations module',
        title: locations.value.length,
        description: 'Locations organized by parent and type.',
      },
      {
        eyebrow: 'Locations module',
        title: locationTypes.value.length,
        description: 'Reusable location type records.',
      },
      {
        eyebrow: 'Census module',
        title: persons.value.length,
        description: 'People records with current identity pointers.',
      },
      {
        eyebrow: 'Census module',
        title: identities.value.length,
        description: 'Name records connected to people.',
      },
      {
        eyebrow: 'Education module',
        title: schools.value.length,
        description: 'Schools available for education-specific census records.',
      },
      {
        eyebrow: 'Education module',
        title: schoolYears.value.length,
        description: 'School years with start and end dates.',
      },
      {
        eyebrow: 'Education module',
        title: schoolCalendars.value.length,
        description: 'School calendars connected to schools and years.',
      },
      {
        eyebrow: 'Education module',
        title: schoolEnrollments.value.length,
        description: 'Person enrollments in school calendars.',
      },
      {
        eyebrow: 'Platform',
        title: 'Connected',
        description: 'Authentication and records are served by the backend API.',
      },
      {
        eyebrow: 'Platform',
        title: 'Ready',
        description: 'Project documentation is available from the docs route.',
      },
    ],
  }))
  
  watch([currentPath, assetModels, assets], () => {
    syncObjectFocusFromPath()
  })
  
  watch([currentPath, users], () => {
    syncUserEditFormFromRoute()
  })
  
  onMounted(async () => {
    window.addEventListener('popstate', syncPath)
    window.addEventListener('resize', syncViewport)
    window.addEventListener('keydown', handleWindowKeydown)
    colorSchemeQuery.addEventListener('change', syncSystemTheme)
    syncViewport()
    await loadCurrentUser()
    redirectFromRoot()
  })
  
  onUnmounted(() => {
    window.removeEventListener('popstate', syncPath)
    window.removeEventListener('resize', syncViewport)
    window.removeEventListener('keydown', handleWindowKeydown)
    colorSchemeQuery.removeEventListener('change', syncSystemTheme)
  })

  return {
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
    signIn,
    signUp,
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
  }
}
