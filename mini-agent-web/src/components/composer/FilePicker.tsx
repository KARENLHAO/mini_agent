import { useRef } from 'react'
import type React from 'react'
import { useFileStore } from '../../features/files/fileStore'
import styles from './composer.module.css'

export default function FilePicker({ conversationId }: { conversationId: string }) {
  const fileInputRef = useRef<HTMLInputElement | null>(null)
  const { uploadFile } = useFileStore()
  const disabled = !conversationId

  const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return
    await uploadFile(conversationId, file)
    event.target.value = ''
  }

  return (
    <div className={styles.filePicker}>
      <input
        ref={fileInputRef}
        type="file"
        accept=".md,.txt,.pdf,.docx,.xlsx,.csv,.png,.jpg,.jpeg,.gif,.zip,.tar,.tar.gz,.tgz,.tar.bz2,.tbz2,.tar.xz,.txz,.pdb,.cif,.mmcif,.smi"
        onChange={handleUpload}
        disabled={disabled}
        hidden
      />
      <button
        className={styles.fileButton}
        onClick={() => fileInputRef.current?.click()}
        disabled={disabled}
      >
        Upload
      </button>
    </div>
  )
}
