/**
 * WebGL / 3D initialization failure boundary for the orchestration stage.
 * Falls back to the accessible 2D topology view and keeps the app usable.
 */
import { Component, type ErrorInfo, type ReactNode } from 'react'
import { AgentTopology2D } from '../components/AgentTopology2D'
import type { AgentRole } from '../config/agents'

export type SceneErrorBoundaryProps = {
  agents: AgentRole[]
  selectedId: string | null
  onSelect: (id: string | null) => void
  children?: ReactNode
}

type BoundaryState = { failed: boolean }

export function TopologyFallback({
  agents,
  selectedId,
  onSelect,
}: Omit<SceneErrorBoundaryProps, 'children'>) {
  return (
    <div className="flex h-full w-full flex-col">
      <div className="min-h-0 flex-1">
        <AgentTopology2D agents={agents} selectedId={selectedId} onSelect={onSelect} />
      </div>
      <p className="nx-label shrink-0 px-3 pb-1 pt-2">3D unavailable — showing topology view</p>
    </div>
  )
}

export class SceneErrorBoundary extends Component<SceneErrorBoundaryProps, BoundaryState> {
  state: BoundaryState = { failed: false }

  static getDerivedStateFromError(): BoundaryState {
    return { failed: true }
  }

  componentDidCatch(error: Error, info: ErrorInfo): void {
    console.warn('NEXORA 3D stage unavailable; using topology view.', error, info)
  }

  render(): ReactNode {
    if (this.state.failed) {
      return (
        <TopologyFallback
          agents={this.props.agents}
          selectedId={this.props.selectedId}
          onSelect={this.props.onSelect}
        />
      )
    }
    return this.props.children ?? null
  }
}
