# NEXORA — MASTER FRONTEND DESIGN & IMPLEMENTATION PROMPT
## Cinematic Forest Noir | AI Trading Intelligence | 3D Multi-Agent Orchestration

**Product:** NEXORA — AI Trading Intelligence  
**Primary Homepage:** Orchestrator Command Center  
**Visual Reference:** Owner-provided NEXORA Orchestrator Command Center screenshot  
**Implementation Scope:** Complete frontend redesign and implementation  
**Primary Environment:** Desktop and laptop, with fully responsive tablet and mobile support  
**Technology:** Existing React, Vite, TypeScript, Tailwind CSS v4, shadcn/ui and Lucide stack  
**3D Technology:** Three.js

---

# 1. YOUR ROLE AND OBJECTIVE

Act as a principal frontend architect, premium fintech product designer, creative director, Three.js engineer and senior React/TypeScript developer.

Your assignment is to transform the existing NEXORA frontend into a complete, premium, production-quality AI trading intelligence application.

The supplied reference image establishes the intended visual identity:

- Central robotic orchestrator.
- Individual robotic agents surrounding it.
- Cinematic forest-green environment.
- Emerald task-delegation streams.
- Champagne-gold result and evidence streams.
- Premium financial dashboard.
- Right-side system intelligence rail.
- Bottom Bento dashboard.
- Sophisticated navigation and status bar.

Treat the screenshot as a visual blueprint, not a rigid pixel-perfect specification.

You have creative freedom to improve the design, composition, typography, component architecture, animations, interactions and usability.

Do not merely reproduce the screenshot.

Build a complete, working application using the real repository structure and available backend functionality.

**The final result must feel like an institutional-grade AI trading operations centre, not a generic admin dashboard or gaming interface.**

# 2. NON-NEGOTIABLE PROJECT BOUNDARIES

This is a frontend-only project.

Before making changes, inspect the complete repository and understand:

1. Existing frontend structure.
2. Existing application routes.
3. Existing components and styles.
4. Existing backend APIs.
5. Actual response schemas.
6. Existing SSE/event-stream architecture.
7. Actual agent and skill definitions.
8. Authentication and authorization.
9. Existing integration mechanisms.
10. Existing tests and validation scripts.

Do not guess how the backend works.

Do not invent API endpoints, event names, payload fields or integration contracts.

## Strict change boundary

All implementation changes must remain inside:

`web/`

Do not modify:

- Backend code.
- Trading strategy logic.
- Agent implementation.
- Agent instructions.
- Database schemas.
- API contracts.
- Existing orchestration logic.
- Exchange integration logic.
- Authentication architecture.
- Security policies.
- Existing validation scripts.
- Existing test expectations.

If a frontend requirement cannot be supported by existing backend functionality, implement an honest unavailable state or clearly labelled demonstration state.

Never modify backend functionality simply to make a visual component appear operational.

# 3. DESIGN SYSTEM — FOREST NOIR

Use the visual identity:

**Forest Noir + Emerald Intelligence + Champagne Gold + Metallic Ivory**

The following are starting design tokens. You may refine them if the resulting design is more coherent, but maintain the overall visual identity.

## 3.1 Colour tokens

| Token | Hex | Purpose |
|---|---|---|
| Obsidian background | `#080D0B` | Main application background |
| Deep forest | `#0D1914` | Primary navigation and surfaces |
| Forest surface | `#12231B` | Elevated cards |
| Secondary surface | `#182A20` | Secondary panels |
| Emerald primary | `#00C987` | Primary positive accent |
| Emerald glow | `#24E6A0` | Active highlights |
| Deep emerald | `#087B55` | Secondary green |
| Champagne gold | `#D9B66F` | Premium accent |
| Warm gold | `#F0D39A` | Highlight details |
| Metallic ivory | `#EDE9DD` | Primary light text |
| Muted ivory | `#B8B9AA` | Secondary text |
| Muted grey | `#7E8980` | Disabled and tertiary text |
| Border | `#294034` | Standard borders |
| Positive | `#16C784` | Positive movement |
| Negative | `#EA5A5A` | Negative movement |
| Warning | `#E9A94B` | Warning states |
| Critical | `#D93636` | Critical safety states |

