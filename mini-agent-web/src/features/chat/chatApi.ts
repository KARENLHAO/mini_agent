import { buildUrl, endpoints } from '../../services/endpoints'
import { useSettingsStore } from '../settings/settingsStore'
import type { ChatRequest, StreamEvent } from '../../types'
import { streamChat } from './stream/streamClient'

const getBase = () => useSettingsStore.getState().apiBase

export async function streamChatRequest(
  payload: ChatRequest,
  signal: AbortSignal,
  onEvent: (event: StreamEvent) => void
) {
  const url = buildUrl(getBase(), endpoints.chatStream)
  return streamChat(url, payload, signal, onEvent)
}
