/**
 * Backend adapter.
 *
 * The current dashboard backend exposes HTML pages, a POST pause action and
 * one SSE contract: GET /events?after=<index> returning event frames. It does
 * not expose a JSON API. This module uses only that real contract and reports
 * every other data source as unavailable. No endpoint or payload is invented.
 */

import type { ConnectionState, DeliveryEvent, EventKind } from './types'

const KNOWN_KINDS: EventKind[] = [
  'new_signal',
  'dca_result',
  'news_alert',
  'withdrawn_signal',
  'session_expired',
  'system_error',
  'blind_trade_step',
]

const RETRY_MS = 6000
const MAX_EVENTS = 120

export type EventSubscription = {
  unsubscribe: () => void
}

type SubscribeOptions = {
  onEvent: (event: DeliveryEvent) => void
  onState: (state: ConnectionState, message: string) => void
}

function parseFrames(text: string): DeliveryEvent[] {
  const parsed: DeliveryEvent[] = []
  for (const block of text.split('\n\n')) {
    const lines = block.split('\n')
    const kindLine = lines.find((line) => line.startsWith('event:'))
    const dataLine = lines.find((line) => line.startsWith('data:'))
    if (!kindLine || !dataLine) continue
    const kind = kindLine.slice(6).trim() as EventKind
    if (!KNOWN_KINDS.includes(kind)) continue
    try {
      const data = JSON.parse(dataLine.slice(5).trim()) as Record<string, unknown>
      const at = typeof data.at === 'string' ? data.at : new Date(0).toISOString()
      const id = typeof data.event_id === 'string' ? data.event_id : `${kind}-${at}-${parsed.length}`
      parsed.push({ id, kind, at, payload: data })
    } catch {
      // A malformed frame is ignored; it never becomes a displayed signal.
    }
  }
  return parsed
}

/** Subscribe using the documented /events cursor. Safe when no backend exists. */
export function subscribeToEvents({ onEvent, onState }: SubscribeOptions): EventSubscription {
  let stopped = false
  let cursor = 0
  let timer: number | undefined
  let controller: AbortController | undefined

  const poll = async () => {
    if (stopped) return
    onState(cursor === 0 ? 'connecting' : 'retrying', 'Connecting to the event stream.')
    controller = new AbortController()
    try {
      const response = await fetch(`/events?after=${cursor}`, {
        signal: controller.signal,
        headers: { Accept: 'text/event-stream' },
        credentials: 'same-origin',
      })
      const contentType = response.headers.get('content-type') ?? ''
      if (!response.ok || !contentType.includes('text/event-stream')) {
        throw new Error('event stream unavailable')
      }
      const frames = parseFrames(await response.text())
      onState('connected', 'Event stream connected. No new events are invented by this view.')
      for (const event of frames) {
        cursor += 1
        onEvent(event)
      }
    } catch {
      if (!stopped) {
        onState(
          'not-connected',
          'No event stream is available. Values shown as NOT CONNECTED are not cached or guessed.',
        )
      }
    } finally {
      if (!stopped) timer = window.setTimeout(poll, RETRY_MS)
    }
  }

  void poll()

  return {
    unsubscribe: () => {
      stopped = true
      if (timer !== undefined) window.clearTimeout(timer)
      controller?.abort()
    },
  }
}

export const dataAvailability = {
  livePrices: {
    state: 'unavailable' as const,
    reason: 'The backend exposes no price endpoint. TradingView is read by the browser worker.',
  },
  health: {
    state: 'unavailable' as const,
    reason: 'Health is rendered by the dashboard backend; no JSON health contract exists.',
  },
  taskEvents: {
    state: 'not-run' as const,
    reason: 'The event contract carries delivery events, not agent task delegation.',
  },
  charts: {
    state: 'unavailable' as const,
    reason: 'No historical price data is exposed to the frontend. Nothing is simulated as live.',
  },
} as const

export const MAX_VISIBLE_EVENTS = MAX_EVENTS
