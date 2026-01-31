import { create } from 'zustand'
import type { KBFile } from '../../types'
import { listFiles, uploadFile } from './kbApi'

export type KBState = {
  files: KBFile[]
  attachedByConversation: Record<string, string[]>
  isLoading: boolean
  error?: string
  loadFiles: () => Promise<void>
  getAttachedIds: (conversationId: string) => string[]
  toggleAttachment: (conversationId: string, id: string) => void
  clearAttachments: (conversationId: string) => void
  upload: (file: File) => Promise<KBFile | null>
}

export const useKBStore = create<KBState>((set, get) => ({
  files: [],
  attachedByConversation: {},
  isLoading: false,
  error: undefined,
  loadFiles: async () => {
    set({ isLoading: true, error: undefined })
    try {
      const data = await listFiles()
      set({ files: data, isLoading: false })
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false })
    }
  },
  getAttachedIds: (conversationId) => get().attachedByConversation[conversationId] ?? [],
  toggleAttachment: (conversationId, id) =>
    set((state) => {
      const current = state.attachedByConversation[conversationId] ?? []
      const exists = current.includes(id)
      return {
        attachedByConversation: {
          ...state.attachedByConversation,
          [conversationId]: exists ? current.filter((item) => item !== id) : [...current, id]
        }
      }
    }),
  clearAttachments: (conversationId) =>
    set((state) => ({
      attachedByConversation: { ...state.attachedByConversation, [conversationId]: [] }
    })),
  upload: async (file) => {
    try {
      const created = await uploadFile(file)
      set((state) => ({ files: [created, ...state.files] }))
      return created
    } catch (error) {
      set({ error: (error as Error).message })
      return null
    }
  }
}))
