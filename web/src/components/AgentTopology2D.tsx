import { useMemo } from 'react'
import { categoryMeta, type AgentRole } from '../config/agents'
import { copy } from '../config/brand'

/** Accessible 2D fallback for WebGL failure, reduced-data devices or no GPU. */
export function AgentTopology2D({
  agents,
  selectedId,
  onSelect,
}: {
  agents: AgentRole[]
  selectedId: string | null
  onSelect: (id: string | null) => void
}) {
  const nodes = useMemo(() => {
    const count = agents.length
    return agents.map((agent, index) => {
      const angle = (index / count) * Math.PI * 2 - Math.PI / 2
      return {
        agent,
        left: 50 + Math.cos(angle) * 38,
        top: 50 + Math.sin(angle) * 38,
      }
    })
  }, [agents])

  return (
    <div className="flex h-full w-full flex-col">
      <div className="nx-grid-lines relative min-h-[280px] flex-1 overflow-hidden rounded-control border border-line bg-obsidian/50">
        <div
          className="absolute left-1/2 top-1/2 z-10 w-[124px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-gold/50 bg-forest px-3 py-4 text-center shadow-[0_0_36px_-12px_rgba(217,182,111,0.5)]"
          aria-hidden="true"
        >
          <span className="block font-display text-[13px] font-semibold text-gold-light">ORCHESTRATOR</span>
          <span className="nx-label mt-1 block">CENTRAL NODE</span>
        </div>

        {nodes.map(({ agent, left, top }) => {
          const selected = selectedId === agent.id
          const tone = categoryMeta[agent.category].tone
          return (
            <button
              key={agent.id}
              type="button"
              onClick={() => onSelect(selected ? null : agent.id)}
              aria-pressed={selected}
              title={agent.name}
              className={`nx-focus-ring absolute z-20 w-[98px] -translate-x-1/2 -translate-y-1/2 rounded-full border px-2 py-2 text-center transition-all duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] ${
                selected
                  ? 'border-gold bg-gold/15 text-gold-light'
                  : tone === 'emerald'
                    ? 'border-emerald-primary/40 bg-panel text-emerald-glow hover:border-emerald-primary'
                    : 'border-line bg-panel text-ivory-muted hover:border-emerald-primary/50'
              }`}
              style={{ left: `${left}%`, top: `${top}%` }}
            >
              <span className="block truncate font-display text-[10px] font-semibold">
                {agent.name.split(' / ').pop()}
              </span>
              <span className="nx-label block truncate text-[8px]">
                {categoryMeta[agent.category].short}
              </span>
            </button>
          )
        })}
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-4 text-[11px] text-ivory-muted">
        <span className="inline-flex items-center gap-2">
          <span className="h-1.5 w-5 rounded-full bg-emerald-primary" />
          {copy.stage.outbound}
        </span>
        <span className="inline-flex items-center gap-2">
          <span className="h-1.5 w-5 rounded-full bg-gold" />
          {copy.stage.inbound}
        </span>
        <span className="ml-auto nx-label">{copy.stage.noWebgl}</span>
      </div>
    </div>
  )
}
