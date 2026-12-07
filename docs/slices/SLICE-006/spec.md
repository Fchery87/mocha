# SLICE-006: scoped instructions, compaction, manual compact/clear and cache stability

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-009, FR-017, FR-007, FR-026, NFR-002, NFR-005, NFR-007, NFR-009. Prerequisites: [005](../SLICE-005/spec.md).

## User-visible result

Mocha loads the right `AGENTS.md` / `CLAUDE.md` guidance for touched files, compacts long conversations automatically at 80% capacity or manually via `/compact`, clears conversation view cleanly via `/clear`, preserves prompt-cache prefix stability, and spills oversized output safely.

## Interfaces and behavior

Use [storage/context](../../contracts/storage-and-context.md#context) and [instruction precedence](../../contracts/tools-and-policy.md#trust-and-instructions). Global `~/.mocha/AGENTS.md` and root workspace `AGENTS.md`/`CLAUDE.md` stay in the cached static prefix; newly discovered or reloaded subtree `AGENTS.md`/`CLAUDE.md` files inject as structured reminders at the **turn tail** (folding into the prefix only at compaction) so KV prompt caches never invalidate mid-session. Nearest applicable directory scope refines local instructions; `AGENTS.md` beats `CLAUDE.md` at each level; explicit user instructions retain priority. Limits: 64 KiB per file, 256 KiB combined; report overflow; reject workspace-escaping symlinks; never elevate trust or grants.

Implement threshold compaction (80% of effective capacity after output/reasoning/vision-tile reserves, cutting strictly on complete turn/tool-exchange boundaries), manual `/compact` (`compact_context`, persisting `context_compacted` with optional `turn_id` when idle), and `/clear` (`clear_session`, persisting `session_cleared`), emitting `compaction_status` and `session_cleared` events. Preserve goals, decisions, touched-file state, active guidance, unresolved calls, grants/taint, and evidence references while keeping original history intact. Keep prompt prefix ordering stable across turns to maximize provider prompt-cache hit rates (FR-026). One safe compaction retry is allowed on context-limit error within turn budgets (deterministically pre-pruning old large tool outputs to spill refs before invoking the summarizer on over-limit retries).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 006-A01 | Nested changed guidance | Correct `AGENTS.md`/`CLAUDE.md` fallback and scope selected per touched path without executing repository config. |
| 006-A02 | Batch/symlink/oversized guidance | No scope escape; overflow/conflict reports actionable warning rather than silent omission. |
| 006-A03 | Threshold & manual `/compact` + `/clear` | Handoff preserves goals, grants, taint, pending calls and evidence; `compaction_status` emits cleanly; `/clear` resets model view while retaining durable originals. |
| 006-A04 | Compaction failure or insufficient capacity | Original history retained, typed failure, no endless retry or silent paid-model switch. |
| 006-A05 | Prompt-cache prefix stability | Discovering subtree `AGENTS.md` files mid-session injects at turn tail without mutating cached static system/tool/history prefixes across multi-turn tool loops. |
| 006-A06 | Missing capacity limits | Interactive request or headless exit 2; estimates labelled distinctly from reported usage. |
| 006-A07 | Oversized or secret-bearing output | Bounded display and redacted spill reference; no known credential leaks across chunk boundaries. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-006`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-006/evidence/`.

## Dependencies and stop conditions

005 turn/queue/live-streaming semantics and 004 spill are required. Cross-adapter multi-provider switching expands in [SLICE-015](../SLICE-015/spec.md).
