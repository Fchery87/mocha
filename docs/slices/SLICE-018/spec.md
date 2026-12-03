# SLICE-018: native ChatGPT connection and account lifecycle (SIWC)

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M3. Lane: m3-external-a (decoupled from M2 daily driver per ADR-0004). Requirements: FR-008, FR-006, FR-007, FR-020, NFR-002, NFR-003, NFR-007, NFR-009. Prerequisites: [008](../SLICE-008/spec.md), [015](../SLICE-015/spec.md).

## User-visible result

An eligible user explicitly signs Mocha into ChatGPT via official Sign in with ChatGPT (SIWC) and completes a supported coding-tool turn using that connection. API-key connections remain independently usable and logout/expiry/revocation never corrupt history or leak tokens.

## Interfaces and behavior

Complete the distinct [official SIWC profile](../../contracts/providers-and-mcp.md#native-chatgpt-sign-in), building on the early feasibility report from [SLICE-008](../SLICE-008/spec.md). `mocha login chatgpt`, `mocha logout chatgpt`, and the provider picker share the one-account-per-auth-method lifecycle. OpenAI BYOK and ChatGPT remain separate connections with zero silent fallback between allowances.

Use Mocha's issued registration/client ID, stable opaque host identity, PKCE/state/nonce, granted inference checks, and temporary `127.0.0.1` callback (5-minute timeout or cancellation). Use the public Responses endpoint, account-specific model list, `store:false`, `stream:true`, and full local input history — excluding unsupported BYOK fields (`previous_response_id`, `max_output_tokens`, `temperature`) and hosted tools. Treat only `response.completed` as success. Serialize cross-process credential generations for refresh/logout; distinguish local deletion from confirmed remote revocation.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 018-A01 | Real registered eligible inference | Records Mocha registration, selected account/model/profile and successful tool-capable completed response without retaining credentials. |
| 018-A02 | PKCE/state/nonce or callback failure | Rejects wrong/missing identity evidence, closes listener and retains no plaintext token. |
| 018-A03 | Timeout/cancel/browserless login | Clear actionable outcome, no stale listener or invented fallback auth flow. |
| 018-A04 | Forbidden BYOK request fields | Profile fixtures prove excluded fields are not serialized and required `store:false`/`stream:true` settings are set. |
| 018-A05 | Concurrent refresh/logout & save failure | Serialized protected generations; logout cannot be undone by an old refresher; uncertain rotated-token save stops obsolete token reuse. |
| 018-A06 | Quota/eligibility/error after partial text | Failure remains failure; no false `Done` or silent BYOK fallback charge. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-018`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-018/evidence/`.

## Dependencies and stop conditions

008 SIWC feasibility probe and 015 continuation profile are required. External OpenAI registration/eligibility is a confirmed M3 release gate, never blocking M2 daily-driver readiness.
