import clsx from 'clsx'
import type React from 'react'

export default function Modal({
  open,
  onClose,
  children
}: {
  open: boolean
  onClose: () => void
  children: React.ReactNode
}) {
  return (
    <div className={clsx('modal-backdrop', open && 'open')} onClick={onClose}>
      <div className="modal-panel" onClick={(event) => event.stopPropagation()}>
        {children}
      </div>
    </div>
  )
}