Use CSS variables and Tailwind-compatible design tokens.

Do not scatter arbitrary hex values throughout individual components.

## 3.2 Typography

Use:

- **Space Grotesk:** headings, major metrics and brand-oriented titles.
- **Inter:** body text, tables, descriptions, labels and general UI.
- Monospace typography only for technical identifiers, timestamps and appropriate numerical data.

Load fonts through a reliable project-supported method and provide sensible system fallbacks.

## 3.3 Geometry and surfaces

Starting design values:

- Standard card radius: 16px.
- Large panel radius: 22px.
- Small control radius: 10px.
- Standard border: 1px solid `#294034`.
- Primary spacing unit: 4px.
- Standard card padding: 18–24px.
- Sidebar width: approximately 260px when expanded.
- Compact sidebar: approximately 76px.
- Header height: approximately 84px.

These values are design starting points, not rigid restrictions.

## 3.4 Visual language

Use:

- Layered dark surfaces.
- Restrained glassmorphism.
- Emerald ambient lighting.
- Champagne-gold metallic accents.
- Sophisticated shadows.
- Fine borders.
- Carefully controlled gradients.
- Clear visual depth.
- High-contrast typography.

Avoid:

- Purple-blue sci-fi styling.
- Excessive neon.
- Cartoon graphics.
- Cheap gaming aesthetics.
- Excessive glowing borders.
- Low-contrast glass surfaces.
- Unnecessary decorative animations.

Critical safety information must never depend on transparency or blur.

# 4. BRAND AND CONFIGURATION CENTRALIZATION

All reusable brand and presentation content must be centralized.

Create appropriate configuration files inside `web/`.

At minimum, centralize:

- Brand name.
- Logo configuration.
- Tagline.
- Colour tokens.
- Typography.
- Navigation labels.
- Navigation icons.
- Route configuration.
- Agent names.
- Agent categories.
- Agent visual variants.
- Module labels.
- Status labels.
- Shared UI copy.
- Demo-mode labels.
- Feature availability configuration.

Do not hardcode agent names, brand names, navigation labels, colours or repeated UI copy inside individual components.

Build reusable configuration-driven components.

The actual agent roster and descriptions must be derived from the repository's verified agent/skill definitions.

Configuration must not become an alternative source of truth for backend operational status.

Runtime states must come from actual application data.

# 5. NAVIGATION ARCHITECTURE

Preserve the established six-core-page architecture.

Provide seven navigation destinations in total:

1. Orchestrator — HOME.
2. Command Center.
3. AI Agent Network.
4. Trading Intelligence.
5. Loss Guard.
6. Integrations.
7. Settings.

The first six are the core operational destinations.

Settings is the seventh utility/configuration destination.

Do not interpret this navigation clarification as permission to invent additional backend pages or routes.

Preserve existing routes wherever they already exist.

The Orchestrator must be the default homepage.

Opening the application must take the user directly to the Orchestrator Command Center.

# 6. IMPLEMENTATION ORDER — THREE MANDATORY PHASES

Do not attempt to build every advanced feature simultaneously.

Work in the following order.

Each phase must be functional and verified before progressing.

## PHASE 1 — COMPLETE APPLICATION SHELL

Build the full application framework first.

The shell must include:

- Global background.
- Top status bar.
- Left navigation.
- Main content layout.
- Right-side intelligence rail.
- Bottom Bento dashboard.
- Reusable cards.
- Typography system.
- Design tokens.
- Navigation interactions.
- Responsive behaviour.
- Loading states.
- Empty states.
- Error states.
- Unavailable states.

The Orchestrator must already be the homepage.

### Initial 3D placeholder

At this stage, reserve the central Orchestrator region for the future 3D environment.

It must have an intentional, attractive loading/placeholder presentation.

Do not display primitive CSS robots as if they were finished 3D models.

### Honest empty states

Connect available backend data immediately.

If data is not yet available, display an appropriate state.

Examples:

- NO DATA AVAILABLE.
- NOT CONNECTED.
- WAITING FOR DATA.
- NOT RUN.
- OPEN.
- NOT PUBLISHED.
- UNAVAILABLE.

If mock data is necessary for layout development, use an explicit DEMO MODE badge.

Never display demo information as LIVE.

