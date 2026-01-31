export type Conversation = {
  id: string
  title: string
  created_at?: string
  updated_at?: string
  attached_file_ids?: string[]
}

export type KBFile = {
  id: string
  name: string
  size?: number
  created_at?: string
}

export type ConversationFile = {
  file_id: string
  name: string
  mime: string
  size_bytes: number
  role?: string
  tool_name?: string
  download_url?: string
  preview?: {
    status: string
    line_count?: number
    preview_line_count?: number
    preview_char_count?: number
    content?: string
  }
}

export type ChatRequest = {
  conversation_id: string
  message: string
  attached_file_ids: string[]
  settings: {
    temperature: number
    max_steps: number
    model?: string
    api_key?: string
  }
}
