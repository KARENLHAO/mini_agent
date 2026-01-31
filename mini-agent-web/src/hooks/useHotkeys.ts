import { useCallback } from 'react'
import type React from 'react'

type HotkeysOptions = {
  onSubmit: () => void
  disabled?: boolean
}

export function useHotkeys({ onSubmit, disabled }: HotkeysOptions) {
  const onKeyDown = useCallback(
    (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
      if (event.key !== 'Enter') return
      if (event.shiftKey) return
      if (disabled) return
      event.preventDefault()
      onSubmit()
    },
    [disabled, onSubmit]
  )

  return { onKeyDown }
}
