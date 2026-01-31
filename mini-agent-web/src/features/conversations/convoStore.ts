import { create } from 'zustand'
import type { Conversation } from '../../types'
import {
  createConversation,
  deleteConversation,
  listConversations,
  updateConversation
} from './convoApi'

export type ConvoState = {
  conversations: Conversation[]
  currentId?: string
  isLoading: boolean
  error?: string
  loadConversations: () => Promise<void>
  setCurrent: (id: string) => void
  createNew: () => Promise<Conversation | null>
  rename: (id: string, title: string) => Promise<void>
  remove: (id: string) => Promise<void>
}

export const useConvoStore = create<ConvoState>((set, get) => ({
  conversations: [],
  currentId: undefined,
  isLoading: false,
  error: undefined,
  loadConversations: async () => {
    set({ isLoading: true, error: undefined })
    try {
      const data = await listConversations()
      if (data.length === 0) {
        const created = await createConversation('New Chat')
        set({ conversations: [created], currentId: created.id, isLoading: false })
        return
      }

      const current = get().currentId
      set({
        conversations: data,
        currentId: current && data.find((c) => c.id === current) ? current : data[0]?.id,
        isLoading: false
      })
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false })
    }
  },
  setCurrent: (id) => set({ currentId: id }),
  createNew: async () => {
    try {
      const created = await createConversation('New Chat')
      set((state) => ({
        conversations: [created, ...state.conversations],
        currentId: created.id
      }))
      return created
    } catch (error) {
      set({ error: (error as Error).message })
      return null
    }
  },
  rename: async (id, title) => {
    try {
      const updated = await updateConversation(id, title)
      set((state) => ({
        conversations: state.conversations.map((item) => (item.id === id ? updated : item))
      }))
    } catch (error) {
      set({ error: (error as Error).message })
    }
  },
  remove: async (id) => {
    try {
      await deleteConversation(id)
      set((state) => {
        const remaining = state.conversations.filter((item) => item.id !== id)
        return {
          conversations: remaining,
          currentId: remaining[0]?.id
        }
      })
    } catch (error) {
      set({ error: (error as Error).message })
    }
  }
}))
