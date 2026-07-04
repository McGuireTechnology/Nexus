<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { toast } from 'vue-sonner'
import { Sonner } from '@/components/ui/sonner'
import {
  BookOpen,
  Boxes,
  ClipboardList,
  IdCard,
  Layers,
  LayoutDashboard,
  LogOut,
  MapPin,
  Tags,
  ArrowRightLeft,
  Building2,
  CalendarDays,
  CalendarRange,
  ChevronRight,
  PanelLeftClose,
  PanelLeftOpen,
  PanelRightClose,
  Pencil,
  Plus,
  RefreshCw,
  Search,
  Trash2,
  UserPlus,
  UserRound,
  Users,
  Wrench,
} from '@lucide/vue'
import AuthPanel from '@/components/AuthPanel.vue'
import ObjectCollectionView from '@/components/ObjectCollectionView.vue'
import { useSplitPanel } from '@/application/useSplitPanel'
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
import { DatePicker } from '@/components/ui/date-picker'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
} from '@/components/ui/sheet'

const authMode = ref('signin')
const token = ref('')
const currentUser = ref(null)
const tenants = ref([])
const tenantScopeOptions = ref([])
const selectedTenantFilter = ref('')
const selectedProjectFilter = ref('')
const selectedSchoolFilter = ref('')
const selectedSchoolYearFilter = ref('')
const selectedSchoolCalendarFilter = ref('')
const users = ref([])
const userGroups = ref([])
const projects = ref([])
const issues = ref([])
const configurationItems = ref([])
const contacts = ref([])
const issueTypes = ref([])
const issueStatuses = ref([])
const issuePriorities = ref([])
const issueWorkflows = ref([])
const issueWorkflowStatuses = ref([])
const issueWorkflowTransitions = ref([])
const issueLinkTypes = ref([])
const issueFields = ref([])
const issueScreens = ref([])
const issueScreenFields = ref([])
const schoolGradeLevels = ref([])
const employmentAssignmentTypes = ref([])
const currentUserSessions = ref([])
const currentUserPreferences = ref(null)
const currentUserGroups = ref([])
const assets = ref([])
const assetModels = ref([])
const assetManufacturers = ref([])
const assetAssignments = ref([])
const assetTypes = ref([])
const assetCirculations = ref([])
const assetRepairs = ref([])
const persons = ref([])
const identities = ref([])
const schools = ref([])
const schoolYears = ref([])
const schoolCalendars = ref([])
const schoolEnrollments = ref([])
const schoolEmployments = ref([])
const schoolEmploymentAssignments = ref([])
const locationTypes = ref([])
const locations = ref([])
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

const signInForm = reactive({
  identifier: '',
  password: '',
})

const signUpForm = reactive({
  username: '',
  email: '',
  password: '',
})

const tenantForm = reactive({
  name: '',
  key: '',
})

const assetForm = reactive({
  modelId: '',
  name: '',
  serialNumber: '',
  quantity: 1,
})

const assetEditForm = reactive({
  id: '',
  modelId: '',
  name: '',
  serialNumber: '',
  quantity: 1,
})

const assetModelForm = reactive({
  name: '',
  trackingType: 'serialized',
  assetTypeId: '',
  manufacturerId: '',
  endOfSupport: '',
})

const assetModelEditForm = reactive({
  id: '',
  name: '',
  trackingType: 'serialized',
  assetTypeId: '',
  manufacturerId: '',
  endOfSupport: '',
})

const assetManufacturerForm = reactive({
  name: '',
})

const assetTypeForm = reactive({
  name: '',
  endOfSupportLabel: '',
})

const projectForm = reactive({
  name: '',
  key: '',
  description: '',
})

const assetAssignmentForm = reactive({
  assetId: '',
  ownerType: 'location',
  personId: '',
  locationId: '',
  startDate: new Date().toISOString().slice(0, 10),
  endDate: '',
})

const assetCirculationForm = reactive({
  assetId: '',
  circulationType: 'moved_to_location',
  personId: '',
  locationId: '',
  occurredAt: '',
  notes: '',
})

const assetRepairForm = reactive({
  assetId: '',
  title: '',
  description: '',
  locationId: '',
  priority: 'normal',
  status: 'open',
  reportedAt: '',
  resolvedAt: '',
})

const issueForm = reactive({
  projectId: '',
  issueType: 'service_request',
  title: '',
  description: '',
  priority: 'normal',
  status: 'open',
  openedAt: '',
  closedAt: '',
})

const identityForm = reactive({
  personId: '',
  lastName: '',
  firstName: '',
  middleName: '',
})

const locationTypeForm = reactive({
  name: '',
})

const locationForm = reactive({
  parentId: '',
  name: '',
  typeId: '',
})

const schoolForm = reactive({
  name: '',
  key: '',
})

const schoolYearForm = reactive({
  name: '',
  key: '',
  start: '',
  end: '',
})

const schoolCalendarForm = reactive({
  schoolId: '',
  calendarId: '',
  name: '',
  key: '',
})

const schoolEnrollmentForm = reactive({
  personId: '',
  calendarId: '',
})

const schoolEmploymentForm = reactive({
  personId: '',
  startDate: '',
  endDate: '',
})

const schoolEmploymentAssignmentForm = reactive({
  personId: '',
  schoolId: '',
  startDate: '',
  endDate: '',
})

const userGroupForm = reactive({
  name: '',
})

const userEditForm = reactive({
  id: '',
  username: '',
  email: '',
  personId: '',
  password: '',
})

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
    openMenuGroupId.value = ''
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

