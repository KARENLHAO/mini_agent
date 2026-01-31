import { useConvoStore } from '../../../features/conversations/convoStore'
import { useChatStore } from '../../../features/chat/chatStore'
import styles from './Topbar.module.css'

export default function Topbar({ onOpenSettings }: { onOpenSettings: () => void }) {
  const { conversations, currentId } = useConvoStore()
  const { isStreaming } = useChatStore()

  const current = conversations.find((item) => item.id === currentId)

  return (
    <header className={styles.topbar}>
      <div>
        <h2>{current?.title ?? 'New Conversation'}</h2>
        <p>{isStreaming ? 'Agent is thinking…' : 'Ready when you are'}</p>
      </div>
      <button className={styles.settings} onClick={onOpenSettings}>
        Settings
      </button>
    </header>
  )
}
