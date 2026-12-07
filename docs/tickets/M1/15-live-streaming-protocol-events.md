# 15: Stream live tool_output_delta, thinking_delta, usage_updated, and todo_updated events

Spec: [SLICE-005](../../slices/SLICE-005/spec.md) · [Runtime Contract](../../contracts/runtime.md#protocol-v1)
Blocked by: M1/13
Size: small

## Goal

Wire live streaming protocol v1 events (`tool_output_delta`, `thinking_delta`, `usage_updated` with cached-token counts, and `todo_updated`) from `mocha-tools`, `mocha-llm`, and `mocha-engine` with display-only coalescing that never drops semantic or terminal events.

## Done when

- [ ] Running `bash` commands emit redacted `tool_output_delta` chunks (stdout/stderr tagged) live while executing, using a **two-lane delivery queue** (reserved 256-event semantic lane + 1 MiB coalescing display lane keyed by `(event_type, call_id, stream)`) decoupled from `bash` pipe-to-spill draining so stalled clients cannot deadlock a 64 KiB pipe.
- [ ] Anthropic Messages and OpenAI Responses emit `thinking_delta`, `thinking_level_changed` (wired to M1 `set_thinking_level` + durable persistence), and canonical inclusive `usage_updated` (persisted as `usage_recorded`, including `cached_input_tokens`, `cache_creation_tokens`, `context_used_tokens`, `context_window_tokens`, and `source: provider_reported|estimated`) after every model step.
- [ ] Calling `todo` emits `todo_updated` (and persists `todo_updated` in `session.schema.json`) matching `docs/contracts/protocol.schema.json`.
- [ ] Unhappy paths handled: full display channel coalesces only delta frames and never drops `approval_required`, `evidence`, or `turn_finished`; secrets split across `tool_output_delta` chunks are redacted before emission.
- [ ] `cargo xtask verify slice-005` passes all `005-A01`–`005-A07` cases (once paired with `M1/14`).

## Notes

- Can run in parallel with `M1/14`.
