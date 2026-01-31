import type { StreamEvent } from '../../../types'

type ParserHandler = (event: StreamEvent) => void

export function createSSEParser(handler: ParserHandler) {
  let buffer = ''

  const feed = (chunk: string) => {
    buffer += chunk

    let separatorIndex = buffer.search(/\r?\n\r?\n/)
    while (separatorIndex !== -1) {
      const block = buffer.slice(0, separatorIndex)
      buffer = buffer.slice(separatorIndex).replace(/^\r?\n\r?\n/, '')

      const parsed = parseBlock(block)
      if (parsed) {
        handler(parsed)
      }

      separatorIndex = buffer.search(/\r?\n\r?\n/)
    }
  }

  const end = () => {
    if (buffer.trim().length === 0) return
    const parsed = parseBlock(buffer)
    if (parsed) handler(parsed)
    buffer = ''
  }

  return { feed, end }
}

function parseBlock(block: string): StreamEvent | null {
  const lines = block.split(/\r?\n/)
  let event = 'message'
  const dataLines: string[] = []

  for (const line of lines) {
    if (!line.trim()) continue
    if (line.startsWith('event:')) {
      event = line.replace('event:', '').trim()
      continue
    }
    if (line.startsWith('data:')) {
      dataLines.push(line.replace('data:', '').trim())
    }
  }

  if (dataLines.length === 0) return null
  const dataText = dataLines.join('\n')
  let data: unknown = dataText
  try {
    data = JSON.parse(dataText)
  } catch {
    data = dataText
  }

  return { event, data }
}
