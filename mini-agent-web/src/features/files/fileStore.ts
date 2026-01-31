import { create } from 'zustand'
import type { ConversationFile } from '../../types'
import { listConversationFiles, uploadConversationFile } from './fileApi'

export type FileState = {
  filesByConversation: Record<string, ConversationFile[]>
  pendingByConversation: Record<string, string[]>
  isLoading: boolean
  error?: string
  loadConversationFiles: (conversationId: string) => Promise<void>
  getConversationFiles: (conversationId: string) => ConversationFile[]
  getPendingFiles: (conversationId: string) => ConversationFile[]
  addPending: (conversationId: string, fileId: string) => void
  removePending: (conversationId: string, fileId: string) => void
  clearPending: (conversationId: string) => void
  uploadFile: (conversationId: string, file: File) => Promise<ConversationFile | null>
  clearConversation: (conversationId: string) => void
}

export const useFileStore = create<FileState>((set, get) => ({
  filesByConversation: {},
  pendingByConversation: {},
  isLoading: false,
  error: undefined,
  loadConversationFiles: async (conversationId) => {
    if (!conversationId) return
    set({ isLoading: true, error: undefined })
    try {
      const data = await listConversationFiles(conversationId)
      set((state) => ({
        filesByConversation: { ...state.filesByConversation, [conversationId]: data },
        isLoading: false
      }))
    } catch (error) {
      set({ error: (error as Error).message, isLoading: false })
    }
  },
  getConversationFiles: (conversationId) => get().filesByConversation[conversationId] ?? [],
  getPendingFiles: (conversationId) => {
    const pendingIds = get().pendingByConversation[conversationId] ?? []
    const files = get().filesByConversation[conversationId] ?? []
    return files.filter((file) => pendingIds.includes(file.file_id))
  },
  addPending: (conversationId, fileId) =>
    set((state) => {
      const current = state.pendingByConversation[conversationId] ?? []
      if (current.includes(fileId)) {
        return state
      }
      return {
        pendingByConversation: {
          ...state.pendingByConversation,
          [conversationId]: [...current, fileId]
        }
      }
    }),
  removePending: (conversationId, fileId) =>
    set((state) => {
      const current = state.pendingByConversation[conversationId] ?? []
      return {
        pendingByConversation: {
          ...state.pendingByConversation,
          [conversationId]: current.filter((id) => id !== fileId)
        }
      }
    }),
  clearPending: (conversationId) =>
    set((state) => ({
      pendingByConversation: { ...state.pendingByConversation, [conversationId]: [] }
    })),
  uploadFile: async (conversationId, file) => {
    if (!conversationId) return null
    try {
      const created = await uploadConversationFile(conversationId, file)
      set((state) => {
        const existing = state.filesByConversation[conversationId] ?? []
        return {
          filesByConversation: {
            ...state.filesByConversation,
            [conversationId]: [created, ...existing]
          }
        }
      })
      get().addPending(conversationId, created.file_id)
      return created
    } catch (error) {
      set({ error: (error as Error).message })
      return null
    }
  },
  clearConversation: (conversationId) =>
    set((state) => ({
      filesByConversation: { ...state.filesByConversation, [conversationId]: [] },
      pendingByConversation: { ...state.pendingByConversation, [conversationId]: [] }
    }))
}))
