# Tests — llm-model-selftest

Static artifacts only. Use recorded API fixtures (model list, capability responses, rate-limit headers), never live data. No runnable harness exists in this planning pass.

## AT-29 — no model passes

- **Given** a recorded model list where every candidate fails at least one capability test.
- **When** the self-test completes.
- **Then** the validity flag is false and the orchestrator releases no signal. [AT-29, SY-10, SY-03]

## AT-29 — empty model list

- **Given** `GET /v1/models` returns an empty list for the key.
- **When** the self-test runs.
- **Then** no valid model is recorded, no candidate is recommended for any role, and no signal is released. [AT-29, SY-10, SY-03]

## AT-30 — no secret in output

- **Given** a recorded self-test run using a fake key value.
- **When** the result and any status output are written.
- **Then** neither contains the key, a cookie or a token; only the base URL host is shown. [AT-30, SY-10]

## SY-10 — capability results and role recommendation

- **Given** a recorded model A that passes plain chat and tool calling but fails image input, and a model B that passes all three.
- **When** results are saved.
- **Then** A is marked vision-failed and is not recommended for the vision role, B is recommended for vision, and each recommendation records the reason. No model is added from outside `GET /v1/models`. [SY-10]

## SY-10 / OI-18 — measured rate limit

- **Given** a recorded response that carries a rate-limit header with a value different from the docs' 30-40 requests per minute.
- **When** the self-test saves the result.
- **Then** the measured value and its timestamp are stored, the docs' report is not substituted, and the recorded value is used to size queues. The self-test mechanism is APPROVED (D03, Q-20); no pre-decided model or limit is invented (OI-18 / Q-20). [SY-10, OI-18, Q-20]
