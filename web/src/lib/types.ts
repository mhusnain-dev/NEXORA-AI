export type EventKind =
  | 'new_signal'
  | 'dca_result'
  | 'news_alert'
  | 'withdrawn_signal'
  | 'session_expired'
  | 'system_error'
  | 'blind_trade_step'

export type DeliveryEvent = {
  id: string
  kind: EventKind
  at: string
  payload: Record<string, unknown>
}

export type ConnectionState = 'connecting' | 'connected' | 'retrying' | 'not-connected'

export type DataState = 'loading' | 'available' | 'empty' | 'unavailable' | 'not-run' | 'error'

export type SnapshotStatus = {
  connection: ConnectionState
  events: DeliveryEvent[]
  lastEventAt: string | null
  message: string
}
