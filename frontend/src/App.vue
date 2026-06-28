<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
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
  ExternalLink,
  PanelLeftClose,
  PanelLeftOpen,
  PanelTop,
  Pencil,
  Plus,
  Trash2,
  UserPlus,
  UserRound,
  Users,
  Wrench,
} from '@lucide/vue'
import AuthPanel from '@/components/AuthPanel.vue'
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

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://api.localhost'
const DOCS_URL = import.meta.env.VITE_DOCS_URL || 'http://127.0.0.1:5173/'
const APP_VERSION = __APP_VERSION__
const IS_LOCAL_DEV = import.meta.env.DEV

const authMode = ref('signin')
const token = ref('')
const currentUser = ref(null)
const tenants = ref([])
const tenantScopeOptions = ref([])
const canSelectAllTenants = ref(false)
const selectedTenantFilter = ref('')
const users = ref([])
const userGroups = ref([])
const userGroupMemberships = ref([])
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
const menuLayout = ref(window.localStorage.getItem('nexus-menu-layout') === 'topbar' ? 'topbar' : 'sidebar')
const isSidebarCollapsed = ref(false)
const isMobileViewport = ref(window.matchMedia('(max-width: 720px)').matches)
const hasFinePointer = ref(window.matchMedia('(hover: hover) and (pointer: fine)').matches)
const isCompactViewport = ref(window.matchMedia('(max-width: 1080px)').matches)
const isAddSheetOpen = ref(false)
const isAddSheetPinned = ref(false)
const selectedManufacturer = ref(null)
const focusedAssetModel = ref(null)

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
})

const assetForm = reactive({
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

const assetManufacturerForm = reactive({
  name: '',
})

const assetManufacturerEditForm = reactive({
  id: '',
  name: '',
})

const assetTypeForm = reactive({
  name: '',
  endOfSupportLabel: '',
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
})

const schoolYearForm = reactive({
  name: '',
  start: '',
  end: '',
})

const schoolCalendarForm = reactive({
  schoolId: '',
  calendarId: '',
  name: '',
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

const userGroupMembershipForm = reactive({
  userId: '',
  userGroupId: '',
})

const isAuthenticated = computed(() => Boolean(currentUser.value))
const normalizedMenuFilter = computed(() => menuFilter.value.trim().toLowerCase())
const sidebarLabelsHidden = computed(() => isMobileViewport.value || isSidebarCollapsed.value)
const isSignInPage = computed(() => currentPath.value === '/signin')
const isDashboard = computed(() => currentPath.value === '/dashboard')
const isTenantsPage = computed(() => currentPath.value === '/tenants')
const isAssetManufacturersPage = computed(() => currentPath.value === '/asset-manufacturers')
const isAssetTypesPage = computed(() => currentPath.value === '/asset-types')
const isUsersPage = computed(() => currentPath.value === '/users')
const isUserGroupsPage = computed(() => currentPath.value === '/user-groups')
const isUserGroupMembershipsPage = computed(() => currentPath.value === '/user-group-memberships')
const isAssetsPage = computed(() => currentPath.value === '/assets')
const isAssetModelsPage = computed(() => currentPath.value === '/asset-models')
const isAssetAssignmentsPage = computed(() => currentPath.value === '/asset-assignments')
const isAssetCirculationsPage = computed(() => currentPath.value === '/asset-circulations')
const isAssetRepairsPage = computed(() => currentPath.value === '/asset-repairs')
const isPersonsPage = computed(() => currentPath.value === '/persons')
const isIdentitiesPage = computed(() => currentPath.value === '/identities')
const isSchoolsPage = computed(() => currentPath.value === '/schools')
const isSchoolYearsPage = computed(() => currentPath.value === '/school-years')
const isSchoolCalendarsPage = computed(() => currentPath.value === '/school-calendars')
const isSchoolEnrollmentsPage = computed(() => currentPath.value === '/school-enrollments')
const isSchoolEmploymentsPage = computed(() => currentPath.value === '/school-employments')
const isSchoolEmploymentAssignmentsPage = computed(() => currentPath.value === '/school-employment-assignments')
const isLocationsPage = computed(() => currentPath.value === '/locations')
const isLocationTypesPage = computed(() => currentPath.value === '/location-types')
const selectedAssetModel = computed(() =>
  assetModels.value.find((assetModel) => assetModel.id === assetForm.modelId),
)
const selectedAssetModelIsCountable = computed(
  () => selectedAssetModel.value?.tracking_type === 'countable',
)
const protectedRouteActive = computed(
  () =>
    isDashboard.value ||
    isTenantsPage.value ||
    isAssetTypesPage.value ||
    isAssetManufacturersPage.value ||
    isUsersPage.value ||
    isUserGroupsPage.value ||
    isUserGroupMembershipsPage.value ||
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
    isLocationTypesPage.value,
)

function menuMatches(label) {
  if (!normalizedMenuFilter.value) {
    return true
  }

  return label.toLowerCase().includes(normalizedMenuFilter.value)
}

const showDesktopGroupedMenu = computed(
  () => !isMobileViewport.value && hasFinePointer.value && !isCompactViewport.value,
)
const isTopMenuLayout = computed(() => menuLayout.value === 'topbar' || isMobileViewport.value)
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
    {
      id: 'assets',
      label: 'Assets',
      icon: Boxes,
      items: [
        { type: 'item', label: 'Assets', icon: Boxes, active: isAssetsPage.value, path: '/assets' },
        {
          type: 'item',
          label: 'Manufacturers',
          icon: Building2,
          active: isAssetManufacturersPage.value,
          path: '/asset-manufacturers',
        },
        {
          type: 'item',
          label: 'Types',
          icon: Tags,
          active: isAssetTypesPage.value,
          path: '/asset-types',
        },
        {
          type: 'item',
          label: 'Models',
          icon: Layers,
          active: isAssetModelsPage.value,
          path: '/asset-models',
        },
        {
          type: 'item',
          label: 'Assignments',
          icon: ClipboardList,
          active: isAssetAssignmentsPage.value,
          path: '/asset-assignments',
        },
        {
          type: 'item',
          label: 'Circulations',
          icon: ArrowRightLeft,
          active: isAssetCirculationsPage.value,
          path: '/asset-circulations',
        },
        {
          type: 'item',
          label: 'Repairs',
          icon: Wrench,
          active: isAssetRepairsPage.value,
          path: '/asset-repairs',
        },
      ],
    },
    {
      id: 'locations',
      label: 'Locations',
      icon: MapPin,
      items: [
        {
          type: 'item',
          label: 'Locations',
          icon: MapPin,
          active: isLocationsPage.value,
          path: '/locations',
        },
        {
          type: 'item',
          label: 'Types',
          icon: Tags,
          active: isLocationTypesPage.value,
          path: '/location-types',
        },
      ],
    },
    {
      id: 'census',
      label: 'Census',
      icon: UserRound,
      items: [
        {
          type: 'item',
          label: 'People',
          icon: UserRound,
          active: isPersonsPage.value,
          path: '/persons',
        },
        {
          type: 'item',
          label: 'Identities',
          icon: IdCard,
          active: isIdentitiesPage.value,
          path: '/identities',
        },
      ],
      eduItems: [
        {
          type: 'item',
          label: 'Schools',
          icon: Building2,
          active: isSchoolsPage.value,
          path: '/schools',
        },
        {
          type: 'item',
          label: 'Years',
          icon: CalendarRange,
          active: isSchoolYearsPage.value,
          path: '/school-years',
        },
        {
          type: 'item',
          label: 'Calendars',
          icon: CalendarDays,
          active: isSchoolCalendarsPage.value,
          path: '/school-calendars',
        },
        {
          type: 'item',
          label: 'Enrollments',
          icon: UserPlus,
          active: isSchoolEnrollmentsPage.value,
          path: '/school-enrollments',
        },
        {
          type: 'item',
          label: 'Employments',
          icon: UserPlus,
          active: isSchoolEmploymentsPage.value,
          path: '/school-employments',
        },
        {
          type: 'item',
          label: 'Employment Assignments',
          icon: ClipboardList,
          active: isSchoolEmploymentAssignmentsPage.value,
          path: '/school-employment-assignments',
        },
      ],
    },
    {
      id: 'users',
      label: 'Users',
      icon: Users,
      items: [
        { type: 'item', label: 'Users', icon: Users, active: isUsersPage.value, path: '/users' },
        {
          type: 'item',
          label: 'Groups',
          icon: Tags,
          active: isUserGroupsPage.value,
          path: '/user-groups',
        },
        {
          type: 'item',
          label: 'Memberships',
          icon: ClipboardList,
          active: isUserGroupMembershipsPage.value,
          path: '/user-group-memberships',
        },
      ],
    },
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

      if (group.id !== 'census') {
        const visibleItems =
          menuMatches(group.label) || !normalizedMenuFilter.value
            ? group.items.filter((item) => item.type === 'item')
            : group.items.filter((item) => item.type === 'item' && menuMatches(item.label))

        return {
          ...group,
          items: visibleItems,
          active: visibleItems.some((item) => item.active),
        }
      }

      const baseItems =
        menuMatches(group.label) || !normalizedMenuFilter.value
          ? group.items
          : group.items.filter((item) => menuMatches(item.label))
      const eduItems =
        menuMatches('Census EDU') || menuMatches(group.label) || !normalizedMenuFilter.value
          ? group.eduItems
          : group.eduItems.filter((item) => menuMatches(item.label))

      const combinedItems = [...baseItems]

      if (eduItems.length > 0) {
        combinedItems.push({ type: 'header', label: 'Census EDU' })
        combinedItems.push(...eduItems)
      }

      return {
        ...group,
        items: combinedItems,
        active: [...baseItems, ...eduItems].some((item) => item.active),
        hidden: combinedItems.length === 0,
      }
    })
    .filter((group) => !group.hidden)
})
const flatMenuItems = computed(() =>
  groupedMenu.value.flatMap((group) => {
    if (group.direct) {
      return [{ ...group.direct, group: group.label }]
    }

    return group.items
      .filter((item) => item.type === 'item')
      .map((item) => ({ ...item, group: group.label }))
  }),
)

