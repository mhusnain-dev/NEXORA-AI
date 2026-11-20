import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { TopBar } from './TopBar'
import { Sidebar } from './Sidebar'

export function AppShell() {
  const [mobileOpen, setMobileOpen] = useState(false)

  return (
    <div className="min-h-[100dvh] bg-obsidian">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-control focus:border focus:border-emerald-primary focus:bg-panel focus:px-4 focus:py-2 focus:text-ivory"
      >
        Skip to main content
      </a>

      <TopBar onMenu={() => setMobileOpen(true)} />

      <div className="flex">
        <Sidebar mobileOpen={mobileOpen} onCloseMobile={() => setMobileOpen(false)} />
        <main
          id="main-content"
          className="min-w-0 flex-1 px-4 py-6 md:px-6 md:py-8 xl:px-8"
        >
          <div className="mx-auto max-w-[1680px]">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
