<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://api.localhost'
const DOCS_URL = import.meta.env.VITE_DOCS_URL || 'http://127.0.0.1:5173/'
const storedToken = localStorage.getItem('assets_token')

const authMode = ref('signin')
const token = ref(storedToken || '')
const currentUser = ref(null)
const users = ref([])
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

const isAuthenticated = computed(() => Boolean(token.value && currentUser.value))
const isSignInPage = computed(() => currentPath.value === '/signin')
const isDashboard = computed(() => currentPath.value === '/dashboard')
const isUsersPage = computed(() => currentPath.value === '/users')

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
    if (isDashboard.value || isUsersPage.value) {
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

    if (isSignInPage.value) {
      replacePath('/dashboard')
    }
  } catch (error) {
    localStorage.removeItem('assets_token')
    token.value = ''
    currentUser.value = null
    setMessage(error.message)

    if (isDashboard.value || isUsersPage.value) {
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
    isLoading.value = false
    redirectToDocs()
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
  <main class="app-shell">
    <section v-if="isSignInPage" class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">Assets</p>
          <h1>Sign in</h1>
        </div>
      </header>

      <section class="auth-layout" aria-label="Authentication">
        <div class="auth-panel">
          <div class="tabs" role="tablist" aria-label="Authentication mode">
            <button
              :class="{ active: authMode === 'signin' }"
              type="button"
              role="tab"
              @click="authMode = 'signin'"
            >
              Sign in
            </button>
            <button
              :class="{ active: authMode === 'signup' }"
              type="button"
              role="tab"
              @click="authMode = 'signup'"
            >
              Sign up
            </button>
          </div>

          <form v-if="authMode === 'signin'" class="form-stack" @submit.prevent="signIn">
            <label>
              Username or email
              <input v-model="signInForm.identifier" autocomplete="username" required />
            </label>

            <label>
              Password
              <input
                v-model="signInForm.password"
                autocomplete="current-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Sign in
            </button>
          </form>

          <form v-else class="form-stack" @submit.prevent="signUp">
            <label>
              Username
              <input v-model="signUpForm.username" autocomplete="username" minlength="3" required />
            </label>

            <label>
              Email
              <input v-model="signUpForm.email" autocomplete="email" required type="email" />
            </label>

            <label>
              Password
              <input
                v-model="signUpForm.password"
                autocomplete="new-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Create account
            </button>
          </form>
        </div>
      </section>

      <p v-if="message" class="status-message" role="status">{{ message }}</p>
    </section>

    <section v-else-if="isDashboard" class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">Assets</p>
          <h1>Dashboard</h1>
        </div>

        <button v-if="isAuthenticated" class="secondary-button" type="button" @click="signOut">
          Sign out
        </button>
      </header>

      <section v-if="!isAuthenticated" class="auth-layout" aria-label="Authentication">
        <div class="auth-panel">
          <div class="tabs" role="tablist" aria-label="Authentication mode">
            <button
              :class="{ active: authMode === 'signin' }"
              type="button"
              role="tab"
              @click="authMode = 'signin'"
            >
              Sign in
            </button>
            <button
              :class="{ active: authMode === 'signup' }"
              type="button"
              role="tab"
              @click="authMode = 'signup'"
            >
              Sign up
            </button>
          </div>

          <form v-if="authMode === 'signin'" class="form-stack" @submit.prevent="signIn">
            <label>
              Username or email
              <input v-model="signInForm.identifier" autocomplete="username" required />
            </label>

            <label>
              Password
              <input
                v-model="signInForm.password"
                autocomplete="current-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Sign in
            </button>
          </form>

          <form v-else class="form-stack" @submit.prevent="signUp">
            <label>
              Username
              <input v-model="signUpForm.username" autocomplete="username" minlength="3" required />
            </label>

            <label>
              Email
              <input v-model="signUpForm.email" autocomplete="email" required type="email" />
            </label>

            <label>
              Password
              <input
                v-model="signUpForm.password"
                autocomplete="new-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Create account
            </button>
          </form>
        </div>
      </section>

      <section v-else class="dashboard-view" aria-label="Dashboard">
        <div class="current-user">
          <div>
            <p class="eyebrow">Signed in</p>
            <h2>{{ currentUser.username }}</h2>
            <p>{{ currentUser.email }}</p>
          </div>

          <button class="secondary-button" type="button" @click="pushPath('/users')">
            Manage users
          </button>
        </div>

        <div class="dashboard-grid">
          <article class="dashboard-panel">
            <p class="eyebrow">Users</p>
            <h2>{{ users.length }}</h2>
            <p>Registered accounts available from the user management page.</p>
          </article>

          <article class="dashboard-panel">
            <p class="eyebrow">API</p>
            <h2>Connected</h2>
            <p>Authentication and user records are served by the backend API.</p>
          </article>

          <article class="dashboard-panel">
            <p class="eyebrow">Docs</p>
            <h2>Ready</h2>
            <p>Project documentation is available from the docs route.</p>
          </article>
        </div>
      </section>

      <p v-if="message" class="status-message" role="status">{{ message }}</p>
    </section>

    <section v-else-if="isUsersPage" class="workspace">
      <header class="topbar">
        <div>
          <p class="eyebrow">Assets</p>
          <h1>User Management</h1>
        </div>

        <div class="topbar-actions">
          <button class="secondary-button" type="button" @click="pushPath('/dashboard')">
            Dashboard
          </button>
          <button v-if="isAuthenticated" class="secondary-button" type="button" @click="signOut">
            Sign out
          </button>
        </div>
      </header>

      <section v-if="!isAuthenticated" class="auth-layout" aria-label="Authentication">
        <div class="auth-panel">
          <div class="tabs" role="tablist" aria-label="Authentication mode">
            <button
              :class="{ active: authMode === 'signin' }"
              type="button"
              role="tab"
              @click="authMode = 'signin'"
            >
              Sign in
            </button>
            <button
              :class="{ active: authMode === 'signup' }"
              type="button"
              role="tab"
              @click="authMode = 'signup'"
            >
              Sign up
            </button>
          </div>

          <form v-if="authMode === 'signin'" class="form-stack" @submit.prevent="signIn">
            <label>
              Username or email
              <input v-model="signInForm.identifier" autocomplete="username" required />
            </label>

            <label>
              Password
              <input
                v-model="signInForm.password"
                autocomplete="current-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Sign in
            </button>
          </form>

          <form v-else class="form-stack" @submit.prevent="signUp">
            <label>
              Username
              <input v-model="signUpForm.username" autocomplete="username" minlength="3" required />
            </label>

            <label>
              Email
              <input v-model="signUpForm.email" autocomplete="email" required type="email" />
            </label>

            <label>
              Password
              <input
                v-model="signUpForm.password"
                autocomplete="new-password"
                minlength="8"
                required
                type="password"
              />
            </label>

            <button class="primary-button" :disabled="isLoading" type="submit">
              Create account
            </button>
          </form>
        </div>
      </section>

      <section v-else class="users-view" aria-label="Users">
        <div class="current-user">
          <div>
            <p class="eyebrow">Signed in</p>
            <h2>{{ currentUser.username }}</h2>
            <p>{{ currentUser.email }}</p>
          </div>

          <button class="secondary-button" :disabled="isLoading" type="button" @click="loadUsers">
            Refresh users
          </button>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Username</th>
                <th>Email</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id">
                <td>{{ user.username }}</td>
                <td>{{ user.email }}</td>
                <td>{{ formatDate(user.created_at) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <p v-if="message" class="status-message" role="status">{{ message }}</p>
    </section>

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Assets</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
