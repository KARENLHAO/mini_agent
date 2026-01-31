export const DEFAULT_API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000'

export const endpoints = {
  health: '/health',
  conversations: '/conversations',
  kbFiles: '/kb/files',
  chatStream: '/chat/stream',
  conversationFiles: (conversationId: string) => `/api/conversations/${conversationId}/files`
}

export function buildUrl(base: string, path: string) {
  return `${base.replace(/\/$/, '')}${path}`
}