const addSheetTitle = computed(() => {
  if (isAssetManufacturersPage.value) return 'Add asset manufacturer'
  if (isAssetTypesPage.value) return 'Add asset type'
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
  if (isUserGroupsPage.value) return 'Add user group'
  if (isUserGroupMembershipsPage.value) return 'Add user group membership'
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
    openDocs()
    return
  }

  if (item.path) {
    pushPath(item.path)
  }
}

function runTopLevelGroup(group) {
  if (group.direct) {
    runGroupedMenuItem(group.direct)
    return
  }

  const actionableItems = group.items.filter((item) => item.type === 'item')

  if (actionableItems.length === 1) {
    runGroupedMenuItem(actionableItems[0])
  }
}

function toggleSidebar() {
  if (isMobileViewport.value || isTopMenuLayout.value) {
    return
  }

  isSidebarCollapsed.value = !isSidebarCollapsed.value
}

function setMenuLayout(nextLayout) {
  menuLayout.value = nextLayout === 'topbar' ? 'topbar' : 'sidebar'
  window.localStorage.setItem('nexus-menu-layout', menuLayout.value)

  if (isTopMenuLayout.value) {
    isSidebarCollapsed.value = false
  }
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
  }
}

function handleWindowKeydown(event) {
  if (event.key === 'Escape') {
    if (selectedManufacturer.value) {
      closeManufacturerDetail()
    } else if (focusedAssetModel.value) {
      closeAssetModelDetail()
    } else if (isAddSheetOpen.value) {
      requestCloseAddSheet()
    }
  }
}

function replacePath(path) {
  window.history.replaceState({}, '', path)
  currentPath.value = path
  closeAddSheet()
  closeManufacturerDetail()
  if (path !== '/asset-models') {
    closeAssetModelDetail()
  }
}

function pushPath(path) {
  window.history.pushState({}, '', path)
  currentPath.value = path
  closeAddSheet()
  closeManufacturerDetail()
  if (path !== '/asset-models') {
    closeAssetModelDetail()
  }
}

function syncPath() {
  currentPath.value = window.location.pathname
  closeAddSheet()
  closeManufacturerDetail()
  if (!isAssetModelsPage.value) {
    closeAssetModelDetail()
  }
}

function redirectToDocs() {
  window.location.replace(DOCS_URL)
}

function openDocs() {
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
  canSelectAllTenants.value = false
  selectedTenantFilter.value = ''
  users.value = []
  userGroups.value = []
  userGroupMemberships.value = []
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
  assetManufacturerEditForm.id = ''
  assetManufacturerEditForm.name = ''
  userGroupForm.name = ''
  userGroupMembershipForm.userId = ''
  userGroupMembershipForm.userGroupId = ''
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

const tenantFilterOptions = computed(() => {
  const options = tenantScopeOptions.value.map((tenant) => ({
    value: tenant.id,
    label: tenant.name,
  }))

  if (canSelectAllTenants.value) {
    options.unshift({
      value: 'all',
      label: 'All tenants',
    })
  }

  return options
})

const selectedTenantFilterLabel = computed(() => {
  return tenantFilterOptions.value.find((option) => option.value === selectedTenantFilter.value)?.label || 'Tenant scope'
})

function assetModelName(modelId) {
  return assetModels.value.find((assetModel) => assetModel.id === modelId)?.name || modelId
}

function assetModelById(modelId) {
  return assetModels.value.find((assetModel) => assetModel.id === modelId) || null
}

function assetManufacturerName(manufacturerId) {
  return assetManufacturers.value.find((manufacturer) => manufacturer.id === manufacturerId)?.name || manufacturerId
}

const selectedManufacturerModels = computed(() => {
  if (!selectedManufacturer.value) return []
  return assetModels.value.filter((model) => model.manufacturer_id === selectedManufacturer.value.id)
})

const focusedAssetModelAssets = computed(() => {
  if (!focusedAssetModel.value) return []
  return assets.value.filter((asset) => asset.model_id === focusedAssetModel.value.id)
})

function closeManufacturerDetail() {
  selectedManufacturer.value = null
}

function openManufacturerDetail(manufacturer) {
  if (assetManufacturerEditForm.id) return
  selectedManufacturer.value = manufacturer
}

function openAssetModelDetail(model) {
  focusedAssetModel.value = model
}

function closeAssetModelDetail() {
  focusedAssetModel.value = null
}

function navigateToAssetModel(model) {
  pushPath('/asset-models')
  focusedAssetModel.value = model
}

function activeWriteTenantId() {
  if (!currentUser.value) return ''
  if (!selectedTenantFilter.value || selectedTenantFilter.value === 'all') {
    return currentUser.value.tenant_id
  }

  return selectedTenantFilter.value
}

function canManageAssetManufacturer(manufacturer) {
  if (!currentUser.value || selectedTenantFilter.value === 'all') {
    return false
  }

  return manufacturer.tenant_id === activeWriteTenantId()
}

function assetTypeName(assetTypeId) {
  return assetTypes.value.find((assetType) => assetType.id === assetTypeId)?.name || assetTypeId
}

function assetTypeEndOfSupportLabel(assetTypeId) {
  return assetTypes.value.find((assetType) => assetType.id === assetTypeId)?.end_of_support_label || ''
}

function assetModelEndOfSupportDisplay(assetModel) {
  const label = assetTypeEndOfSupportLabel(assetModel.asset_type_id)
  const date = assetModel.end_of_support || ''

  if (!date) {
    return label
  }

  return label ? `${date} ${label}` : date
}

function assetCardEndOfSupportLabel(modelId) {
  const assetModel = assetModelById(modelId)
  if (!assetModel) return 'EOS'

  return assetTypeEndOfSupportLabel(assetModel.asset_type_id) || 'EOS'
}

function assetCardEndOfSupportValue(modelId) {
  const assetModel = assetModelById(modelId)
  if (!assetModel) return 'Not set'

  return assetModel.end_of_support || 'Not set'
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

function formatFieldName(value) {
  return String(value)
    .replace(/_/g, ' ')
    .replace(/^\w/, (letter) => letter.toUpperCase())
}

function formatErrorDetail(detail) {
  if (!Array.isArray(detail)) {
    return detail
  }

  return detail
    .map((item) => {
      const field = Array.isArray(item.loc) ? item.loc.at(-1) : null
      return field ? `${formatFieldName(field)}: ${item.msg}` : item.msg
    })
    .join(' ')
}

async function readResponse(response) {
  const contentType = response.headers.get('content-type') || ''

  if (contentType.includes('application/json')) {
    return response.json()
  }

  return { detail: await response.text() }
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: 'include',
    ...options,
  })
  const data = await readResponse(response)

  if (!response.ok) {
    const detail = formatErrorDetail(data.detail)

    if (response.status === 401 && path !== '/auth/token' && path !== '/auth/signup') {
      handleAuthFailure(detail, {
        suppressMessage: path === '/auth/me' && detail === 'Not authenticated.',
      })
    }

    throw new Error(detail || 'Request failed')
  }

  return data
}

