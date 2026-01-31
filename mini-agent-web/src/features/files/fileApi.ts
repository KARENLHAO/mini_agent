import { fetchForm, fetchJson } from '../../services/http'
import { buildUrl, endpoints } from '../../services/endpoints'
import { useSettingsStore } from '../settings/settingsStore'
import type { ConversationFile } from '../../types'

const getBase = () => useSettingsStore.getState().apiBase

export async function listConversationFiles(conversationId: string): Promise<ConversationFile[]> {
  const url = buildUrl(getBase(), endpoints.conversationFiles(conversationId))
  return fetchJson<ConversationFile[]>(url, { method: 'GET' })
}

export async function uploadConversationFile(
  conversationId: string,
  file: File
): Promise<ConversationFile> {
  const url = buildUrl(getBase(), endpoints.conversationFiles(conversationId))
  const form = new FormData()
  form.append('file', file)
  return fetchForm<ConversationFile>(url, form)
}
