# SLICE-003: provider setup, credentials, prompt caching, Anthropic and OpenAI Responses

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-006, FR-007, FR-020, FR-022, FR-026, NFR-003, NFR-004, NFR-007, NFR-009. Prerequisites: [002](../SLICE-002/spec.md).

## User-visible result

A user connects **Anthropic** (Messages), **OpenAI** (Responses), or a **Custom** endpoint through protected key entry or an environment variable, selects a coding model, and submits real turns with explicit prompt caching and accurate cached-token reporting. The remaining ten providers and two API families fan out in M2 [SLICE-008](../SLICE-008/spec.md) without delaying the coding loop ([ADR-0004](../../adr/0004-loop-first-milestones-and-decoupled-external-gates.md)).

## Interfaces and behavior

Use [provider configuration](../../contracts/providers-and-mcp.md#connections-and-model-selection), [models.schema.json](../../contracts/models.schema.json), and the 61-entry sanitized legacy import fixture. Commands are `mocha providers`, `mocha providers connect <provider>`, `mocha providers disconnect <provider>`, `mocha models`, `mocha models select <provider>/<model>`, and `mocha models default <provider>/<model>`.

Resolve credentials strictly at the host adapter boundary via OS keychain (pure-Rust Secret Service) or named environment references; redact known secrets across all sinks and chunk boundaries; never store plaintext keys when Secret Service is unavailable. Implement cross-process configuration transactions with revision conflict checks from [shared state](../../contracts/storage-and-context.md#shared-state-across-processes).

Implement **Anthropic Messages** and **OpenAI Responses** streaming adapters with bounded parsers (4 MiB/event, 1 MiB/tool-args), pre-output retries (max 3), and **explicit prompt caching (FR-026)**:
- Anthropic Messages places `cache_control: {"type": "ephemeral"}` breakpoints on static system constraints, final tool definition, and stable conversation prefix, reporting `cache_read_input_tokens` and `cache_creation_input_tokens`.
- OpenAI Responses preserves prefix stability without volatile early tokens and reports `cached_tokens`.

Before first inference, resolve model context/output limits and validate a fitting context view. Do not advertise live tool execution before [SLICE-004](../SLICE-004/spec.md); unexpected provider tool requests fail with `unsupported_tool_execution`.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 003-A01 | Fresh setup | Guided connection for Anthropic, OpenAI (Responses), and Custom works without hand-edited preset files. |
| 003-A02 | Sanitized legacy import | All 61 entries load with per-model API overrides; missing limits require input rather than guessed capacity. |
| 003-A03 | Malformed update or newer schema | File/line/problem reported, last valid state preserved, unsupported migration retains original. |
| 003-A04 | Concurrent default/connection edits | Explicit revision conflict; no silent lost update or broadened authorization. |
| 003-A05 | Credential exposure fixture | Known keys absent from TUI, stdout, JSON, logs, spill previews and diagnostics, including split output chunks. |
| 003-A06 | Secret Service unavailable | Environment connection works; protected-entry failure is actionable and stores no plaintext key. |
| 003-A07 | Anthropic & OpenAI Responses streams | Fragmented UTF-8/JSON/SSE, tool calls, opaque reasoning/signatures and prompt-cache breakpoints/usage round-trip accurately. |
| 003-A08 | Endpoint change/redirect | Reconnection required for credential rebinding; a different origin never receives a forwarded key. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-003`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md) doc/schema checks. Retain sanitized outputs, fixture hashes, and case manifests in `docs/slices/SLICE-003/evidence/`.

## Dependencies and stop conditions

002 durable storage/versioning is required. Remaining 10 providers, Chat Completions, and Gemini Interactions belong to [SLICE-008](../SLICE-008/spec.md). Native ChatGPT sign-in (SIWC) belongs to M3 [SLICE-018](../SLICE-018/spec.md).