function storeSession(data) {
  token.value = data.access_token
  currentUser.value = data.user
  replacePath('/dashboard')
}

async function loadCurrentUser() {
  try {
    currentUser.value = await request('/auth/me', {
      headers: scopedAuthHeaders({ includeTenantFilter: false }),
    })
    await loadTenantScopeOptions()
    await loadTenants()
    await loadAssetTypes()
    await loadAssetManufacturers()
    await loadUsers()
    await loadUserGroups()
    await loadUserGroupMemberships()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetCirculations()
    await loadAssetRepairs()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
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

  const data = await request('/auth/tenant-scope', {
    headers: scopedAuthHeaders({ includeTenantFilter: false }),
  })

  tenantScopeOptions.value = data.tenants || []
  canSelectAllTenants.value = Boolean(data.can_select_all)

  const tenantIds = new Set(tenantScopeOptions.value.map((tenant) => tenant.id))

  if (!selectedTenantFilter.value) {
    if (tenantIds.has(currentUser.value.tenant_id)) {
      selectedTenantFilter.value = currentUser.value.tenant_id
    } else if (tenantScopeOptions.value.length > 0) {
      selectedTenantFilter.value = tenantScopeOptions.value[0].id
    }
  }

  if (selectedTenantFilter.value === 'all' && !canSelectAllTenants.value) {
    selectedTenantFilter.value = ''
    return
  }

  if (selectedTenantFilter.value && selectedTenantFilter.value !== 'all' && !tenantIds.has(selectedTenantFilter.value)) {
    selectedTenantFilter.value = ''
  }
}

async function handleTenantFilterChange(nextTenantFilter = selectedTenantFilter.value) {
  if (!currentUser.value) return

  selectedTenantFilter.value = nextTenantFilter

  isLoading.value = true
  setMessage('')

  try {
    await loadTenants()
    await loadAssetTypes()
    await loadAssetManufacturers()
    await loadUsers()
    await loadUserGroups()
    await loadUserGroupMemberships()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetCirculations()
    await loadAssetRepairs()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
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

async function loadUsers() {
  if (!currentUser.value) return

  users.value = await request('/users', {
    headers: scopedAuthHeaders(),
  })

  if (!userGroupMembershipForm.userId && users.value.length > 0) {
    userGroupMembershipForm.userId = users.value[0].id
  }
}

async function loadUserGroups() {
  if (!currentUser.value) return

  userGroups.value = await request('/user-groups', {
    headers: scopedAuthHeaders(),
  })

  if (!userGroupMembershipForm.userGroupId && userGroups.value.length > 0) {
    userGroupMembershipForm.userGroupId = userGroups.value[0].id
  }
}

async function loadUserGroupMemberships() {
  if (!currentUser.value) return

  userGroupMemberships.value = await request('/user-group-memberships', {
    headers: scopedAuthHeaders(),
  })
}

async function loadAssetManufacturers() {
  if (!currentUser.value) return

  assetManufacturers.value = await request('/asset-manufacturers', {
    headers: scopedAuthHeaders(),
  })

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

  assetTypes.value = await request('/asset-types', {
    headers: scopedAuthHeaders(),
  })

  if (!assetModelForm.assetTypeId && assetTypes.value.length > 0) {
    assetModelForm.assetTypeId = assetTypes.value[0].id
  }
}

async function loadTenants() {
  if (!currentUser.value) return

  tenants.value = await request('/tenants', {
    headers: scopedAuthHeaders(),
  })
}

async function loadAssets() {
  if (!currentUser.value) return

  assets.value = await request('/assets', {
    headers: scopedAuthHeaders(),
  })

  if (!assetAssignmentForm.assetId && assets.value.length > 0) {
    assetAssignmentForm.assetId = assets.value[0].id
  }

  if (!assetCirculationForm.assetId && assets.value.length > 0) {
    assetCirculationForm.assetId = assets.value[0].id
  }

  if (!assetRepairForm.assetId && assets.value.length > 0) {
    assetRepairForm.assetId = assets.value[0].id
  }
}

async function loadAssetModels() {
  if (!currentUser.value) return

  assetModels.value = await request('/asset-models', {
    headers: scopedAuthHeaders(),
  })

  if (!assetForm.modelId && assetModels.value.length > 0) {
    assetForm.modelId = assetModels.value[0].id
  }

  if (!assetModelForm.assetTypeId && assetTypes.value.length > 0) {
    assetModelForm.assetTypeId = assetTypes.value[0].id
  }

  if (!assetModelForm.manufacturerId && assetManufacturers.value.length > 0) {
    assetModelForm.manufacturerId = assetManufacturers.value[0].id
  }
}

async function loadPersons() {
  if (!currentUser.value) return

  persons.value = await request('/persons', {
    headers: scopedAuthHeaders(),
  })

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

  identities.value = await request('/identities', {
    headers: scopedAuthHeaders(),
  })
}

async function loadSchools() {
  if (!currentUser.value) return

  schools.value = await request('/schools', {
    headers: scopedAuthHeaders(),
  })

  if (!schoolCalendarForm.schoolId && schools.value.length > 0) {
    schoolCalendarForm.schoolId = schools.value[0].id
  }

  if (!schoolEmploymentAssignmentForm.schoolId && schools.value.length > 0) {
    schoolEmploymentAssignmentForm.schoolId = schools.value[0].id
  }
}

async function loadSchoolYears() {
  if (!currentUser.value) return

  schoolYears.value = await request('/school-years', {
    headers: scopedAuthHeaders(),
  })

  if (!schoolCalendarForm.calendarId && schoolYears.value.length > 0) {
    schoolCalendarForm.calendarId = schoolYears.value[0].id
  }
}

async function loadSchoolCalendars() {
  if (!currentUser.value) return

  schoolCalendars.value = await request('/school-calendars', {
    headers: scopedAuthHeaders(),
  })

  if (!schoolEnrollmentForm.calendarId && schoolCalendars.value.length > 0) {
    schoolEnrollmentForm.calendarId = schoolCalendars.value[0].id
  }
}

async function loadSchoolEnrollments() {
  if (!currentUser.value) return

  schoolEnrollments.value = await request('/school-enrollments', {
    headers: scopedAuthHeaders(),
  })
}

async function loadSchoolEmployments() {
  if (!currentUser.value) return

  schoolEmployments.value = await request('/school-employments', {
    headers: scopedAuthHeaders(),
  })
}

async function loadSchoolEmploymentAssignments() {
  if (!currentUser.value) return

  schoolEmploymentAssignments.value = await request('/school-employment-assignments', {
    headers: scopedAuthHeaders(),
  })
}

async function loadLocationTypes() {
  if (!currentUser.value) return

  locationTypes.value = await request('/location-types', {
    headers: scopedAuthHeaders(),
  })

  if (!locationForm.typeId && locationTypes.value.length > 0) {
    locationForm.typeId = locationTypes.value[0].id
  }
}

async function loadLocations() {
  if (!currentUser.value) return

  locations.value = await request('/locations', {
    headers: scopedAuthHeaders(),
  })

  if (!assetAssignmentForm.locationId && locations.value.length > 0) {
    assetAssignmentForm.locationId = locations.value[0].id
  }

  if (!assetCirculationForm.locationId && locations.value.length > 0) {
    assetCirculationForm.locationId = locations.value[0].id
  }
}

async function loadAssetAssignments() {
  if (!currentUser.value) return

  assetAssignments.value = await request('/asset-assignments', {
    headers: scopedAuthHeaders(),
  })
}

async function loadAssetCirculations() {
  if (!currentUser.value) return

  assetCirculations.value = await request('/asset-circulations', {
    headers: scopedAuthHeaders(),
  })
}

async function loadAssetRepairs() {
  if (!currentUser.value) return

  assetRepairs.value = await request('/asset-repairs', {
    headers: scopedAuthHeaders(),
  })
}

async function signIn() {
  isLoading.value = true
  setMessage('')

  try {
    const formData = new URLSearchParams()
    formData.set('username', signInForm.identifier)
    formData.set('password', signInForm.password)

    const data = await request('/auth/token', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    })

    storeSession(data)
    signInForm.password = ''
    await loadTenantScopeOptions()
    await loadTenants()
    await loadUsers()
    await loadAssetTypes()
    await loadAssetManufacturers()
    await loadAssetModels()
    await loadAssets()
    await loadUserGroups()
    await loadUserGroupMemberships()
    await loadAssetAssignments()
    await loadAssetCirculations()
    await loadAssetRepairs()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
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
    const data = await request('/auth/signup', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(signUpForm),
    })

    storeSession(data)
    signUpForm.password = ''
    await loadTenantScopeOptions()
    await loadTenants()
    await loadAssetTypes()
    await loadAssetManufacturers()
    await loadUsers()
    await loadUserGroups()
    await loadUserGroupMemberships()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetCirculations()
    await loadAssetRepairs()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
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
    await request('/auth/signout', { method: 'POST' })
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
    await request('/tenants', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: tenantForm.name,
      }),
    })

    tenantForm.name = ''
    await loadCurrentUser()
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
    await request('/assets', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model_id: assetForm.modelId,
        name: assetForm.name,
        serial_number: selectedAssetModelIsCountable.value ? null : assetForm.serialNumber,
        quantity: selectedAssetModelIsCountable.value ? Number(assetForm.quantity) : 1,
      }),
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

