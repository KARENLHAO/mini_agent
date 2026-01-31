import { fetchJson } from '../../services/http'
import { buildUrl, endpoints } from '../../services/endpoints'
import { useSettingsStore } from '../settings/settingsStore'
import type { Conversation } from '../../types'

const getBase = () => useSettingsStore.getState().apiBase

export async function listConversations(): Promise<Conversation[]> {
  const url = buildUrl(getBase(), endpoints.conversations)
  return fetchJson<Conversation[]>(url, { method: 'GET' })
}

export async function createConversation(title = 'New Chat'): Promise<Conversation> {
  const url = buildUrl(getBase(), endpoints.conversations)
  return fetchJson<Conversation>(url, {
    method: 'POST',
    body: JSON.stringify({ title })
  })
}

export async function updateConversation(id: string, title: string): Promise<Conversation> {
  const url = buildUrl(getBase(), `${endpoints.conversations}/${id}`)
  return fetchJson<Conversation>(url, {
    method: 'PATCH',
    body: JSON.stringify({ title })
  })
}

export async function deleteConversation(id: string): Promise<void> {
  const url = buildUrl(getBase(), `${endpoints.conversations}/${id}`)
  await fetchJson(url, { method: 'DELETE' })
}
