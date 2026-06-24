<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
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
  UserPlus,
  UserRound,
  Users,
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
const TOKEN_STORAGE_KEY = 'nexus_token'
const LEGACY_TOKEN_STORAGE_KEY = 'assets_token'
const storedToken =
  localStorage.getItem(TOKEN_STORAGE_KEY) || localStorage.getItem(LEGACY_TOKEN_STORAGE_KEY)

const authMode = ref('signin')
const token = ref(storedToken || '')
const currentUser = ref(null)
const users = ref([])
const assets = ref([])
const assetModels = ref([])
const assetAssignments = ref([])
const assetTransactions = ref([])
const persons = ref([])
const identities = ref([])
const schools = ref([])
const schoolYears = ref([])
const schoolCalendars = ref([])
const schoolEnrollments = ref([])
const locationTypes = ref([])
const locations = ref([])
const message = ref('')
const isLoading = ref(false)
const currentPath = ref(window.location.pathname)
const hasCheckedSession = ref(false)

const signInForm = reactive({
  identifier: '',
  password: '',
})

const signUpForm = reactive({
  username: '',
  email: '',
  password: '',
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
})

const assetAssignmentForm = reactive({
  assetId: '',
  ownerType: 'location',
  personId: '',
  locationId: '',
  startDate: new Date().toISOString().slice(0, 10),
  endDate: '',
})

