# NEXORA Web

A frontend-only React application in the Forest Noir visual language. It is a clean
implementation inside `web/`; it does not change backend code, trading rules, agent
definitions, API contracts, schemas, tests or validation scripts.

## Run

```bash
cd web
npm install
npm run dev        # http://localhost:5173
npm run build      # typecheck + production bundle
npm run preview
```

Add `?demo=1` to the URL for the explicitly labelled demonstration state. Demo mode
never presents values as live, never creates a trade recommendation and never claims
an agent executed a task.

## What is connected

The dashboard backend exposes HTML pages, `POST /settings/pause` and one SSE contract:
`GET /events?after=<index>` with event kinds `new_signal`, `dca_result`, `news_alert`,
`withdrawn_signal`, `session_expired`, `system_error` and `blind_trade_step`.

This app subscribes to that SSE contract only. Every other panel reports an honest
`UNAVAILABLE`, `NOT CONNECTED`, `NOT RUN`, `OPEN` or `NOT PUBLISHED` state. There is no
JSON API, so no price, health percentage, signal, vote, recommendation or integration
connection is invented.

## Structure

- `src/config/` — brand, navigation, the 28-role roster, integrations, shared copy.
- `src/lib/` — backend adapter, application state, shared types.
- `src/components/` — application shell, top bar, sidebar, intelligence rail, stage,
  reusable panels, states and the 2D topology fallback.
- `src/pages/` — the seven destinations.
- `src/three/` — lazy-loaded procedural Three.js orchestration scene.

## Design system

All colours, fonts, radii and motion curves are defined once in
`src/styles/index.css` as Tailwind v4 theme tokens. The palette is Forest Noir:
obsidian, deep forest, emerald task flows, champagne-gold evidence flows and ivory
text. Type is Space Grotesk for display and Inter for body, with IBM Plex Mono for
identifiers and timestamps.

## Safety

Signals only. No order placement, wallet or withdrawal. No secrets are read, stored
or rendered; only environment variable **names** appear in the Integrations and
Settings views. Reduced-motion preferences and keyboard navigation are respected.
