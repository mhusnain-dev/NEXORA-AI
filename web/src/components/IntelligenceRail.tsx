import { statusLabel } from '../config/brand'
import { rosterFacts } from '../config/agents'
import { useApp } from '../lib/AppContext'
import { dataAvailability } from '../lib/backend'
import { uiIcons } from './icons'
import { KeyValue, Panel, StateBlock, StatusPill } from './ui'

function formatTime(value: string | null) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toISOString().replace('T', ' ').slice(0, 19) + 'Z'
}

export function IntelligenceRail() {
  const { snapshot, connectionLabel } = useApp()
  const connected = snapshot.connection === 'connected'

  return (
    <aside
      aria-label="System intelligence rail"
      className="flex w-full shrink-0 flex-col gap-4 xl:w-[320px]"
    >
      <Panel
        eyebrow="Intelligence / 01"
        title="System Overview"
        aside={<StatusPill label={connected ? statusLabel.connected : statusLabel.notConnected} tone={connected ? 'emerald' : 'muted'} />}
      >
        <div className="space-y-1">
          <KeyValue label="Config" value="phase-5-futures-1" mono />
          <KeyValue label="Scan cadence" value="15 min UTC" mono />
          <KeyValue label="Defined roles" value={String(rosterFacts.skillRoles)} mono />
          <KeyValue label="Voting workers" value={String(rosterFacts.votingWorkers)} mono />
          <KeyValue label="Last event" value={formatTime(snapshot.lastEventAt)} mono />
        </div>
        <div className="mt-4">
          <StateBlock
            label={dataAvailability.health.state.toUpperCase()}
            detail={dataAvailability.health.reason}
            icon={uiIcons.activity}
          />
        </div>
      </Panel>

      <Panel
        eyebrow="Intelligence / 02"
        title="Loss Guard"
        aside={<StatusPill label={statusLabel.notRun} tone="warning" />}
      >
        <StateBlock
          label="PROTECTION STATE UNVERIFIED"
          detail="The backend has not reported a protection state in this view. No ACTIVE claim is made."
          tone="warning"
          icon={uiIcons.lock}
        />
        <div className="mt-3 space-y-1">
          <KeyValue label="Stop required on futures" value="Yes" tone="emerald" />
          <KeyValue label="Adding to loser" value="Blocked" tone="emerald" />
          <KeyValue label="TP1 break-even" value="Defined" tone="emerald" />
          <KeyValue label="Event stream" value={connectionLabel} mono />
        </div>
      </Panel>

      <Panel
        eyebrow="Intelligence / 03"
        title="Market Snapshot"
        aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}
      >
        <StateBlock
          label={dataAvailability.livePrices.state.toUpperCase()}
          detail={dataAvailability.livePrices.reason}
          icon={uiIcons.eye}
        />
        <p className="mt-3 text-[11px] leading-relaxed text-grey-muted">
          CoinMarketCap supplies slow reference fields only. TradingView is the analytical source of
          truth for the workers.
        </p>
      </Panel>
    </aside>
  )
}
