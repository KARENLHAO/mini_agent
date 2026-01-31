import { useCallback, useEffect, useRef, useState } from 'react'

export function useAutoScroll(deps: unknown[] = [], isStreaming = false) {
  const containerRef = useRef<HTMLDivElement | null>(null)
  const bottomRef = useRef<HTMLDivElement | null>(null)
  const [isAtBottom, setIsAtBottom] = useState(true)

  const scrollToBottom = useCallback((smooth = true) => {
    bottomRef.current?.scrollIntoView({
      behavior: smooth ? 'smooth' : 'auto',
      block: 'end'
    })
  }, [])

  useEffect(() => {
    const el = containerRef.current
    if (!el) return

    const handleScroll = () => {
      const threshold = 120
      const atBottom = el.scrollTop + el.clientHeight >= el.scrollHeight - threshold
      setIsAtBottom(atBottom)
    }

    handleScroll()
    el.addEventListener('scroll', handleScroll)
    return () => el.removeEventListener('scroll', handleScroll)
  }, [])

  useEffect(() => {
    if (isAtBottom || isStreaming) {
      scrollToBottom(false)
    }
  }, [isAtBottom, isStreaming, scrollToBottom, ...deps])

  return {
    containerRef,
    bottomRef,
    isAtBottom,
    showScrollButton: !isAtBottom && !isStreaming,
    scrollToBottom
  }
}
