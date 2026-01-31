import { useMemo, useRef, useState } from 'react'
import { useConvoStore } from '../../../features/conversations/convoStore'
import { useKBStore } from '../../../features/kb/kbStore'
import { useSettingsStore } from '../../../features/settings/settingsStore'
import { useDebounce } from '../../../hooks/useDebounce'
import ConversationList from './ConversationList'
import styles from './Sidebar.module.css'

const appName = import.meta.env.VITE_APP_NAME ?? 'Mini Agent'

export default function Sidebar() {
  const { conversations, currentId, setCurrent, createNew, remove, rename } = useConvoStore()
  const { modelName, modelApiKey, setModelName, setModelApiKey } = useSettingsStore()
  const { files: kbFiles, upload, toggleAttachment, getAttachedIds } = useKBStore()
  const kbInputRef = useRef<HTMLInputElement | null>(null)
  const [query, setQuery] = useState('')
  const debounced = useDebounce(query, 200)
  const kbAttached = currentId ? getAttachedIds(currentId) : []

  const filtered = useMemo(() => {
    if (!debounced.trim()) return conversations
    return conversations.filter((item) => item.title.toLowerCase().includes(debounced.toLowerCase()))
  }, [conversations, debounced])

  return (
    <aside className={styles.sidebar}>
      <div className={styles.brand}>
        <div>
          <h1>{appName}</h1>
          <p>Conversations</p>
        </div>
        <button className={styles.newButton} onClick={() => createNew()}>
          + New
        </button>
      </div>

      <div className={styles.search}>
        <input
          placeholder="Search…"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
      </div>

      <section className={styles.modelPanel}>
        <div className={styles.sectionTitle}>Model</div>
        <label className={styles.field}>
          <span>Model Name</span>
          <input
            value={modelName}
            onChange={(event) => setModelName(event.target.value)}
            placeholder="gpt-4o-mini / gemini-1.5-pro"
          />
        </label>
        <label className={styles.field}>
          <span>API Key</span>
          <input
            type="password"
            value={modelApiKey}
            onChange={(event) => setModelApiKey(event.target.value)}
            placeholder="sk-... (optional)"
          />
        </label>
        <p className={styles.helper}>仅前端保存，随请求一起发送（后端可选支持）。</p>
      </section>

      <ConversationList
        conversations={filtered}
        currentId={currentId}
        onSelect={setCurrent}
        onDelete={remove}
        onRename={rename}
      />

      <section className={styles.kbPanel}>
        <div className={styles.sectionTitle}>Knowledge Base</div>
        <input
          ref={kbInputRef}
          type="file"
          accept=".md,.txt,.pdf,.docx,.xlsx,.csv,.png,.jpg,.jpeg,.gif,.zip,.tar,.tar.gz,.tgz,.tar.bz2,.tbz2,.tar.xz,.txz,.pdb,.cif,.mmcif,.smi"
          hidden
          onChange={async (event) => {
            const file = event.target.files?.[0]
            if (!file) return
            await upload(file)
            event.target.value = ''
          }}
        />
        <button
          className={styles.kbUpload}
          onClick={() => kbInputRef.current?.click()}
        >
          Upload KB
        </button>
        <div className={styles.kbList}>
          {kbFiles.length === 0 && <div className={styles.kbEmpty}>暂无知识库文件</div>}
          {kbFiles.map((file) => {
            const active = kbAttached.includes(file.id)
            return (
              <button
                key={file.id}
                className={`${styles.kbItem} ${active ? styles.kbItemActive : ''}`}
                onClick={() => currentId && toggleAttachment(currentId, file.id)}
                disabled={!currentId}
              >
                <span>{file.name}</span>
                <span className={styles.kbMeta}>{active ? '已用于对话' : '用于对话'}</span>
              </button>
            )
          })}
        </div>
      </section>
    </aside>
  )
}
