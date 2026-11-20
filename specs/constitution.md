# Constitution — NEXORA AI Autonomous Crypto Signal Intelligence System

Persistent, project-wide rules. Every spec and phase inherits these. Derived from
`AGENTS.md`, `docs/01` (owner decisions) and the SDD method.

## Principles
- The system emits signals only — never orders, wallets or withdrawals. Fail closed on any missing, stale or failed input.
- TradingView (via Playwright) is the analytical source of truth for indicator values, states and chart levels; code calculates risk/sizing maths from the values it reads. The AI interprets TradingView information and applies the skill's rules in plain English; the orchestrator re-checks key numbers and rejects a failed vote. Never silently substitute an independently calculated indicator value or invent a state; if an indicator cannot be read, document it and investigate alternatives.
- No invention. Implement COURSE and APPROVED rules; implement PROPOSED only as a named, configurable parameter with the stated default; do not implement OPEN — ask the owner.
- The spec is the source of truth and code is a build output. Keep the spec alive: change it first, then re-derive code in the same change.
- Every rule has an ID, a source, a status and at least one test. Keep `docs/11_traceability_matrix.md` complete and current.
- All user-facing text is simple English. Never promise or imply profit.

## Constraints
- This is a planning pass: produce specs, skills, roadmap and questions — no production application code.
- Truth order: `docs/01` (owner) > study book > other docs/schemas. Conflicts are logged in `docs/10` + `questions/QUESTIONS.md`, never resolved silently.
- Secrets only in environment variables; Binance keys read-only and IP-restricted; no third-party content committed.
- Tests use recorded fixtures, never live data. Throttle browser reads (≤6 page loads/min — rule SY-11, test AT-34); never bypass captchas or verification.
- Stop at the end of every phase and wait for the owner's approval. Ask open items one topic at a time in `docs/10` order.

## Definition of done (per phase and for the planning pass)
- Behavior matches the agreed spec, including edge cases; every acceptance criterion is an executable check or a manual run-through that has been run.
- Every rule has an ID/source/status/test; every PROPOSED and OPEN item is visible in `questions/QUESTIONS.md`; every schema example validates.
- No invented rule: spot-check 10 random rules against the study book and report the result.
- A human has reviewed the diff against the spec before the phase is called done.
