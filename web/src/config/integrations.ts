/** Integration inventory. Priority is documented order, not availability. */

export type Integration = {
  id: string
  name: string
  role: string
  priority: number | null
  envNames: string[]
  note: string
}

export const integrations: Integration[] = [
  {
    id: 'tradingview',
    name: 'TradingView',
    role: 'Analytical source of truth for indicator values, states and chart levels.',
    priority: null,
    envNames: [],
    note: 'Read through Playwright. Saved sessions are owner-provided.',
  },
  {
    id: 'binance',
    name: 'Binance',
    role: 'Read-only market data and official maintenance-margin tier source.',
    priority: 1,
    envNames: ['BINANCE_API_KEY', 'BINANCE_API_SECRET'],
    note: 'Read-only and IP-restricted. Never used to place an order.',
  },
  {
    id: 'bybit',
    name: 'Bybit',
    role: 'Exchange listing information.',
    priority: 2,
    envNames: [],
    note: 'Public market data only.',
  },
  {
    id: 'bitget',
    name: 'Bitget',
    role: 'Exchange listing information.',
    priority: 3,
    envNames: [],
    note: 'Public market data only.',
  },
  {
    id: 'okx',
    name: 'OKX',
    role: 'Exchange listing information.',
    priority: 4,
    envNames: [],
    note: 'Public market data only.',
  },
  {
    id: 'coinglass',
    name: 'CoinGlass',
    role: 'Liquidation heatmap for the liquidity rule.',
    priority: null,
    envNames: [],
    note: 'Read through Playwright within the page-load limit.',
  },
  {
    id: 'coinmarketcap',
    name: 'CoinMarketCap',
    role: 'Slow reference fields: rank, supply, followers and Fear and Greed.',
    priority: null,
    envNames: ['CMC_API_KEY'],
    note: 'Slow reference fields only. Not a real-time price feed.',
  },
  {
    id: 'nvidia',
    name: 'NVIDIA',
    role: 'LLM tasks after model and rate-limit self-test.',
    priority: null,
    envNames: ['NVIDIA_API_KEY', 'NVIDIA_BASE_URL'],
    note: 'No valid model means no signal.',
  },
  {
    id: 'telegram',
    name: 'Telegram private channel',
    role: 'Primary alert delivery.',
    priority: null,
    envNames: ['TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHANNEL_ID'],
    note: 'Delivery is only claimed when confirmed by the notifier.',
  },
  {
    id: 'discord',
    name: 'Discord fallback',
    role: 'Secondary delivery when Telegram fails once.',
    priority: null,
    envNames: ['DISCORD_WEBHOOK_URL'],
    note: 'The message states plainly why it appears there.',
  },
]

export const recordedStates = [
  { id: 'spot-shadow', label: 'Spot four-week shadow run', value: 'NOT RUN' },
  { id: 'futures-shadow', label: 'Futures four-week shadow run', value: 'NOT RUN' },
  { id: 'deploy', label: 'Railway deployment', value: 'NOT RUN' },
  { id: 'region', label: 'Singapore region test', value: 'NOT RUN' },
  { id: 'liquidation', label: 'Futures liquidation source (FU-10)', value: 'APPROVED' },
  { id: 'extraction', label: 'Indicator extraction method', value: 'OPEN' },
  { id: 'candle', label: 'Unclosed Insider Trend candle handling', value: 'OPEN' },
  { id: 'publication', label: 'Live signal publication', value: 'NOT PUBLISHED' },
] as const

export const tradingModules = [
  {
    id: 'coin-hunting',
    label: 'Coin Hunting',
    detail: 'Rank, followers, supply and Binance listing gate.',
    ruleIds: 'CH-01…CH-06',
  },
  {
    id: 'market-intelligence',
    label: 'Market Intelligence',
    detail: 'Insider Trend, Fear and Greed and caution state.',
    ruleIds: 'IT-01, NR-20',
  },
  {
    id: 'price-action',
    label: 'Price Action',
    detail: 'Engulfing, support, liquidity and RSI readings.',
    ruleIds: 'NR-06…NR-09, NR-13',
  },
  {
    id: 'spot-intelligence',
    label: 'Spot Intelligence',
    detail: 'Eleven voting spot methods and one ladder tracker.',
    ruleIds: 'CF-01…CF-04',
  },
  {
    id: 'futures-intelligence',
    label: 'Futures Intelligence',
    detail: 'Four voters; three of four required for a short or long.',
    ruleIds: 'CF-05, FU-01…FU-14',
  },
  {
    id: 'liquidation-intelligence',
    label: 'Liquidation Intelligence',
    detail: 'Official tier source required for the exact price.',
    ruleIds: 'FU-10, FU-04',
  },
  {
    id: 'news-watchdog',
    label: 'News Watchdog',
    detail: 'Three caution levels; Level 3 pauses new signals.',
    ruleIds: 'NW-01…NW-07',
  },
]
