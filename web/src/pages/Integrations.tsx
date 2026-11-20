import { integrations, recordedStates } from '../config/integrations'
import { statusLabel } from '../config/brand'
import { KeyValue, PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'
import { uiIcons } from '../components/icons'

export function IntegrationsPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Destination / 06"
        title="Integrations"
        description="Providers in documented priority order. Priority is not availability, and no connection is claimed without confirmation."
        aside={<StatusPill label={statusLabel.notConnected} tone="muted" />}
      />

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_330px]">
        <Panel eyebrow="Providers / 01" title="Supported integrations">
          <ul className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {integrations.map((item) => (
              <li key={item.id} className="nx-card nx-card-hover flex flex-col gap-2 p-4">
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="font-display text-[14px] text-ivory">{item.name}</p>
                    {item.priority !== null ? (
                      <p className="nx-label mt-0.5">Priority {item.priority}</p>
                    ) : (
                      <p className="nx-label mt-0.5">Shared service</p>
                    )}
                  </div>
                  <StatusPill label={statusLabel.notConnected} tone="muted" dot={false} />
                </div>
                <p className="text-[11px] leading-relaxed text-ivory-muted">{item.role}</p>
                <p className="text-[11px] leading-relaxed text-grey-muted">{item.note}</p>
                {item.envNames.length ? (
                  <div className="mt-auto flex flex-wrap gap-1.5 border-t border-line/60 pt-2">
                    {item.envNames.map((name) => (
                      <span key={name} className="nx-num rounded border border-line bg-obsidian/50 px-1.5 py-0.5 text-[9px] text-ivory-muted">
                        {name}
                      </span>
                    ))}
                  </div>
                ) : null}
              </li>
            ))}
          </ul>
          <p className="mt-4 text-[11px] leading-relaxed text-grey-muted">
            Only variable names are shown. Values belong in the deployment environment and never in
            this repository or interface.
          </p>
        </Panel>

        <div className="flex flex-col gap-4">
          <Panel eyebrow="Runtime / 02" title="Recorded states">
            <div className="space-y-1">
              {recordedStates.map((state) => (
                <KeyValue
                  key={state.id}
                  label={state.label}
                  value={state.value}
                  mono
                  tone={state.value === 'APPROVED' ? 'emerald' : state.value === 'NOT RUN' || state.value === 'OPEN' || state.value === 'NOT PUBLISHED' ? 'warning' : 'muted'}
                />
              ))}
            </div>
          </Panel>

          <Panel eyebrow="Safety / 03" title="Access">
            <StateBlock
              label="READ ONLY"
              detail="The Binance key is read-only and IP-restricted. There is no order placement, wallet or withdrawal path."
              icon={uiIcons.lock}
            />
          </Panel>
        </div>
      </div>
    </div>
  )
}