async function createAssetModel() {
  isLoading.value = true
  setMessage('')

  try {
    const createdAssetModel = await request('/asset-models', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: assetModelForm.name,
        tracking_type: assetModelForm.trackingType,
        asset_type_id: assetModelForm.assetTypeId,
        manufacturer_id: assetModelForm.manufacturerId,
        end_of_support: assetModelForm.endOfSupport || null,
      }),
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

async function createAssetManufacturer() {
  isLoading.value = true
  setMessage('')

  try {
    const createdAssetManufacturer = await request('/asset-manufacturers', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: assetManufacturerForm.name,
      }),
    })

    assetManufacturerForm.name = ''
    await loadAssetManufacturers()
    assetModelForm.manufacturerId = createdAssetManufacturer.id
  } catch (error) {
    setMessage(error.message)
  } finally {
    isLoading.value = false
  }
}

function startEditingAssetManufacturer(manufacturer) {
  if (!canManageAssetManufacturer(manufacturer)) {
    setMessage('You can only edit manufacturers owned by your tenant.')
    return
  }

  assetManufacturerEditForm.id = manufacturer.id
  assetManufacturerEditForm.name = manufacturer.name
}

function cancelEditingAssetManufacturer() {
  assetManufacturerEditForm.id = ''
  assetManufacturerEditForm.name = ''
}

async function updateAssetManufacturer(manufacturerId) {
  isLoading.value = true
  setMessage('')

  try {
    await request(`/asset-manufacturers/${manufacturerId}`, {
      method: 'PUT',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: assetManufacturerEditForm.name,
      }),
    })

    await loadAssetManufacturers()
    cancelEditingAssetManufacturer()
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
    await request(`/asset-manufacturers/${manufacturerId}`, {
      method: 'DELETE',
      headers: scopedAuthHeaders(),
    })

    if (assetManufacturerEditForm.id === manufacturerId) {
      cancelEditingAssetManufacturer()
    }

    await loadAssetManufacturers()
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
    const createdAssetType = await request('/asset-types', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: assetTypeForm.name,
        end_of_support_label: assetTypeForm.endOfSupportLabel || null,
      }),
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
    await request('/asset-assignments', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        asset_id: assetAssignmentForm.assetId,
        person_id: assetAssignmentForm.ownerType === 'person' ? assetAssignmentForm.personId : null,
        location_id:
          assetAssignmentForm.ownerType === 'location' ? assetAssignmentForm.locationId : null,
        start_date: assetAssignmentForm.startDate,
        end_date: assetAssignmentForm.endDate || null,
      }),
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

    await request('/asset-circulations', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        asset_id: assetCirculationForm.assetId,
        circulation_type: assetCirculationForm.circulationType,
        person_id: requiresPerson ? assetCirculationForm.personId : null,
        location_id: requiresLocation ? assetCirculationForm.locationId : null,
        occurred_at: assetCirculationForm.occurredAt || null,
        notes: assetCirculationForm.notes || null,
      }),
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
    await request('/asset-repairs', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        asset_id: assetRepairForm.assetId,
        title: assetRepairForm.title,
        description: assetRepairForm.description || null,
        location_id: assetRepairForm.locationId || null,
        status: assetRepairForm.status,
        priority: assetRepairForm.priority,
        reported_at: assetRepairForm.reportedAt || null,
        resolved_at: assetRepairForm.resolvedAt || null,
      }),
    })

    assetRepairForm.title = ''
    assetRepairForm.description = ''
    assetRepairForm.locationId = ''
    assetRepairForm.status = 'open'
    assetRepairForm.priority = 'normal'
    assetRepairForm.reportedAt = ''
    assetRepairForm.resolvedAt = ''
    await loadAssetRepairs()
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
    const createdPerson = await request('/persons', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({}),
    })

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
    await request('/identities', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        person_id: identityForm.personId,
        last_name: identityForm.lastName,
        first_name: identityForm.firstName,
        middle_name: identityForm.middleName || null,
      }),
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
    const createdSchool = await request('/schools', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: schoolForm.name,
      }),
    })

    schoolForm.name = ''
    await loadSchools()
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
    const createdSchoolYear = await request('/school-years', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: schoolYearForm.name,
        start: schoolYearForm.start,
        end: schoolYearForm.end,
      }),
    })

    schoolYearForm.name = ''
    schoolYearForm.start = ''
    schoolYearForm.end = ''
    await loadSchoolYears()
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
    const createdSchoolCalendar = await request('/school-calendars', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        school_id: schoolCalendarForm.schoolId,
        calendar_id: schoolCalendarForm.calendarId,
        name: schoolCalendarForm.name,
      }),
    })

    schoolCalendarForm.name = ''
    await loadSchoolCalendars()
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
    await request('/school-enrollments', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        person_id: schoolEnrollmentForm.personId,
        calendar_id: schoolEnrollmentForm.calendarId,
      }),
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
    await request('/school-employments', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        person_id: schoolEmploymentForm.personId,
        start_date: schoolEmploymentForm.startDate,
        end_date: schoolEmploymentForm.endDate || null,
      }),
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
    await request('/school-employment-assignments', {
      method: 'POST',
      headers: {
        ...scopedAuthHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        person_id: schoolEmploymentAssignmentForm.personId,
        school_id: schoolEmploymentAssignmentForm.schoolId,
        start_date: schoolEmploymentAssignmentForm.startDate,
        end_date: schoolEmploymentAssignmentForm.endDate || null,
      }),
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
    const createdLocationType = await request('/location-types', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: locationTypeForm.name,
      }),
    })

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
    await request('/user-groups', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: userGroupForm.name,
      }),
    })

    userGroupForm.name = ''
    await loadUserGroups()
    if (!userGroupMembershipForm.userGroupId && userGroups.value.length > 0) {
      userGroupMembershipForm.userGroupId = userGroups.value[0].id
    }
  } catch (error) {
    setMessage(error.message)
  } finally {
    isLoading.value = false
  }
}

