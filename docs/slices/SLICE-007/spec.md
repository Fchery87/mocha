# SLICE-007: plain terminal daily workflow, @/! escapes, basic doctor and M1 qualification

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-005, FR-006, FR-007, FR-018, FR-021, FR-026, NFR-001, NFR-003, NFR-005, NFR-008, NFR-009. Prerequisites: [006](../SLICE-006/spec.md).

## User-visible result

**M1 Exit (Loop-First Usable Coding Agent):** The maintainer completes independently verified edit-test-repair tasks in both headless and plain TUI using Anthropic or OpenAI Responses — with live command streaming, `@` fuzzy file mentions, `!` user shell escape, `/compact`, `/clear`, `/cost`, `/model`, `/thinking`, honest evidence receipts, and basic `mocha doctor`.

## Interfaces and behavior

Implement the M1 subset of [DESIGN.md](../../../DESIGN.md): top bar (with live context meter and pure-Rust `.git/HEAD` branch display — zero `git` spawn before trust), the pour (honest activity vs. measured progress), borderless transcript with `▎` rails and live `tool_output_delta` / `thinking_delta` rows, tabular telemetry, diff tints, floating rounded composer card with mandatory **bracketed paste (`DEC 2004`)** and `Shift+Enter` / `Ctrl+J` / `\`+`Enter` newline fallbacks, basic approvals, Espresso dark/light (Espresso Dark + Oat Milk Light), `NO_COLOR`, ASCII fallback, 80×24 legibility, resize handling, and full terminal-control/OSC/CSI/Bidi sanitization on **all** untrusted/external display strings (including split chunks, paths, branch names, and approval previews).

Implement core daily-driver composer escapes (FR-026):
- `@<query>` fuzzy workspace file/folder completion backed by `ignore` (respects `.gitignore`, never escapes workspace).
- `!<cmd>` direct user-initiated shell passthrough routed via protocol v1 `run_user_shell`, scrubbing Mocha credential env vars, redacting/sanitizing output, invalidating the workspace read ledger, and persisting `user_shell_executed` distinct from agent tool calls.
- Core M1 slash commands: `/model`, `/thinking` (M1 Anthropic/OpenAI Responses), `/compact`, `/clear`, `/cost`, `/resume`, `/sessions`, `/help`.

Fresh non-mock install enters guided provider setup (Anthropic / OpenAI Responses / Custom), never a fake mock response. Basic `mocha doctor` reports config/model validity, credential availability without values, sandbox capability probes, required external tools, and PATH shadowing honestly.

Run independent edit-test-repair qualification using `TASK-BUG-001` and `TASK-FEATURE-001` from [coding-acceptance.json](../../fixtures/coding-acceptance.json) in both headless and TUI, plus empirical M1 idle RSS and split harness/I/O performance calibration ([ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 007-A01 | Headless & TUI edit-test-repair | Both complete frozen coding corpus tasks and independently graded checks with recorded command/hash evidence. |
| 007-A02 | `@` mentions & `!` shell escape | Fuzzy `@` resolves workspace files respecting `.gitignore`; `!` runs user command cleanly and records output honestly. |
| 007-A03 | Live progress, usage & evidence receipt | Live `tool_output_delta` / `thinking_delta` / `usage_updated` render cleanly; no invented percentage or unverified "tests passed" claim. |
| 007-A04 | Resize, `NO_COLOR`, ASCII, 80×24, bracketed paste & OSC/Bidi sanitization | Readable state, keyboard accessibility, multiline bracketed paste never auto-submits, terminal restoration, and hostile OSC/CSI/Bidi bytes in outputs, paths, or branch names are neutralized. |
| 007-A05 | Doctor failure & missing setup | Missing capabilities/tools/credentials shown without secret values or false passed checks; fresh start opens guided setup. |
| 007-A06 | Regression replay | Reconstructs mechanics without live effects; untrusted stream/patch/config cases exercised. |
| 007-A07 | M1 performance & RSS calibration | Raw JSON records startup, p99 keystroke, streaming CPU, in-process harness overhead (≤ 1 ms), durable `fsync` overhead (≤ 15 ms), and calibrated M1 RSS (≤ 24 MB ceiling). |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-007`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-007/evidence/`.

## Dependencies and stop conditions

001–006 evidence is required. Completing SLICE-007 unblocks M2 parallel lanes: Lane A (`SLICE-008` full 12 providers) and Lane B (`SLICE-009` permission modes) can start immediately in parallel!
