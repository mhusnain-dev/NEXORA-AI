import { Suspense, lazy, useMemo, useState } from 'react'
import { agentById, agentRoles, categoryMeta } from '../config/agents'
import { copy } from '../config/brand'
import { useApp } from '../lib/AppContext'
import { uiIcons } from './icons'

const OrchestratorScene = lazy(() => import('../three/OrchestratorScene'))
const SceneErrorBoundary = lazy(() =>
  import('../three/SceneErrorBoundary').then((module) => ({
    default: module.SceneErrorBoundary,
  })),
)

function StageLoading() {
  return (
    <div className="absolute inset-0 grid place-items-center bg-obsidian/40">
      <div className="max-w-sm px-6 text-center">
        <div className="relative mx-auto mb-5 h-16 w-16">
          <span className="absolute inset-0 rounded-full border border-emerald-primary/25" />
          <span className="absolute inset-2 rounded-full border border-gold/25" />
          <span className="absolute inset-5 rounded-full bg-emerald-primary/15 nx-breathe" />
        </div>
        <p className="font-display text-[15px] text-ivory">{copy.stage.placeholderTitle}</p>
        <p className="mt-2 text-[12px] leading-relaxed text-grey-muted">
          {copy.stage.placeholderBody}
        </p>
      </div>
    </div>
  )
}

export function OrchestrationStage() {
  const { selectedAgent, setSelectedAgent, demo, reducedMotion } = useApp()
  const [resetKey, setResetKey] = useState(0)
  const selected = selectedAgent ? agentById.get(selectedAgent) : undefined
  const category = selected ? categoryMeta[selected.category] : undefined

  const agents = useMemo(() => agentRoles, [])

  return (
    <section className="nx-shell flex min-h-[540px] flex-col" aria-label={copy.stage.title}>
      <div className="nx-plate flex min-h-[540px] flex-col overflow-hidden">
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4">
          <div>
            <p className="nx-label">Stage / 00</p>
            <h2 className="mt-1 font-display text-[17px] font-semibold text-ivory">
              {copy.stage.title}
            </h2>
            <p className="mt-0.5 text-[11px] text-grey-muted">{copy.stage.subtitle}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <div className="hidden items-center gap-4 sm:flex">
              <span className="inline-flex items-center gap-2 text-[10px] text-ivory-muted">
                <span className="h-[2px] w-5 rounded-full bg-emerald-primary" />
                {copy.stage.outbound}
              </span>
              <span className="inline-flex items-center gap-2 text-[10px] text-ivory-muted">
                <span className="h-[2px] w-5 rounded-full bg-gold" />
                {copy.stage.inbound}
              </span>
            </div>
            <button
              type="button"
              onClick={() => setResetKey((key) => key + 1)}
              className="nx-focus-ring inline-flex items-center gap-2 rounded-full border border-line bg-panel/60 px-3 py-1.5 font-mono text-[10px] tracking-[0.08em] text-ivory-muted transition-colors duration-300 hover:border-emerald-primary/40 hover:text-ivory"
            >
              <uiIcons.reset size={13} strokeWidth={1.6} />
              {copy.stage.resetCamera}
            </button>
          </div>
        </header>

        <div className="relative min-h-[400px] flex-1 overflow-hidden bg-[radial-gradient(ellipse_at_50%_35%,rgba(8,123,85,0.16),transparent_60%)]">
          <span className="pointer-events-none absolute left-4 top-4 z-10 h-5 w-5 border-l border-t border-emerald-primary/30" />
          <span className="pointer-events-none absolute right-4 top-4 z-10 h-5 w-5 border-r border-t border-emerald-primary/30" />
          <span className="pointer-events-none absolute bottom-4 left-4 z-10 h-5 w-5 border-b border-l border-gold/25" />
          <span className="pointer-events-none absolute bottom-4 right-4 z-10 h-5 w-5 border-b border-r border-gold/25" />

          <Suspense fallback={<StageLoading />}>
            <SceneErrorBoundary
              agents={agents}
              selectedId={selectedAgent}
              onSelect={setSelectedAgent}
            >
              <OrchestratorScene
                agents={agents}
                selectedId={selectedAgent}
                onSelect={setSelectedAgent}
                simulated={demo}
                reducedMotion={reducedMotion}
                resetKey={resetKey}
              />
            </SceneErrorBoundary>
          </Suspense>

          {demo ? (
            <div className="pointer-events-none absolute left-1/2 top-3 z-20 -translate-x-1/2 rounded-full border border-gold/40 bg-obsidian/85 px-3 py-1 font-mono text-[9px] tracking-[0.12em] text-gold-light">
              SIMULATED FLOW — NOT A REAL TASK EVENT
            </div>
          ) : null}
        </div>

        <footer className="flex min-h-[76px] flex-wrap items-center justify-between gap-3 border-t border-line px-5 py-3">
          {selected && category ? (
            <div className="min-w-0">
              <p className="nx-label truncate">{category.label} / {category.short}</p>
              <p className="truncate font-display text-[14px] text-ivory">{selected.name}</p>
              <p className="mt-0.5 max-w-xl truncate text-[11px] text-ivory-muted">
                {selected.description}
              </p>
            </div>
          ) : (
            <p className="text-[12px] text-grey-muted">{copy.stage.selectHint}</p>
          )}
          <span className="nx-num shrink-0 text-[10px] text-grey-muted">
            {agentRoles.length} DEFINED / 0 RUNNING
          </span>
        </footer>
      </div>
    </section>
  )
}
