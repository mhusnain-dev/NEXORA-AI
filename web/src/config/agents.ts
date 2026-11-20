/**
 * Agent and skill roster.
 * Source of truth: docs/03_skill_catalog.md and the 28 folders under /skills.
 * This is presentation data only. It never claims that an agent is running.
 */

export type AgentCategory =
  | 'orchestrator'
  | 'gate'
  | 'spot-method'
  | 'futures-method'
  | 'support'
  | 'engine'
  | 'utility'

export type AgentRole = {
  id: string
  name: string
  category: AgentCategory
  description: string
  votes: boolean
  market?: 'spot' | 'futures'
  style?: 'scalp' | 'swing'
}

export const categoryMeta: Record<
  AgentCategory,
  { label: string; short: string; tone: 'gold' | 'emerald' | 'neutral' }
> = {
  orchestrator: { label: 'Orchestrator', short: 'ORCH', tone: 'gold' },
  gate: { label: 'Gates', short: 'GATE', tone: 'emerald' },
  'spot-method': { label: 'Spot methods', short: 'SPOT', tone: 'emerald' },
  'futures-method': { label: 'Futures methods', short: 'FUT', tone: 'emerald' },
  support: { label: 'Support workers', short: 'SUP', tone: 'neutral' },
  engine: { label: 'Signal engine', short: 'ENG', tone: 'neutral' },
  utility: { label: 'Utilities', short: 'UTIL', tone: 'neutral' },
}

