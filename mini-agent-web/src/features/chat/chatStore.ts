import { create } from 'zustand'
import { nanoid } from 'nanoid'
import type { ChatRequest, Message, TimelineItem, ToolEvent, StreamEvent, ConversationFile } from '../../types'
import { appendDelta, appendMessage, appendToolEvent } from './reducers'
import { streamChatRequest } from './chatApi'

export type ChatState = {
  itemsByConversation: Record<string, TimelineItem[]>
  activeAssistantMessageId?: string
  isStreaming: boolean
  abortController?: AbortController | null
  toolCallMap: Record<string, Record<string, { name?: string; arguments?: Record<string, unknown> }>>
  error?: string
  sendMessage: (
    conversationId: string,
    content: string,
    attachedFileIds: string[],
    settings: { temperature: number; max_steps: number; model?: string; api_key?: string },
    attachments?: ConversationFile[]
  ) => Promise<void>
  stopStream: () => void
  clearConversation: (conversationId: string) => void
}

function now() {
  return new Date().toISOString()
}

export const useChatStore = create<ChatState>((set, get) => ({
  itemsByConversation: {},
  activeAssistantMessageId: undefined,
  isStreaming: false,
  abortController: null,
  toolCallMap: {},
  error: undefined,
  sendMessage: async (conversationId, content, attachedFileIds, settings, attachments) => {
    if (!conversationId) return
    if (!content.trim()) return
    if (get().isStreaming) return

    const userMessage: Message = {
      id: nanoid(),
      conversationId,
      role: 'user',
      content,
      attachments,
      createdAt: now()
    }

    const assistantMessage: Message = {
      id: nanoid(),
      conversationId,
      role: 'assistant',
      content: '',
      createdAt: now()
    }

    const controller = new AbortController()

    set((state) => {
      const items = state.itemsByConversation[conversationId] ?? []
      const withUser = appendMessage(items, userMessage)
      const withAssistant = appendMessage(withUser, assistantMessage)
      return {
        itemsByConversation: {
          ...state.itemsByConversation,
          [conversationId]: withAssistant
        },
        activeAssistantMessageId: assistantMessage.id,
        isStreaming: true,
        abortController: controller,
        error: undefined
      }
    })

    const payload: ChatRequest = {
      conversation_id: conversationId,
      message: content,
      attached_file_ids: attachedFileIds,
      settings: {
        temperature: settings.temperature,
        max_steps: settings.max_steps,
        model: settings.model,
        api_key: settings.api_key
      }
    }

    const handleEvent = (event: StreamEvent) => {
      const eventName = event.event
      const data = (event.data ?? {}) as {
        text?: string
        call_id?: string
        name?: string
        arguments?: Record<string, unknown>
        result?: unknown
        error?: string
        message?: string
      }
      if (eventName === 'message_delta') {
        const text = data?.text ?? ''
        const activeId = get().activeAssistantMessageId
        if (!activeId) return
        set((state) => {
          const items = state.itemsByConversation[conversationId] ?? []
          return {
            itemsByConversation: {
              ...state.itemsByConversation,
              [conversationId]: appendDelta(items, activeId, text)
            }
          }
        })
        return
      }

      if (eventName === 'tool_call') {
        const callId = data?.call_id
        const toolEvent: ToolEvent = {
          id: nanoid(),
          conversationId,
          kind: 'tool_call',
          callId,
          name: data?.name,
          arguments: data?.arguments,
          createdAt: now()
        }
        set((state) => ({
          itemsByConversation: {
            ...state.itemsByConversation,
            [conversationId]: appendToolEvent(
              state.itemsByConversation[conversationId] ?? [],
              toolEvent
            )
          },
          toolCallMap: {
            ...state.toolCallMap,
            [conversationId]: {
              ...(state.toolCallMap[conversationId] ?? {}),
              [callId]: { name: data?.name, arguments: data?.arguments }
            }
          }
        }))
        return
      }

      if (eventName === 'tool_result') {
        const callId = data?.call_id
        const lookup = get().toolCallMap[conversationId]?.[callId]
        const toolEvent: ToolEvent = {
          id: nanoid(),
          conversationId,
          kind: 'tool_result',
          callId,
          name: lookup?.name,
          arguments: lookup?.arguments,
          result: data?.result,
          error: data?.error,
          createdAt: now()
        }
        set((state) => ({
          itemsByConversation: {
            ...state.itemsByConversation,
            [conversationId]: appendToolEvent(
              state.itemsByConversation[conversationId] ?? [],
              toolEvent
            )
          }
        }))
        return
      }

      if (eventName === 'error') {
        const toolEvent: ToolEvent = {
          id: nanoid(),
          conversationId,
          kind: 'error',
          error: data?.message ?? 'Stream error',
          createdAt: now()
        }
        set((state) => ({
          itemsByConversation: {
            ...state.itemsByConversation,
            [conversationId]: appendToolEvent(
              state.itemsByConversation[conversationId] ?? [],
              toolEvent
            )
          },
          error: data?.message ?? 'Stream error'
        }))
        return
      }

      if (eventName === 'done') {
        set({ isStreaming: false, activeAssistantMessageId: undefined, abortController: null })
      }
    }

    try {
      await streamChatRequest(payload, controller.signal, handleEvent)
      set({ isStreaming: false, activeAssistantMessageId: undefined, abortController: null })
    } catch (error) {
      if (controller.signal.aborted) {
        set({ isStreaming: false, activeAssistantMessageId: undefined, abortController: null })
        return
      }
      const message = (error as Error).message || 'Stream failed'
      const toolEvent: ToolEvent = {
        id: nanoid(),
        conversationId,
        kind: 'error',
        error: message,
        createdAt: now()
      }
      set((state) => ({
        itemsByConversation: {
          ...state.itemsByConversation,
          [conversationId]: appendToolEvent(state.itemsByConversation[conversationId] ?? [], toolEvent)
        },
        error: message,
        isStreaming: false,
        activeAssistantMessageId: undefined,
        abortController: null
      }))
    }
  },
  stopStream: () => {
    const controller = get().abortController
    if (controller) {
      controller.abort()
    }
    set({ isStreaming: false, activeAssistantMessageId: undefined, abortController: null })
  },
  clearConversation: (conversationId) =>
    set((state) => ({
      itemsByConversation: {
        ...state.itemsByConversation,
        [conversationId]: []
      }
    }))
}))
