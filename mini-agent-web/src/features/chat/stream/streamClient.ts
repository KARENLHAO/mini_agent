import { createSSEParser } from './sseParser'
import type { StreamEvent } from '../../../types'

export async function streamChat(
  url: string,
  body: Record<string, unknown>,
  signal: AbortSignal,
  onEvent: (event: StreamEvent) => void
) {
  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream'
    },
    body: JSON.stringify(body),
    signal
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || response.statusText || 'Stream request failed')
  }

  if (!response.body) {
    throw new Error('ReadableStream not supported or empty response body')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  const parser = createSSEParser(onEvent)

  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    if (value) {
      parser.feed(decoder.decode(value, { stream: true }))
    }
  }

  parser.end()
}