### Phase 1 acceptance

The application shell must:

- Build successfully.
- Render correctly.
- Have functional navigation.
- Use the approved design system.
- Display honest states.
- Work at desktop, tablet and mobile widths.

## PHASE 2 — ALL SEVEN DESTINATIONS AND REAL DATA BINDINGS

Implement all seven navigation destinations.

Connect each component to the actual backend contracts.

Do not invent new backend endpoints.

### Destination 1 — Orchestrator

Build the complete homepage layout with:

- Reserved central orchestration stage.
- System Overview.
- Loss Guard status.
- Market Snapshot.
- Latest Decision.
- Trading Recommendation.
- Agent Activity.
- News Alerts.

The 3D stage may remain a temporary loading or topology placeholder until Phase 3.

### Destination 2 — Command Center

Include available operational information:

- System status.
- Market scanning.
- Current monitoring.
- Recent signals.
- System alerts.
- Operational events.
- Validation activity.
- Important decisions.

### Destination 3 — AI Agent Network

Include:

- Actual agent roster.
- Agent categories.
- Agent descriptions.
- Agent responsibilities.
- Actual operational status.
- Task history.
- Delegation relationships where supported.
- Returned results.
- Validation information.
- Agent detail views.

### Destination 4 — Trading Intelligence

Map the existing trading modules into appropriate tabs or sections:

- Coin Hunting.
- Market Intelligence.
- Price Action.
- Spot Intelligence.
- Futures Intelligence.
- Liquidation Intelligence.
- News Watchdog.

Preserve the actual module logic and terminology.

### Destination 5 — Loss Guard

Include:

- Actual protection state.
- Risk-management status.
- Relevant warnings.
- Validation information.
- Risk-related events.
- Relevant audit history.

Loss Guard must have high visual prominence.

Critical warnings must use solid, high-contrast treatments.

### Destination 6 — Integrations

Include the actual supported integrations:

- TradingView.
- Binance.
- Bybit.
- Bitget.
- OKX.
- Telegram private channel.
- Discord fallback.

Display real connection, configuration, synchronization and error states.

### Destination 7 — Settings

Use the existing configuration architecture.

Include supported settings for:

- Application preferences.
- Display preferences.
- Notifications.
- Available integration configuration.
- Relevant user settings.

Do not invent settings that require unsupported backend functionality.

### Real data binding requirements

Every UI component must use the actual data contract appropriate to its purpose.

Do not place arbitrary values into presentation components.

Create appropriate reusable states for:

- Loading.
- Success.
- Empty.
- Unavailable.
- Stale.
- Error.
- Demo.

A disconnected backend must never be disguised as a successful connection.

## PHASE 3 — ADVANCED 3D ORCHESTRATOR ENVIRONMENT

This phase creates the visual identity of NEXORA.

The Orchestrator homepage must ultimately feature a cinematic, interactive 3D robotic command environment.

The 3D implementation must not block the rest of the application.

### 3.1 Central robotic orchestrator

Create a detailed, humanoid mechanical orchestrator.

Required characteristics:

- Realistic mechanical anatomy.
- Layered metallic armour.
- Articulated arms.
- Mechanical hands and fingers.
- Visible joints.
- Detailed torso.
- Distinctive robotic head and visor.
- Emerald illuminated elements.
- Champagne-gold mechanical details.
- Physically based materials.
- Realistic lighting and shadows.

It must be larger and more prominent than the surrounding agents.

Place it on a distinctive elevated platform.

Its posture and gestures must communicate coordination and leadership.

### 3.2 Individual agent robots

Create a distinct robotic visual identity for each agent.

Do not repeat one generic robot model across the entire network.

Use shared visual design language but distinguish agents through:

- Silhouette.
- Armour design.
- Head design.
- Shoulder structure.
- Sensor modules.
- Mechanical tools.
- Accent details.
- Platform design.

Agent categories may have their own visual characteristics.

These visual characteristics must not imply unverified capabilities.

Use actual agent names and categories from the repository.

### 3.3 Required 3D implementation and fallback hierarchy

Use this priority order:

**Tier 1 — Required implementation**

Build original procedural Three.js robotic models with:

