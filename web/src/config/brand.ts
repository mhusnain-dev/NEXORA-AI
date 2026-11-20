/**
 * Brand, navigation and shared UI copy.
 * Presentation configuration only — not a source of operational truth.
 */

export const brand = {
  name: 'NEXORA',
  subtitle: 'AI Trading Intelligence',
  mark: 'NX',
  tagline: 'Signals, with the evidence attached.',
  disclaimer:
    'Signals only. No automatic execution. No profit is promised or implied.',
} as const

export type NavIconKey =
  | 'orchestrator'
  | 'command'
  | 'network'
  | 'intelligence'
  | 'shield'
  | 'plug'
  | 'settings'

export type NavDestination = {
  id: string
  label: string
  route: string
  icon: NavIconKey
  kind: 'core' | 'utility'
  home?: boolean
  description: string
}

export const navigation: NavDestination[] = [
  {
    id: 'orchestrator',
    label: 'Orchestrator',
    route: '/',
    icon: 'orchestrator',
    kind: 'core',
    home: true,
    description: 'The command stage and system overview.',
  },
  {
    id: 'command-center',
    label: 'Command Center',
    route: '/command-center',
    icon: 'command',
    kind: 'core',
    description: 'Scan activity, signals and operational events.',
  },
  {
    id: 'agent-network',
    label: 'AI Agent Network',
    route: '/agent-network',
    icon: 'network',
    kind: 'core',
    description: 'Defined roles, categories and task history.',
  },
  {
    id: 'trading-intelligence',
    label: 'Trading Intelligence',
    route: '/trading-intelligence',
    icon: 'intelligence',
    kind: 'core',
    description: 'Coin Hunting, price action and market modules.',
  },
  {
    id: 'loss-guard',
    label: 'Loss Guard',
    route: '/loss-guard',
    icon: 'shield',
    kind: 'core',
    description: 'Protection state, risk rules and audit trail.',
  },
  {
    id: 'integrations',
    label: 'Integrations',
    route: '/integrations',
    icon: 'plug',
    kind: 'core',
    description: 'Data and delivery providers in priority order.',
  },
  {
    id: 'settings',
    label: 'Settings',
    route: '/settings',
    icon: 'settings',
    kind: 'utility',
    description: 'Supported preferences and key presence.',
  },
]

export const statusLabel = {
  operational: 'OPERATIONAL',
  running: 'RUNNING',
  connected: 'CONNECTED',
  validated: 'VALIDATED',
  approved: 'APPROVED',
  open: 'OPEN',
  unavailable: 'UNAVAILABLE',
  notRun: 'NOT RUN',
  notPublished: 'NOT PUBLISHED',
  error: 'ERROR',
  noSignal: 'NO SIGNAL',
  demo: 'DEMO MODE',
  notConnected: 'NOT CONNECTED',
  private: 'PRIVATE DASHBOARD',
  noData: 'NO DATA AVAILABLE',
  waiting: 'WAITING FOR DATA',
  defined: 'DEFINED',
  notSet: 'NOT SET',
  set: 'SET',
} as const

export const copy = {
  shell: {
    private: 'Private dashboard',
    demoBanner: 'Demo values are illustrative. Nothing here is a live signal.',
    demoOn: 'Demo on',
    demoOff: 'Demo off',
    connectionTitle: 'Event stream',
    navToggle: 'Toggle navigation',
    notifications: 'Notifications',
    profile: 'Operator',
  },
  states: {
    noData: 'NO DATA AVAILABLE',
    waiting: 'WAITING FOR DATA',
    unavailable: 'UNAVAILABLE',
    notRun: 'NOT RUN',
    notPublished: 'NOT PUBLISHED',
    open: 'OPEN',
    notConnected: 'NOT CONNECTED',
    noEvents: 'No events received yet. The event stream will update this list.',
  },
  stage: {
    title: 'Orchestration stage',
    subtitle: 'Task delegation and evidence return',
    outbound: 'Delegated task',
    inbound: 'Returned evidence',
    selectHint: 'Select a node for its defined role',
    resetCamera: 'Reset view',
    placeholderTitle: 'Preparing the orchestration stage',
    placeholderBody:
      'The 3D environment loads on demand. The dashboard stays usable without it.',
    noWebgl: '2D topology view',
  },
  disclaimerShort: 'Signals only · No automatic execution · No profit promise',
} as const

export const featureAvailability = {
  jsonApi: false,
  sse: true,
  agentTaskEvents: false,
  liveMarketPrices: false,
  orderPlacement: false,
  realtimeCharts: false,
} as const
