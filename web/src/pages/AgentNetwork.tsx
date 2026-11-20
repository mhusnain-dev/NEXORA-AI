import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  agentRoles,
  categoryMeta,
  rosterFacts,
  type AgentCategory,
} from '../config/agents'
import { statusLabel } from '../config/brand'
import { useApp } from '../lib/AppContext'
import { uiIcons } from '../components/icons'
import { PageHeader, Panel, StateBlock, StatusPill } from '../components/ui'

const categories: Array<AgentCategory | 'all'> = [
  'all',
  'orchestrator',
  'gate',
  'spot-method',
  'futures-method',
  'support',
  'engine',
  'utility',
]

export function AgentNetworkPage() {
  const { selectedAgent, setSelectedAgent, snapshot } = useApp()
  const [params, setParams] = useSearchParams()
  const query = params.get('q') ?? ''
  const categoryParam = params.get('category') as AgentCategory | 'all' | null
  const category: AgentCategory | 'all' =
    categoryParam && categories.includes(categoryParam) ? categoryParam : 'all'

  const updateParam = (key: string, value: string) => {
    const next = new URLSearchParams(params)
    if (value && value !== 'all') next.set(key, value)
    else next.delete(key)
    setParams(next, { replace: true })
  }

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase()
    return agentRoles.filter((role) => {
      const matchesCategory = category === 'all' || role.category === category
      const matchesQuery =
        needle.length === 0 ||
        role.name.toLowerCase().includes(needle) ||
        role.description.toLowerCase().includes(needle) ||
        role.id.includes(needle)
      return matchesCategory && matchesQuery
    })
  }, [query, category])

  const selected = agentRoles.find((role) => role.id === selectedAgent) ?? null

  return (
    <div>
      <PageHeader
        eyebrow="Destination / 03"
        title="AI Agent Network"
        description="The defined roster from the repository. A folder or role definition is not a running agent."
        aside={
          <>
            <StatusPill label={`${rosterFacts.skillRoles} DEFINED`} tone="neutral" dot={false} />
            <StatusPill label={`${rosterFacts.votingWorkers} VOTERS`} tone="emerald" dot={false} />
            <StatusPill label="0 RUNNING" tone="muted" dot={false} />
          </>
        }
      />

      <div className="mb-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: 'Skill roles', value: rosterFacts.skillRoles },
          { label: 'True workers', value: rosterFacts.workerRoles },
          { label: 'Spot / futures voters', value: `${rosterFacts.spotVoters} / ${rosterFacts.futuresVoters}` },
          { label: 'Utilities', value: rosterFacts.utilityRoles },
        ].map((stat) => (
          <div key={stat.label} className="nx-card px-4 py-3">
            <p className="nx-label">{stat.label}</p>
            <p className="nx-value mt-1 text-[22px] text-ivory">{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
        <Panel
          eyebrow="Roster / 01"
          title="Defined roles"
          aside={<span className="nx-num text-[11px] text-grey-muted">{filtered.length} SHOWN</span>}
        >
          <div className="mb-4 flex flex-col gap-3 sm:flex-row">
            <label className="flex-1">
              <span className="nx-label mb-1 block">Search roles</span>
              <span className="relative block">
                <uiIcons.search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-grey-muted" />
                <input
                  type="search"
                  name="role-search"
                  autoComplete="off"
                  spellCheck={false}
                  value={query}
                  onChange={(event) => updateParam('q', event.target.value)}
                  placeholder="Name, id or responsibility…"
                  className="nx-focus-ring w-full rounded-control border border-line bg-obsidian/60 py-2 pl-9 pr-3 text-[12px] text-ivory placeholder:text-grey-muted"
                />
              </span>
            </label>
            <label className="sm:w-52">
              <span className="nx-label mb-1 block">Category</span>
              <select
                value={category}
                onChange={(event) => updateParam('category', event.target.value)}
                className="nx-focus-ring w-full rounded-control border border-line bg-obsidian/60 px-3 py-2 text-[12px] text-ivory"
              >
                {categories.map((item) => (
                  <option key={item} value={item}>
                    {item === 'all' ? 'All categories' : categoryMeta[item].label}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <ul className="nx-scroll max-h-[620px] space-y-2 overflow-y-auto pr-1">
            {filtered.map((role) => {
              const meta = categoryMeta[role.category]
              const active = selectedAgent === role.id
              return (
                <li key={role.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedAgent(active ? null : role.id)}
                    aria-pressed={active}
                    className={`nx-focus-ring flex w-full items-start gap-3 rounded-control border px-3 py-3 text-left transition-all duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] ${
                      active
                        ? 'border-gold/45 bg-gold/10'
                        : 'border-line/70 bg-obsidian/25 hover:border-emerald-primary/35 hover:bg-panel/50'
                    }`}
                  >
                    <span
                      className={`mt-1 h-2 w-2 shrink-0 rounded-full ${
                        meta.tone === 'gold' ? 'bg-gold' : meta.tone === 'emerald' ? 'bg-emerald-primary' : 'bg-grey-muted'
                      }`}
                    />
                    <span className="min-w-0 flex-1">
                      <span className="flex flex-wrap items-center gap-2">
                        <span className="font-display text-[13px] text-ivory">{role.name}</span>
                        {role.votes ? (
                          <span className="nx-label text-emerald-glow">VOTES</span>
                        ) : null}
                      </span>
                      <span className="mt-1 block text-[11px] leading-relaxed text-ivory-muted">
                        {role.description}
                      </span>
                      <span className="nx-num mt-1.5 block text-[10px] text-grey-muted">{role.id}</span>
                    </span>
                    <StatusPill label={statusLabel.defined} tone="muted" dot={false} />
                  </button>
                </li>
              )
            })}
            {filtered.length === 0 ? (
              <StateBlock label={statusLabel.noData} detail="No role matches this filter." icon={uiIcons.search} />
            ) : null}
          </ul>
        </Panel>

        <div className="flex flex-col gap-4">
          <Panel eyebrow="Roster / 02" title="Role detail">
            {selected ? (
              <div className="space-y-3">
                <div>
                  <p className="nx-label">{categoryMeta[selected.category].label}</p>
                  <h3 className="mt-1 font-display text-[17px] text-ivory">{selected.name}</h3>
                </div>
                <p className="text-[12px] leading-relaxed text-ivory-muted">{selected.description}</p>
                <div className="space-y-1 border-t border-line pt-3">
                  <div className="flex justify-between py-1 text-[12px]">
                    <span className="nx-label">Id</span>
                    <span className="nx-num text-[10px] text-ivory">{selected.id}</span>
                  </div>
                  <div className="flex justify-between py-1 text-[12px]">
                    <span className="nx-label">Votes</span>
                    <span className="text-ivory">{selected.votes ? 'Yes' : 'No'}</span>
                  </div>
                  <div className="flex justify-between py-1 text-[12px]">
                    <span className="nx-label">Market</span>
                    <span className="text-ivory">{selected.market ?? 'Shared'}</span>
                  </div>
                  <div className="flex justify-between py-1 text-[12px]">
                    <span className="nx-label">Runtime</span>
                    <span className="text-warning">{statusLabel.notRun}</span>
                  </div>
                </div>
              </div>
            ) : (
              <StateBlock label={statusLabel.noData} detail={statusLabel.defined + ' — select a role from the list.'} icon={uiIcons.cpu} />
            )}
          </Panel>

          <Panel eyebrow="Roster / 03" title="Task history">
            {snapshot.events.length === 0 ? (
              <StateBlock
                label={statusLabel.noData}
                detail="Delivery events do not carry agent task delegation. No task history is invented."
                icon={uiIcons.branch}
              />
            ) : (
              <ul className="space-y-2">
                {snapshot.events.slice(0, 6).map((event) => (
                  <li key={event.id} className="rounded-control border border-line/70 px-3 py-2">
                    <p className="nx-label text-emerald-glow">{event.kind.replaceAll('_', ' ')}</p>
                    <p className="nx-num mt-1 text-[10px] text-grey-muted">{event.at}</p>
                  </li>
                ))}
              </ul>
            )}
          </Panel>
        </div>
      </div>
    </div>
  )
}
