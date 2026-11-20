import type { ReactNode } from 'react'
import { brand, statusLabel } from '../config/brand'
import { integrations } from '../config/integrations'
import { useApp } from '../lib/AppContext'
import { dataAvailability } from '../lib/backend'
import { uiIcons } from '../components/icons'
import { KeyValue, PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'

function SettingRow({
  label,
  detail,
  control,
}: {
  label: string
  detail: string
  control: ReactNode
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-4 border-b border-line/70 py-3 first:pt-0 last:border-0 last:pb-0">
      <div className="min-w-0 max-w-md">
        <p className="text-[13px] text-ivory">{label}</p>
        <p className="mt-0.5 text-[11px] leading-relaxed text-ivory-muted">{detail}</p>
      </div>
      {control}
    </div>
  )
}

export function SettingsPage() {
  const { demo, setDemo, reducedMotion, snapshot } = useApp()
  const secretNames = integrations.flatMap((item) => item.envNames)

  return (
    <div>
      <PageHeader
        eyebrow="Destination / 07"
        title="Settings"
        description="Supported preferences only. Nothing here can change a trading rule, threshold or production behaviour."
        aside={<StatusPill label="UTILITY" tone="neutral" dot={false} />}
      />

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
        <Panel eyebrow="Preferences / 01" title="Application">
          <SettingRow
            label="Demo mode"
            detail="Shows clearly labelled illustration values. Never presented as live."
            control={
              <button
                type="button"
                onClick={() => setDemo(!demo)}
                aria-pressed={demo}
                className={`nx-focus-ring inline-flex items-center gap-2 rounded-full border px-4 py-1.5 font-mono text-[10px] tracking-[0.08em] transition-all duration-500 ${
                  demo
                    ? 'border-gold/50 bg-gold/15 text-gold-light'
                    : 'border-line bg-panel/60 text-ivory-muted hover:border-emerald-primary/40'
                }`}
              >
                <span className={`h-1.5 w-1.5 rounded-full ${demo ? 'bg-gold' : 'bg-grey-muted'}`} />
                {demo ? statusLabel.demo : 'LIVE VIEW'}
              </button>
            }
          />
          <SettingRow
            label="Reduced motion"
            detail="Followed from the operating system. The 3D scene stops continuous animation."
            control={<StatusPill label={reducedMotion ? 'ON' : 'OFF'} tone={reducedMotion ? 'emerald' : 'muted'} dot={false} />}
          />
          <SettingRow
            label="Event stream"
            detail="The dashboard subscribes to the documented /events cursor."
            control={<StatusPill label={snapshot.connection.toUpperCase()} tone={snapshot.connection === 'connected' ? 'emerald' : 'muted'} dot={false} />}
          />
        </Panel>

        <Panel eyebrow="Preferences / 02" title="Notifications">
          <StateBlock
            label={statusLabel.unavailable}
            detail="Notification settings are owned by the backend notifier. No delivery claim is made from this interface."
            icon={uiIcons.bell}
          />
          <div className="mt-3 space-y-1">
            <KeyValue label="Primary channel" value="Telegram private channel" />
            <KeyValue label="Fallback" value="Discord, with failure note" />
            <KeyValue label="Events this session" value={String(snapshot.events.length)} mono />
          </div>
        </Panel>

        <Panel eyebrow="Preferences / 03" title="Integration configuration">
          <StateBlock
            label="NAMES ONLY"
            detail="Set values in the deployment environment. This interface never reads, stores or displays a secret value."
            icon={uiIcons.key}
          />
          <div className="mt-3 flex flex-wrap gap-1.5">
            {[...new Set(secretNames)].map((name) => (
              <span key={name} className="nx-num rounded border border-line bg-obsidian/50 px-2 py-1 text-[10px] text-ivory-muted">
                {name}
              </span>
            ))}
          </div>
          <p className="mt-3 text-[11px] leading-relaxed text-grey-muted">
            {dataAvailability.health.reason}
          </p>
        </Panel>

        <Panel eyebrow="Preferences / 04" title="Manual pause" aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}>
          <StateBlock
            label="BACKEND ACTION"
            detail="The pause action is served by the dashboard backend at POST /settings/pause. It is not available in a standalone frontend build."
            icon={uiIcons.lock}
          />
          <form action="/settings/pause" method="post" className="mt-4 space-y-3 opacity-70">
            <fieldset disabled>
              <legend className="nx-label mb-2">Pause engine</legend>
              <label className="mr-5 inline-flex items-center gap-2 text-[12px] text-ivory-muted">
                <input type="radio" name="paused" value="true" /> On
              </label>
              <label className="inline-flex items-center gap-2 text-[12px] text-ivory-muted">
                <input type="radio" name="paused" value="false" defaultChecked /> Off
              </label>
              <button
                type="submit"
                className="nx-focus-ring mt-4 block rounded-full border border-line bg-panel px-4 py-2 font-mono text-[10px] tracking-[0.08em] text-ivory-muted"
              >
                Save pause setting
              </button>
            </fieldset>
          </form>
        </Panel>
      </div>

      <footer className="mt-6 border-t border-line pt-5 text-[11px] leading-relaxed text-grey-muted">
        <p>{brand.name} · {brand.tagline}</p>
        <p className="mt-1">{brand.disclaimer}</p>
      </footer>
    </div>
  )
}
