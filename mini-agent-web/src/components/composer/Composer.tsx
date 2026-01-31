import { useEffect, useState } from 'react'
import { useHotkeys } from '../../hooks/useHotkeys'
import { useChatStore } from '../../features/chat/chatStore'
import { useKBStore } from '../../features/kb/kbStore'
import { useFileStore } from '../../features/files/fileStore'
import { useSettingsStore } from '../../features/settings/settingsStore'
import AttachmentBar from './AttachmentBar'
import FilePicker from './FilePicker'
import styles from './composer.module.css'

export default function Composer({ conversationId }: { conversationId: string }) {
  const [value, setValue] = useState('')
  const { sendMessage, stopStream, isStreaming } = useChatStore()
  const { getAttachedIds } = useKBStore()
  const pendingFiles = useFileStore((state) => {
    const pendingIds = state.pendingByConversation[conversationId] ?? []
    const files = state.filesByConversation[conversationId] ?? []
    return files.filter((file) => pendingIds.includes(file.file_id))
  })
  const clearPending = useFileStore((state) => state.clearPending)
  const { temperature, maxSteps, modelName, modelApiKey } = useSettingsStore()
  const attachedIds = getAttachedIds(conversationId)
  const handleSend = () => {
    if (!value.trim()) return
    sendMessage(conversationId, value, attachedIds, {
      temperature,
      max_steps: maxSteps,
      model: modelName,
      api_key: modelApiKey
    }, pendingFiles)
    clearPending(conversationId)
    setValue('')
  }

  const { onKeyDown } = useHotkeys({ onSubmit: handleSend, disabled: isStreaming })

  useEffect(() => {
    if (!conversationId) {
      setValue('')
    }
  }, [conversationId])

  return (
    <div className={styles.composerWrap}>
      <AttachmentBar conversationId={conversationId} />
      <div className={styles.composer}>
        <textarea
          value={value}
          onChange={(event) => setValue(event.target.value)}
          onKeyDown={onKeyDown}
          placeholder={isStreaming ? '等待回复…' : '输入你的问题，Enter 发送'}
          disabled={!conversationId || isStreaming}
          rows={3}
        />
        <div className={styles.actions}>
          <FilePicker conversationId={conversationId} />
          {isStreaming ? (
            <button className={styles.stop} onClick={stopStream}>
              Stop
            </button>
          ) : (
            <button className={styles.send} onClick={handleSend} disabled={!value.trim()}>
              Send
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
