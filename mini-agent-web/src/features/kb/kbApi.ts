import { fetchForm, fetchJson } from '../../services/http'
import { buildUrl, endpoints } from '../../services/endpoints'
import { useSettingsStore } from '../settings/settingsStore'
import type { KBFile } from '../../types'

const getBase = () => useSettingsStore.getState().apiBase

export async function listFiles(): Promise<KBFile[]> {
  const url = buildUrl(getBase(), endpoints.kbFiles)
  return fetchJson<KBFile[]>(url, { method: 'GET' })
}

export async function uploadFile(file: File): Promise<KBFile> {
  const url = buildUrl(getBase(), endpoints.kbFiles)
  const form = new FormData()
  form.append('file', file)
  return fetchForm<KBFile>(url, form)
}
