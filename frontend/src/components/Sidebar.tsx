import { NavLink } from 'react-router-dom'
import { navigation } from '../navigation'

export default function Sidebar({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <div className="flex h-full w-60 flex-col border-r border-line bg-panel">
      <div className="flex h-14 items-center border-b border-line px-4 font-semibold">
        AI Engineer
      </div>
      <nav className="flex-1 space-y-1 overflow-y-auto p-2">
        {navigation.map(({ path, label, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            onClick={onNavigate}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-md px-3 py-2 text-sm transition-colors ${
                isActive
                  ? 'bg-accent/15 text-accent'
                  : 'text-muted hover:bg-line/50 hover:text-ink'
              }`
            }
          >
            <Icon className="size-4" />
            {label}
          </NavLink>
        ))}
      </nav>
    </div>
  )
}