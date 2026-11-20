import { useSearchParams } from 'react-router-dom'
import { tradingModules } from '../config/integrations'
import { statusLabel } from '../config/brand'
import { dataAvailability } from '../lib/backend'
import { uiIcons } from '../components/icons'
import { KeyValue, PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'

export function TradingIntelligencePage() {
  const [params, setParams] = useSearchParams()
  const requested = params.get('module')
  const module = tradingModules.find((item) => item.id === requested) ?? tradingModules[0]
  const selectModule = (id: string) => {
    const next = new URLSearchParams(params)
    if (id === tradingModules[0].id) next.delete('module')
    else next.set('module', id)
    setParams(next, { replace: true })
  }

  return (
    <div>
      <PageHeader
        eyebrow="Destination / 04"
        title="Trading Intelligence"
        description="The implemented method families, shown with their recorded rule ids. No method is presented as validated without evidence."
        aside={<StatusPill label={statusLabel.notPublished} tone="warning" />}
      />

      <div className="nx-scroll mb-5 flex gap-2 overflow-x-auto pb-2" role="tablist" aria-label="Trading modules">
        {tradingModules.map((item) => {
          const selected = item.id === module.id
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={selected}
              onClick={() => selectModule(item.id)}
              className={`nx-focus-ring shrink-0 rounded-full border px-4 py-2 text-[12px] transition-all duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] ${
                selected
                  ? 'border-emerald-primary/45 bg-emerald-primary/12 text-emerald-glow'
                  : 'border-line bg-panel/50 text-ivory-muted hover:border-emerald-primary/30 hover:text-ivory'
              }`}
            >
              {item.label}
            </button>
          )
        })}
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <Panel
          eyebrow="Module / 01"
          title={module.label}
          aside={<StatusPill label={statusLabel.notRun} tone="warning" />}
        >
          <p className="max-w-2xl text-[13px] leading-relaxed text-ivory-muted">{module.detail}</p>
          <div className="mt-5 space-y-1">
            <KeyValue label="Rule ids" value={module.ruleIds} mono />
            <KeyValue label="Market data" value={statusLabel.unavailable} tone="muted" />
            <KeyValue label="Chart values" value="TradingView via Playwright" />
            <KeyValue label="Independent calculator" value="Forbidden" tone="emerald" />
          </div>
          <div className="mt-5">
            <StateBlock
              label={dataAvailability.charts.state.toUpperCase()}
              detail={dataAvailability.charts.reason}
              icon={uiIcons.activity}
            />
          </div>
        </Panel>

        <div className="flex flex-col gap-4">
          <Panel eyebrow="Integrity / 02" title="Safety rules">
            <ul className="space-y-3 text-[12px] leading-relaxed text-ivory-muted">
              <li className="flex gap-2"><uiIcons.check size={14} className="mt-0.5 shrink-0 text-emerald-primary" />Signals only. No order placement.</li>
              <li className="flex gap-2"><uiIcons.check size={14} className="mt-0.5 shrink-0 text-emerald-primary" />Closed candles, UTC, as of the candle close.</li>
              <li className="flex gap-2"><uiIcons.check size={14} className="mt-0.5 shrink-0 text-emerald-primary" />Missing data fails closed.</li>
              <li className="flex gap-2"><uiIcons.check size={14} className="mt-0.5 shrink-0 text-emerald-primary" />Percentages only for position sizing.</li>
            </ul>
          </Panel>

          <Panel eyebrow="Integrity / 03" title="Open method questions">
            <StateBlock
              label={statusLabel.open}
              detail="Indicator extraction (Q-10 / OI-16) and the unclosed Insider Trend candle (C-16) remain OPEN. FU-10 is APPROVED; the exact price comes from official Binance tier data."
              tone="warning"
              icon={uiIcons.alert}
            />
          </Panel>
        </div>
      </div>
    </div>
  )
}
