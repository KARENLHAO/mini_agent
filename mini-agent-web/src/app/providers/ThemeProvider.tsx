import { useEffect } from 'react'
import type React from 'react'

const THEME_KEY = 'mini-agent-theme'

export type ThemeMode = 'light' | 'dark'

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    const stored = (localStorage.getItem(THEME_KEY) as ThemeMode | null) ?? 'light'
    document.documentElement.dataset.theme = stored
  }, [])

  return <>{children}</>
}

export function setTheme(mode: ThemeMode) {
  localStorage.setItem(THEME_KEY, mode)
  document.documentElement.dataset.theme = mode
}