- Detailed geometry.
- Multiple mechanical components.
- PBR metallic materials.
- Appropriate roughness and metalness.
- Realistic lighting.
- Contact shadows.
- Depth.
- Layered construction.
- Articulated movement.
- High-quality rendering.

The result must look like intentionally designed robotic models, not basic boxes, cylinders or primitive humanoid placeholders.

**Tier 2 — Optional enhancement**

Use properly licensed GLB/GLTF models when suitable assets are available.

These can enhance the procedural models or replace particular models if they provide a genuinely superior result.

Do not block implementation while searching for external models.

Do not use unlicensed copyrighted assets.

**Tier 3 — Performance fallback**

Provide a reduced-detail 3D mode for lower-powered devices.

**Tier 4 — WebGL fallback**

If WebGL is unavailable or initialization fails, show a polished 2D agent topology/list representation.

The rest of the application must remain fully functional.

Never silently leave an empty 3D canvas.

### 3.4 Spatial arrangement

Arrange agents around the orchestrator in a balanced, visually coherent formation.

The orchestrator is the centre.

Agent positions should be:

- Equidistant where practical.
- Balanced.
- Spacious.
- Individually identifiable.
- Free from overlapping labels.
- Responsive to viewport changes.

Every agent should have its own physical platform.

The orchestrator should have a larger central platform.

### 3.5 Delegation gestures

Give the orchestrator controlled, meaningful gestures.

Examples:

- Preparing a task.
- Extending a hand.
- Directing a task towards an agent.
- Receiving results.
- Reviewing returned evidence.

Avoid random movement.

Where possible, drive animations using real task events.

### 3.6 Outbound task delegation

Represent Orchestrator-to-Agent communication using emerald/green directional flows.

Use:

- Animated particles.
- Directional light paths.
- Moving pulses.
- Task packets.
- Target-agent illumination.

The direction must clearly be outward from the central orchestrator.

### 3.7 Inbound results and evidence

Represent Agent-to-Orchestrator communication using champagne-gold directional flows.

Use:

- Returning particles.
- Gold light trails.
- Directional indicators.
- Result packets.
- Evidence-return animation.

The direction must clearly be inward towards the orchestrator.

The viewer must immediately understand the difference between task delegation and returned evidence.

### 3.8 Event-driven behaviour

Connect animations to actual backend events where supported.

When a real task is delegated:

- Illuminate the appropriate agent.
- Display its actual task.
- Animate the outbound flow.

When an actual result returns:

- Animate the inbound flow.
- Show the returned result state.
- Display the relevant timestamp.
- Show validation status where supported.

Never manufacture successful task events to make the scene look busy.

Clearly identify demonstration or simulated activity.

### 3.9 Interactive controls

Implement:

- Camera rotation.
- Zoom.
- Default camera reset.
- Agent selection.
- Agent highlighting.
- Agent details.
- Task information.
- Returned results.
- Evidence information.
- Validation state.

Agent selection should open an elegant detail panel.

Use accessible alternatives for users who cannot interact with the 3D scene.

# 7. ORCHESTRATOR HOMEPAGE LAYOUT

Follow the supplied reference's overall composition while improving its usability.

## Top status bar

Include:

- NEXORA logo.
- NEXORA brand name.
- AI Trading Intelligence subtitle.
- System health.
- BTC/ETH market ticker where real data exists.
- Live connection status.
- Notifications.
- User profile.

Show real connection states only.

## Left sidebar

Include all seven destinations.

Orchestrator must be first and marked HOME.

Support:

- Expanded and collapsed modes.
- Active state.
- Hover state.
- Tooltips.
- Responsive mobile navigation.
- Keyboard navigation.

## Central area

The 3D Orchestrator environment must dominate the main visual area.

Include:

- Central robotic orchestrator.
- Individual robotic agents.
- Agent labels.
- Individual platforms.
- Emerald delegation flows.
- Gold result flows.
- Clear visual legend.
- Agent selection interactions.

## Right intelligence rail

Include three panels:

### System Overview

Show supported actual information:

- System health.
- Agent availability.
- Validated signals.
- Last scan.
- Data freshness.

Never invent a health percentage.

### Loss Guard

Show actual protection state, risk-management status and relevant warnings.

Do not show ACTIVE unless the backend confirms it.

### Market Snapshot

