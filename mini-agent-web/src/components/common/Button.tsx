import clsx from 'clsx'
import type React from 'react'

export default function Button({
  children,
  variant = 'primary',
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'primary' | 'ghost' | 'danger' }) {
  return (
    <button {...props} className={clsx('btn', `btn-${variant}`, props.className)}>
      {children}
    </button>
  )
}
