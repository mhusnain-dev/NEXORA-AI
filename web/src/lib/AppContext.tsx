import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react'
import { subscribeToEvents } from './backend'
import type { ConnectionState, DeliveryEvent, SnapshotStatus } from './types'
import { MAX_VISIBLE_EVENTS } from './backend'

type AppContextValue = {
  snapshot: SnapshotStatus
  demo: boolean
  setDemo: (value: boolean) => void
  selectedAgent: string | null
  setSelectedAgent: (id: string | null) => void
  reducedMotion: boolean
  connectionLabel: string
}

const AppContext = createContext<AppContextValue | null>(null)

function usePrefersReducedMotion() {
  const [reduced, setReduced] = useState(false)
  useEffect(() => {
    const query = window.matchMedia('(prefers-reduced-motion: reduce)')
    setReduced(query.matches)
    const update = (event: MediaQueryListEvent) => setReduced(event.matches)
    query.addEventListener('change', update)
    return () => query.removeEventListener('change', update)
  }, [])
  return reduced
}

const stateLabel: Record<ConnectionState, string> = {
  connecting: 'CONNECTING',
  connected: 'CONNECTED',
  retrying: 'RETRYING',
  'not-connected': 'NOT CONNECTED',
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [demo, setDemoState] = useState(() => {
    if (typeof window === 'undefined') return false
    return new URLSearchParams(window.location.search).get('demo') === '1'
  })
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null)
  const [events, setEvents] = useState<DeliveryEvent[]>([])
  const [state, setState] = useState<ConnectionState>('connecting')
  const [message, setMessage] = useState('Connecting to the event stream.')
  const eventsRef = useRef<DeliveryEvent[]>([])
  const reducedMotion = usePrefersReducedMotion()

  useEffect(() => {
    const subscription = subscribeToEvents({
      onState: (next, text) => {
        setState(next)
        setMessage(text)
      },
      onEvent: (event) => {
        eventsRef.current = [event, ...eventsRef.current].slice(0, MAX_VISIBLE_EVENTS)
        setEvents(eventsRef.current)
      },
    })
    return () => subscription.unsubscribe()
  }, [])

  const setDemo = useCallback((value: boolean) => {
    setDemoState(value)
    const url = new URL(window.location.href)
    if (value) url.searchParams.set('demo', '1')
    else url.searchParams.delete('demo')
    window.history.replaceState(null, '', url)
  }, [])

  const snapshot = useMemo<SnapshotStatus>(
    () => ({
      connection: state,
      events,
      lastEventAt: events[0]?.at ?? null,
      message,
    }),
    [state, events, message],
  )

  const value = useMemo<AppContextValue>(
    () => ({
      snapshot,
      demo,
      setDemo,
      selectedAgent,
      setSelectedAgent,
      reducedMotion,
      connectionLabel: stateLabel[state],
    }),
    [snapshot, demo, setDemo, selectedAgent, reducedMotion, state],
  )

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) throw new Error('useApp must be used inside AppProvider')
  return context
}
