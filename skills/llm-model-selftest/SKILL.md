---
name: llm-model-selftest
description: Run the NVIDIA model self-test at first start and once daily — list the models the key can use via GET /v1/models, test each candidate for plain chat, tool calling and image input, measure the real rate limit, save the result and recommend one model per role. Do not use to generate trading signals, to place an order, to read TradingView or Coinglass pages, or to print, log or store the API key.
---

# LLM model self-test

## Source and status

- Truth: `docs/02_architecture.md` (LLM use, D03), `docs/06_data_sources_and_tools.md` (NVIDIA NIM, D03), `docs/07_deployment_railway.md` (environment variable names), `docs/11_traceability_matrix.md` (SY-10), `docs/09_acceptance_tests.md` (AT-29). Verbatim excerpts: `references/docs-nvidia-selftest.md`.
- Status: SY-10 self-test mechanism is APPROVED (owner decision D03; confirmed Q-20, 2026-11-19). Its parameters (test interval, capability fixtures, candidate order) stay as named configurable PROPOSED values flagged for review. Fail-closed (SY-03) stays as written for this skill.
- Owner decision Q-10: NVIDIA is the AI brain, TradingView is the analytical source of truth. This skill only checks which models work; it does not judge market information or replace any analytical source.
- The free rate limit is reported as about 30 to 40 requests per minute in the docs. That number is a report, not the owner's real limit.

## Data required

- Environment variables, names only: `NVIDIA_BASE_URL` and `NVIDIA_API_KEY`. Values are secrets and must never be printed, logged, committed or stored.
- An OpenAI-style client pointed at `NVIDIA_BASE_URL`.
- `GET /v1/models` response for that key.
- Recorded, fixed test fixtures: one plain-chat prompt, one tool schema with a fixed expected call, one small image with a fixed description check. No live market data and no page reads.
- One config file holding the named parameters (`selftest_interval_hours` = 24, capability fixtures, candidate order). No hard-coded model IDs or rate-limit numbers.

## Steps

1. Run the full test at first start and then once every 24 hours (`selftest_interval_hours`, PROPOSED). [SY-10]

2. Build the client from `NVIDIA_BASE_URL` and `NVIDIA_API_KEY` environment variables. Do not echo, log or persist either value. [SY-10]

3. Call `GET /v1/models` to list the models this key can use. Record the returned model IDs. If the call fails or returns no models, record no-valid-model. [SY-10]

4. Test every candidate model with three fixed fixtures: (a) plain chat returns a non-empty answer, (b) tool calling invokes the fixed tool with the expected arguments, (c) image input returns a description of the fixed image. Record pass or fail and any error text, with no key in the text. [SY-10]

5. Measure the rate limit from the API response headers or counters where available. Store the observed value with the measurement time. Do not substitute the reported 30-40 requests per minute. [SY-10]

6. If a model fails one capability, try the next candidate. If no model passes, set no-valid-model and block signal release. [SY-10, SY-03]

7. Save the result: timestamp, base URL host only (never the key), available model IDs, capability results, measured rate limit, config version and a validity flag. [SY-10]

8. Recommend one model per role from the passing candidates: plain chat, tool calling, and vision. Use a vision model only if the heatmaps cannot be read from page data. Record why each model was chosen. [SY-10]

9. Do not use the test to create a vote or signal, and do not open TradingView or Coinglass pages from this skill. [SY-01, Q-10]

## Output

- A self-test record with timestamp, host only, model IDs, capability results, measured rate limit with timestamp, recommended model per role, config version and a validity flag (no valid model -> no signal).
- A short plain-English status for the Settings and health page: last run time, number of usable models, whether vision is available. No key material.

## Safety

- Signals only: no order placement. [SY-01]
- Never print, log, commit or store the key, a cookie or a token. [AT-30]
- Fail closed: if no model passes, the orchestrator releases no signals. A failed model is tried against the next candidate; if none works, no signal. [SY-03, AT-29]
- No captcha or site verification is bypassed. This skill makes no browser page loads, so the 6-loads-per-minute Playwright throttle does not apply.
- TradingView remains the analytical source of truth for indicator values and states; no independent indicator engine and no arbitrary tolerances (Q-10). The indicator-extraction method is OPEN and is not changed here.
- Proposed values are named configurable parameters in the one config file, never hard-coded: `selftest_interval_hours` = 24. The candidate list comes from `GET /v1/models`, not from a fixed list. [SY-10]

## Schemas

- No `signal.schema.json` or `vote.schema.json` output; this skill writes a self-test record only.
- Record schema and storage location: not specified. Flag for the owner; not implemented here.
- API shape: OpenAI-style `GET /v1/models` and chat/completions with tools and image input.

## OPEN items

- OPEN (measurement, not a decision): the owner's real rate limit and the actual usable models for the NVIDIA account (OI-18 / Q-20). The self-test mechanism is approved (D03, Q-20); run it and set queue sizes from the measured value. No pre-decision is needed.
- OPEN — not specified: self-test result record schema and where it is stored. Not implemented; ask the owner.
- OPEN — not implemented: indicator-extraction method from TradingView/Coinglass (Q-10, Phase 0 feasibility). This skill does not read pages and does not resolve that question.