const selectedTenantFilterKey = computed(() =>
  contextRecordKey(selectedTenantRecord.value, selectedTenantFilterLabel.value),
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

const selectedProjectFilterKey = computed(() =>
  selectedProjectFilter.value
    ? contextRecordKey(selectedProjectRecord.value, selectedProjectFilterLabel.value)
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
    currentKey: selectedTenantFilterKey.value,
    isSelected: Boolean(selectedTenantFilter.value),
    sections: tenantContextSections.value,
  },
  {
    id: 'project',
    label: 'Project Context',
    shortLabel: 'Project',
    tone: 'project',
    currentLabel: selectedProjectFilter.value ? selectedProjectFilterLabel.value : 'No project selected',
    currentKey: selectedProjectFilterKey.value,
    isSelected: Boolean(selectedProjectFilter.value),
    sections: projectContextSections.value,
  },
  {
    id: 'school',
    label: 'School Context',
    shortLabel: 'School',
    tone: 'school',
    currentLabel: selectedSchoolFilter.value ? selectedSchoolFilterLabel.value : 'No school selected',
    currentKey: selectedSchoolFilterKey.value,
    isSelected: Boolean(selectedSchoolFilter.value),
    sections: schoolContextSections.value,
  },
  {
    id: 'school-year',
    label: 'School Year Context',
    shortLabel: 'School Year',
    tone: 'school-year',
    currentLabel: selectedSchoolYearFilter.value ? selectedSchoolYearFilterLabel.value : 'No school year selected',
    currentKey: selectedSchoolYearFilterKey.value,
    isSelected: Boolean(selectedSchoolYearFilter.value),
    sections: schoolYearContextSections.value,
  },
  {
    id: 'school-calendar',
    label: 'School Calendar Context',
    shortLabel: 'School Calendar',
    tone: 'school-calendar',
    currentLabel: selectedSchoolCalendarFilter.value ? selectedSchoolCalendarFilterLabel.value : 'No calendar selected',
    currentKey: selectedSchoolCalendarFilterKey.value,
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
    key: selectedTenantFilterKey.value,
    path: '/tenants',
  },
  {
    id: 'project',
    label: 'Current project',
    value: selectedProjectFilter.value ? selectedProjectFilterLabel.value : 'Not selected',
    key: selectedProjectFilterKey.value,
    path: '/projects',
  },
  {
    id: 'school',
    label: 'Current school',
    value: selectedSchoolFilter.value ? selectedSchoolFilterLabel.value : 'Not selected',
    key: selectedSchoolFilterKey.value,
    path: '/schools',
  },
  {
    id: 'school-year',
    label: 'Current school year',
    value: selectedSchoolYearFilter.value ? selectedSchoolYearFilterLabel.value : 'Not selected',
    key: selectedSchoolYearFilterKey.value,
    path: '/school-years',
  },
  {
    id: 'calendar',
    label: 'Current calendar',
    value: selectedSchoolCalendarFilter.value ? selectedSchoolCalendarFilterLabel.value : 'Not selected',
    key: selectedSchoolCalendarFilterKey.value,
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
        key: tenantForm.key.trim() || undefined,
      },
      { scoped: false },
    )

    tenantForm.name = ''
    tenantForm.key = ''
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
      name: assetForm.name,
      serial_number: selectedAssetModelIsCountable.value ? null : assetForm.serialNumber,
      quantity: selectedAssetModelIsCountable.value ? Number(assetForm.quantity) : 1,
    })

    assetForm.name = ''
    assetForm.serialNumber = ''
    assetForm.quantity = 1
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
      key: projectForm.key.trim() || undefined,
      description: projectForm.description || null,
    })

    projectForm.name = ''
    projectForm.key = ''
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
  syncViewport()
  await loadCurrentUser()
  redirectFromRoot()
})

onUnmounted(() => {
  window.removeEventListener('popstate', syncPath)
  window.removeEventListener('resize', syncViewport)
  window.removeEventListener('keydown', handleWindowKeydown)
})
</script>