export const agentRoles: AgentRole[] = [
  {
    id: 'orchestrator-scan-and-confirm',
    name: 'Orchestrator / Scan and Confirm',
    category: 'orchestrator',
    description:
      'Runs the scan, dispatches workers, applies the confirmation rule, controls caution mode and hands confirmed signals to the engine. It never creates a vote.',
    votes: false,
  },

  {
    id: 'gate-coin-hunting',
    name: 'Gate / Coin Hunting',
    category: 'gate',
    description:
      'Checks rank, followers, supply and Binance listing before a coin can be considered.',
    votes: false,
  },
  {
    id: 'gate-news-watchdog',
    name: 'Gate / News Watchdog',
    category: 'gate',
    description:
      'Reads new headlines and classifies them as Watch, Warning or Danger caution notes.',
    votes: false,
  },

  {
    id: 'method-price-action',
    name: 'Price Action',
    category: 'spot-method',
    description:
      'Trend, engulfing candle, liquidity and RSI conditions with 4H and 1D DCA levels.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-hidden-bullish',
    name: 'Hidden Bullish',
    category: 'spot-method',
    description:
      'Course hidden-bullish pattern with RSI 25–40 at both lows and positive 30-minute momentum.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-vi-smoothed-ha',
    name: 'VI / Smoothed Heiken Ashi',
    category: 'spot-method',
    description:
      'Trend, RSI cross through 55 and the approved VI red–transparent–green state sequence.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-sentiment',
    name: 'Sentiment',
    category: 'spot-method',
    description:
      'RSI heatmap, TradingView Strong Sell rating and support lines. Fails closed if TradingView cannot be read.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-gains',
    name: 'Gains',
    category: 'spot-method',
    description:
      'Binance top-gainer conditions plus official monitoring-tag and delisting checks.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-blind-trade',
    name: 'Blind Trade',
    category: 'spot-method',
    description:
      'Ladder tracker for five owner-supplied prices per pair. It does not vote and never suggests prices.',
    votes: false,
    market: 'spot',
  },
  {
    id: 'method-swing-fear-greed',
    name: 'Swing / Fear and Greed',
    category: 'spot-method',
    description:
      'Coin Hunting, Insider Trend and a Fear and Greed reading at or below 19.',
    votes: true,
    market: 'spot',
    style: 'swing',
  },
  {
    id: 'method-swing-order-block',
    name: 'Swing / Order Block',
    category: 'spot-method',
    description: 'Order block on the daily, weekly or monthly chart with price in its zone.',
    votes: true,
    market: 'spot',
    style: 'swing',
  },
  {
    id: 'method-engulfing-candle',
    name: 'Engulfing Candle',
    category: 'spot-method',
    description: 'Uptrend, demand zone and bullish engulfing candle. Labelled PROPOSED.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-support-rsi',
    name: 'Support and RSI',
    category: 'spot-method',
    description: 'Daily support with dual RSI confirmation. Labelled PROPOSED.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-consolidation',
    name: 'Consolidation',
    category: 'spot-method',
    description: 'Consolidation, engulfing-based levels and price at support. Labelled PROPOSED.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },
  {
    id: 'method-order-block-trades',
    name: 'Order Block Trades',
    category: 'spot-method',
    description: 'Order block, fair-value-gap retest and trade-two entry. Labelled PROPOSED.',
    votes: true,
    market: 'spot',
    style: 'scalp',
  },

  {
    id: 'method-fut-insider-trend-bearish',
    name: 'Futures / Insider Trend',
    category: 'futures-method',
    description:
      'Only the full Bearish zone votes short. ST Bearish is undefined and ignored.',
    votes: true,
    market: 'futures',
    style: 'scalp',
  },
  {
    id: 'method-fut-hidden-bearish',
    name: 'Futures / Hidden Bearish',
    category: 'futures-method',
    description: 'Hidden bearish pattern votes short; its mirror is a PROPOSED long vote.',
    votes: true,
    market: 'futures',
    style: 'scalp',
  },
  {
    id: 'method-fut-rsi-extremes',
    name: 'Futures / RSI Extremes',
    category: 'futures-method',
    description: '15-minute RSI 80–90 votes short and 10–20 votes long.',
    votes: true,
    market: 'futures',
    style: 'scalp',
  },
  {
    id: 'method-fut-vi-ema-cross',
    name: 'Futures / VI and EMA Cross',
    category: 'futures-method',
    description: 'EMA 34 below EMA 55 with red Smoothed Heiken Ashi votes short.',
    votes: true,
    market: 'futures',
    style: 'scalp',
  },

  {
    id: 'support-market-context',
    name: 'Support / Market Context',
    category: 'support',
    description: 'Insider Trend zones and the Fear and Greed level.',
    votes: false,
  },
  {
    id: 'support-liquidity',
    name: 'Support / Liquidity',
    category: 'support',
    description: 'Checks a level against the 12h, 24h and 48h liquidation heatmap.',
    votes: false,
  },
  {
    id: 'support-exchange-listing',
    name: 'Support / Exchange Listing',
    category: 'support',
    description: 'Lists the exchanges and symbols where a pair trades.',
    votes: false,
  },
  {
    id: 'support-risk-sizing',
    name: 'Support / Risk and Sizing',
    category: 'support',
    description:
      'Percentages only. Futures caps, mandatory stop and the exact liquidation source rule.',
    votes: false,
  },
  {
    id: 'support-loss-guard',
    name: 'Support / Loss Guard',
    category: 'support',
    description:
      'Tracks open signals, cooldown, DCA re-checks and TP1 break-even. Never adds to a losing futures trade.',
    votes: false,
  },
  {
    id: 'support-validator',
    name: 'Support / Validator',
    category: 'support',
    description:
      'Records votes, signals and outcomes for the shadow-run evidence targets.',
    votes: false,
  },
  {
    id: 'support-notifier',
    name: 'Support / Notifier',
    category: 'support',
    description:
      'Delivers events with retry and the labelled Discord fallback when Telegram fails.',
    votes: false,
  },

  {
    id: 'signal-engine-lifecycle',
    name: 'Signal Engine / Lifecycle',
    category: 'engine',
    description:
      'Builds signals from confirmed votes, adds take profits and tracks the state machine.',
    votes: false,
  },
  {
    id: 'llm-model-selftest',
    name: 'LLM Model Self-Test',
    category: 'utility',
    description:
      'Checks usable models and measures the real rate limit. Nothing is assumed.',
    votes: false,
  },
]

export const rosterFacts = {
  skillRoles: agentRoles.length,
  workerRoles: agentRoles.filter((role) => role.category !== 'utility' && role.category !== 'engine')
    .length,
  votingWorkers: agentRoles.filter((role) => role.votes).length,
  spotVoters: agentRoles.filter((role) => role.votes && role.market === 'spot').length,
  futuresVoters: agentRoles.filter((role) => role.votes && role.market === 'futures').length,
  utilityRoles: agentRoles.filter(
    (role) => role.category === 'utility' || role.category === 'engine',
  ).length,
} as const

export const agentById = new Map(agentRoles.map((role) => [role.id, role]))
