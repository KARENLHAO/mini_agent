import { useEffect, useMemo, useRef } from 'react'
import { useChatStore } from '../../features/chat/chatStore'
import { useAutoScroll } from '../../hooks/useAutoScroll'
import MessageItem from './MessageItem'
import ToolEventItem from './ToolEventItem'
import styles from './chat.module.css'
import { useToast } from '../../app/providers/ToastProvider'

export default function MessageList({ conversationId }: { conversationId: string }) {
  const { itemsByConversation, isStreaming, error } = useChatStore()
  const items = useMemo(() => itemsByConversation[conversationId] ?? [], [itemsByConversation, conversationId])
  const { containerRef, bottomRef, showScrollButton, scrollToBottom } = useAutoScroll([items], isStreaming)
  const { addToast } = useToast()
  const lastError = useRef<string | null>(null)

  useEffect(() => {
    if (error && error !== lastError.current) {
      addToast(error, 'error')
      lastError.current = error
    }
  }, [error, addToast])

  return (
    <section className={styles.messageSection}>
      <div className={styles.messageList} ref={containerRef}>
        {items.length === 0 ? (
          <div className={styles.emptyState}>
            <h3>开始你的对话</h3>
            <p>输入问题或上传资料，让 agent 帮你一起思考。</p>
          </div>
        ) : (
          items.map((item) =>
            item.type === 'message' ? (
              <MessageItem key={item.payload.id} message={item.payload} />
            ) : (
              <ToolEventItem key={item.payload.id} event={item.payload} />
            )
          )
        )}
        <div ref={bottomRef} />
      </div>
      {showScrollButton && (
        <button className={styles.scrollButton} onClick={() => scrollToBottom()}>
          回到底部
        </button>
      )}
    </section>
  )
}
