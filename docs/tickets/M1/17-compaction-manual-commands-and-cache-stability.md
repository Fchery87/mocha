# 17: Implement 80% threshold compaction, manual /compact & /clear, and cache stability

Spec: [SLICE-006](../../slices/SLICE-006/spec.md) · [Storage Contract](../../contracts/storage-and-context.md#context)
Blocked by: M1/14, M1/15
Size: medium

## Goal

Implement automatic 80%-capacity context compaction, manual `compact_context` (`/compact`) and `clear_session` (`/clear`) protocol methods, `compaction_status` events, durable `context_compacted` records, and prompt-cache prefix-stability tests.

## Done when

- [ ] Effective capacity (`contextWindow - output_reserve - reasoning_reserve`) accounts for system instructions, tool schemas, vision-tile image token reserves, and pending exchanges; threshold compaction triggers at 80%, cuts strictly on complete turn/tool-exchange boundaries, and emits `compaction_status` (`started` → `completed` / `failed`).
- [ ] Manual `compact_context` (`/compact`, persisting `context_compacted` with optional `turn_id` when idle) and `clear_session` (`/clear`, emitting and persisting `session_cleared`) preserve original durable history, active grants, unresolved calls, evidence references, and monotonic taint state (`006-A03`).
- [ ] Context-limit provider errors allow at most one safe compaction retry within the same turn budgets (deterministically pre-pruning oversized historical tool outputs to spill refs before invoking the summarizer on over-limit retries); failed compaction leaves original history usable with a typed failure and zero silent paid-model switch (`006-A04`).
- [ ] Prompt-assembly fixture proves static system prompt, root `AGENTS.md`, tool schemas, and prior history prefix remain byte-stable across multi-turn tool loops even when subtree `AGENTS.md` files are discovered mid-session (`006-A05`).
- [ ] Unhappy paths handled: missing capacity limits prompt interactively or exit 2 headless; oversized outputs spill cleanly with chunk-safe redaction (`006-A06`, `006-A07`).
- [ ] `cargo xtask verify slice-006` passes all `006-A01`–`006-A07` cases (paired with `M1/16`).

## Notes

- Can run in parallel with `M1/16`.
