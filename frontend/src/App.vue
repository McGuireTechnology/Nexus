<script setup>
import { Sonner } from '@/components/ui/sonner'
import AuthPanel from '@/components/AuthPanel.vue'
import AuthenticatedAppShell from '@/components/shell/AuthenticatedAppShell.vue'
import { useNexusApp } from '@/application/useNexusApp'

const app = useNexusApp()
const {
  APP_VERSION,
  authMode,
  currentUser,
  hasCheckedSession,
  isAuthenticated,
  isLoading,
  isSignInPage,
  protectedRouteActive,
  signIn,
  signInForm,
  signUp,
  signUpForm,
} = app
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

    <AuthenticatedAppShell v-else-if="protectedRouteActive" :app="app" />

    <section v-else-if="hasCheckedSession" class="workspace not-found">
      <p class="eyebrow">Nexus</p>
      <h1>Page not found</h1>
    </section>
  </main>
</template>
