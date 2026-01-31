export type Role = 'user' | 'assistant' | 'system'

export type Message = {
  id: string
  conversationId: string
  role: Role
  content: string
  attachments?: {
    file_id: string
    name: string
    mime: string
    size_bytes: number
    download_url?: string
    preview?: {
      status: string
      line_count?: number
      preview_line_count?: number
      preview_char_count?: number
      content?: string
    }
  }[]
  createdAt: string
}

export type ToolEventKind = 'tool_call' | 'tool_result' | 'error'

export type ToolEvent = {
  id: string
  conversationId: string
  kind: ToolEventKind
  callId?: string
  name?: string
  arguments?: Record<string, unknown>
  result?: unknown
  error?: string
  createdAt: string
}

export type TimelineItem =
  | { type: 'message'; payload: Message }
  | { type: 'tool'; payload: ToolEvent }

export type StreamEvent = {
  event: string
  data: unknown
}