const assetTransactionForm = reactive({
  assetId: '',
  transactionType: 'moved_to_location',
  personId: '',
  locationId: '',
  occurredAt: '',
  notes: '',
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

const isAuthenticated = computed(() => Boolean(token.value && currentUser.value))
const messageTone = computed(() => {
  if (!message.value) return 'info'

  const value = message.value.toLowerCase()

  if (
    /(incorrect|invalid|failed|not exist|cannot|required|expired|unauthorized|error|conflict)/.test(
      value,
    )
  ) {
    return 'danger'
  }

  if (/(warning|caution|threshold|review)/.test(value)) {
    return 'warning'
  }

  if (/(success|saved|created|updated|signed out|complete|ok)/.test(value)) {
    return 'success'
  }

  return 'info'
})
const isSignInPage = computed(() => currentPath.value === '/signin')
const isDashboard = computed(() => currentPath.value === '/dashboard')
const isUsersPage = computed(() => currentPath.value === '/users')
const isAssetsPage = computed(() => currentPath.value === '/assets')
const isAssetModelsPage = computed(() => currentPath.value === '/asset-models')
const isAssetAssignmentsPage = computed(() => currentPath.value === '/asset-assignments')
const isAssetTransactionsPage = computed(() => currentPath.value === '/asset-transactions')
const isPersonsPage = computed(() => currentPath.value === '/persons')
const isIdentitiesPage = computed(() => currentPath.value === '/identities')
const isSchoolsPage = computed(() => currentPath.value === '/schools')
const isSchoolYearsPage = computed(() => currentPath.value === '/school-years')
const isSchoolCalendarsPage = computed(() => currentPath.value === '/school-calendars')
const isSchoolEnrollmentsPage = computed(() => currentPath.value === '/school-enrollments')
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
    isUsersPage.value ||
    isAssetsPage.value ||
    isAssetModelsPage.value ||
    isAssetAssignmentsPage.value ||
    isAssetTransactionsPage.value ||
    isPersonsPage.value ||
    isIdentitiesPage.value ||
    isSchoolsPage.value ||
    isSchoolYearsPage.value ||
    isSchoolCalendarsPage.value ||
    isSchoolEnrollmentsPage.value ||
    isLocationsPage.value ||
    isLocationTypesPage.value,
)

function replacePath(path) {
  window.history.replaceState({}, '', path)
  currentPath.value = path
}

function pushPath(path) {
  window.history.pushState({}, '', path)
  currentPath.value = path
}

function syncPath() {
  currentPath.value = window.location.pathname
}

function redirectToDocs() {
  window.location.replace(DOCS_URL)
}

function openDocs() {
  window.location.href = DOCS_URL
}

function redirectFromRoot() {
  if (currentPath.value !== '/') return

  if (token.value) {
    replacePath('/dashboard')
    return
  }

  redirectToDocs()
}

function setMessage(value) {
  message.value = value
}

function authHeaders() {
  return {
    Authorization: `Bearer ${token.value}`,
  }
}

function assetModelName(modelId) {
  return assetModels.value.find((assetModel) => assetModel.id === modelId)?.name || modelId
}

function assetName(assetId) {
  return assets.value.find((asset) => asset.id === assetId)?.name || assetId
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

function formatTransactionType(value) {
  return String(value)
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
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
  const response = await fetch(`${API_BASE_URL}${path}`, options)
  const data = await readResponse(response)

  if (!response.ok) {
    const detail = formatErrorDetail(data.detail)

    throw new Error(detail || 'Request failed')
  }

  return data
}

function storeSession(data) {
  token.value = data.access_token
  currentUser.value = data.user
  localStorage.setItem(TOKEN_STORAGE_KEY, data.access_token)
  localStorage.removeItem(LEGACY_TOKEN_STORAGE_KEY)
  replacePath('/dashboard')
}

async function loadCurrentUser() {
  if (!token.value) {
    if (protectedRouteActive.value) {
      replacePath('/signin')
    }

    hasCheckedSession.value = true
    return
  }

  try {
    currentUser.value = await request('/auth/me', {
      headers: authHeaders(),
    })
    await loadUsers()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetTransactions()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
    await loadSchoolEnrollments()
    await loadLocationTypes()
    await loadLocations()

    if (isSignInPage.value) {
      replacePath('/dashboard')
    }
  } catch (error) {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    localStorage.removeItem(LEGACY_TOKEN_STORAGE_KEY)
    token.value = ''
    currentUser.value = null
    setMessage(error.message)

    if (protectedRouteActive.value) {
      replacePath('/signin')
    }
  } finally {
    hasCheckedSession.value = true
  }
}

async function loadUsers() {
  if (!token.value) return

  users.value = await request('/users', {
    headers: authHeaders(),
  })
}

async function loadAssets() {
  if (!token.value) return

  assets.value = await request('/assets', {
    headers: authHeaders(),
  })

  if (!assetAssignmentForm.assetId && assets.value.length > 0) {
    assetAssignmentForm.assetId = assets.value[0].id
  }

  if (!assetTransactionForm.assetId && assets.value.length > 0) {
    assetTransactionForm.assetId = assets.value[0].id
  }
}

async function loadAssetModels() {
  if (!token.value) return

  assetModels.value = await request('/asset-models', {
    headers: authHeaders(),
  })

  if (!assetForm.modelId && assetModels.value.length > 0) {
    assetForm.modelId = assetModels.value[0].id
  }
}

async function loadPersons() {
  if (!token.value) return

  persons.value = await request('/persons', {
    headers: authHeaders(),
  })

  if (!identityForm.personId && persons.value.length > 0) {
    identityForm.personId = persons.value[0].id
  }

  if (!schoolEnrollmentForm.personId && persons.value.length > 0) {
    schoolEnrollmentForm.personId = persons.value[0].id
  }

  if (!assetAssignmentForm.personId && persons.value.length > 0) {
    assetAssignmentForm.personId = persons.value[0].id
  }

  if (!assetTransactionForm.personId && persons.value.length > 0) {
    assetTransactionForm.personId = persons.value[0].id
  }
}

async function loadIdentities() {
  if (!token.value) return

  identities.value = await request('/identities', {
    headers: authHeaders(),
  })
}

async function loadSchools() {
  if (!token.value) return

  schools.value = await request('/schools', {
    headers: authHeaders(),
  })

  if (!schoolCalendarForm.schoolId && schools.value.length > 0) {
    schoolCalendarForm.schoolId = schools.value[0].id
  }
}

async function loadSchoolYears() {
  if (!token.value) return

  schoolYears.value = await request('/school-years', {
    headers: authHeaders(),
  })

  if (!schoolCalendarForm.calendarId && schoolYears.value.length > 0) {
    schoolCalendarForm.calendarId = schoolYears.value[0].id
  }
}

async function loadSchoolCalendars() {
  if (!token.value) return

  schoolCalendars.value = await request('/school-calendars', {
    headers: authHeaders(),
  })

  if (!schoolEnrollmentForm.calendarId && schoolCalendars.value.length > 0) {
    schoolEnrollmentForm.calendarId = schoolCalendars.value[0].id
  }
}

async function loadSchoolEnrollments() {
  if (!token.value) return

  schoolEnrollments.value = await request('/school-enrollments', {
    headers: authHeaders(),
  })
}

async function loadLocationTypes() {
  if (!token.value) return

  locationTypes.value = await request('/location-types', {
    headers: authHeaders(),
  })

  if (!locationForm.typeId && locationTypes.value.length > 0) {
    locationForm.typeId = locationTypes.value[0].id
  }
}

async function loadLocations() {
  if (!token.value) return

  locations.value = await request('/locations', {
    headers: authHeaders(),
  })

  if (!assetAssignmentForm.locationId && locations.value.length > 0) {
    assetAssignmentForm.locationId = locations.value[0].id
  }

  if (!assetTransactionForm.locationId && locations.value.length > 0) {
    assetTransactionForm.locationId = locations.value[0].id
  }
}

async function loadAssetAssignments() {
  if (!token.value) return

  assetAssignments.value = await request('/asset-assignments', {
    headers: authHeaders(),
  })
}

async function loadAssetTransactions() {
  if (!token.value) return

  assetTransactions.value = await request('/asset-transactions', {
    headers: authHeaders(),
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
    await loadUsers()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetTransactions()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
    await loadSchoolEnrollments()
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
    await loadUsers()
    await loadAssetModels()
    await loadAssets()
    await loadAssetAssignments()
    await loadAssetTransactions()
    await loadPersons()
    await loadIdentities()
    await loadSchools()
    await loadSchoolYears()
    await loadSchoolCalendars()
    await loadSchoolEnrollments()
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
    await request('/auth/signout', {
      method: 'POST',
      headers: authHeaders(),
    })
  } catch (error) {
    setMessage(error.message)
  } finally {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    localStorage.removeItem(LEGACY_TOKEN_STORAGE_KEY)
    token.value = ''
    currentUser.value = null
    users.value = []
    assets.value = []
    assetModels.value = []
    assetAssignments.value = []
    assetTransactions.value = []
    persons.value = []
    identities.value = []
    schools.value = []
    schoolYears.value = []
    schoolCalendars.value = []
    schoolEnrollments.value = []
    locationTypes.value = []
    locations.value = []
    isLoading.value = false
    redirectToDocs()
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
      }),
    })

    assetModelForm.name = ''
    assetModelForm.trackingType = 'serialized'
    await loadAssetModels()
    assetForm.modelId = createdAssetModel.id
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

async function createAssetTransaction() {
  isLoading.value = true
  setMessage('')

  try {
    const requiresPerson = assetTransactionForm.transactionType === 'given_to_person'
    const requiresLocation = [
      'moved_to_location',
      'received_into_location',
      'location_confirmation',
    ].includes(assetTransactionForm.transactionType)

    await request('/asset-transactions', {
      method: 'POST',
      headers: {
        ...authHeaders(),
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        asset_id: assetTransactionForm.assetId,
        transaction_type: assetTransactionForm.transactionType,
        person_id: requiresPerson ? assetTransactionForm.personId : null,
        location_id: requiresLocation ? assetTransactionForm.locationId : null,
        occurred_at: assetTransactionForm.occurredAt || null,
        notes: assetTransactionForm.notes || null,
      }),
    })

    assetTransactionForm.occurredAt = ''
    assetTransactionForm.notes = ''
    await loadAssetTransactions()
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
        ...authHeaders(),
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
        ...authHeaders(),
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
        ...authHeaders(),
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
        ...authHeaders(),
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
  redirectFromRoot()
  await loadCurrentUser()
})