async function createUserGroupMembership() {
  isLoading.value = true
  setMessage('')

  try {
    await request('/user-group-memberships', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userGroupMembershipForm.userId,
        user_group_id: userGroupMembershipForm.userGroupId,
      }),
    })

    await loadUserGroupMemberships()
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
    await request('/locations', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        parent_id: locationForm.parentId || null,
        name: locationForm.name,
        type_id: locationForm.typeId,
      }),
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

function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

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
      :class="{ 'app-frame--top-menu': isTopMenuLayout }"
    >
      <aside
        v-if="isAuthenticated && !isTopMenuLayout"
        class="left-menu"
        :class="{ 'left-menu--collapsed': isSidebarCollapsed && !isMobileViewport }"
        aria-label="Primary navigation"
      >
        <div class="menu-brand">
          <span class="menu-logo">N</span>
          <div>
            <strong>Nexus</strong>
            <span>by McGuire Technology</span>
          </div>
        </div>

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
              <div v-for="group in groupedMenu" :key="group.id" class="menu-item-group">
                <button
                  class="menu-item menu-item--top-level"
                  :class="{ active: group.active }"
                  type="button"
                  :aria-label="menuAriaLabel(group.label)"
                  :aria-haspopup="group.items.length > 0 ? 'menu' : undefined"
                  @click="runTopLevelGroup(group)"
                >
                  <component :is="group.icon" class="menu-icon" />
                  <span>{{ group.label }}</span>
                  <ChevronRight
                    v-if="group.items.filter((item) => item.type === 'item').length > 1"
                    class="menu-caret-icon"
                    aria-hidden="true"
                  />
                </button>

                <div
                  v-if="group.items.length > 0"
                  class="menu-popout"
                  role="menu"
                  :aria-label="`${group.label} submenu`"
                >
                  <template v-for="item in group.items" :key="`${group.id}-${item.label}-${item.type}`">
                    <p v-if="item.type === 'header'" class="menu-popout-header">{{ item.label }}</p>
                    <button
                      v-else
                      class="menu-item menu-item--submenu"
                      :class="{ active: item.active }"
                      type="button"
                      :aria-label="menuAriaLabel(item.label)"
                      @click="runGroupedMenuItem(item)"
                    >
                      <component :is="item.icon" class="menu-icon" />
                      <span>{{ item.label }}</span>
                    </button>
                  </template>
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
                @click="runGroupedMenuItem(item)"
              >
                <component :is="item.icon" class="menu-icon" />
                <span>{{ item.label }}</span>
              </button>
            </template>
          </div>
        </nav>

        <div class="menu-footer">
          <div v-if="currentUser" class="menu-user">
            <div v-if="tenantFilterOptions.length > 0" class="menu-item-group menu-item-group--footer">
              <button
                class="menu-item menu-item--footer-menu"
                :class="{ active: false }"
                type="button"
                :disabled="isLoading"
              >
                <Building2 class="menu-icon" />
                <div class="menu-footer-trigger-copy">
                  <strong>Tenants</strong>
                  <span class="menu-footer-trigger-value">{{ selectedTenantFilterLabel }}</span>
                </div>
                <ChevronRight class="menu-caret-icon" aria-hidden="true" />
              </button>

              <div class="menu-popout menu-popout--footer" role="menu" aria-label="Tenant filter menu">
                <div class="menu-popout-header-group">
                  <p class="menu-popout-header">Tenants</p>
                  <p class="menu-popout-caption">Manage tenants and choose what tenant data the app loads.</p>
                </div>
                <button
                  class="menu-item menu-item--submenu menu-item--footer-option"
                  :class="{ active: isTenantsPage }"
                  type="button"
                  @click="pushPath('/tenants')"
                >
                  <span>Manage tenants</span>
                </button>
                <button
                  v-for="option in tenantFilterOptions"
                  :key="option.value"
                  class="menu-item menu-item--submenu menu-item--footer-option"
                  :class="{ active: option.value === selectedTenantFilter }"
                  type="button"
                  @click="handleTenantFilterChange(option.value)"
                >
                  <span>{{ option.label }}</span>
                </button>
              </div>
            </div>

            <div class="menu-item-group menu-item-group--footer">
              <button class="menu-item menu-item--footer-menu" type="button">
                <UserRound class="menu-icon" />
                <div class="menu-footer-trigger-copy">
                  <strong>User</strong>
                  <span class="menu-footer-trigger-value">{{ currentUser.username }}</span>
                </div>
                <ChevronRight class="menu-caret-icon" aria-hidden="true" />
              </button>

              <div class="menu-popout menu-popout--footer" role="menu" aria-label="User menu">
                <div class="menu-popout-header-group">
                  <p class="menu-popout-header">User</p>
                  <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
                </div>
                <button
                  class="menu-item menu-item--submenu"
                  type="button"
                  @click="setMenuLayout('topbar')"
                >
                  <PanelTop class="menu-icon" />
                  <span>Use top bar menu</span>
                </button>
                <button
                  class="menu-item menu-item--submenu menu-item--danger"
                  type="button"
                  @click="signOut"
                >
                  <LogOut class="menu-icon" />
                  <span>Sign out</span>
                </button>
              </div>
            </div>

            <button
              class="menu-item menu-item--footer-menu"
              type="button"
              aria-label="Open docs"
              @click="openDocs"
            >
              <BookOpen class="menu-icon" />
              <div class="menu-footer-trigger-copy">
                <strong>Docs</strong>
                <span class="menu-footer-trigger-value">Project docs</span>
              </div>
            </button>
          </div>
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

      <header v-if="isAuthenticated && isTopMenuLayout" class="top-menu" aria-label="Application menu">
        <div class="top-menu-brand">
          <span class="menu-logo">N</span>
          <div>
            <strong>Nexus</strong>
            <span>by McGuire Technology</span>
          </div>
        </div>

        <div class="top-menu-search">
          <Input
            v-model="menuFilter"
            class="menu-search-input"
            type="search"
            placeholder="Filter navigation"
            aria-label="Filter navigation"
          />
        </div>

        <nav class="top-menu-nav" aria-label="Primary navigation">
          <div v-for="group in groupedMenu" :key="group.id" class="menu-item-group top-menu-group">
            <button
              class="menu-item menu-item--top-level top-menu-item"
              :class="{ active: group.active }"
              type="button"
              :aria-haspopup="group.items.length > 0 ? 'menu' : undefined"
              @click="runTopLevelGroup(group)"
            >
              <component :is="group.icon" class="menu-icon" />
              <span>{{ group.label }}</span>
            </button>

            <div
              v-if="group.items.length > 0"
              class="menu-popout top-menu-popout"
              role="menu"
              :aria-label="`${group.label} submenu`"
            >
              <template v-for="item in group.items" :key="`top-${group.id}-${item.label}-${item.type}`">
                <p v-if="item.type === 'header'" class="menu-popout-header">{{ item.label }}</p>
                <button
                  v-else
                  class="menu-item menu-item--submenu"
                  :class="{ active: item.active }"
                  type="button"
                  @click="runGroupedMenuItem(item)"
                >
                  <component :is="item.icon" class="menu-icon" />
                  <span>{{ item.label }}</span>
                </button>
              </template>
            </div>
          </div>
        </nav>

        <div class="top-menu-actions">
          <div v-if="tenantFilterOptions.length > 0" class="menu-item-group top-menu-group">
            <button class="menu-item top-menu-action" type="button" :disabled="isLoading">
              <Building2 class="menu-icon" />
              <span>{{ selectedTenantFilterLabel }}</span>
            </button>
            <div class="menu-popout top-menu-popout top-menu-popout--right" role="menu" aria-label="Tenant filter menu">
              <div class="menu-popout-header-group">
                <p class="menu-popout-header">Tenants</p>
                <p class="menu-popout-caption">Manage tenants and choose what tenant data the app loads.</p>
              </div>
              <button class="menu-item menu-item--submenu" :class="{ active: isTenantsPage }" type="button" @click="pushPath('/tenants')">
                <span>Manage tenants</span>
              </button>
              <button
                v-for="option in tenantFilterOptions"
                :key="option.value"
                class="menu-item menu-item--submenu"
                :class="{ active: option.value === selectedTenantFilter }"
                type="button"
                @click="handleTenantFilterChange(option.value)"
              >
                <span>{{ option.label }}</span>
              </button>
            </div>
          </div>

          <div class="menu-item-group top-menu-group">
            <button class="menu-item top-menu-action" type="button">
              <UserRound class="menu-icon" />
              <span>{{ currentUser.username }}</span>
            </button>
            <div class="menu-popout top-menu-popout top-menu-popout--right" role="menu" aria-label="User menu">
              <div class="menu-popout-header-group">
                <p class="menu-popout-header">User</p>
                <p class="menu-popout-caption">Signed in as {{ currentUser.email }}</p>
              </div>
              <button
                v-if="!isMobileViewport"
                class="menu-item menu-item--submenu"
                type="button"
                @click="setMenuLayout('sidebar')"
              >
                <PanelLeftOpen class="menu-icon" />
                <span>Use sidebar menu</span>
              </button>
              <button class="menu-item menu-item--submenu menu-item--danger" type="button" @click="signOut">
                <LogOut class="menu-icon" />
                <span>Sign out</span>
              </button>
            </div>
          </div>

          <button
            class="menu-item top-menu-action"
            type="button"
            aria-label="Open docs"
            title="Docs"
            @click="openDocs"
          >
            <BookOpen class="menu-icon" />
            <span>Docs</span>
          </button>
        </div>
      </header>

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
                  <Button variant="outline" @click="pushPath('/asset-repairs')">Repairs</Button>
                  <Button variant="outline" @click="pushPath('/locations')">Locations</Button>
                  <Button variant="outline" @click="pushPath('/persons')">Census</Button>
                  <Button variant="outline" @click="pushPath('/schools')">Census Edu</Button>
                  <Button variant="outline" @click="pushPath('/users')">Users</Button>
                  <Button variant="outline" @click="pushPath('/user-groups')">User groups</Button>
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
                    <p class="eyebrow">Users module</p>
                    <CardTitle>{{ users.length }}</CardTitle>
                    <CardDescription>
                      Registered accounts available from the user management page.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Users module</p>
                    <CardTitle>{{ userGroups.length }}</CardTitle>
                    <CardDescription>
                      Reusable user groups available from the user groups page.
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
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetRepairs.length }}</CardTitle>
                    <CardDescription>Repair records tracked across assets.</CardDescription>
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
                    <p class="eyebrow">Census Edu module</p>
                    <CardTitle>{{ schools.length }}</CardTitle>
                    <CardDescription>Schools available for education-specific census records.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census Edu module</p>
                    <CardTitle>{{ schoolYears.length }}</CardTitle>
                    <CardDescription>School years with start and end dates.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census Edu module</p>
                    <CardTitle>{{ schoolCalendars.length }}</CardTitle>
                    <CardDescription>School calendars connected to schools and years.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census Edu module</p>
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

          <section v-else-if="isAssetModelsPage" class="workspace workspace--wide">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Models</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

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

              <div class="master-detail-layout" :class="{ 'master-detail-layout--open': focusedAssetModel }">
                <Card class="master-panel">
                  <CardHeader>
                    <CardTitle>Asset models</CardTitle>
                    <CardDescription>{{ assetModels.length }} tracked records</CardDescription>
                  </CardHeader>
                  <CardContent>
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
                          <h3 class="object-record-card__title">{{ assetModel.name }}</h3>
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
                              <dt>End of support</dt>
                              <dd>{{ assetModelEndOfSupportDisplay(assetModel) || '-' }}</dd>
                            </div>
                            <div class="object-record-card__detail">
                              <dt>Tenant ID</dt>
                              <dd>{{ assetModel.tenant_id }}</dd>
                            </div>
                          </dl>
                        </CardContent>
                      </Card>
                    </div>
                  </CardContent>
                </Card>

                <aside v-if="focusedAssetModel" class="detail-pane" aria-label="Asset model detail">
                  <div class="detail-pane-header">
                    <div>
                      <p class="eyebrow">Asset model</p>
                      <h2 class="detail-pane-title">{{ focusedAssetModel.name }}</h2>
                      <p class="detail-pane-meta">{{ formatFieldName(focusedAssetModel.tracking_type) }}</p>
                    </div>
                    <button class="detail-pane-close" type="button" aria-label="Close detail" @click="closeAssetModelDetail">
                      ×
                    </button>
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
                        <dt>End of support</dt>
                        <dd>{{ assetModelEndOfSupportDisplay(focusedAssetModel) || '-' }}</dd>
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
                          <TableRow v-for="asset in focusedAssetModelAssets" :key="asset.id">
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

          <section v-else-if="isAssetTypesPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Types</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Asset types">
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

              <Card>
                <CardHeader>
                  <CardTitle>Asset types</CardTitle>
                  <CardDescription>{{ assetTypes.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="assetTypes.length === 0" class="record-empty-state">No asset types yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="assetType in assetTypes" :key="assetType.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ assetType.name }}</h3>
                        <p class="object-record-card__meta">{{ formatDate(assetType.created_at) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>EOS label</dt>
                            <dd>{{ assetType.end_of_support_label || '-' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ assetType.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetManufacturersPage" class="workspace workspace--wide">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Manufacturers</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Asset manufacturers">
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

              <div class="master-detail-layout" :class="{ 'master-detail-layout--open': selectedManufacturer }">
                <Card class="master-panel">
                  <CardHeader>
                    <CardTitle>Asset manufacturers</CardTitle>
                    <CardDescription>{{ assetManufacturers.length }} tracked records</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div v-if="assetManufacturers.length === 0" class="record-empty-state">No asset manufacturers yet.</div>
                    <div v-else class="asset-cards-grid master-record-grid">
                      <Card
                        v-for="manufacturer in assetManufacturers"
                        :key="manufacturer.id"
                        class="manufacturer-record-card"
                        :class="{
                          'manufacturer-record-card--shared': !canManageAssetManufacturer(manufacturer),
                          'manufacturer-record-card--selected': selectedManufacturer?.id === manufacturer.id,
                          'manufacturer-record-card--clickable': !assetManufacturerEditForm.id,
                        }"
                        @click="openManufacturerDetail(manufacturer)"
                      >
                        <CardHeader class="manufacturer-record-card__header">
                          <template v-if="assetManufacturerEditForm.id === manufacturer.id">
                            <Input
                              v-model="assetManufacturerEditForm.name"
                              autocomplete="off"
                              maxlength="120"
                              required
                              @click.stop
                            />
                          </template>
                          <template v-else>
                            <div class="manufacturer-record-card__title-row">
                              <h3 class="manufacturer-record-card__name">{{ manufacturer.name }}</h3>
                              <span v-if="!canManageAssetManufacturer(manufacturer)" class="manufacturer-record-card__badge">Shared</span>
                            </div>
                          </template>
                          <p class="manufacturer-record-card__meta">{{ formatDate(manufacturer.created_at) }}</p>
                        </CardHeader>

                        <CardFooter v-if="canManageAssetManufacturer(manufacturer)" class="manufacturer-record-card__actions">
                          <template v-if="assetManufacturerEditForm.id === manufacturer.id">
                            <Button
                              type="button"
                              :disabled="isLoading || !assetManufacturerEditForm.name.trim()"
                              @click.stop="updateAssetManufacturer(manufacturer.id)"
                            >
                              Save
                            </Button>
                            <Button type="button" variant="outline" :disabled="isLoading" @click.stop="cancelEditingAssetManufacturer">
                              Cancel
                            </Button>
                          </template>
                          <template v-else>
                            <Button
                              type="button"
                              variant="outline"
                              :disabled="isLoading"
                              @click.stop="startEditingAssetManufacturer(manufacturer)"
                            >
                              <Pencil class="manufacturer-record-card__action-icon" />
                              Edit
                            </Button>
                            <Button
                              type="button"
                              variant="outline"
                              :disabled="isLoading"
                              @click.stop="deleteAssetManufacturer(manufacturer.id)"
                            >
                              <Trash2 class="manufacturer-record-card__action-icon" />
                              Delete
                            </Button>
                          </template>
                        </CardFooter>
                      </Card>
                    </div>
                  </CardContent>
                </Card>

                <aside v-if="selectedManufacturer" class="detail-pane" aria-label="Manufacturer detail">
                  <div class="detail-pane-header">
                    <div>
                      <p class="eyebrow">Asset manufacturer</p>
                      <h2 class="detail-pane-title">{{ selectedManufacturer.name }}</h2>
                      <p class="detail-pane-meta">{{ formatDate(selectedManufacturer.created_at) }}</p>
                    </div>
                    <button class="detail-pane-close" type="button" aria-label="Close detail" @click="closeManufacturerDetail">
                      ×
                    </button>
                  </div>

                  <div class="detail-pane-body">
                    <section>
                      <h3 class="detail-pane-section-title">Asset models</h3>
                      <p class="detail-pane-section-count">{{ selectedManufacturerModels.length }} model{{ selectedManufacturerModels.length === 1 ? '' : 's' }}</p>
                      <div v-if="selectedManufacturerModels.length === 0" class="record-empty-state">
                        No asset models reference this manufacturer.
                      </div>
                      <Table v-else>
                        <TableHeader>
                          <TableRow>
                            <TableHead>Name</TableHead>
                            <TableHead>Type</TableHead>
                            <TableHead>Tracking</TableHead>
                            <TableHead class="shortcut-table-head">Open</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          <TableRow v-for="model in selectedManufacturerModels" :key="model.id">
                            <TableCell>{{ model.name }}</TableCell>
                            <TableCell>{{ assetTypeName(model.asset_type_id) }}</TableCell>
                            <TableCell>{{ formatFieldName(model.tracking_type) }}</TableCell>
                            <TableCell class="shortcut-table-cell">
                              <button
                                class="object-shortcut-button"
                                type="button"
                                :aria-label="`Open ${model.name} in asset models`"
                                :title="`Open ${model.name} in asset models`"
                                @click="navigateToAssetModel(model)"
                              >
                                <ExternalLink class="object-shortcut-icon" />
                              </button>
                            </TableCell>
                          </TableRow>
                        </TableBody>
                      </Table>
                    </section>
                  </div>
                </aside>
              </div>
            </section>
          </section>

          <section v-else-if="isAssetsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Assets</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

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

              <Card>
                <CardHeader>
                  <CardTitle>Assets</CardTitle>
                  <CardDescription>{{ assets.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="assets.length === 0" class="record-empty-state">
                    No assets yet.
                  </div>

                  <div v-else class="asset-cards-grid" role="list" aria-label="Asset records">
                    <Card v-for="asset in assets" :key="asset.id" class="asset-record-card" role="listitem">
                      <CardHeader class="asset-record-card__header">
                        <CardTitle class="asset-record-card__title">{{ asset.name }}</CardTitle>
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
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetAssignmentsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Assignments</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Asset assignments">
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

              <Card>
                <CardHeader>
                  <CardTitle>Assignments</CardTitle>
                  <CardDescription>{{ assetAssignments.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="assetAssignments.length === 0" class="record-empty-state">No assignments yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="assignment in assetAssignments" :key="assignment.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ assetName(assignment.asset_id) }}</h3>
                        <p class="object-record-card__meta">
                          {{
                            assignment.location_id
                              ? locationName(assignment.location_id)
                              : personName(assignment.person_id)
                          }}
                        </p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Start</dt>
                            <dd>{{ assignment.start_date }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>End</dt>
                            <dd>{{ assignment.end_date || '-' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Tenant ID</dt>
                            <dd>{{ assignment.tenant_id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetCirculationsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Circulations</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Asset circulations">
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

              <Card>
                <CardHeader>
                  <CardTitle>Circulations</CardTitle>
                  <CardDescription>{{ assetCirculations.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="assetCirculations.length === 0" class="record-empty-state">No circulations yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="circulation in assetCirculations" :key="circulation.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ assetName(circulation.asset_id) }}</h3>
                        <p class="object-record-card__meta">{{ formatFieldName(circulation.circulation_type) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Target</dt>
                            <dd>
                              {{
                                circulation.location_id
                                  ? locationName(circulation.location_id)
                                  : personName(circulation.person_id)
                              }}
                            </dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Occurred</dt>
                            <dd>{{ formatDate(circulation.occurred_at) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Tenant ID</dt>
                            <dd>{{ circulation.tenant_id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetRepairsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Repairs</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Asset repairs">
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

              <Card>
                <CardHeader>
                  <CardTitle>Repairs</CardTitle>
                  <CardDescription>{{ assetRepairs.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="assetRepairs.length === 0" class="record-empty-state">No repairs yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="repair in assetRepairs" :key="repair.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ repair.title }}</h3>
                        <p class="object-record-card__meta">{{ assetName(repair.asset_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Status</dt>
                            <dd>{{ formatFieldName(repair.status) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Priority</dt>
                            <dd>{{ formatFieldName(repair.priority) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Location</dt>
                            <dd>{{ repair.location_id ? locationName(repair.location_id) : '-' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Reported</dt>
                            <dd>{{ formatDate(repair.reported_at) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Resolved</dt>
                            <dd>{{ repair.resolved_at ? formatDate(repair.resolved_at) : '-' }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isLocationsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Locations module</p>
                <h1>Locations</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Locations">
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

              <Card>
                <CardHeader>
                  <CardTitle>Locations</CardTitle>
                  <CardDescription>{{ locations.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="locations.length === 0" class="record-empty-state">No locations yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="location in locations" :key="location.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ location.name }}</h3>
                        <p class="object-record-card__meta">{{ locationTypeName(location.type_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Parent</dt>
                            <dd>{{ location.parent_id ? locationName(location.parent_id) : '-' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ location.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isLocationTypesPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Locations module</p>
                <h1>Types</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Location types">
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

              <Card>
                <CardHeader>
                  <CardTitle>Location types</CardTitle>
                  <CardDescription>{{ locationTypes.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="locationTypes.length === 0" class="record-empty-state">No location types yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="locationType in locationTypes" :key="locationType.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ locationType.name }}</h3>
                        <p class="object-record-card__meta">{{ formatDate(locationType.created_at) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ locationType.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isPersonsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census module</p>
                <h1>People</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="People">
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

              <Card>
                <CardHeader>
                  <CardTitle>People</CardTitle>
                  <CardDescription>{{ persons.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="persons.length === 0" class="record-empty-state">No people yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="person in persons" :key="person.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ personName(person.id) }}</h3>
                        <p class="object-record-card__meta">{{ person.id }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Current identity ID</dt>
                            <dd>{{ person.current_identity_id || 'None' }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isIdentitiesPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census module</p>
                <h1>Identities</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Identities">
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

              <Card>
                <CardHeader>
                  <CardTitle>Identities</CardTitle>
                  <CardDescription>{{ identities.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="identities.length === 0" class="record-empty-state">No identities yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="identity in identities" :key="identity.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">
                          {{ identity.first_name }} {{ identity.middle_name || '' }} {{ identity.last_name }}
                        </h3>
                        <p class="object-record-card__meta">{{ identity.person_id }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ identity.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>Schools</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Schools">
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

                    <Button :disabled="isLoading" type="submit">Add school</Button>
                  </form>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Schools</CardTitle>
                  <CardDescription>{{ schools.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schools.length === 0" class="record-empty-state">No schools yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="school in schools" :key="school.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ school.name }}</h3>
                        <p class="object-record-card__meta">{{ formatDate(school.created_at) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ school.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolYearsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>School Years</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="School years">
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

              <Card>
                <CardHeader>
                  <CardTitle>School years</CardTitle>
                  <CardDescription>{{ schoolYears.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schoolYears.length === 0" class="record-empty-state">No school years yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="schoolYear in schoolYears" :key="schoolYear.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ schoolYear.name }}</h3>
                        <p class="object-record-card__meta">{{ schoolYear.start }} - {{ schoolYear.end }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ schoolYear.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolCalendarsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>School Calendars</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="School calendars">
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

                    <Button :disabled="isLoading || schools.length === 0 || schoolYears.length === 0" type="submit">
                      Add calendar
                    </Button>
                  </form>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>School calendars</CardTitle>
                  <CardDescription>{{ schoolCalendars.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schoolCalendars.length === 0" class="record-empty-state">No school calendars yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="schoolCalendar in schoolCalendars" :key="schoolCalendar.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ schoolCalendar.name }}</h3>
                        <p class="object-record-card__meta">{{ schoolName(schoolCalendar.school_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Calendar</dt>
                            <dd>{{ schoolYearName(schoolCalendar.calendar_id) }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ schoolCalendar.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolEnrollmentsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>School Enrollments</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="School enrollments">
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

              <Card>
                <CardHeader>
                  <CardTitle>School enrollments</CardTitle>
                  <CardDescription>{{ schoolEnrollments.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schoolEnrollments.length === 0" class="record-empty-state">No school enrollments yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="schoolEnrollment in schoolEnrollments" :key="schoolEnrollment.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ personName(schoolEnrollment.person_id) }}</h3>
                        <p class="object-record-card__meta">{{ schoolCalendarName(schoolEnrollment.calendar_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ schoolEnrollment.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolEmploymentsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>School Employments</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="School employments">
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

              <Card>
                <CardHeader>
                  <CardTitle>School employments</CardTitle>
                  <CardDescription>{{ schoolEmployments.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schoolEmployments.length === 0" class="record-empty-state">No school employments yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="schoolEmployment in schoolEmployments" :key="schoolEmployment.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ personName(schoolEmployment.person_id) }}</h3>
                        <p class="object-record-card__meta">{{ schoolEmployment.start_date }} - {{ schoolEmployment.end_date || 'Active' }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ schoolEmployment.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isSchoolEmploymentAssignmentsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census Edu module</p>
                <h1>School Employment Assignments</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="School employment assignments">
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

              <Card>
                <CardHeader>
                  <CardTitle>School employment assignments</CardTitle>
                  <CardDescription>{{ schoolEmploymentAssignments.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="schoolEmploymentAssignments.length === 0" class="record-empty-state">No school employment assignments yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card
                      v-for="schoolEmploymentAssignment in schoolEmploymentAssignments"
                      :key="schoolEmploymentAssignment.id"
                      class="object-record-card"
                    >
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ personName(schoolEmploymentAssignment.person_id) }}</h3>
                        <p class="object-record-card__meta">{{ schoolName(schoolEmploymentAssignment.school_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Start</dt>
                            <dd>{{ schoolEmploymentAssignment.start_date }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>End</dt>
                            <dd>{{ schoolEmploymentAssignment.end_date || 'Active' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ schoolEmploymentAssignment.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isTenantsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Platform</p>
                <h1>Tenants</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="Tenants">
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

              <Card>
                <CardHeader>
                  <CardTitle>Tenants</CardTitle>
                  <CardDescription>{{ tenants.length }} visible record(s)</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="tenants.length === 0" class="record-empty-state">
                    No tenant records available.
                  </div>
                  <div v-else class="tenant-cards-grid">
                    <Card v-for="tenant in tenants" :key="tenant.id" class="tenant-record-card">
                      <CardHeader class="tenant-record-card__header">
                        <CardTitle class="tenant-record-card__title">{{ tenant.name }}</CardTitle>
                        <CardDescription class="tenant-record-card__meta">
                          Created {{ formatDate(tenant.created_at) }}
                        </CardDescription>
                      </CardHeader>
                      <CardContent class="tenant-record-card__body">
                        <dl class="tenant-record-card__details">
                          <div class="tenant-record-card__detail">
                            <dt>Tenant ID</dt>
                            <dd>{{ tenant.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isUsersPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Users module</p>
                <h1>Users</h1>
              </div>
            </header>

            <section class="users-view" aria-label="Users">
              <Card>
                <CardHeader>
                  <p class="eyebrow">Signed in</p>
                  <CardTitle>{{ currentUser.username }}</CardTitle>
                  <CardDescription>
                    {{ currentUser.email }}
                    <template v-if="currentUser.person_id"> · {{ currentUser.person_id }}</template>
                  </CardDescription>
                </CardHeader>
                <CardFooter>
                  <Button variant="outline" @click="pushPath('/user-groups')">
                    Manage user groups
                  </Button>
                  <Button :disabled="isLoading" variant="outline" @click="loadUsers">
                    Refresh users
                  </Button>
                </CardFooter>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Users</CardTitle>
                  <CardDescription>{{ users.length }} registered accounts</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="users.length === 0" class="record-empty-state">No users available.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="user in users" :key="user.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ user.username }}</h3>
                        <p class="object-record-card__meta">{{ user.email }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>Person ID</dt>
                            <dd>{{ user.person_id || '-' }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Created</dt>
                            <dd>{{ formatDate(user.created_at) }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isUserGroupsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Users module</p>
                <h1>User Groups</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="User groups">
              <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
                <CardHeader class="add-sheet-header">
                  <CardTitle>Add user group</CardTitle>
                  <CardDescription>Create a reusable user group object.</CardDescription>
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

              <Card>
                <CardHeader>
                  <CardTitle>User groups</CardTitle>
                  <CardDescription>{{ userGroups.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="userGroups.length === 0" class="record-empty-state">No user groups yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="userGroup in userGroups" :key="userGroup.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ userGroup.name }}</h3>
                        <p class="object-record-card__meta">{{ formatDate(userGroup.created_at) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ userGroup.id }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
                <CardFooter>
                  <Button variant="outline" @click="pushPath('/user-group-memberships')">
                    Manage memberships
                  </Button>
                </CardFooter>
              </Card>
            </section>
          </section>

          <section v-else-if="isUserGroupMembershipsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Users module</p>
                <h1>User Group Memberships</h1>
              </div>
              <div class="topbar-actions">
                <Button type="button" @click="openAddSheet">
                  <Plus class="topbar-action-icon" />
                  Add
                </Button>
              </div>
            </header>

            <section class="management-view" aria-label="User group memberships">
              <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
                <CardHeader class="add-sheet-header">
                  <CardTitle>Add user group membership</CardTitle>
                  <CardDescription>Assign a user account to a user group.</CardDescription>
                  <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
                    ×
                  </button>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createUserGroupMembership)">
                    <Label>
                      User
                      <select
                        v-model="userGroupMembershipForm.userId"
                        class="select-control"
                        required
                        :disabled="users.length === 0"
                      >
                        <option value="" disabled>Select a user</option>
                        <option v-for="user in users" :key="user.id" :value="user.id">
                          {{ user.username }}
                        </option>
                      </select>
                    </Label>

                    <Label>
                      User group
                      <select
                        v-model="userGroupMembershipForm.userGroupId"
                        class="select-control"
                        required
                        :disabled="userGroups.length === 0"
                      >
                        <option value="" disabled>Select a user group</option>
                        <option v-for="userGroup in userGroups" :key="userGroup.id" :value="userGroup.id">
                          {{ userGroup.name }}
                        </option>
                      </select>
                    </Label>

                    <Button :disabled="isLoading || users.length === 0 || userGroups.length === 0" type="submit">
                      Add membership
                    </Button>
                  </form>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>User group memberships</CardTitle>
                  <CardDescription>{{ userGroupMemberships.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <div v-if="userGroupMemberships.length === 0" class="record-empty-state">No user group memberships yet.</div>
                  <div v-else class="object-cards-grid">
                    <Card v-for="membership in userGroupMemberships" :key="membership.id" class="object-record-card">
                      <CardHeader class="object-record-card__header">
                        <h3 class="object-record-card__title">{{ userName(membership.user_id) }}</h3>
                        <p class="object-record-card__meta">{{ userGroupName(membership.user_group_id) }}</p>
                      </CardHeader>
                      <CardContent class="object-record-card__body">
                        <dl class="object-record-card__details">
                          <div class="object-record-card__detail">
                            <dt>ID</dt>
                            <dd>{{ membership.id }}</dd>
                          </div>
                          <div class="object-record-card__detail">
                            <dt>Created</dt>
                            <dd>{{ formatDate(membership.created_at) }}</dd>
                          </div>
                        </dl>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </section>
          </section>
        </template>

      </section>
    </section>

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Nexus</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
