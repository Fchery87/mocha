# SLICE-017: M2 daily-driver multi-file coding and Shipwright workflow qualification

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: m2-gate. Requirements: FR-025, FR-026, NFR-001, NFR-003, NFR-005, NFR-006, NFR-008, NFR-009. Prerequisites: [008](../SLICE-008/spec.md), [012](../SLICE-012/spec.md), [013](../SLICE-013/spec.md), [014](../SLICE-014/spec.md), [015](../SLICE-015/spec.md), [016](../SLICE-016/spec.md).

## User-visible result

**M2 Exit (Complete Daily-Driver Workbench):** All four M2 parallel lanes converge and pass end-to-end daily-driver acceptance — multi-file coding refactors, crash/rewind recovery, local/static-bearer MCP, full TUI, and a complete single-lane Shipwright loop (`/sharpen → /spec → /tickets → /build → /verify → /review → /ship → /learn`) — independent of M3 external third-party gates ([ADR-0004](../../adr/0004-loop-first-milestones-and-decoupled-external-gates.md)).

## Interfaces and behavior

Execute integrated M2 qualification across all delivered subsystems:
1. Run `TASK-BUG-001`, `TASK-FEATURE-001`, and `TASK-RECOVERY-001` from [coding-acceptance.json](../../fixtures/coding-acceptance.json) plus a multi-file refactor + test-repair scenario graded outside the agent-writable workspace.
2. Execute a full end-to-end single-lane **Shipwright** workflow on a disposable repo (discover `AGENTS.md`, cut a ticket, build test-first with evidence gate, verify live, run 3-axis `/review`, confirm `/ship` approval boundary, append `/learn` lesson).
3. Verify integrated M2 performance budgets (warm startup ≤ 20 ms, keystroke p99 ≤ 8 ms, streaming CPU ≤ 3%, in-process harness overhead ≤ 1 ms, durable `fsync` ≤ 15 ms, shadow-Git checkpoint ≤ 75 ms, 10k resume ≤ 100 ms, calibrated RSS ≤ 24 MB ceiling) with all safety/persistence/MCP/Shipwright code linked.
4. Complete the maintainer daily-driver readiness checklist (setup, 12 providers/4 APIs, prompt caching, `@`/`!`/`ctrl+g`/`/diff`/`/compact`/`/thinking`, loopback dev server test, `web_fetch`, rewind, stdio/HTTP MCP, and Shipwright loop).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 017-A01 | Multi-file edit-test-repair & recovery | Independently graded multi-file task and `TASK-RECOVERY-001` (crash before durable result + confirmed rewind with sticky taint) pass in TUI and headless. |
| 017-A02 | End-to-end Shipwright loop | Full `/workflow` → `/build` (test-first evidence gate) → `/verify` → `/review` → `/ship` (human approval) → `/learn` succeeds cleanly with durable resume mid-loop. |
| 017-A03 | Daily-driver ergonomics integration | Prompt caching, `@` mentions, `!` shell escape, `ctrl+g` `$EDITOR`, loopback dev-server test, `/diff`, `/compact`, `/thinking`, and approval-gated `web_fetch` all work seamlessly. |
| 017-A04 | Integrated security & secret hygiene (NFR-006/009) | Combined adversarial suite across tools, `web_fetch`, MCP, rewind, and Shipwright passes with zero credential leaks or authority bypasses. |
| 017-A05 | Integrated M2 performance & accessibility (NFR-001/008) | All split performance budgets and 80×24/NO_COLOR/reduced-motion/keyboard-only checks pass with raw JSON evidence. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-017`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo deny check`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-017/evidence/`.

## Dependencies and stop conditions

All M2 lanes (`008`, `012`, `013`, `014`, `015`, `016`) must pass. M3 external gates (`SLICE-018` SIWC, `SLICE-019` Remote MCP OAuth/CIMD, `SLICE-020` multi-arch signed releases) do NOT block M2 daily-driver readiness.
