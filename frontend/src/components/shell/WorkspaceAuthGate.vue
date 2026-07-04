<script setup>
import AuthPanel from '@/components/AuthPanel.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  authMode,
  isLoading,
  signIn,
  signInForm,
  signUp,
  signUpForm,
} = app
</script>

<template>
  <section class="auth-layout" aria-label="Authentication">
    <AuthPanel
      v-model:auth-mode="authMode"
      :is-loading="isLoading"
      :sign-in-form="signInForm"
      :sign-up-form="signUpForm"
      @sign-in="signIn"
      @sign-up="signUp"
    />
  </section>
</template>
