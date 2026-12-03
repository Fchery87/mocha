# 15: Stream live tool_output_delta, thinking_delta, usage_updated, and todo_updated events

Spec: [SLICE-005](../../slices/SLICE-005/spec.md) · [Runtime Contract](../../contracts/runtime.md#protocol-v1)
Blocked by: M1/13
Size: small

## Goal

Wire live streaming protocol v1 events (`tool_output_delta`, `thinking_delta`, `usage_updated` with cached-token counts, and `todo_updated`) from `mocha-tools`, `mocha-llm`, and `mocha-engine` with display-only coalescing that never drops semantic or terminal events.

## Done when

- [ ] Running `bash` commands emit redacted `tool_output_delta` chunks (stdout/stderr tagged) live while executing, coalesced cleanly under backpressure.
- [ ] Anthropic Messages and OpenAI Responses emit `thinking_delta` during reasoning phases and `usage_updated` (including `cached_input_tokens`, `cache_creation_tokens`, `context_used_tokens`, `context_window_tokens`, and `source: provider_reported|estimated`) after every model step.
- [ ] Calling `todo` emits `todo_updated` matching `docs/contracts/protocol.schema.json`.
- [ ] Unhappy paths handled: full display channel coalesces only delta frames and never drops `approval_required`, `evidence`, or `turn_finished`; secrets split across `tool_output_delta` chunks are redacted before emission.
- [ ] `cargo xtask verify slice-005` passes all `005-A01`–`005-A07` cases (once paired with `M1/14`).

## Notes

- Can run in parallel with `M1/14`.
