import { useEffect, useState } from 'react'
import { ThemeProvider } from './providers/ThemeProvider'
import { ToastProvider } from './providers/ToastProvider'
import { useConvoStore } from '../features/conversations/convoStore'
import { useKBStore } from '../features/kb/kbStore'
import { useSettingsStore } from '../features/settings/settingsStore'
import { useFileStore } from '../features/files/fileStore'
import Sidebar from '../components/layout/Sidebar/Sidebar'
import Topbar from '../components/layout/Topbar/Topbar'
import MessageList from '../components/chat/MessageList'
import Composer from '../components/composer/Composer'
import SettingsDrawer from '../features/settings/SettingsDrawer'
import styles from '../components/layout/SplitView.module.css'

export default function App() {
  const [settingsOpen, setSettingsOpen] = useState(false)
  const { loadConversations, currentId } = useConvoStore()
  const { loadFiles } = useKBStore()
  const { loadConversationFiles } = useFileStore()
  const { hydrate } = useSettingsStore()

  useEffect(() => {
    hydrate()
    loadConversations()
    loadFiles()
  }, [hydrate, loadConversations, loadFiles])

  useEffect(() => {
    if (currentId) {
      loadConversationFiles(currentId)
    }
  }, [currentId, loadConversationFiles])

  return (
    <ThemeProvider>
      <ToastProvider>
        <div className={styles.appShell}>
          <Sidebar />
          <main className={styles.chatPane}>
            <Topbar onOpenSettings={() => setSettingsOpen(true)} />
            <MessageList conversationId={currentId ?? ''} />
            <Composer conversationId={currentId ?? ''} />
          </main>
          <SettingsDrawer open={settingsOpen} onClose={() => setSettingsOpen(false)} />
        </div>
      </ToastProvider>
    </ThemeProvider>
  )
}