onUnmounted(() => {
  window.removeEventListener('popstate', syncPath)
})
</script>

<template>
  <main class="app-shell" :class="{ 'app-shell--framed': isAuthenticated && !isSignInPage }">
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

      <Card v-if="message" :class="['status-message', `status-message--${messageTone}`]" role="status">
        <CardContent>{{ message }}</CardContent>
      </Card>
    </section>

    <section v-else-if="protectedRouteActive" class="app-frame">
      <aside v-if="isAuthenticated" class="left-menu" aria-label="Primary navigation">
        <div class="menu-brand">
          <span class="menu-logo">N</span>
          <div>
            <strong>Nexus</strong>
            <span>by McGuire Technology</span>
          </div>
        </div>

        <nav class="menu-nav">
          <span class="menu-section-title">Platform</span>
          <button
            class="menu-item"
            :class="{ active: isDashboard }"
            type="button"
            @click="pushPath('/dashboard')"
          >
            <LayoutDashboard class="menu-icon" />
            <span>Dashboard</span>
          </button>
          <span class="menu-section-title">Assets</span>
          <button
            class="menu-item"
            :class="{ active: isAssetsPage }"
            type="button"
            @click="pushPath('/assets')"
          >
            <Boxes class="menu-icon" />
            <span>Assets</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isAssetModelsPage }"
            type="button"
            @click="pushPath('/asset-models')"
          >
            <Layers class="menu-icon" />
            <span>Models</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isAssetAssignmentsPage }"
            type="button"
            @click="pushPath('/asset-assignments')"
          >
            <ClipboardList class="menu-icon" />
            <span>Assignments</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isAssetTransactionsPage }"
            type="button"
            @click="pushPath('/asset-transactions')"
          >
            <ArrowRightLeft class="menu-icon" />
            <span>Transactions</span>
          </button>
          <span class="menu-section-title">Locations</span>
          <button
            class="menu-item"
            :class="{ active: isLocationsPage }"
            type="button"
            @click="pushPath('/locations')"
          >
            <MapPin class="menu-icon" />
            <span>Locations</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isLocationTypesPage }"
            type="button"
            @click="pushPath('/location-types')"
          >
            <Tags class="menu-icon" />
            <span>Types</span>
          </button>
          <span class="menu-section-title">Census</span>
          <button
            class="menu-item"
            :class="{ active: isPersonsPage }"
            type="button"
            @click="pushPath('/persons')"
          >
            <UserRound class="menu-icon" />
            <span>Persons</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isIdentitiesPage }"
            type="button"
            @click="pushPath('/identities')"
          >
            <IdCard class="menu-icon" />
            <span>Identities</span>
          </button>
          <span class="menu-section-title">Census Edu</span>
          <button
            class="menu-item"
            :class="{ active: isSchoolsPage }"
            type="button"
            @click="pushPath('/schools')"
          >
            <Building2 class="menu-icon" />
            <span>Schools</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isSchoolYearsPage }"
            type="button"
            @click="pushPath('/school-years')"
          >
            <CalendarRange class="menu-icon" />
            <span>Years</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isSchoolCalendarsPage }"
            type="button"
            @click="pushPath('/school-calendars')"
          >
            <CalendarDays class="menu-icon" />
            <span>Calendars</span>
          </button>
          <button
            class="menu-item"
            :class="{ active: isSchoolEnrollmentsPage }"
            type="button"
            @click="pushPath('/school-enrollments')"
          >
            <UserPlus class="menu-icon" />
            <span>Enrollments</span>
          </button>
          <span class="menu-section-title">Users</span>
          <button
            class="menu-item"
            :class="{ active: isUsersPage }"
            type="button"
            @click="pushPath('/users')"
          >
            <Users class="menu-icon" />
            <span>Users</span>
          </button>
          <button class="menu-item" type="button" @click="openDocs">
            <BookOpen class="menu-icon" />
            <span>Docs</span>
          </button>
        </nav>

        <div class="menu-footer">
          <div v-if="currentUser" class="menu-user">
            <strong>{{ currentUser.username }}</strong>
            <span>{{ currentUser.email }}</span>
          </div>
          <button class="menu-item menu-item--danger" type="button" @click="signOut">
            <LogOut class="menu-icon" />
            <span>Sign out</span>
          </button>
          <span class="app-version">{{ APP_VERSION }}</span>
        </div>
      </aside>

      <section class="app-content">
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
                <CardFooter class="gap-2">
                  <Button variant="outline" @click="pushPath('/assets')">Assets</Button>
                  <Button variant="outline" @click="pushPath('/asset-models')">Models</Button>
                  <Button variant="outline" @click="pushPath('/asset-assignments')">
                    Assignments
                  </Button>
                  <Button variant="outline" @click="pushPath('/asset-transactions')">
                    Transactions
                  </Button>
                  <Button variant="outline" @click="pushPath('/locations')">Locations</Button>
                  <Button variant="outline" @click="pushPath('/persons')">Census</Button>
                  <Button variant="outline" @click="pushPath('/schools')">Census Edu</Button>
                  <Button variant="outline" @click="pushPath('/users')">Users</Button>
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
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetAssignments.length }}</CardTitle>
                    <CardDescription>Asset ownership assignments with date ranges.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets module</p>
                    <CardTitle>{{ assetTransactions.length }}</CardTitle>
                    <CardDescription>Asset movement, receipt, maintenance, and audit events.</CardDescription>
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
                    <CardDescription>Person records with current identity pointers.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Census module</p>
                    <CardTitle>{{ identities.length }}</CardTitle>
                    <CardDescription>Name records connected to persons.</CardDescription>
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

          <section v-else-if="isAssetModelsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Models</h1>
              </div>
            </header>

            <section class="management-view" aria-label="Asset models">
              <Card>
                <CardHeader>
                  <CardTitle>Add asset model</CardTitle>
                  <CardDescription>Create a reusable model for assets.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--compact" @submit.prevent="createAssetModel">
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

                    <Button :disabled="isLoading" type="submit">Add model</Button>
                  </form>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Asset models</CardTitle>
                  <CardDescription>{{ assetModels.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>Tracking</TableHead>
                        <TableHead>ID</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="assetModel in assetModels" :key="assetModel.id">
                        <TableCell>{{ assetModel.name }}</TableCell>
                        <TableCell>{{ assetModel.tracking_type }}</TableCell>
                        <TableCell>{{ assetModel.id }}</TableCell>
                        <TableCell>{{ formatDate(assetModel.created_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="assetModels.length === 0">
                        <TableCell colspan="4">No asset models yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Assets</h1>
              </div>
            </header>

            <section class="management-view" aria-label="Assets">
              <Card>
                <CardHeader>
                  <CardTitle>Add asset</CardTitle>
                  <CardDescription>Create a basic asset record assigned to a model.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form" @submit.prevent="createAsset">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>Model</TableHead>
                        <TableHead>Serial number</TableHead>
                        <TableHead>Quantity</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="asset in assets" :key="asset.id">
                        <TableCell>{{ asset.name }}</TableCell>
                        <TableCell>{{ assetModelName(asset.model_id) }}</TableCell>
                        <TableCell>{{ asset.serial_number || '' }}</TableCell>
                        <TableCell>{{ asset.quantity }}</TableCell>
                        <TableCell>{{ formatDate(asset.created_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="assets.length === 0">
                        <TableCell colspan="5">No assets yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="Asset assignments">
              <Card>
                <CardHeader>
                  <CardTitle>Add assignment</CardTitle>
                  <CardDescription>Assign an asset to a person or location for a date range.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createAssetAssignment">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Asset</TableHead>
                        <TableHead>Owner</TableHead>
                        <TableHead>Start</TableHead>
                        <TableHead>End</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="assignment in assetAssignments" :key="assignment.id">
                        <TableCell>{{ assetName(assignment.asset_id) }}</TableCell>
                        <TableCell>
                          {{
                            assignment.location_id
                              ? locationName(assignment.location_id)
                              : personName(assignment.person_id)
                          }}
                        </TableCell>
                        <TableCell>{{ assignment.start_date }}</TableCell>
                        <TableCell>{{ assignment.end_date || '' }}</TableCell>
                      </TableRow>
                      <TableRow v-if="assetAssignments.length === 0">
                        <TableCell colspan="4">No assignments yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isAssetTransactionsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets module</p>
                <h1>Transactions</h1>
              </div>
            </header>

            <section class="management-view" aria-label="Asset transactions">
              <Card>
                <CardHeader>
                  <CardTitle>Add transaction</CardTitle>
                  <CardDescription>Record an asset movement, receipt, maintenance, or audit event.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createAssetTransaction">
                    <Label>
                      Asset
                      <select
                        v-model="assetTransactionForm.assetId"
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
                        v-model="assetTransactionForm.transactionType"
                        class="select-control"
                        required
                      >
                        <option value="given_to_person">Given to person</option>
                        <option value="moved_to_location">Moved to location</option>
                        <option value="received_into_location">Received into location</option>
                        <option value="maintenance">Maintenance</option>
                        <option value="location_confirmation">Location confirmation</option>
                      </select>
                    </Label>

                    <Label v-if="assetTransactionForm.transactionType === 'given_to_person'">
                      Person
                      <select
                        v-model="assetTransactionForm.personId"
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
                          'received_into_location',
                          'location_confirmation',
                        ].includes(assetTransactionForm.transactionType)
                      "
                    >
                      Location
                      <select
                        v-model="assetTransactionForm.locationId"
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
                      <Input v-model="assetTransactionForm.occurredAt" type="datetime-local" />
                    </Label>

                    <Label>
                      Notes
                      <Input v-model="assetTransactionForm.notes" autocomplete="off" maxlength="2000" />
                    </Label>

                    <Button
                      :disabled="
                        isLoading ||
                        assets.length === 0 ||
                        (assetTransactionForm.transactionType === 'given_to_person' &&
                          persons.length === 0) ||
                        ([
                          'moved_to_location',
                          'received_into_location',
                          'location_confirmation',
                        ].includes(assetTransactionForm.transactionType) &&
                          locations.length === 0)
                      "
                      type="submit"
                    >
                      Add transaction
                    </Button>
                  </form>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Transactions</CardTitle>
                  <CardDescription>{{ assetTransactions.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Asset</TableHead>
                        <TableHead>Type</TableHead>
                        <TableHead>Target</TableHead>
                        <TableHead>Occurred</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="transaction in assetTransactions" :key="transaction.id">
                        <TableCell>{{ assetName(transaction.asset_id) }}</TableCell>
                        <TableCell>{{ formatTransactionType(transaction.transaction_type) }}</TableCell>
                        <TableCell>
                          {{
                            transaction.location_id
                              ? locationName(transaction.location_id)
                              : personName(transaction.person_id)
                          }}
                        </TableCell>
                        <TableCell>{{ formatDate(transaction.occurred_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="assetTransactions.length === 0">
                        <TableCell colspan="4">No transactions yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="Locations">
              <Card>
                <CardHeader>
                  <CardTitle>Add location</CardTitle>
                  <CardDescription>Create a location with an optional parent.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createLocation">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>Type</TableHead>
                        <TableHead>Parent</TableHead>
                        <TableHead>ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="location in locations" :key="location.id">
                        <TableCell>{{ location.name }}</TableCell>
                        <TableCell>{{ locationTypeName(location.type_id) }}</TableCell>
                        <TableCell>{{ location.parent_id ? locationName(location.parent_id) : '' }}</TableCell>
                        <TableCell>{{ location.id }}</TableCell>
                      </TableRow>
                      <TableRow v-if="locations.length === 0">
                        <TableCell colspan="4">No locations yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="Location types">
              <Card>
                <CardHeader>
                  <CardTitle>Add location type</CardTitle>
                  <CardDescription>Create a reusable type for locations.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--compact" @submit.prevent="createLocationType">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>ID</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="locationType in locationTypes" :key="locationType.id">
                        <TableCell>{{ locationType.name }}</TableCell>
                        <TableCell>{{ locationType.id }}</TableCell>
                        <TableCell>{{ formatDate(locationType.created_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="locationTypes.length === 0">
                        <TableCell colspan="3">No location types yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          </section>

          <section v-else-if="isPersonsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Census module</p>
                <h1>Persons</h1>
              </div>
            </header>

            <section class="management-view" aria-label="Persons">
              <Card>
                <CardHeader>
                  <CardTitle>Add person</CardTitle>
                  <CardDescription>Create a person record with an optional current identity.</CardDescription>
                </CardHeader>
                <CardFooter>
                  <Button :disabled="isLoading" @click="createPerson">Add person</Button>
                </CardFooter>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Persons</CardTitle>
                  <CardDescription>{{ persons.length }} tracked records</CardDescription>
                </CardHeader>
                <CardContent>
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>ID</TableHead>
                        <TableHead>Current identity ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="person in persons" :key="person.id">
                        <TableCell>{{ person.id }}</TableCell>
                        <TableCell>{{ person.current_identity_id || 'None' }}</TableCell>
                      </TableRow>
                      <TableRow v-if="persons.length === 0">
                        <TableCell colspan="2">No persons yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="Identities">
              <Card>
                <CardHeader>
                  <CardTitle>Add identity</CardTitle>
                  <CardDescription>Create a name record for an existing person.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createIdentity">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>First name</TableHead>
                        <TableHead>Middle name</TableHead>
                        <TableHead>Last name</TableHead>
                        <TableHead>Person ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="identity in identities" :key="identity.id">
                        <TableCell>{{ identity.first_name }}</TableCell>
                        <TableCell>{{ identity.middle_name || '' }}</TableCell>
                        <TableCell>{{ identity.last_name }}</TableCell>
                        <TableCell>{{ identity.person_id }}</TableCell>
                      </TableRow>
                      <TableRow v-if="identities.length === 0">
                        <TableCell colspan="4">No identities yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="Schools">
              <Card>
                <CardHeader>
                  <CardTitle>Add school</CardTitle>
                  <CardDescription>Create a school record.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--compact" @submit.prevent="createSchool">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>ID</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="school in schools" :key="school.id">
                        <TableCell>{{ school.name }}</TableCell>
                        <TableCell>{{ school.id }}</TableCell>
                        <TableCell>{{ formatDate(school.created_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="schools.length === 0">
                        <TableCell colspan="3">No schools yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="School years">
              <Card>
                <CardHeader>
                  <CardTitle>Add school year</CardTitle>
                  <CardDescription>Create a school year date range.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createSchoolYear">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>Start</TableHead>
                        <TableHead>End</TableHead>
                        <TableHead>ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="schoolYear in schoolYears" :key="schoolYear.id">
                        <TableCell>{{ schoolYear.name }}</TableCell>
                        <TableCell>{{ schoolYear.start }}</TableCell>
                        <TableCell>{{ schoolYear.end }}</TableCell>
                        <TableCell>{{ schoolYear.id }}</TableCell>
                      </TableRow>
                      <TableRow v-if="schoolYears.length === 0">
                        <TableCell colspan="4">No school years yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="School calendars">
              <Card>
                <CardHeader>
                  <CardTitle>Add school calendar</CardTitle>
                  <CardDescription>Connect a school to a calendar year.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createSchoolCalendar">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Name</TableHead>
                        <TableHead>School</TableHead>
                        <TableHead>Calendar</TableHead>
                        <TableHead>ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="schoolCalendar in schoolCalendars" :key="schoolCalendar.id">
                        <TableCell>{{ schoolCalendar.name }}</TableCell>
                        <TableCell>{{ schoolName(schoolCalendar.school_id) }}</TableCell>
                        <TableCell>{{ schoolYearName(schoolCalendar.calendar_id) }}</TableCell>
                        <TableCell>{{ schoolCalendar.id }}</TableCell>
                      </TableRow>
                      <TableRow v-if="schoolCalendars.length === 0">
                        <TableCell colspan="4">No school calendars yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
            </header>

            <section class="management-view" aria-label="School enrollments">
              <Card>
                <CardHeader>
                  <CardTitle>Add enrollment</CardTitle>
                  <CardDescription>Enroll a person in a school calendar.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form management-form--identity" @submit.prevent="createSchoolEnrollment">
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Person ID</TableHead>
                        <TableHead>Calendar</TableHead>
                        <TableHead>ID</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="schoolEnrollment in schoolEnrollments" :key="schoolEnrollment.id">
                        <TableCell>{{ schoolEnrollment.person_id }}</TableCell>
                        <TableCell>{{ schoolCalendarName(schoolEnrollment.calendar_id) }}</TableCell>
                        <TableCell>{{ schoolEnrollment.id }}</TableCell>
                      </TableRow>
                      <TableRow v-if="schoolEnrollments.length === 0">
                        <TableCell colspan="3">No school enrollments yet.</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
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
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Username</TableHead>
                        <TableHead>Email</TableHead>
                        <TableHead>Person ID</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="user in users" :key="user.id">
                        <TableCell>{{ user.username }}</TableCell>
                        <TableCell>{{ user.email }}</TableCell>
                        <TableCell>{{ user.person_id || '' }}</TableCell>
                        <TableCell>{{ formatDate(user.created_at) }}</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          </section>
        </template>

        <Card v-if="message" :class="['status-message', `status-message--${messageTone}`]" role="status">
          <CardContent>{{ message }}</CardContent>
        </Card>
      </section>
    </section>

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Nexus</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