Show actual supported market information and data freshness.

## Bottom Bento dashboard

Include four panels:

### Latest Decision

Show the actual plain-English decision-log output.

### Trading Recommendation

Show the separate structured CF-11 recommendation.

### Agent Activity

Show actual agent events and activity.

### News Alerts

Show actual News Watchdog information.

All cards must open their corresponding detailed views.

# 8. AGENT INVENTORY AND CLASSIFICATION

The known NEXORA skill inventory contains 28 roles, including the orchestrator.

The known structure:

- 1 orchestrator.
- 2 gate workers.
- 16 method workers.
- 7 support workers.
- 1 engine utility.
- 1 model self-test utility.

Strict worker count: 26.

The two utility entries are not autonomous agents.

The known runtime voting structure is:

- 11 Spot voters.
- 4 Futures voters.
- 15 voting workers in total.

The method-blind-trade worker does not vote. It tracks five owner-supplied prices.

The orchestrator coordinates and rechecks code-generated numbers. It does not create its own vote.

Do not confuse:

- Total skill roles.
- True worker roles.
- Runtime voting workers.
- Currently running agents.
- Utility tools.

Do not display all 28 as online merely because their folders exist.

Build the roster from actual repository data.

# 9. TRADING DATA AND SAFETY INTEGRITY

These rules override every design preference.

Never fabricate trading information.

Preserve the existing owner-approved rules.

### Market scanning

Q-28: Market scanning starts after the 15-minute UTC candle closes.

### Decision outputs

Q-31: Plain-English decision log and structured CF-11 recommendation are separate outputs.

### Binance source

GA-08: Preserve the official Binance source requirement.

### Blind trade

BT-02: Preserve the approved blind-trade steps exactly.

### Futures liquidation

Q-17: Exact Futures liquidation information must come from the official Binance source.

`futures_liquidation_source` remains null/OPEN until verified.

### Position sizing

Q-18 and R-12: Percentages only.

Never derive account balance, account value or leverage.

### ST Bearish

Q-03 and Q-04: ST Bearish is ignored. Only the approved full Bearish condition is relevant to the approved Futures SHORT logic.

### VI and RSI

Q-11 and Q-12: Preserve the approved VI and RSI rules.

Do not replace the owner's VI method with a conventional moving-average crossover.

### Coin Hunting and alerts

Q-33, Q-34 and Q-35: Preserve Coin Hunting, always-on monitoring, step-based alerts, Telegram private-channel functionality and Discord fallback.

Never claim Telegram or Discord delivery without actual confirmation.

### Owner decisions

R-13: Latest owner decision supersedes stale VI wording.

R-14: Preserve both approved configuration/skill parameter names.

### Existing project states

Preserve these recorded states:

- Spot four-week shadow run: NOT RUN.
- Futures four-week shadow run: NOT RUN.
- Railway deployment: NOT RUN.
- Singapore deployment test: NOT RUN.
- Futures liquidation source: null/OPEN.
- Q-10 indicator extraction: OPEN.
- OI-16 indicator extraction: OPEN.
- C-16 unclosed Insider Trend candle handling: OPEN.
- Live signal publication: NOT PUBLISHED.
- AT-22 and AT-13: not passing tests; do not misrepresent them as passing.

These are known recorded states, not permission to assume they are still current.

Inspect the current repository and actual runtime before presenting current status.

### Status vocabulary

Distinguish clearly:

- OPERATIONAL.
- RUNNING.
- CONNECTED.
- VALIDATED.
- APPROVED.
- OPEN.
- UNAVAILABLE.
- NOT RUN.
- NOT PUBLISHED.
- ERROR.
- NO SIGNAL.
- DEMO MODE.

These states are not interchangeable.

Null must not become zero.

Missing values must not be fabricated.

# 10. EXCHANGE PRIORITY

Preserve:

1. Binance.
2. Bybit.
3. Bitget.
4. OKX.

Priority does not imply availability or connectivity.

Show actual connection and availability states.

Do not imply order execution.

# 11. CF-11 RECOMMENDATION PRESENTATION

Display actual structured recommendation information.

Supported directions:

- SPOT BUY.
- FUTURES LONG.
- FUTURES SHORT.

Show supported fields:

