import { create } from 'zustand'
import { DEFAULT_API_BASE } from '../../services/endpoints'

export type SettingsState = {
  apiBase: string
  temperature: number
  maxSteps: number
  modelName: string
  modelApiKey: string
  setApiBase: (value: string) => void
  setTemperature: (value: number) => void
  setMaxSteps: (value: number) => void
  setModelName: (value: string) => void
  setModelApiKey: (value: string) => void
  hydrate: () => void
}

const SETTINGS_KEY = 'mini-agent-settings'

const defaultState = {
  apiBase: DEFAULT_API_BASE,
  temperature: 0.2,
  maxSteps: 6,
  modelName: '',
  modelApiKey: ''
}

export const useSettingsStore = create<SettingsState>((set) => ({
  ...defaultState,
  setApiBase: (value) =>
    set((state) => {
      const next = { ...state, apiBase: value }
      persist(next)
      return next
    }),
  setTemperature: (value) =>
    set((state) => {
      const next = { ...state, temperature: value }
      persist(next)
      return next
    }),
  setMaxSteps: (value) =>
    set((state) => {
      const next = { ...state, maxSteps: value }
      persist(next)
      return next
    }),
  setModelName: (value) =>
    set((state) => {
      const next = { ...state, modelName: value }
      persist(next)
      return next
    }),
  setModelApiKey: (value) =>
    set((state) => {
      const next = { ...state, modelApiKey: value }
      persist(next)
      return next
    }),
  hydrate: () => {
    const raw = localStorage.getItem(SETTINGS_KEY)
    if (!raw) return
    try {
      const parsed = JSON.parse(raw) as Partial<typeof defaultState>
      set((state) => ({
        ...state,
        ...parsed
      }))
    } catch {
      // ignore invalid cache
    }
  }
}))

function persist(state: {
  apiBase: string
  temperature: number
  maxSteps: number
  modelName: string
  modelApiKey: string
}) {
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(state))
}