<template>
  <main class="app-shell" :class="{ 'app-shell--framed': isAuthenticated && !isSignInPage }">
    <Sonner />

    <section v-if="isSignInPage" class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">Nexus</p>
          <h1>Sign in</h1>
        </div>
      </header>

      <section class="auth-layout" aria-label="Authentication">
        <AuthPanel
          v-model:auth-mode="authMode"
          :is-loading="isLoading"
          :sign-in-form="signInForm"
          :sign-up-form="signUpForm"
          @sign-in="signIn"
          @sign-up="signUp"
        />
        <p class="app-version app-version--auth">{{ APP_VERSION }}</p>
      </section>

    </section>

    <section
      v-else-if="protectedRouteActive"
      class="app-frame"
      :class="{
        'app-frame--sidebar-collapsed': isSidebarCollapsed && !isMobileViewport,
        'app-frame--nav-open': isNavDrawerOpen,
        'app-frame--controls-open': isControlsDrawerOpen,
      }"
    >
      <button
        v-if="isMobileViewport && (isNavDrawerOpen || isControlsDrawerOpen)"
        class="shell-drawer-backdrop"
        type="button"
        aria-label="Close menu"
        @click="closeShellDrawers"
      ></button>

      <header v-if="isAuthenticated" class="top-menu" aria-label="Application controls">
        <button
          v-if="isMobileViewport"
          class="menu-item top-menu-action top-menu-edge-action"
          type="button"
          aria-label="Open navigation"
          :aria-expanded="isNavDrawerOpen"
          @click="toggleNavDrawer"
        >
          <PanelLeftOpen class="menu-icon" />
        </button>

        <div class="top-menu-brand">
          <span class="menu-logo">N</span>
          <div>
            <strong>Nexus</strong>
            <span>by McGuire Technology</span>
          </div>
        </div>

        <div v-if="!isMobileViewport" class="top-menu-search">
          <Search class="toolbar-search-icon" aria-hidden="true" />
          <Input
            class="toolbar-search-input toolbar-search-input--dark"
            type="search"
            placeholder="Search Nexus"
            aria-label="Search Nexus"
          />
        </div>

        <div v-if="!isMobileViewport" class="top-menu-actions">
          <div
            v-for="group in topBarContextMenus"
            :key="group.id"
            class="menu-item-group top-menu-group"
          >
            <button
              class="menu-item top-menu-action top-menu-context-action"
              :class="[`top-menu-context-action--${group.tone}`, { 'top-menu-context-action--empty': !group.isSelected }]"
              type="button"
              :disabled="isLoading"
              :title="`${group.shortLabel}: ${group.currentLabel}`"
            >
              <component :is="group.icon" class="menu-icon" />
              <span class="top-menu-context-copy">
                <span>{{ group.shortLabel }}</span>
                <strong>{{ group.currentKey }}</strong>
              </span>
            </button>
            <div class="menu-popout top-menu-popout top-menu-popout--right menu-popout--context" role="menu" :aria-label="`${group.label} filter menu`">
              <div class="menu-popout-header-group">
                <p class="menu-popout-header">{{ group.label }}</p>
                <p class="menu-popout-caption">{{ group.currentLabel }}</p>
              </div>
              <div
                class="context-menu-group"
                :class="[`context-menu-group--${group.tone}`, { 'context-menu-group--selected': group.isSelected }]"
              >
                <div class="context-menu-group-header">
                  <span class="context-menu-dot" aria-hidden="true"></span>
                  <div>
                    <strong>{{ group.label }}</strong>
                    <span>{{ group.currentLabel }}</span>
                  </div>
                </div>
                <div v-for="section in group.sections" :key="section.id" class="context-menu-section">
                  <div class="context-menu-section-header">
                    <span>{{ section.label }}</span>
                    <small>{{ section.selectedValue ? section.selectedLabel : 'Not selected' }}</small>
                  </div>
                  <div class="context-menu-options">
                    <button
                      v-for="option in section.options"
                      :key="option.value"
                      class="context-menu-option"
                      :class="{ active: option.value === section.selectedValue }"
                      type="button"
                      @click="section.onSelect(option.value)"
                    >
                      {{ option.label }}
                    </button>
                    <span v-if="section.options.length === 0" class="context-menu-empty">No records</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="menu-item-group top-menu-group">
            <button class="menu-item top-menu-action top-menu-user-action" type="button" :title="currentUser.email">
              <UserRound class="menu-icon" />
              <span>{{ currentUser.username }}</span>
            </button>
            <div class="menu-popout top-menu-popout top-menu-popout--right" role="menu" aria-label="User menu">
              <div class="menu-popout-header-group">
                <p class="menu-popout-header">User</p>
                <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
              </div>
              <button class="menu-item menu-item--submenu menu-item--danger" type="button" @click="signOut">
                <LogOut class="menu-icon" />
                <span>Sign out</span>
              </button>
            </div>
          </div>

          <button
            class="menu-item top-menu-action top-menu-docs-action"
            type="button"
            aria-label="Open docs"
            title="Docs"
            @click="openDocs"
          >
            <BookOpen class="menu-icon" />
            <span>Docs</span>
          </button>
        </div>

        <button
          v-else
          class="menu-item top-menu-action top-menu-edge-action"
          type="button"
          aria-label="Open context and user controls"
          :aria-expanded="isControlsDrawerOpen"
          @click="toggleControlsDrawer"
        >
          <UserRound class="menu-icon" />
        </button>
      </header>

      <aside
        v-if="isAuthenticated"
        class="left-menu"
        :class="{
          'left-menu--collapsed': isSidebarCollapsed && !isMobileViewport,
          'left-menu--drawer-open': isNavDrawerOpen,
        }"
        aria-label="Primary navigation"
      >
        <div v-show="!isSidebarCollapsed || isMobileViewport" class="menu-search">
          <Input
            v-model="menuFilter"
            class="menu-search-input"
            type="search"
            placeholder="Filter navigation"
            aria-label="Filter navigation"
          />
        </div>

        <nav
          class="menu-nav"
          :class="{ 'menu-nav--grouped': showDesktopGroupedMenu }"
        >
          <div class="menu-nav-scroll">
            <template v-if="showDesktopGroupedMenu">
              <div
                v-for="group in groupedMenu"
                :key="group.id"
                class="menu-item-group"
                :class="{
                  'menu-item-group--open': openMenuGroupId === group.id,
                  'menu-item-group--split': Boolean(group.path),
                }"
              >
                <button
                  class="menu-item menu-item--top-level"
                  :class="{ active: group.active }"
                  type="button"
                  :aria-label="menuAriaLabel(group.label)"
                  :aria-haspopup="!group.path && group.items.length > 0 ? 'menu' : undefined"
                  :aria-expanded="!group.path && group.items.length > 0 ? openMenuGroupId === group.id : undefined"
                  @click="runTopLevelGroup(group)"
                >
                  <component :is="group.icon" class="menu-icon" />
                  <span>{{ group.label }}</span>
                  <ChevronRight
                    v-if="!group.path && group.items.filter((item) => item.type === 'item').length > 1"
                    class="menu-caret-icon"
                    aria-hidden="true"
                  />
                </button>
                <button
                  v-if="group.path && group.items.length > 0"
                  class="menu-submenu-toggle"
                  type="button"
                  :aria-label="`${group.label} menu`"
                  aria-haspopup="menu"
                  :aria-expanded="openMenuGroupId === group.id"
                  @click.stop.prevent="toggleMenuGroup(group)"
                >
                  <ChevronRight class="menu-caret-icon" aria-hidden="true" />
                </button>

                <div
                  v-if="group.items.length > 0"
                  class="menu-popout menu-popout--columns"
                  role="menu"
                  :aria-label="`${group.label} submenu`"
                >
                  <div
                    v-for="section in group.sections"
                    :key="`${group.id}-${section.label}`"
                    class="menu-popout-column"
                  >
                    <p class="menu-popout-header">{{ section.label }}</p>
                    <button
                      v-for="item in section.items"
                      :key="`${group.id}-${section.label}-${item.path}`"
                      class="menu-item menu-item--submenu"
                      :class="{ active: item.active }"
                      type="button"
                      :aria-label="menuAriaLabel(item.label)"
                      @click.stop.prevent="runGroupedMenuItem(item)"
                    >
                      <component :is="item.icon" class="menu-icon" />
                      <span>{{ item.label }}</span>
                    </button>
                  </div>
                </div>
              </div>
            </template>

            <template v-else>
              <button
                v-for="item in flatMenuItems"
                :key="`${item.group}-${item.label}`"
                class="menu-item"
                :class="{ active: item.active }"
                type="button"
                :aria-label="menuAriaLabel(item.label)"
                @click.stop.prevent="runGroupedMenuItem(item)"
              >
                <component :is="item.icon" class="menu-icon" />
                <span>{{ item.label }}</span>
              </button>
            </template>
          </div>
        </nav>

        <div class="menu-footer">
          <div class="menu-footer-actions">
            <span class="app-version">{{ APP_VERSION }}</span>
            <button
              class="menu-collapse-toggle"
              type="button"
              :aria-label="isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
              :title="isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
              @click="toggleSidebar"
            >
              <PanelLeftOpen v-if="isSidebarCollapsed" class="menu-collapse-icon" />
              <PanelLeftClose v-else class="menu-collapse-icon" />
            </button>
          </div>
        </div>
      </aside>

      <aside
        v-if="isAuthenticated && isMobileViewport"
        class="controls-drawer"
        :class="{ 'controls-drawer--open': isControlsDrawerOpen }"
        aria-label="Context and user controls"
      >
        <div class="menu-popout-header-group">
          <p class="menu-popout-header">Context</p>
          <p class="menu-popout-caption">{{ contextSummary }}</p>
        </div>

        <div
          v-for="group in contextMenuGroups"
          :key="group.id"
          class="context-menu-group"
          :class="[`context-menu-group--${group.tone}`, { 'context-menu-group--selected': group.isSelected }]"
        >
          <div class="context-menu-group-header">
            <span class="context-menu-dot" aria-hidden="true"></span>
            <div>
              <strong>{{ group.label }}</strong>
              <span>{{ group.currentLabel }}</span>
            </div>
          </div>
          <div v-for="section in group.sections" :key="section.id" class="context-menu-section">
            <div class="context-menu-section-header">
              <span>{{ section.label }}</span>
              <small>{{ section.selectedValue ? section.selectedLabel : 'Not selected' }}</small>
            </div>
            <div class="context-menu-options">
              <button
                v-for="option in section.options"
                :key="option.value"
                class="context-menu-option"
                :class="{ active: option.value === section.selectedValue }"
                type="button"
                @click="section.onSelect(option.value)"
              >
                {{ option.label }}
              </button>
              <span v-if="section.options.length === 0" class="context-menu-empty">No records</span>
            </div>
          </div>
        </div>

        <div class="controls-drawer-section">
          <p class="menu-popout-header">User</p>
          <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
          <button class="menu-item menu-item--submenu" type="button" @click="openDocs">
            <BookOpen class="menu-icon" />
            <span>Docs</span>
          </button>
          <button class="menu-item menu-item--submenu menu-item--danger" type="button" @click="signOut">
            <LogOut class="menu-icon" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      <div
        v-if="isAddSheetOpen && canOpenAddSheet && !isAddSheetPinned"
        class="add-sheet-backdrop"
        :aria-label="`Close ${addSheetTitle}`"
        @click="requestCloseAddSheet"
      ></div>

      <div
        v-if="isAddSheetOpen && canOpenAddSheet"
        class="add-sheet-global-actions"
        :style="{ right: `calc(14px + ${addSheetRightOffset})` }"
      >
        <button
          class="add-sheet-pin"
          type="button"
          :aria-pressed="isAddSheetPinned ? 'true' : 'false'"
          :aria-label="isAddSheetPinned ? 'Unpin add panel' : 'Pin add panel'"
          :title="isAddSheetPinned ? 'Unpin add panel' : 'Pin add panel'"
          @click="toggleAddSheetPinned"
        >
          <PanelLeftClose v-if="isAddSheetPinned" class="add-sheet-pin-icon" />
          <PanelLeftOpen v-else class="add-sheet-pin-icon" />
        </button>
      </div>

      <Sheet :open="isEditSheetOpen" @update:open="handleEditSheetOpenChange">
        <SheetContent class="object-editor-sheet sm:max-w-md">
          <SheetHeader>
            <SheetTitle>Edit asset model</SheetTitle>
            <SheetDescription>{{ assetModelEditForm.name || 'Update this model record.' }}</SheetDescription>
          </SheetHeader>

          <form class="object-editor-form" @submit.prevent="updateAssetModel">
            <Label>
              Asset type
              <select
                v-model="assetModelEditForm.assetTypeId"
                class="select-control"
                required
                :disabled="assetTypes.length === 0"
              >
                <option value="" disabled>Select an asset type</option>
                <option v-for="assetType in assetTypes" :key="assetType.id" :value="assetType.id">
                  {{ assetType.name }}
                </option>
              </select>
            </Label>

            <Label>
              Manufacturer
              <select
                v-model="assetModelEditForm.manufacturerId"
                class="select-control"
                required
                :disabled="assetManufacturers.length === 0"
              >
                <option value="" disabled>Select a manufacturer</option>
                <option
                  v-for="manufacturer in assetManufacturers"
                  :key="manufacturer.id"
                  :value="manufacturer.id"
                >
                  {{ manufacturer.name }}
                </option>
              </select>
            </Label>

            <Label>
              Name
              <Input
                v-model="assetModelEditForm.name"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Label>
              Tracking
              <select v-model="assetModelEditForm.trackingType" class="select-control" required>
                <option value="serialized">Serialized</option>
                <option value="countable">Countable</option>
              </select>
            </Label>

            <Label class="flex flex-col gap-2">
              {{ assetModelEditForm.assetTypeId ? assetTypeEndOfSupportLabel(assetModelEditForm.assetTypeId) || 'End of support' : 'End of support' }}
              <DatePicker v-model="assetModelEditForm.endOfSupport" placeholder="Pick a date" />
            </Label>

            <SheetFooter>
              <Button type="button" variant="outline" :disabled="isLoading" @click="closeEditSheet">
                Cancel
              </Button>
              <Button
                type="submit"
                :disabled="
                  isLoading ||
                  !assetModelEditForm.name.trim() ||
                  !assetModelEditForm.assetTypeId ||
                  !assetModelEditForm.manufacturerId
                "
              >
                Save changes
              </Button>
            </SheetFooter>
          </form>
        </SheetContent>
      </Sheet>

      <Sheet :open="isAssetEditSheetOpen" @update:open="(open) => (open ? (isAssetEditSheetOpen = true) : closeAssetEditSheet())">
        <SheetContent class="object-editor-sheet sm:max-w-md">
          <SheetHeader>
            <SheetTitle>Edit asset</SheetTitle>
            <SheetDescription>{{ assetEditForm.name || 'Update this asset record.' }}</SheetDescription>
          </SheetHeader>

          <form class="object-editor-form" @submit.prevent="updateAsset">
            <Label>
              Model
              <select
                v-model="assetEditForm.modelId"
                class="select-control"
                required
                :disabled="assetModels.length === 0"
              >
                <option value="" disabled>Select a model</option>
                <option v-for="assetModel in assetModels" :key="assetModel.id" :value="assetModel.id">
                  {{ assetModel.name }} ({{ assetModel.tracking_type }})
                </option>
              </select>
            </Label>

            <Label>
              Name
              <Input v-model="assetEditForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label v-if="!selectedAssetEditModelIsCountable()">
              Serial number
              <Input
                v-model="assetEditForm.serialNumber"
                autocomplete="off"
                maxlength="120"
                required
              />
            </Label>

            <Label v-else>
              Quantity
              <Input
                v-model="assetEditForm.quantity"
                min="1"
                required
                type="number"
              />
            </Label>

            <SheetFooter>
              <Button type="button" variant="outline" :disabled="isLoading" @click="closeAssetEditSheet">
                Cancel
              </Button>
              <Button
                type="submit"
                :disabled="isLoading || !assetEditForm.name.trim() || !assetEditForm.modelId"
              >
                Save changes
              </Button>
            </SheetFooter>
          </form>
        </SheetContent>
      </Sheet>

      <section
        class="app-content"
        :class="{ 'app-content--sheet-stacked': activeSheetCount > 0 }"
        :style="{ '--sheet-stack-offset': contentSheetOffset, '--add-sheet-right-offset': addSheetRightOffset }"
      >
        <section v-if="!isAuthenticated" class="auth-layout" aria-label="Authentication">
          <AuthPanel
            v-model:auth-mode="authMode"
            :is-loading="isLoading"
            :sign-in-form="signInForm"
            :sign-up-form="signUpForm"
            @sign-in="signIn"
            @sign-up="signUp"
          />
        </section>

        <template v-else>
          <section v-if="isDashboard" class="workspace">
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
                  <Button variant="outline" @click="pushPath('/assets')">Assets</Button>
                  <Button variant="outline" @click="pushPath('/asset-models')">Models</Button>
                  <Button variant="outline" @click="pushPath('/tenants')">Tenants</Button>
                  <Button variant="outline" @click="pushPath('/asset-assignments')">
                    Assignments
                  </Button>
                  <Button variant="outline" @click="pushPath('/asset-circulations')">
                    Circulations
                  </Button>
                  <Button variant="outline" @click="pushPath('/projects')">Projects</Button>
                  <Button variant="outline" @click="pushPath('/issues')">Issues</Button>
                  <Button variant="outline" @click="pushPath('/asset-repairs')">Repairs</Button>
                  <Button variant="outline" @click="pushPath('/locations')">Locations</Button>
                  <Button variant="outline" @click="pushPath('/persons')">Census</Button>
                  <Button variant="outline" @click="pushPath('/schools')">Education</Button>
                  <Button variant="outline" @click="pushPath('/users')">Users</Button>
                  <Button variant="outline" @click="pushPath('/groups')">Groups</Button>
                </CardFooter>
              </Card>

              <div class="dashboard-grid">
                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assets.length }}</CardTitle>
                    <CardDescription>Tracked assets with names and serial numbers.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetModels.length }}</CardTitle>
                    <CardDescription>Asset models available for tracked assets.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">System module</p>
                    <CardTitle>{{ users.length }}</CardTitle>
                    <CardDescription>
                      Registered accounts available from the user management page.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">System module</p>
                    <CardTitle>{{ userGroups.length }}</CardTitle>
                    <CardDescription>
                      Reusable groups available from the groups page.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Platform</p>
                    <CardTitle>{{ tenants.length }}</CardTitle>
                    <CardDescription>Tenant boundaries available to this user session.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetAssignments.length }}</CardTitle>
                    <CardDescription>Asset ownership assignments with date ranges.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetCirculations.length }}</CardTitle>
                    <CardDescription>Circulation records tracked across assets.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Projects module</p>
                    <CardTitle>{{ projects.length }}</CardTitle>
                    <CardDescription>Projects organizing issue work.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Service module</p>
                    <CardTitle>{{ issues.length }}</CardTitle>
                    <CardDescription>Issues tracked across service workflows.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Service module</p>
                    <CardTitle>{{ assetRepairs.length }}</CardTitle>
                    <CardDescription>Repair requests tied to tracked assets.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Locations module</p>
                    <CardTitle>{{ locations.length }}</CardTitle>
                    <CardDescription>Locations organized by parent and type.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Locations module</p>
                    <CardTitle>{{ locationTypes.length }}</CardTitle>
                    <CardDescription>Reusable location type records.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census module</p>
                    <CardTitle>{{ persons.length }}</CardTitle>
                    <CardDescription>People records with current identity pointers.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census module</p>
                    <CardTitle>{{ identities.length }}</CardTitle>
                    <CardDescription>Name records connected to people.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Education module</p>
                    <CardTitle>{{ schools.length }}</CardTitle>
                    <CardDescription>Schools available for education-specific census records.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Education module</p>
                    <CardTitle>{{ schoolYears.length }}</CardTitle>
                    <CardDescription>School years with start and end dates.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Education module</p>
                    <CardTitle>{{ schoolCalendars.length }}</CardTitle>
                    <CardDescription>School calendars connected to schools and years.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Education module</p>
                    <CardTitle>{{ schoolEnrollments.length }}</CardTitle>
                    <CardDescription>Person enrollments in school calendars.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Platform</p>
                    <CardTitle>Connected</CardTitle>
                    <CardDescription>
                      Authentication and records are served by the backend API.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Platform</p>
                    <CardTitle>Ready</CardTitle>
                    <CardDescription>Project documentation is available from the docs route.</CardDescription>
                  </CardHeader>
                </Card>
              </div>
            </section>
          </section>

          <section v-else-if="activePackageNavigationPage" class="workspace workspace--wide">
            <header class="topbar">
              <div>
                <p class="eyebrow">Navigation</p>
                <h1>{{ activePackageNavigationPage.label }}</h1>
                <p class="topbar-subtitle">Package tools and related user views.</p>
              </div>
            </header>

            <section class="package-nav-grid" :aria-label="`${activePackageNavigationPage.label} navigation`">
              <div
                v-for="section in activePackageNavigationSections"
                :key="`${activePackageNavigationPage.id}-${section.label}`"
                class="package-nav-section"
              >
                <p class="package-nav-section-title">{{ section.label }}</p>
                <div class="package-nav-section-items">
                  <button
                    v-for="item in section.items"
                    :key="`${activePackageNavigationPage.id}-${item.path}`"
                    class="package-nav-card"
                    :class="{ active: item.active }"
                    type="button"
                    @click="pushPath(item.path)"
                  >
                    <component :is="item.icon || activePackageNavigationPage.icon" class="package-nav-card-icon" />
                    <span>{{ item.label }}</span>
                  </button>
                </div>
              </div>
            </section>
          </section>

          <section v-else-if="isMePortalPage" class="workspace workspace--wide">
            <header class="topbar">
              <div>
                <p class="eyebrow">Account</p>
                <h1>User portal</h1>
                <p class="topbar-subtitle">{{ currentUser.username }} · {{ currentUser.email }}</p>
              </div>
              <div class="topbar-actions">
                <Button variant="outline" @click="pushPath('/me/sessions')">Sessions</Button>
                <Button variant="outline" @click="pushPath('/users')">Users</Button>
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
                <Card
                  v-for="context in mePortalContextCards"
                  :key="context.id"
                  class="me-context-card"
                >
                  <CardHeader>
                    <p class="eyebrow">{{ context.label }}</p>
                    <CardTitle class="me-context-title">{{ context.key }}</CardTitle>
                    <CardDescription>{{ context.value }}</CardDescription>
                  </CardHeader>
                  <CardFooter>
                    <Button variant="outline" @click="pushPath(context.path)">Open</Button>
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
                  <div
                    v-for="endpoint in mePortalEndpointCards"
                    :key="endpoint.path"
                    class="me-endpoint-row"
                  >
                    <span>{{ endpoint.method }}</span>
                    <strong>{{ endpoint.path }}</strong>
                    <small>{{ endpoint.label }}</small>
                    <em>{{ endpoint.count }}</em>
                  </div>
                </CardContent>
              </Card>

              <div class="me-portal-grid">
                <Card
                  v-for="collection in mePortalCollections"
                  :key="collection.id"
                  class="me-related-card"
                >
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
                      @click="pushPath(`${collection.path}/${record.id}`)"
                    >
                      <span>{{ portalRecordTitle(record) }}</span>
                      <small>{{ portalRecordMeta(record) }}</small>
                    </button>
                    <span v-if="collection.records.length === 0" class="me-empty-row">
                      {{ collection.empty }}
                    </span>
                  </CardContent>
                  <CardFooter>
                    <Button variant="outline" @click="pushPath(collection.path)">Open all</Button>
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
                    <div
                      v-for="session in currentUserSessions.slice(0, 5)"
                      :key="session.id"
                      class="me-session-row"
                    >
                      <div>
                        <span>{{ session.id }}</span>
                        <small>{{ session.expires_at ? `Expires ${formatDate(session.expires_at)}` : 'Active session' }}</small>
                      </div>
                      <Button
                        size="sm"
                        variant="outline"
                        :disabled="isLoading"
                        @click="deleteCurrentUserSession(session.id)"
                      >
                        Delete
                      </Button>
                    </div>
                    <span v-if="currentUserSessions.length === 0" class="me-empty-row">
                      No sessions.
                    </span>
                  </CardContent>
                  <CardFooter>
                    <Button variant="outline" @click="pushPath('/me/sessions')">Open sessions</Button>
                  </CardFooter>
                </Card>
              </div>
            </section>
          </section>

          <section v-else-if="isAssetModelsPage" class="workspace workspace--wide">
            <section class="management-view" aria-label="Asset models">
              <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
                <CardHeader class="add-sheet-header">
                  <CardTitle>Add asset model</CardTitle>
                  <CardDescription>Create a reusable model for assets.</CardDescription>
                  <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
                    ×
                  </button>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createAssetModel)">
                    <Label>
                      Asset type
                      <select
                        v-model="assetModelForm.assetTypeId"
                        class="select-control"
                        required
                        :disabled="assetTypes.length === 0"
                      >
                        <option value="" disabled>Select an asset type</option>
                        <option v-for="assetType in assetTypes" :key="assetType.id" :value="assetType.id">
                          {{ assetType.name }}
                        </option>
                      </select>
                    </Label>

                    <Label>
                      Manufacturer
                      <select
                        v-model="assetModelForm.manufacturerId"
                        class="select-control"
                        required
                        :disabled="assetManufacturers.length === 0"
                      >
                        <option value="" disabled>Select a manufacturer</option>
                        <option
                          v-for="manufacturer in assetManufacturers"
                          :key="manufacturer.id"
                          :value="manufacturer.id"
                        >
                          {{ manufacturer.name }}
                        </option>
                      </select>
                    </Label>

                    <Label>
                      Name
                      <Input
                        v-model="assetModelForm.name"
                        autocomplete="off"
                        maxlength="120"
                        required
                      />
                    </Label>

                    <Label>
                      Tracking
                      <select v-model="assetModelForm.trackingType" class="select-control" required>
                        <option value="serialized">Serialized</option>
                        <option value="countable">Countable</option>
                      </select>
                    </Label>

                    <Label class="flex flex-col gap-2">
                      End of support
                      <DatePicker v-model="assetModelForm.endOfSupport" placeholder="Pick a date" />
                    </Label>

                    <Button :disabled="isLoading || assetTypes.length === 0 || assetManufacturers.length === 0" type="submit">
                      Add model
                    </Button>
                  </form>
                </CardContent>
              </Card>

              <div
                class="master-detail-layout master-detail-layout--unframed"
                :class="{
                  'master-detail-layout--open': focusedAssetModel,
                  'master-detail-layout--resizing': isDraggingAssetModelSplit,
                }"
                :style="assetModelDetailSplitStyle"
              >
                <section class="master-panel master-panel--unframed" aria-label="Asset model records">
                  <header class="topbar master-pane-header">
                    <div>
                      <h1>Asset Models</h1>
                      <p class="topbar-subtitle">{{ assetModels.length }} tracked record{{ assetModels.length === 1 ? '' : 's' }}</p>
                    </div>
                    <div class="topbar-actions">
                      <Button type="button" @click="openAddSheet">
                        <Plus class="topbar-action-icon" />
                        Add
                      </Button>
                    </div>
                  </header>

                  <div v-if="assetModels.length === 0" class="record-empty-state">No asset models yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card
                      v-for="assetModel in assetModels"
                      :key="assetModel.id"
                      class="object-record-card object-record-card--clickable"
                      :class="{ 'object-record-card--selected': focusedAssetModel?.id === assetModel.id }"
                      @click="openAssetModelDetail(assetModel)"
                    >
                      <CardHeader class="object-record-card__header">
                        <div class="object-record-card__title-row">
                          <h3 class="object-record-card__title">{{ assetModel.name }}</h3>
                          <button
                            v-if="canManageAssetModel(assetModel)"
                            class="object-edit-button"
                            type="button"
                            aria-label="Edit asset model"
                            title="Edit"
                            @click.stop="startEditingAssetModel(assetModel)"
                          >
                            <Pencil class="object-edit-button__icon" />
                          </button>
                        </div>
                        <p class="object-record-card__meta">{{ assetManufacturerName(assetModel.manufacturer_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Type</dt>
                            <dd>{{ assetTypeName(assetModel.asset_type_id) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Tracking</dt>
                            <dd>{{ formatFieldName(assetModel.tracking_type) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>{{ assetModelEndOfSupportLabel(assetModel) }}</dt>
                            <dd>{{ assetModelEndOfSupportValue(assetModel) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Tenant ID</dt>
                            <dd>{{ assetModel.tenant_id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </section>

                <button
                  v-if="focusedAssetModel"
                  class="master-detail-resizer"
                  type="button"
                  aria-label="Resize asset model detail split"
                  title="Resize"
                  @pointerdown="startAssetModelSplitDrag"
                ></button>

                <aside
                  v-if="focusedAssetModel"
                  class="detail-pane detail-pane--unframed"
                  aria-label="Asset model detail"
                >
                  <div class="detail-pane-header">
                      <div>
                        <p class="eyebrow">Asset model</p>
                        <h2 class="detail-pane-title">{{ focusedAssetModel.name }}</h2>
                        <p class="detail-pane-meta">{{ formatFieldName(focusedAssetModel.tracking_type) }}</p>
                      </div>
                      <div class="detail-pane-actions">
                        <button
                          v-if="canManageAssetModel(focusedAssetModel)"
                          class="detail-pane-action"
                          type="button"
                          aria-label="Edit asset model"
                          title="Edit"
                          @click="startEditingAssetModel(focusedAssetModel)"
                        >
                          <Pencil class="detail-pane-action-icon" />
                        </button>
                        <button class="detail-pane-close" type="button" aria-label="Close detail" title="Close detail" @click="closeAssetModelDetail">
                          <PanelRightClose class="detail-pane-close-icon" />
                        </button>
                      </div>
                  </div>

                  <div class="detail-pane-body">
                      <dl class="detail-field-list" aria-label="Asset model fields">
                        <div>
                          <dt>Type</dt>
                          <dd>{{ assetTypeName(focusedAssetModel.asset_type_id) }}</dd>
                        </div>
                        <div>
                          <dt>Manufacturer</dt>
                          <dd>{{ assetManufacturerName(focusedAssetModel.manufacturer_id) }}</dd>
                        </div>
                        <div>
                          <dt>{{ assetModelEndOfSupportLabel(focusedAssetModel) }}</dt>
                          <dd>{{ assetModelEndOfSupportValue(focusedAssetModel) }}</dd>
                        </div>
                        <div>
                          <dt>ID</dt>
                          <dd>{{ focusedAssetModel.id }}</dd>
                        </div>
                      </dl>

                      <section>
                        <h3 class="detail-pane-section-title">Assets</h3>
                        <p class="detail-pane-section-count">{{ focusedAssetModelAssets.length }} asset{{ focusedAssetModelAssets.length === 1 ? '' : 's' }}</p>
                        <div v-if="focusedAssetModelAssets.length === 0" class="record-empty-state">
                          No assets reference this model.
                        </div>
                        <Table v-else>
                          <TableHeader>
                            <TableRow>
                              <TableHead>Name</TableHead>
                              <TableHead>Serial</TableHead>
                              <TableHead>Qty</TableHead>
                            </TableRow>
                          </TableHeader>
                          <TableBody>
                            <TableRow
                              v-for="asset in focusedAssetModelAssets"
                              :key="asset.id"
                              class="detail-pane-row"
                              @click="openAssetModelRelatedAssetDetail(asset)"
                            >
                              <TableCell>{{ asset.name }}</TableCell>
                              <TableCell>{{ asset.serial_number || '-' }}</TableCell>
                              <TableCell>{{ asset.quantity }}</TableCell>
                            </TableRow>
                          </TableBody>
                        </Table>
                      </section>
                  </div>
                </aside>
              </div>
            </section>
          </section>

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

          <section v-else-if="isAssetsPage" class="workspace workspace--wide">
            <section class="management-view" aria-label="Assets">
              <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
                <CardHeader class="add-sheet-header">
                  <CardTitle>Add asset</CardTitle>
                  <CardDescription>Create a basic asset record assigned to a model.</CardDescription>
                  <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
                    ×
                  </button>
                </CardHeader>
                <CardContent>
                  <form class="management-form" @submit.prevent="submitAddSheet(createAsset)">
                    <Label>
                      Model
                      <select
                        v-model="assetForm.modelId"
                        class="select-control"
                        required
                        :disabled="assetModels.length === 0"
                      >
                        <option value="" disabled>Select a model</option>
                        <option v-for="assetModel in assetModels" :key="assetModel.id" :value="assetModel.id">
                          {{ assetModel.name }} ({{ assetModel.tracking_type }})
                        </option>
                      </select>
                    </Label>

                    <Label>
                      Name
                      <Input v-model="assetForm.name" autocomplete="off" maxlength="120" required />
                    </Label>

                    <Label v-if="!selectedAssetModelIsCountable">
                      Serial number
                      <Input
                        v-model="assetForm.serialNumber"
                        autocomplete="off"
                        maxlength="120"
                        required
                      />
                    </Label>

                    <Label v-else>
                      Quantity
                      <Input
                        v-model="assetForm.quantity"
                        min="1"
                        required
                        type="number"
                      />
                    </Label>

                    <Button :disabled="isLoading || assetModels.length === 0" type="submit">Add asset</Button>
                  </form>
                </CardContent>
              </Card>

              <div
                class="master-detail-layout master-detail-layout--unframed"
                :class="{
                  'master-detail-layout--open': focusedAsset,
                  'master-detail-layout--resizing': isDraggingAssetSplit,
                }"
                :style="assetDetailSplitStyle"
              >
                <section class="master-panel master-panel--unframed" aria-label="Asset records">
                  <header class="topbar master-pane-header">
                    <div>
                      <h1>Assets</h1>
                      <p class="topbar-subtitle">{{ assets.length }} tracked record{{ assets.length === 1 ? '' : 's' }}</p>
                    </div>
                    <div class="topbar-actions">
                      <Button type="button" @click="openAddSheet">
                        <Plus class="topbar-action-icon" />
                        Add
                      </Button>
                    </div>
                  </header>

                  <div v-if="assets.length === 0" class="record-empty-state">
                    No assets yet.
                  </div>

                  <div v-else class="asset-cards-grid" role="list" aria-label="Asset records">
                    <Card
                      v-for="asset in assets"
                      :key="asset.id"
                      class="asset-record-card asset-record-card--clickable"
                      :class="{ 'asset-record-card--selected': focusedAsset?.id === asset.id }"
                      role="listitem"
                      @click="openAssetDetail(asset)"
                    >
                      <CardHeader class="asset-record-card__header">
                        <div class="object-record-card__title-row">
                          <CardTitle class="asset-record-card__title">{{ asset.name }}</CardTitle>
                          <button
                            v-if="canManageAsset(asset)"
                            class="object-edit-button"
                            type="button"
                            aria-label="Edit asset"
                            title="Edit"
                            @click.stop="startEditingAsset(asset)"
                          >
                            <Pencil class="object-edit-button__icon" />
                          </button>
                        </div>
                        <CardDescription class="asset-record-card__meta">{{ assetModelName(asset.model_id) }}</CardDescription>
                      </CardHeader>

                      <CardContent class="asset-record-card__body">
                        <dl class="asset-record-card__details">
                          <div
                            v-if="assetModelById(asset.model_id)?.tracking_type !== 'countable'"
                            class="asset-record-card__detail"
                          >
                            <dt>Serial number</dt>
                            <dd>{{ asset.serial_number || 'None' }}</dd>
                          </div>
                          <div
                            v-else
                            class="asset-record-card__detail"
                          >
                            <dt>Quantity</dt>
                            <dd>{{ asset.quantity }}</dd>
                          </div>
                          <div class="asset-record-card__detail">
                            <dt>{{ assetCardEndOfSupportLabel(asset.model_id) }}</dt>
                            <dd>{{ assetCardEndOfSupportValue(asset.model_id) }}</dd>
                          </div>
                          <div class="asset-record-card__detail">
                            <dt>Tenant ID</dt>
                            <dd>{{ asset.tenant_id }}</dd>
                          </div>
                          <div class="asset-record-card__detail">
                            <dt>Created</dt>
                            <dd>{{ formatDate(asset.created_at) }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </section>

                <button
                  v-if="focusedAsset"
                  class="master-detail-resizer"
                  type="button"
                  aria-label="Resize asset detail split"
                  title="Resize"
                  @pointerdown="startAssetSplitDrag"
                ></button>

                <aside v-if="focusedAsset" class="detail-pane detail-pane--unframed" aria-label="Asset detail">
                  <div class="detail-pane-header">
                    <div>
                      <p class="eyebrow">Asset</p>
                      <h2 class="detail-pane-title">{{ focusedAsset.name }}</h2>
                      <p class="detail-pane-meta">{{ assetModelName(focusedAsset.model_id) }}</p>
                    </div>
                    <div class="detail-pane-actions">
                      <button
                        v-if="canManageAsset(focusedAsset)"
                        class="detail-pane-action"
                        type="button"
                        aria-label="Edit asset"
                        title="Edit"
                        @click="startEditingAsset(focusedAsset)"
                      >
                        <Pencil class="detail-pane-action-icon" />
                      </button>
                      <button class="detail-pane-close" type="button" aria-label="Close asset detail" title="Close asset detail" @click="closeAssetDetail">
                        <PanelRightClose class="detail-pane-close-icon" />
                      </button>
                    </div>
                  </div>

                  <div class="detail-pane-body">
                    <dl class="detail-field-list" aria-label="Asset fields">
                      <div>
                        <dt>Model</dt>
                        <dd>{{ assetModelName(focusedAsset.model_id) }}</dd>
                      </div>
                      <div v-if="assetModelById(focusedAsset.model_id)?.tracking_type !== 'countable'">
                        <dt>Serial number</dt>
                        <dd>{{ focusedAsset.serial_number || '-' }}</dd>
                      </div>
                      <div v-else>
                        <dt>Quantity</dt>
                        <dd>{{ focusedAsset.quantity }}</dd>
                      </div>
                      <div>
                        <dt>{{ assetCardEndOfSupportLabel(focusedAsset.model_id) }}</dt>
                        <dd>{{ assetCardEndOfSupportValue(focusedAsset.model_id) }}</dd>
                      </div>
                      <div>
                        <dt>Tenant ID</dt>
                        <dd>{{ focusedAsset.tenant_id }}</dd>
                      </div>
                      <div>
                        <dt>ID</dt>
                        <dd>{{ focusedAsset.id }}</dd>
                      </div>
                      <div>
                        <dt>Created</dt>
                        <dd>{{ formatDate(focusedAsset.created_at) }}</dd>
                      </div>
                    </dl>
                  </div>
                </aside>
              </div>
            </section>
          </section>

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

          <ObjectCollectionView
            v-else-if="isProjectsPage"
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
                      Key
                      <Input v-model="projectForm.key" autocomplete="off" maxlength="32" />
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

          <ObjectCollectionView
            v-else-if="isLocationsPage"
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

          <ObjectCollectionView
            v-else-if="activeModuleSupportView"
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

                    <Label>
                      Key
                      <Input v-model="tenantForm.key" autocomplete="off" maxlength="32" />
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

      </section>
    </section>

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Nexus</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
