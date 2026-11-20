import { statusLabel } from '../config/brand'
import { useApp } from '../lib/AppContext'
import { uiIcons } from '../components/icons'
import { KeyValue, PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'

const protections = [
  { label: 'Stop on every futures signal', detail: 'A futures signal without a stop is invalid.' },
  { label: 'Cooldown after a stop-out', detail: 'No immediate re-entry after a losing stop.' },
  { label: 'No adding to a loser', detail: 'Extra buying on a losing futures trade is blocked.' },
  { label: 'TP1 break-even', detail: 'The average is recalculated and the stop is moved.' },
  { label: 'Watch-level re-check', detail: 'DCA entry 2 and 3 are re-checked at the candle close.' },
]

export function LossGuardPage() {
  const { snapshot } = useApp()

  return (
    <div>
      <PageHeader
        eyebrow="Destination / 05"
        title="Loss Guard"
        description="Trading discipline that survives a bad day. Protection state is only claimed when the backend confirms it."
        aside={<StatusPill label={statusLabel.notRun} tone="warning" />}
      />

      <section className="nx-shell mb-5">
        <div className="nx-plate flex flex-col gap-4 border-critical/30 bg-[linear-gradient(120deg,rgba(217,54,54,0.09),transparent_60%)] p-5 md:flex-row md:items-center">
          <span className="grid h-11 w-11 shrink-0 place-items-center rounded-full border border-critical/50 bg-critical/15 text-negative">
            <uiIcons.alert size={20} strokeWidth={1.7} />
          </span>
          <div className="min-w-0 flex-1">
            <p className="nx-label text-negative">UNVERIFIED PROTECTION STATE</p>
            <h2 className="mt-1 font-display text-[18px] text-ivory">
              No ACTIVE protection is claimed in this view
            </h2>
            <p className="mt-1 text-[12px] leading-relaxed text-ivory-muted">
              The backend has not reported an open position or a Loss Guard state through this
              frontend. Risk rules below are defined, not running.
            </p>
          </div>
          <StatusPill label={statusLabel.notRun} tone="critical" />
        </div>
      </section>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
        <Panel eyebrow="Guard / 01" title="Protection rules" aside={<StatusPill label="DEFINED" tone="neutral" dot={false} />}>
          <ul className="divide-y divide-line/70">
            {protections.map((item, index) => (
              <li key={item.label} className="flex items-start gap-4 py-3 first:pt-0 last:pb-0">
                <span className="nx-num mt-0.5 text-[10px] text-gold">0{index + 1}</span>
                <div className="min-w-0">
                  <p className="text-[13px] text-ivory">{item.label}</p>
                  <p className="mt-0.5 text-[11px] leading-relaxed text-ivory-muted">{item.detail}</p>
                </div>
              </li>
            ))}
          </ul>
        </Panel>

        <div className="flex flex-col gap-4">
          <Panel eyebrow="Guard / 02" title="Risk events" aside={<span className="nx-num text-[11px] text-grey-muted">{snapshot.events.length} EVENTS</span>}>
            <StateBlock
              label={statusLabel.noData}
              detail="Loss Guard events are not published on the delivery event stream. No risk event is fabricated."
              icon={uiIcons.lock}
            />
          </Panel>

          <Panel eyebrow="Guard / 03" title="Validation" aside={<StatusPill label={statusLabel.notRun} tone="warning" />}>
            <div className="space-y-1">
              <KeyValue label="Spot evidence" value="100 signals / 4 weeks" mono />
              <KeyValue label="Futures evidence" value="100 signals / 4 weeks" mono />
              <KeyValue label="Current status" value={statusLabel.notRun} tone="warning" />
              <KeyValue label="Auto execution" value="Never" tone="emerald" />
            </div>
          </Panel>
        </div>
      </div>
    </div>
  )
}