- Pair.
- Direction.
- Timestamp.
- Exchange priority.
- Entry.
- Stop loss.
- TP1.
- TP2.
- TP3.
- Agent votes.
- Validation.
- Market context.
- Evidence.
- Data freshness.

If fewer than three verified targets exist, missing targets remain unavailable.

Do not make an incomplete recommendation look executable.

No automatic trade execution.

# 12. REAL-TIME DATA AND SSE

Inspect the existing backend event architecture.

Use SSE wherever supported.

Do not replace existing SSE with polling.

Do not invent event contracts.

Implement:

- Connection states.
- Reconnection handling.
- Stale-data indicators.
- Actual timestamps.
- Error states.
- Relevant UI updates.
- Appropriate event-to-component bindings.

The 3D scene must consume real task and agent events where those contracts exist.

# 13. INTEGRATIONS AND SECURITY

Display real integration states for:

- TradingView.
- Binance.
- Bybit.
- Bitget.
- OKX.
- Telegram private channel.
- Discord fallback.

Never expose:

- API keys.
- Passwords.
- Tokens.
- Cookies.
- Private credentials.
- Telegram secrets.

Use safe environment-variable names and configuration states only.

Preserve existing login gating and authorization.

# 14. DEMO MODE AND MISSING BACKEND DATA

This rule is mandatory.

If the backend or a specific data source is unavailable:

1. Use an honest empty state where appropriate.
2. Use demo data only when needed to demonstrate layout or interaction.
3. Display a prominent DEMO MODE label.
4. Visually distinguish demo values from real values.
5. Never label demo information LIVE.
6. Never create fake successful trade recommendations.
7. Never create fake agent execution results.
8. Never create fake integration connection states.
9. Never present simulated timestamps as actual event timestamps.

Keep demo data in a dedicated mock-data/configuration layer.

Do not embed mock values directly in production data components.

Make switching between demo and actual data sources explicit.

# 15. CHARTS AND DATA VISUALIZATION

Use professional financial chart design.

Charts must consume actual data or explicitly labelled demonstration data.

Provide:

- Loading state.
- Empty state.
- Unavailable state.
- Stale state.
- Error state.

Never invent historical price data.

Do not imply that a simulated chart is a live exchange chart.

# 16. RESPONSIVE EXPERIENCE

Desktop and laptop are primary.

The application must also work on:

- Smaller laptop displays.
- Tablets.
- Mobile devices.

On smaller screens:

- Adapt navigation.
- Reorganize the Bento layout.
- Reposition the right rail.
- Keep labels readable.
- Prevent horizontal overflow.
- Make agent details accessible.
- Adapt 3D camera and scene scale.

The 3D scene may use reduced detail on lower-powered devices.

If WebGL is unavailable, use the 2D fallback.

The entire application must remain usable.

# 17. PERFORMANCE AND 3D RELIABILITY

Use the project's local dependency/build system.

Do not rely on fragile runtime CDN imports.

Requirements:

- Reliable Vite integration.
- Lazy loading of expensive 3D assets.
- Optimized geometry.
- Appropriate draw-call management.
- Efficient shadows.
- Texture optimization.
- Responsive resizing.
- Resource disposal.
- Memory-leak prevention.
- Loading indicators.
- Error boundaries.
- WebGL failure handling.
- 2D fallback.
- Reduced-motion support.

The 3D experience must be tested in the actual application.

A successful TypeScript build alone does not prove that the 3D scene works.

# 18. ACCESSIBILITY AND INTERACTION

Implement genuinely functional:

- Navigation.
- Tabs.
- Filters.
- Search.
- Sorting.
- Agent selection.
- Agent detail panels.
- Modals.
- Drawers.
- Dropdowns.
- Notifications.
- Chart interactions.
- Camera controls.
- Refresh controls where supported.

Do not create decorative buttons that do nothing.

Include:

- Keyboard navigation.
- Focus indicators.
- Semantic HTML.
- Screen-reader labels.
- Sufficient contrast.
- Reduced-motion support.
- Non-colour status indicators.

# 19. VERIFICATION AND TESTING

Run the existing checks:

`npm run build`

`python3 -m pytest -q`

`python3 validate_q31.py`

