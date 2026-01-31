export default function Icon({ name }: { name: 'settings' | 'send' | 'stop' | 'plus' }) {
  if (name === 'settings') return <span aria-hidden>⚙</span>
  if (name === 'send') return <span aria-hidden>➤</span>
  if (name === 'stop') return <span aria-hidden>■</span>
  if (name === 'plus') return <span aria-hidden>＋</span>
  return <span aria-hidden>•</span>
}
