<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { BookOpen, Boxes, LayoutDashboard, LogOut, Users } from '@lucide/vue'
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
const storedToken = localStorage.getItem('assets_token')

const authMode = ref('signin')
const token = ref(storedToken || '')
const currentUser = ref(null)
const users = ref([])
const assets = ref([])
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
  name: '',
  serialNumber: '',
})

const isAuthenticated = computed(() => Boolean(token.value && currentUser.value))
const isSignInPage = computed(() => currentPath.value === '/signin')
const isDashboard = computed(() => currentPath.value === '/dashboard')
const isUsersPage = computed(() => currentPath.value === '/users')
const isAssetsPage = computed(() => currentPath.value === '/assets')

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
    const detail = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg).join(' ')
      : data.detail

    throw new Error(detail || 'Request failed')
  }

  return data
}

function storeSession(data) {
  token.value = data.access_token
  currentUser.value = data.user
  localStorage.setItem('assets_token', data.access_token)
  replacePath('/dashboard')
}

async function loadCurrentUser() {
  if (!token.value) {
    if (isDashboard.value || isUsersPage.value || isAssetsPage.value) {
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
    await loadAssets()

    if (isSignInPage.value) {
      replacePath('/dashboard')
    }
  } catch (error) {
    localStorage.removeItem('assets_token')
    token.value = ''
    currentUser.value = null
    setMessage(error.message)

    if (isDashboard.value || isUsersPage.value || isAssetsPage.value) {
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
    await loadAssets()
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
    await loadAssets()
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
    localStorage.removeItem('assets_token')
    token.value = ''
    currentUser.value = null
    users.value = []
    assets.value = []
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
        name: assetForm.name,
        serial_number: assetForm.serialNumber,
      }),
    })

    assetForm.name = ''
    assetForm.serialNumber = ''
    await loadAssets()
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
          <p class="eyebrow">Assets</p>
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

      <Card v-if="message" class="status-message" role="status">
        <CardContent>{{ message }}</CardContent>
      </Card>
    </section>

    <section v-else-if="isDashboard || isAssetsPage || isUsersPage" class="app-frame">
      <aside v-if="isAuthenticated" class="left-menu" aria-label="Primary navigation">
        <div class="menu-brand">
          <span class="menu-logo">A</span>
          <div>
            <strong>Assets</strong>
            <span>by McGuire Technology</span>
          </div>
        </div>

        <nav class="menu-nav">
          <button
            class="menu-item"
            :class="{ active: isDashboard }"
            type="button"
            @click="pushPath('/dashboard')"
          >
            <LayoutDashboard class="menu-icon" />
            <span>Dashboard</span>
          </button>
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
                <p class="eyebrow">Assets</p>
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
                  <Button variant="outline" @click="pushPath('/users')">Manage users</Button>
                  <Button variant="outline" @click="pushPath('/assets')">Manage assets</Button>
                </CardFooter>
              </Card>

              <div class="dashboard-grid">
                <Card>
                  <CardHeader>
                    <p class="eyebrow">Assets</p>
                    <CardTitle>{{ assets.length }}</CardTitle>
                    <CardDescription>Tracked assets with names and serial numbers.</CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Users</p>
                    <CardTitle>{{ users.length }}</CardTitle>
                    <CardDescription>
                      Registered accounts available from the user management page.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">API</p>
                    <CardTitle>Connected</CardTitle>
                    <CardDescription>
                      Authentication and records are served by the backend API.
                    </CardDescription>
                  </CardHeader>
                </Card>

                <Card>
                  <CardHeader>
                    <p class="eyebrow">Docs</p>
                    <CardTitle>Ready</CardTitle>
                    <CardDescription>Project documentation is available from the docs route.</CardDescription>
                  </CardHeader>
                </Card>
              </div>
            </section>
          </section>

          <section v-else-if="isAssetsPage" class="workspace">
            <header class="topbar">
              <div>
                <p class="eyebrow">Assets</p>
                <h1>Asset Management</h1>
              </div>
            </header>

            <section class="management-view" aria-label="Assets">
              <Card>
                <CardHeader>
                  <CardTitle>Add asset</CardTitle>
                  <CardDescription>Create a basic asset record with a name and serial number.</CardDescription>
                </CardHeader>
                <CardContent>
                  <form class="management-form" @submit.prevent="createAsset">
                    <Label>
                      Name
                      <Input v-model="assetForm.name" autocomplete="off" maxlength="120" required />
                    </Label>

                    <Label>
                      Serial number
                      <Input
                        v-model="assetForm.serialNumber"
                        autocomplete="off"
                        maxlength="120"
                        required
                      />
                    </Label>

                    <Button :disabled="isLoading" type="submit">Add asset</Button>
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
                        <TableHead>Serial number</TableHead>
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="asset in assets" :key="asset.id">
                        <TableCell>{{ asset.name }}</TableCell>
                        <TableCell>{{ asset.serial_number }}</TableCell>
                        <TableCell>{{ formatDate(asset.created_at) }}</TableCell>
                      </TableRow>
                      <TableRow v-if="assets.length === 0">
                        <TableCell colspan="3">No assets yet.</TableCell>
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
                <p class="eyebrow">Assets</p>
                <h1>User Management</h1>
              </div>
            </header>

            <section class="users-view" aria-label="Users">
              <Card>
                <CardHeader>
                  <p class="eyebrow">Signed in</p>
                  <CardTitle>{{ currentUser.username }}</CardTitle>
                  <CardDescription>{{ currentUser.email }}</CardDescription>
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
                        <TableHead>Created</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      <TableRow v-for="user in users" :key="user.id">
                        <TableCell>{{ user.username }}</TableCell>
                        <TableCell>{{ user.email }}</TableCell>
                        <TableCell>{{ formatDate(user.created_at) }}</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </section>
          </section>
        </template>

        <Card v-if="message" class="status-message" role="status">
          <CardContent>{{ message }}</CardContent>
        </Card>
      </section>
    </section>

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Assets</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
