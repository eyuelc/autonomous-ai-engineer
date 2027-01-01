import { ChevronRight } from 'lucide-react'
import type { ReactNode } from 'react'

export default function Section({ title, count, open, children }: {
  title: string
  count?: number
  open?: boolean
  children: ReactNode
}) {
  return (
    <details open={open} className="group rounded-lg border border-line bg-panel">
      <summary className="flex cursor-pointer list-none items-center gap-2 px-4 py-3 font-medium">
        <ChevronRight className="size-4 text-muted transition-transform group-open:rotate-90" />
        {title}
        {count !== undefined && <span className="ml-auto text-sm text-muted">{count}</span>}
      </summary>
      <div className="border-t border-line p-4 text-sm">{children}</div>
    </details>
  )
}