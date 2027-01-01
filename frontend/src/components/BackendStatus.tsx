import { useEffect, useState } from 'react'
import { checkHealth } from '../api/health'

const states = {
  checking: { label: 'Checking backend', dot: 'bg-waiting' },
  online: { label: 'Backend online', dot: 'bg-completed' },
  offline: { label: 'Backend offline', dot: 'bg-failed' },
}

export default function BackendStatus() {
  const [state, setState] = useState<keyof typeof states>('checking')

  useEffect(() => {
    const check = async () => setState((await checkHealth()) ? 'online' : 'offline')
    check()
    const timer = setInterval(check, 15000)
    return () => clearInterval(timer)
  }, [])

  return (
    <span className="flex items-center gap-2 text-sm text-muted">
      <span className={`size-2 rounded-full ${states[state].dot}`} />
      {states[state].label}
    </span>
  )
}