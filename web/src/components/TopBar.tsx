import { brand, statusLabel } from '../config/brand'
import { useApp } from '../lib/AppContext'
import { dataAvailability } from '../lib/backend'
import { uiIcons } from './icons'
import { StatusPill } from './ui'

function TickerSlot({ symbol }: { symbol: string }) {
  return (
    <div className="hidden items-center gap-2 border-l border-line pl-4 lg:flex">
      <span className="nx-label">{symbol}</span>
      <span className="nx-num text-[12px] text-grey-muted">—</span>
      <StatusPill label={statusLabel.notConnected} tone="muted" dot={false} />
    </div>
  )
}

export function TopBar({ onMenu }: { onMenu: () => void }) {
  const { snapshot, connectionLabel, demo, setDemo } = useApp()
  const connected = snapshot.connection === 'connected'
  const error = snapshot.connection === 'not-connected' || snapshot.connection === 'retrying'

  return (
    <header className="sticky top-0 z-30 border-b border-line bg-obsidian/95 backdrop-blur-md">
      <div className="flex min-h-[84px] items-center gap-4 px-4 md:px-6">
        <button
          type="button"
          onClick={onMenu}
          className="nx-focus-ring rounded-control border border-line p-2 text-ivory-muted transition-colors duration-300 hover:border-emerald-primary/50 hover:text-ivory lg:hidden"
          aria-label="Open navigation"
        >
          <uiIcons.menu size={18} strokeWidth={1.6} />
        </button>

        <a href="/" className="flex shrink-0 items-center gap-3" aria-label="NEXORA home">
          <span className="relative grid h-10 w-10 place-items-center rounded-[13px] border border-gold/35 bg-gradient-to-br from-panel-raised to-obsidian">
            <span className="font-display text-[15px] font-semibold tracking-tight text-gold-light">
              {brand.mark}
            </span>
            <span className="absolute -inset-px rounded-[13px] border border-emerald-primary/10" />
          </span>
          <span className="min-w-0">
            <span className="block font-display text-[17px] font-semibold tracking-[0.16em] text-ivory">
              {brand.name}
            </span>
            <span className="block text-[10px] tracking-[0.14em] text-grey-muted uppercase">
              {brand.subtitle}
            </span>
          </span>
        </a>

        <div className="ml-auto flex items-center gap-3 md:gap-4">
          <div className="hidden items-center gap-3 xl:flex">
            <TickerSlot symbol="BTC" />
            <TickerSlot symbol="ETH" />
          </div>

          <div className="hidden flex-col items-end gap-1 sm:flex">
            <span className="nx-label">Event stream</span>
            <StatusPill
              label={connectionLabel}
              tone={connected ? 'emerald' : error ? 'warning' : 'muted'}
              title={snapshot.message}
            />
          </div>

          <button
            type="button"
            onClick={() => setDemo(!demo)}
            aria-pressed={demo}
            title="Demo mode shows clearly labelled illustration data only."
            className={`nx-focus-ring hidden items-center gap-2 rounded-full border px-3 py-1.5 font-mono text-[10px] tracking-[0.1em] transition-all duration-500 sm:inline-flex ${
              demo
                ? 'border-gold/50 bg-gold/15 text-gold-light'
                : 'border-line bg-panel/60 text-grey-muted hover:border-emerald-primary/40 hover:text-ivory-muted'
            }`}
          >
            <span
              className={`h-1.5 w-1.5 rounded-full ${demo ? 'bg-gold' : 'bg-grey-muted'}`}
              aria-hidden="true"
            />
            {demo ? statusLabel.demo : 'LIVE VIEW'}
          </button>

          <button
            type="button"
            className="nx-focus-ring relative rounded-full border border-line p-2 text-ivory-muted transition-colors duration-300 hover:border-emerald-primary/40 hover:text-ivory"
            aria-label="Notifications"
            title={`Notifications: ${snapshot.events.length} recorded in this session`}
          >
            <uiIcons.bell size={17} strokeWidth={1.6} />
            {snapshot.events.length > 0 ? (
              <span className="absolute right-1 top-1 h-1.5 w-1.5 rounded-full bg-gold" />
            ) : null}
          </button>

          <div className="hidden items-center gap-2 border-l border-line pl-4 sm:flex">
            <span className="grid h-8 w-8 place-items-center rounded-full border border-line bg-panel-raised text-[11px] font-semibold text-ivory-muted">
              OP
            </span>
            <span className="hidden flex-col leading-tight md:flex">
              <span className="text-[12px] text-ivory">{brand.subtitle}</span>
              <span className="nx-label">{statusLabel.private}</span>
            </span>
          </div>
        </div>
      </div>

      {demo ? (
        <div className="border-t border-gold/25 bg-gold/10 px-4 py-1.5 text-center font-mono text-[10px] tracking-[0.12em] text-gold-light">
          {brand.disclaimer}
        </div>
      ) : null}

      <div className="border-t border-line/60 px-4 py-1 md:hidden">
        <StatusPill
          label={connectionLabel}
          tone={connected ? 'emerald' : error ? 'warning' : 'muted'}
          title={dataAvailability.livePrices.reason}
        />
      </div>
    </header>
  )
}
