import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { brand, navigation } from '../config/brand'
import { rosterFacts } from '../config/agents'
import { navIcons, uiIcons } from './icons'

type SidebarProps = {
  mobileOpen: boolean
  onCloseMobile: () => void
}

export function Sidebar({ mobileOpen, onCloseMobile }: SidebarProps) {
  const [collapsed, setCollapsed] = useState(false)
  const isCompact = collapsed

  const content = (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between px-4 py-5">
        {!isCompact ? (
          <div>
            <p className="nx-label">Navigation</p>
            <p className="mt-1 font-display text-[15px] text-ivory">Operations</p>
          </div>
        ) : (
          <span className="nx-label">NX</span>
        )}
        <button
          type="button"
          onClick={() => setCollapsed((value) => !value)}
          className="nx-focus-ring hidden rounded-control border border-line p-1.5 text-grey-muted transition-colors duration-300 hover:border-emerald-primary/40 hover:text-ivory lg:block"
          aria-label={isCompact ? 'Expand navigation' : 'Collapse navigation'}
        >
          {isCompact ? (
            <uiIcons.panelOpen size={15} strokeWidth={1.6} />
          ) : (
            <uiIcons.panelClose size={15} strokeWidth={1.6} />
          )}
        </button>
        <button
          type="button"
          onClick={onCloseMobile}
          className="nx-focus-ring rounded-control border border-line p-1.5 text-grey-muted lg:hidden"
          aria-label="Close navigation"
        >
          <uiIcons.close size={15} strokeWidth={1.6} />
        </button>
      </div>

      <nav aria-label="Primary" className="nx-scroll flex-1 space-y-1 overflow-y-auto px-3 pb-4">
        {navigation.map((item, index) => {
          const Icon = navIcons[item.icon]
          return (
            <NavLink
              key={item.id}
              to={item.route}
              end={item.route === '/'}
              onClick={onCloseMobile}
              title={isCompact ? item.label : undefined}
              className={({ isActive }) =>
                `group relative flex items-center gap-3 rounded-control border px-3 py-2.5 transition-all duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] ${
                  isActive
                    ? 'border-emerald-primary/35 bg-emerald-primary/10 text-ivory'
                    : 'border-transparent text-ivory-muted hover:border-line hover:bg-panel/70 hover:text-ivory'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  {isActive ? (
                    <span
                      className="absolute -left-3 top-1/2 h-7 w-0.5 -translate-y-1/2 bg-emerald-primary"
                      aria-hidden="true"
                    />
                  ) : null}
                  <Icon size={17} strokeWidth={1.5} className="shrink-0" aria-hidden="true" />
                  {!isCompact ? (
                    <span className="flex min-w-0 flex-1 items-center justify-between gap-2">
                      <span className="truncate text-[13px]">{item.label}</span>
                      {item.home ? (
                        <span className="nx-label shrink-0 text-gold">HOME</span>
                      ) : null}
                    </span>
                  ) : null}
                  {!isCompact ? (
                    <span className="nx-num shrink-0 text-[10px] text-ivory-muted">
                      0{index + 1}
                    </span>
                  ) : null}
                </>
              )}
            </NavLink>
          )
        })}
      </nav>

      {!isCompact ? (
        <div className="border-t border-line px-4 py-4">
          <p className="nx-label">Roster</p>
          <div className="mt-3 grid grid-cols-2 gap-2">
            <div className="rounded-control border border-line bg-obsidian/40 px-2.5 py-2">
              <span className="nx-value block text-[18px] text-ivory">{rosterFacts.skillRoles}</span>
              <span className="nx-label">skill roles</span>
            </div>
            <div className="rounded-control border border-line bg-obsidian/40 px-2.5 py-2">
              <span className="nx-value block text-[18px] text-emerald-glow">
                {rosterFacts.votingWorkers}
              </span>
              <span className="nx-label">voters</span>
            </div>
          </div>
          <p className="mt-3 text-[11px] leading-relaxed text-grey-muted">
            {brand.disclaimer}
          </p>
        </div>
      ) : null}
    </div>
  )

  return (
    <>
      <aside
        className={`sticky top-[84px] hidden h-[calc(100dvh-84px)] shrink-0 border-r border-line bg-forest/80 backdrop-blur-sm transition-[width] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] lg:block ${
          isCompact ? 'w-[76px]' : 'w-[260px]'
        }`}
      >
        {content}
      </aside>

      {mobileOpen ? (
        <div className="fixed inset-0 z-40 lg:hidden">
          <button
            type="button"
            className="absolute inset-0 bg-obsidian/80 backdrop-blur-sm"
            aria-label="Close navigation"
            onClick={onCloseMobile}
          />
          <aside className="absolute inset-y-0 left-0 w-[280px] max-w-[85vw] border-r border-line bg-forest shadow-2xl">
            {content}
          </aside>
        </div>
      ) : null}
    </>
  )
}
