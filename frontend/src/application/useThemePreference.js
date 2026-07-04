import { computed, ref } from 'vue'

const THEME_STORAGE_KEY = 'nexus-theme'

function normalizedTheme(value) {
  return value === 'light' || value === 'dark' ? value : ''
}

export function useThemePreference() {
  const colorSchemeQuery = window.matchMedia('(prefers-color-scheme: dark)')
  const storedThemePreference = normalizedTheme(window.localStorage.getItem(THEME_STORAGE_KEY))
  const theme = ref(storedThemePreference || (colorSchemeQuery.matches ? 'dark' : 'light'))
  const isDarkMode = computed(() => theme.value === 'dark')
  const themeToggleLabel = computed(() =>
    isDarkMode.value ? 'Switch to light mode' : 'Switch to dark mode',
  )

  function applyTheme(nextTheme) {
    document.documentElement.classList.toggle('dark', nextTheme === 'dark')
    document.documentElement.dataset.theme = nextTheme
    document.documentElement.style.colorScheme = nextTheme
  }

  function getStoredThemePreference() {
    return normalizedTheme(window.localStorage.getItem(THEME_STORAGE_KEY))
  }

  function syncSystemTheme(event) {
    if (getStoredThemePreference()) return

    theme.value = event.matches ? 'dark' : 'light'
    applyTheme(theme.value)
  }

  function toggleTheme() {
    theme.value = isDarkMode.value ? 'light' : 'dark'
    window.localStorage.setItem(THEME_STORAGE_KEY, theme.value)
    applyTheme(theme.value)
  }

  applyTheme(theme.value)

  return {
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
  }
}
