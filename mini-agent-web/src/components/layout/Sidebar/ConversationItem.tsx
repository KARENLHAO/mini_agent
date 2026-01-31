import { useState } from 'react'
import type { Conversation } from '../../../types'
import styles from './Sidebar.module.css'

export default function ConversationItem({
  item,
  active,
  onSelect,
  onDelete,
  onRename
}: {
  item: Conversation
  active: boolean
  onSelect: () => void
  onDelete: () => void
  onRename: (title: string) => void
}) {
  const [editing, setEditing] = useState(false)
  const [title, setTitle] = useState(item.title)

  const submit = () => {
    const next = title.trim() || 'Untitled'
    setTitle(next)
    onRename(next)
    setEditing(false)
  }

  return (
    <div className={`${styles.item} ${active ? styles.active : ''}`}>
      <button className={styles.itemMain} onClick={onSelect}>
        {editing ? (
          <input
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            onBlur={submit}
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                event.preventDefault()
                submit()
              }
            }}
            autoFocus
          />
        ) : (
          <span>{item.title}</span>
        )}
      </button>
      <div className={styles.itemActions}>
        <button onClick={() => setEditing(true)} title="Rename">
          ✎
        </button>
        <button onClick={onDelete} title="Delete">
          🗑
        </button>
      </div>
    </div>
  )
}
