import type { Message, TimelineItem, ToolEvent } from '../../types'

export function appendMessage(items: TimelineItem[], message: Message): TimelineItem[] {
  return [...items, { type: 'message', payload: message }]
}

export function appendToolEvent(items: TimelineItem[], event: ToolEvent): TimelineItem[] {
  return [...items, { type: 'tool', payload: event }]
}

export function appendDelta(
  items: TimelineItem[],
  messageId: string,
  delta: string
): TimelineItem[] {
  return items.map((item) => {
    if (item.type !== 'message') return item
    if (item.payload.id !== messageId) return item
    return {
      type: 'message',
      payload: {
        ...item.payload,
        content: `${item.payload.content}${delta}`
      }
    }
  })
}
