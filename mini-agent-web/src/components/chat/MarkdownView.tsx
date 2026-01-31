import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import rehypeHighlight from 'rehype-highlight'
import styles from './chat.module.css'

export default function MarkdownView({ content }: { content: string }) {
  return (
    <div className={`markdown ${styles.markdownWrap}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
        components={{
          code({ inline, className, children }) {
            const text = String(children)
            if (inline) {
              return <code className={className}>{children}</code>
            }
            return <CodeBlock code={text} className={className ?? ''} />
          }
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  )
}

function CodeBlock({ code, className }: { code: string; className: string }) {
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 1200)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className={styles.codeBlock}>
      <button onClick={handleCopy} className={styles.copyButton}>
        {copied ? 'Copied' : 'Copy'}
      </button>
      <pre className={className}>
        <code>{code}</code>
      </pre>
    </div>
  )
}
