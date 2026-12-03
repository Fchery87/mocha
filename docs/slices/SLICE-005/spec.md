# SLICE-005: interjection, queued work, loop control and live streaming

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-002, FR-003, FR-022, FR-026, NFR-002, NFR-005. Prerequisites: [004](../SLICE-004/spec.md).

## User-visible result

Users interrupt, interject, or queue follow-ups without reviving cancelled turns or overlapping uncertain mutations, see live streaming command output, thinking summaries, and token/cache usage mid-turn, and stop cleanly on operational limits or repeated-work loops.

## Interfaces and behavior

Extend the control path from [004](../SLICE-004/spec.md) using [runtime contract](../../contracts/runtime.md). Enter during active work and Tab queue a follow-up (capacity 16; overflow keeps composer text intact). Ctrl+Enter (Alt+Enter fallback) interjects by cancelling and submitting at a safe boundary. Persist `queue_added`, `queue_cancelled`, and `queue_activated` durably; each ID activates at most once and crash recovery never auto-submits pending text.

Emit live protocol v1 events ([protocol.schema.json](../../contracts/protocol.schema.json)): `tool_output_delta` (coalesced live stdout/stderr from running `bash` commands), `thinking_delta` (live thinking/reasoning progress), `usage_updated` (live input/output/cached/context tokens), and `todo_updated` (whenever `todo` changes). Coalescing applies only to display deltas and never drops approval, evidence, or terminal events.

A third unchanged identical tool call or second edit/revert cycle triggers one nudge; the next repetition stops with `loop_detected`. Operational limits (50 steps, 200 tool calls, 30 min wall time) stop with `BudgetExhausted` (headless exit 4). No cumulative token cap applies.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 005-A01 | Cancel during provider/tool output | No new dispatch or late-event resurrection; partial observed outcomes retained. |
| 005-A02 | Interject during mutation | New mutation waits for termination/reconciliation; does not race the old process. |
| 005-A03 | Queue sixteen then overflow | Stable order, unique admitted turns, durable persistence, intact overflow composer text. |
| 005-A04 | Live streaming events | `tool_output_delta`, `thinking_delta`, `usage_updated` (with cached tokens), and `todo_updated` stream in order without dropping semantic/final events under backpressure. |
| 005-A05 | Limit reached vs. high cumulative tokens | `BudgetExhausted` names step/tool/time limit (exit 4); high aggregate tokens alone never stop work. |
| 005-A06 | Repeated action/edit-revert | One nudge then `loop_detected` at documented thresholds. |
| 005-A07 | Key focus conflicts | Overlay/dock owns its keys; cancellation and quit remain available through documented paths. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-005`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-005/evidence/`.

## Dependencies and stop conditions

004 minimum cancellation, flat tools, and durability are prerequisites. No unresolved operation may be repeated automatically on interjection or resume.
