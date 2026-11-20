import { statusLabel } from '../config/brand'
import { rosterFacts } from '../config/agents'
import { useApp } from '../lib/AppContext'
import { dataAvailability } from '../lib/backend'
import { IntelligenceRail } from '../components/IntelligenceRail'
import { OrchestrationStage } from '../components/OrchestrationStage'
import { uiIcons } from '../components/icons'
import {
  EmptySignalNotice,
  KeyValue,
  Panel,
  StateBlock,
  StatusPill,
} from '../components/ui'

function EventList({ kinds }: { kinds?: string[] }) {
  const { snapshot } = useApp()
  const events = kinds
    ? snapshot.events.filter((event) => kinds.includes(event.kind))
    : snapshot.events.slice(0, 5)

  if (events.length === 0) {
    return <StateBlock label={statusLabel.noData} detail="No events received in this session." icon={uiIcons.radio} />
  }

  return (
    <ul className="space-y-2" aria-live="polite" aria-relevant="additions">
      {events.slice(0, 5).map((event) => (
        <li
          key={event.id}
          className="rounded-control border border-line/70 bg-obsidian/35 px-3 py-2.5"
        >
          <div className="flex items-center justify-between gap-3">
            <span className="nx-label text-emerald-glow">{event.kind.replaceAll('_', ' ')}</span>
            <span className="nx-num text-[10px] text-grey-muted">{event.at.slice(0, 19)}</span>
          </div>
          <p className="mt-1 truncate text-[12px] text-ivory-muted">
            {JSON.stringify(event.payload).slice(0, 130)}
          </p>
        </li>
      ))}
    </ul>
  )
}

export function OrchestratorPage() {
  const { snapshot, connectionLabel } = useApp()

  return (
    <div className="space-y-5">
      <div className="pb-1">
        <p className="nx-label">Destination / 01 · Home</p>
        <h1 className="mt-1 font-display text-[28px] font-semibold leading-tight text-ivory md:text-[34px]">
          Orchestrator
        </h1>
        <p className="mt-1 text-[13px] leading-relaxed text-ivory-muted">
          Task delegation and evidence return, with data integrity shown before decoration.
        </p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <StatusPill label="HOME" tone="gold" dot={false} />
          <StatusPill
            label={connectionLabel}
            tone={snapshot.connection === 'connected' ? 'emerald' : 'muted'}
            title={snapshot.message}
          />
          <StatusPill label={`${rosterFacts.skillRoles} SKILL ROLES`} tone="neutral" dot={false} />
          <StatusPill label={`${rosterFacts.votingWorkers} VOTERS`} tone="emerald" dot={false} />
        </div>
        <p className="nx-label">Evaluated on closed candles · UTC</p>
      </div>

      <div className="flex flex-col gap-5 xl:flex-row">
        <div className="min-w-0 flex-1">
          <OrchestrationStage />
        </div>
        <IntelligenceRail />
      </div>

      <section aria-label="Operational summary" className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <Panel
          eyebrow="Bento / 01"
          title="Latest Decision"
          aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}
        >
          <StateBlock
            label={dataAvailability.health.state.toUpperCase()}
            detail="The plain-English decision log stays in the dashboard backend. No decision text is invented here."
            icon={uiIcons.file}
          />
          <div className="mt-3 space-y-1">
            <KeyValue label="Rule" value="Q-31 part A" mono />
            <KeyValue label="Schema" value="None — plain English" />
            <KeyValue label="Publication" value={statusLabel.notPublished} tone="warning" />
          </div>
        </Panel>

        <Panel
          eyebrow="Bento / 02"
          title="Trading Recommendation"
          aside={<StatusPill label={statusLabel.noSignal} tone="warning" />}
        >
          <EmptySignalNotice />
          <div className="mt-3 space-y-1">
            <KeyValue label="Rule" value="CF-11 / Q-31 part B" mono />
            <KeyValue label="No auto execution" value="true" mono tone="emerald" />
            <KeyValue label="Evidence" value={statusLabel.unavailable} tone="muted" />
          </div>
        </Panel>

        <Panel
          eyebrow="Bento / 03"
          title="Agent Activity"
          aside={<StatusPill label={snapshot.events.length ? 'RECEIVED' : statusLabel.noData} tone="neutral" />}
        >
          <EventList />
        </Panel>

        <Panel
          eyebrow="Bento / 04"
          title="News Alerts"
          aside={<StatusPill label={statusLabel.unavailable} tone="muted" />}
        >
          <EventList kinds={['news_alert']} />
          <p className="mt-3 text-[11px] leading-relaxed text-grey-muted">
            Caution notes are not facts about the market. Level 3 pauses new signals.
          </p>
        </Panel>
      </section>
    </div>
  )
}
