# 10: Implement Anthropic Messages & OpenAI Responses adapters with prompt caching

Spec: [SLICE-003](../../slices/SLICE-003/spec.md) · [Providers Contract](../../contracts/providers-and-mcp.md#adapter-behavior)
Blocked by: M1/09
Size: medium

## Goal

Create `mocha-llm` implementing guided CLI/host provider setup (`providers`, `models`, `default`) and the two M1 wire adapters — **Anthropic Messages** and **OpenAI Responses** (plus Custom endpoints using either family) — with explicit prompt-cache breakpoints, bounded SSE parsing, and accurate usage/cache reporting.

## Done when

- [ ] `mocha providers`, `providers connect/disconnect`, `models`, `models select`, and `models default` work without hand-editing config files for Anthropic, OpenAI (Responses), and Custom; session selection never rewrites the saved default.
- [ ] Anthropic Messages adapter places explicit `cache_control: {"type": "ephemeral"}` breakpoints on static system prompt, final tool definition, and stable history prefix, reporting `cache_read_input_tokens` and `cache_creation_input_tokens`.
- [ ] OpenAI Responses adapter maintains byte-stable prefix ordering, preserves opaque reasoning items/signatures across turns, and reports `cached_tokens`.
- [ ] Bounded SSE parsers enforce 4 MiB/event and 1 MiB/tool-args limits, handle fragmented UTF-8/JSON/SSE chunks, retry pre-output transient errors at most 3 times (honoring `Retry-After` up to 60s), and never retry after semantic output.
- [ ] Unhappy paths handled: missing context/output limits fail headless with exit 2 (no guessed limits); unexpected provider tool calls before SLICE-004 fail cleanly with `unsupported_tool_execution` and zero dispatch.
- [ ] `cargo xtask verify slice-003` passes all `003-A01`–`003-A08` cases with deterministic loopback HTTP fixtures (no live paid CI calls).

## Notes

- Tool definitions may be unit-tested in adapter serializers here, but must NOT be advertised to live providers until `M1/12`–`M1/13` land.
