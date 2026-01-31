import { useFileStore } from '../../features/files/fileStore'
import styles from './composer.module.css'

export default function AttachmentBar({ conversationId }: { conversationId: string }) {
  const attachedFiles = useFileStore((state) => {
    const pendingIds = state.pendingByConversation[conversationId] ?? []
    const files = state.filesByConversation[conversationId] ?? []
    return files.filter((file) => pendingIds.includes(file.file_id))
  })
  const removePending = useFileStore((state) => state.removePending)

  if (attachedFiles.length === 0) {
    return null
  }

  return (
    <div className={styles.attachmentBar}>
      <div className={styles.attachmentLabel}>待发送文件</div>
      <div className={styles.chips}>
        {attachedFiles.map((file) => (
          <button
            key={file.file_id}
            className={styles.chip}
            onClick={() => removePending(conversationId, file.file_id)}
            title="移除"
          >
            {file.name}
            <span>×</span>
          </button>
        ))}
      </div>
    </div>
  )
}
