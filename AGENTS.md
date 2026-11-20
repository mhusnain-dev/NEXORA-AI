# AGENTS.md — NEXORA AI Autonomous Crypto Signal Intelligence System
Ground rules for every OpenCode session. Read first; these override other sources.

## Resume point
At the start of every session read `SPINE.md` as well: it records what is done, what is open, and the
exact next step. Update it before you stop. This is a pointer, not a change to these rules.

## What this repo is (and is not)
- This is a PLANNING repo. The current pass delivers specs, 28 skills, a roadmap and questions only — NO production application code. Throw-away scripts are allowed only to test a skill rule.
- Mission and brief: `00_PROMPT_FOR_CODING_AGENT.md`, `docs/01`–`docs/11`, `schemas/*.json`, `source/Crypto_Trading_Study_Book_V2.md` (PDF = same text + diagrams, not a separate source).

## Where the truth lives (conflict rule)
1. `docs/01_project_brief.md` — decisions made by the human owner.
2. `source/Crypto_Trading_Study_Book_V2.md` — the trading knowledge; one skill per method comes from it.
3. Other `docs/` files and `schemas/`.
- If sources disagree, STOP and log the conflict in `docs/10_open_items_and_risks.md` and `questions/QUESTIONS.md`. Never choose silently. Owner decisions beat the study book; list every such difference in `questions/QUESTIONS.md`.

## Status labels — use them everywhere
- COURSE: rule is in the study book. Implement.
- APPROVED: owner approved it (in `docs/01`). Implement.
- PROPOSED: implement ONLY as a named, configurable parameter with the stated default; flag for owner review. Never hard-code as a rule.
- OPEN: undecided. Do not implement. Draft with the open part marked "not implemented" and ask the owner.

## No invention
- Never invent a trading rule, threshold, entry, take profit, indicator setting or data field.
- Missing rule → write "not specified" and add a question. Do not fill the gap.
- Every rule cites a rule ID from `docs/11_traceability_matrix.md`; every numeric term cites an NR ID from `docs/04_numeric_rules_draft.md`. All defaults live in one config file, never inline in code.
- Keep `docs/11_traceability_matrix.md` complete: every rule has an ID, source, status and ≥1 test (`docs/09_acceptance_tests.md`).

## Safety (non-negotiable)
- SIGNALS ONLY. No order placement, no wallet, no withdrawal.
- Binance keys are read-only and IP-restricted. Never print, log, commit or store a secret, key, cookie or session file. Secrets live only in environment variables (names in `docs/07`).
- FAIL CLOSED: missing/stale/failed data, a timed-out worker, or no valid LLM model → no signal.
- A vote counts only if every condition is fully true, no relaxed threshold, no partial credit, and still true at release time. The orchestrator re-checks key numbers in code and rejects failed votes; AI can never override a failed check.
- Votes validate against `schemas/vote.schema.json`, signals against `schemas/signal.schema.json`. Every entry (spot and futures) has ≥3 take profits; a futures signal without a stop is invalid.
- Respect throttle limits (`docs/06`): ≤6 Playwright page loads/minute. Never bypass captchas or site verification.
- Every signal carries the disclaimer; never promise or imply profit. Do not add exchanges, indicators, methods or automation not in the docs. Do not copy third-party content into the repo.

## Code vs AI
- TradingView (via Playwright) is the analytical source of truth for indicator values, states and chart levels. Code calculates risk/sizing maths from the values it reads; the AI interprets TradingView information and applies the skill's rules in plain English. Never silently substitute an independently calculated indicator value or invent a state; if an indicator cannot be read, document it and investigate alternatives.
- Data hygiene: closed candles, UTC, evaluated "as of" a candle-close time; store raw data per vote for replay. Prove data-extraction accuracy on ≥3 coins / 2 timeframes in Phase 0; introduce no arbitrary indicator tolerances.

## Working method
- Use spec-driven development: one `specs/constitution.md`; per phase (`docs/08`) write `specs/<phase>/spec.md`, `plan.md`, `tasks.md` (small, ordered, testable, tied to rule IDs).
- Use skill-creator for each of the 28 skills in `docs/03`: `skills/<name>/SKILL.md` (frontmatter `name` + `description`, a "when not to use" line), copied references, schema refs, test cases; run tests until they pass.
- Deliverables: `specs/`, `skills/` (28), `roadmap/ROADMAP.md`, `questions/QUESTIONS.md`, updated `docs/11`.
- Tests use recorded fixtures, never live data (`docs/09`).
- STOP at the end of every phase and wait for the owner's approval. Ask open items one topic at a time in the order in `docs/10`.
- Write all user-facing text in simple English.
