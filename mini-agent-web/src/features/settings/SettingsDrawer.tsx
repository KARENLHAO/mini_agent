import clsx from 'clsx'
import { useEffect } from 'react'
import { useSettingsStore } from './settingsStore'
import styles from './SettingsDrawer.module.css'

export default function SettingsDrawer({
  open,
  onClose
}: {
  open: boolean
  onClose: () => void
}) {
  const { apiBase, temperature, maxSteps, setApiBase, setTemperature, setMaxSteps, hydrate } =
    useSettingsStore()

  useEffect(() => {
    hydrate()
  }, [hydrate])

  return (
    <div className={clsx(styles.overlay, open && styles.open)} onClick={onClose}>
      <div className={styles.drawer} onClick={(event) => event.stopPropagation()}>
        <div className={styles.header}>
          <div>
            <h2>Settings</h2>
            <p>请求参数与后端地址</p>
          </div>
          <button className={styles.close} onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <section className={styles.section}>
          <label>
            API Base
            <input
              value={apiBase}
              onChange={(event) => setApiBase(event.target.value)}
              placeholder="http://localhost:8000"
            />
          </label>
          <p className={styles.helper}>会影响所有新请求，当前默认取自 VITE_API_BASE。</p>
        </section>

        <section className={styles.section}>
          <label>
            Temperature
            <input
              type="number"
              min={0}
              max={1}
              step={0.1}
              value={temperature}
              onChange={(event) => setTemperature(Number(event.target.value))}
            />
          </label>
          <label>
            Max steps
            <input
              type="number"
              min={1}
              max={20}
              step={1}
              value={maxSteps}
              onChange={(event) => setMaxSteps(Number(event.target.value))}
            />
          </label>
        </section>
      </div>
    </div>
  )
}
