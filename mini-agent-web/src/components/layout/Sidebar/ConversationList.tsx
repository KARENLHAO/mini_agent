import type { Conversation } from '../../../types'
import ConversationItem from './ConversationItem'
import styles from './Sidebar.module.css'

export default function ConversationList({
  conversations,
  currentId,
  onSelect,
  onDelete,
  onRename
}: {
  conversations: Conversation[]
  currentId?: string
  onSelect: (id: string) => void
  onDelete: (id: string) => void
  onRename: (id: string, title: string) => void
}) {
  if (conversations.length === 0) {
    return <div className={styles.empty}>暂无会话</div>
  }

  return (
    <div className={styles.list}>
      {conversations.map((item) => (
        <ConversationItem
          key={item.id}
          item={item}
          active={item.id === currentId}
          onSelect={() => onSelect(item.id)}
          onDelete={() => onDelete(item.id)}
          onRename={(title) => onRename(item.id, title)}
        />
      ))}
    </div>
  )
}
