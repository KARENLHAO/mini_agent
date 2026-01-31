import clsx from 'clsx'
import type { Message } from '../../types'
import MarkdownView from './MarkdownView'
import styles from './chat.module.css'

export default function MessageItem({ message }: { message: Message }) {
  const isUser = message.role === 'user'
  const attachments = message.attachments ?? []
  return (
    <div className={clsx(styles.messageRow, isUser ? styles.user : styles.assistant)}>
      <div className={styles.messageBubble}>
        <div className={styles.messageMeta}>{isUser ? 'You' : 'Agent'}</div>
        {isUser && attachments.length > 0 && (
          <div className={styles.messageAttachments}>
            {attachments.map((file) => (
              <span key={file.file_id} className={styles.attachmentChip}>
                {file.name}
              </span>
            ))}
          </div>
        )}
        {isUser ? <p>{message.content}</p> : <MarkdownView content={message.content} />}
      </div>
    </div>
  )
}
