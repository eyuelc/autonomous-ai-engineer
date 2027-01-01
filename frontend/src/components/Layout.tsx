import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { useRecordHistory } from '../state/history'
import Sidebar from './Sidebar'
import TopBar from './TopBar'

export default function Layout() {
  const [menuOpen, setMenuOpen] = useState(false)
  useRecordHistory()

  return (
    <div className="flex h-dvh">
      <aside className="hidden md:block">
        <Sidebar />
      </aside>

      {menuOpen && (
        <div className="fixed inset-0 z-20 flex md:hidden">
          <Sidebar onNavigate={() => setMenuOpen(false)} />
          <button
            type="button"
            className="flex-1 bg-black/60"
            onClick={() => setMenuOpen(false)}
            aria-label="Close menu"
          />
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar onOpenMenu={() => setMenuOpen(true)} />
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}