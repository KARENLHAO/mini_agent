import { useState } from 'react'
import clsx from 'clsx'
import type { ToolEvent } from '../../types'
import styles from './chat.module.css'

export default function ToolEventItem({ event }: { event: ToolEvent }) {
  const [open, setOpen] = useState(event.kind === 'tool_result')
  const isError = event.kind === 'error' || Boolean(event.error)

  return (
    <div className={clsx(styles.toolCard, isError && styles.toolError)}>
      <button className={styles.toolHeader} onClick={() => setOpen((prev) => !prev)}>
        <span>
          {event.kind === 'tool_call' ? 'Tool call' : event.kind === 'tool_result' ? 'Tool result' : 'Error'}
        </span>
        <span className={styles.toolMeta}>{event.name ?? event.callId ?? 'details'}</span>
        <span className={styles.chevron}>{open ? '▾' : '▸'}</span>
      </button>
      {open && (
        <div className={styles.toolBody}>
          {event.kind === 'tool_call' && (
            <pre>{JSON.stringify(event.arguments ?? {}, null, 2)}</pre>
          )}
          {event.kind === 'tool_result' && (
            <pre>{JSON.stringify(event.result ?? event.error ?? {}, null, 2)}</pre>
          )}
          {event.kind === 'error' && <p>{event.error}</p>}
        </div>
      )}
    </div>
  )
}