The previously recorded baseline was 287 passing tests and successful Q-31 validation. This is historical information, not proof of the current branch's state.

Run the actual commands and report actual outputs.

Do not alter tests to conceal failures.

## Visual verification

Verify:

- Desktop homepage.
- All seven destinations.
- Tablet layout.
- Mobile layout.
- 3D initialization.
- Agent selection.
- Camera rotation and zoom.
- Delegation animation.
- Evidence-return animation.
- WebGL failure fallback.
- Missing asset fallback.
- Empty and unavailable states.

Test the actual Vite application.

Do not rely exclusively on static screenshots or code inspection.

# 20. DEFINITION OF DONE

The frontend is complete only when the following checklist is satisfied.

## Application

- [ ] Orchestrator is the default HOME route.
- [ ] All seven navigation destinations work.
- [ ] All six core application pages remain within the established architecture.
- [ ] Settings is the seventh utility destination.
- [ ] All existing modules remain accessible.
- [ ] No existing backend functionality has been removed.
- [ ] Responsive layout works on desktop, tablet and mobile.

## Design

- [ ] Forest Noir design system implemented.
- [ ] Emerald and champagne-gold accents applied consistently.
- [ ] Space Grotesk and Inter typography configured.
- [ ] Design tokens centralized.
- [ ] Brand and agent configuration centralized.
- [ ] No inconsistent hardcoded presentation values scattered across components.

## 3D environment

- [ ] Central orchestrator model implemented.
- [ ] Distinct robotic agents implemented.
- [ ] Individual agent platforms implemented.
- [ ] Balanced spatial arrangement.
- [ ] Interactive camera.
- [ ] Agent selection.
- [ ] Outbound delegation flow.
- [ ] Inbound results/evidence flow.
- [ ] Actual event-driven animations where supported.
- [ ] Lazy loading.
- [ ] WebGL failure fallback.
- [ ] 2D agent topology fallback.
- [ ] 3D scene verified in the actual application.

## Data integrity

- [ ] No invented live market values.
- [ ] No fabricated health percentages.
- [ ] No fake agent online counts.
- [ ] No false ACTIVE states.
- [ ] No fake trading recommendations.
- [ ] No fabricated agent votes.
- [ ] No fake connection states.
- [ ] Demo data is clearly labelled DEMO MODE.
- [ ] OPEN and UNAVAILABLE states remain visible.
- [ ] No exposed secrets.

## Functionality

- [ ] Navigation works.
- [ ] Cards open appropriate details.
- [ ] Filters and controls work.
- [ ] Existing SSE integration is preserved.
- [ ] Loading, error and empty states work.
- [ ] Authentication and access control are preserved.

## Verification

- [ ] Frontend build passes.
- [ ] Existing tests executed.
- [ ] Q-31 validation executed.
- [ ] Actual results documented.
- [ ] No false claims of successful tests.

# 21. FINAL REPORT

When implementation is finished, provide a structured owner report.

Separate everything into three categories:

### REAL / CONNECTED

Features connected to actual backend functionality and verified.

### DEMO / SIMULATED

Features using explicitly labelled mock data or simulated visual behaviour.

### UNAVAILABLE / OPEN

Features that cannot currently be verified or are not supported by existing backend functionality.

Also report:

- Seven navigation destinations.
- Six core operational pages.
- Modules mapped.
- Agent roster source.
- 3D implementation details.
- Data bindings.
- SSE integration.
- Responsive work.
- Accessibility work.
- Build results.
- Test results.
- Remaining limitations.

Never claim completion of a feature that has only been designed but not implemented or tested.

---

# FINAL CREATIVE DIRECTION

The reference screenshot is the visual foundation.

Improve it where you can.

Do not compromise on the robotic visual quality.

Do not sacrifice usability for cinematic effects.

Do not sacrifice data integrity for attractive metrics.

Do not sacrifice backend compatibility for visual convenience.

The Orchestrator is the face of NEXORA.

The agents are its specialized workforce.

Emerald streams communicate delegated tasks.

Champagne-gold streams communicate returned results and evidence.

The dashboard provides operational visibility.

Loss Guard preserves trading discipline.

The human owner remains in control.

**Build NEXORA as a complete, premium, reliable AI trading intelligence command centre — not just an impressive screenshot.**
