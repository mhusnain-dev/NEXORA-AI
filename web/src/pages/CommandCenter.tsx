import { statusLabel } from '../config/brand'
import { useApp } from '../lib/AppContext'
import { dataAvailability } from '../lib/backend'
import { uiIcons } from '../components/icons'
import { KeyValue, PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'

const eventTitles: Record<string, string> = {
  new_signal: 'New signal',
  dca_result: 'DCA result',
  news_alert: 'News alert',
  withdrawn_signal: 'Withdrawn signal',
  session_expired: 'Session problem',
  system_error: 'System error',
  blind_trade_step: 'Blind trade step',
}

export function CommandCenterPage() {
  const { snapshot, connectionLabel } = useApp()
  const recent = snapshot.events.slice(0, 8)

  return (
    <div>
      <PageHeader
        eyebrow="Destination / 02"
        title="Command Center"
        description="Operational visibility for scanning, signals, alerts and recorded decisions. Every value here comes from the event stream or stays explicitly unavailable."
        aside={
          <>
            <StatusPill label={connectionLabel} tone={snapshot.connection === 'connected' ? 'emerald' : 'muted'} />
            <StatusPill label={statusLabel.noSignal} tone="warning" />
          </>
        }
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Panel eyebrow="Operations / 01" title="System status" aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}>
          <StateBlock label={dataAvailability.health.state.toUpperCase()} detail={dataAvailability.health.reason} icon={uiIcons.activity} />
          <div className="mt-3 space-y-1">
            <KeyValue label="Config version" value="phase-5-futures-1" mono />
            <KeyValue label="Scan cadence" value="15 min UTC" mono />
            <KeyValue label="Event stream" value={connectionLabel} mono />
          </div>
        </Panel>

        <Panel eyebrow="Operations / 02" title="Market scanning" aside={<StatusPill label={statusLabel.notRun} tone="warning" />}>
          <StateBlock
            label="NO LIVE SCAN IN THIS VIEW"
            detail="Scans start after the 15-minute UTC candle close. This frontend does not run a scanner."
            icon={uiIcons.scan}
          />
          <div className="mt-3 space-y-1">
            <KeyValue label="Closed candles only" value="Yes" tone="emerald" />
            <KeyValue label="Indicator extraction" value={statusLabel.open} tone="warning" />
            <KeyValue label="Data substitution" value="Forbidden" tone="emerald" />
          </div>
        </Panel>

        <Panel eyebrow="Operations / 03" title="Current monitoring">
          <StateBlock label={statusLabel.noData} detail="No pair list is exposed to this frontend. Coin Hunting is evaluated by the backend gate." icon={uiIcons.eye} />
        </Panel>

        <Panel eyebrow="Operations / 04" title="Recent signals" aside={<StatusPill label={statusLabel.notPublished} tone="warning" />}>
          <StateBlock
            label={statusLabel.noSignal}
            detail="No signal has been published. A separate owner decision is required after the shadow runs."
            icon={uiIcons.circleOff}
          />
        </Panel>

        <Panel eyebrow="Operations / 05" title="Operational events" className="lg:col-span-2">
          {recent.length === 0 ? (
            <StateBlock label={statusLabel.waiting} detail={snapshot.message} icon={uiIcons.radio} />
          ) : (
            <ol className="space-y-2" aria-live="polite" aria-relevant="additions">
              {recent.map((event) => (
                <li key={event.id} className="flex items-start gap-3 rounded-control border border-line/70 bg-obsidian/35 px-3 py-2.5">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-primary" />
                  <div className="min-w-0 flex-1">
                    <p className="text-[12px] text-ivory">{eventTitles[event.kind] ?? event.kind}</p>
                    <p className="nx-num mt-0.5 truncate text-[10px] text-grey-muted">{event.at}</p>
                  </div>
                </li>
              ))}
            </ol>
          )}
        </Panel>

        <Panel eyebrow="Operations / 06" title="Validation activity" aside={<StatusPill label={statusLabel.notRun} tone="warning" />}>
          <StateBlock
            label="SHADOW RUNS NOT RUN"
            detail="Spot and futures each require 100 completed signals and 4 weeks before reliability is claimed."
            icon={uiIcons.check}
          />
        </Panel>

        <Panel eyebrow="Operations / 07" title="Important decisions" aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}>
          <StateBlock
            label={dataAvailability.health.state.toUpperCase()}
            detail="The decision log is rendered by the dashboard backend. Nothing is reconstructed here."
            icon={uiIcons.file}
          />
        </Panel>
      </div>
    </div>
  )
}
