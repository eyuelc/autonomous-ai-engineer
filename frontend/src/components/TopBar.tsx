import { Menu, UserRound } from 'lucide-react'
import BackendStatus from './BackendStatus'

export default function TopBar({ onOpenMenu }: { onOpenMenu: () => void }) {
  return (
    <header className="flex h-14 shrink-0 items-center gap-3 border-b border-line px-4">
      <button
        type="button"
        onClick={onOpenMenu}
        className="rounded-md p-2 hover:bg-line/50 md:hidden"
        aria-label="Open menu"
      >
        <Menu className="size-5" />
      </button>

      <span className="truncate text-sm text-muted">No project selected</span>

      <div className="ml-auto flex items-center gap-4">
        <BackendStatus />
        <span className="rounded-full border border-line p-1.5" title="User profile">
          <UserRound className="size-4 text-muted" />
        </span>
      </div>
    </header>
  )
}