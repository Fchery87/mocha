# Shipwright workflow contract

Specification dated December 3, 2026. Implementation and execution evidence are pending. This contract defines Mocha's native single-lane Shipwright engineering workflow required by [FR-025](../02-prd.md#fr-025-built-in-shipwright-engineering-workflow) and [ADR-0006](../adr/0006-native-single-lane-shipwright-workflow.md).

## Purpose and product boundary

Mocha ships with the **Shipwright** engineering loop built directly into the engine, protocol, and TUI. Users may still chat or run ad-hoc coding turns outside a workflow (`stage: none`), or enter a structured workflow stage via slash commands or the `/workflow` router. Multi-branch parallel lanes (`run-lanes` with git worktrees and concurrent subagents) remain post-MVP; single-lane Shipwright is P0 for M2.

Shipwright workflow state is **distinct from** permission modes and OS containment. A workflow stage can tighten safety (for example, pairing read-only stages with `plan` mode or refusing to mark a ticket complete without recorded check evidence), and can **never** weaken authorization, bypass hard denies, disable containment, or fabricate grants.

## Stages and slash commands

Every Shipwright stage maps to a first-class built-in slash command and a canonical `workflow_stage` value in [protocol v1](protocol.schema.json):

| Command | Canonical stage | Default mode pairing | Primary artifact / output | Done gate |
| --- | --- | --- | --- | --- |
| `/workflow` | (router / status) | Unchanged | Inspects repo state (`AGENTS.md`, specs, tickets, git status) and recommends the next stage | Informational only |
| `/context` | `context` | `approve` (or active) | Creates or refreshes `AGENTS.md` (commands verified by running them) | Every listed command was run or explicitly marked broken |
| `/sharpen` | `sharpen` | `plan` | One-question-at-a-time interview stressing goals, constraints, and non-goals | Summary of decisions, open questions, and out-of-scope confirmed by user |
| `/spec` | `spec` | `plan` (write to spec path on approval) | Written spec under configured `specs_dir` (`docs/specs/<feature>.md`) with observable "Given/When/Then" criteria and test seams | Every story has a testable criterion, non-goals listed, user confirms seams |
| `/tickets` | `tickets` | `plan` (write to tickets path on approval) | Session-sized vertical tickets under `tickets_dir` (`docs/tickets/`) with `Blocked by` and `Done when` checklists | Full spec coverage, acyclic blockers, non-empty ready frontier |
| `/build [ticket]` | `build` | `auto` (or active) | Test-first (`red → green → refactor`) implementation of one ready ticket | Recorded tool evidence confirms required checks ran and passed after final edit |
| `/verify` | `verify` | `auto` (or active) | Live end-to-end check driving the running CLI/API/app against each requirement | Observable verification results recorded; unverified items explicitly labelled |
| `/review` | `review` | `plan` | 3-axis review (**Spec**, **Standards**, **Failure**) + security pass on trust boundaries; findings grouped by severity (`blocker`, `should fix`, `consider`) with `file:line` | Every axis reviewed (or gap stated) and verdict issued |
| `/ship` | `ship` | `approve` | Commit, push, PR description, CI check, and merge preparation | **Explicit human confirmation** required before every irreversible action (commit/push/PR/merge) |
| `/learn` | `learn` | `approve` | Appends one concise, dated rule to `AGENTS.md` `## Lessons` (deduplicating and promoting repeats) | User sees diff and confirms write to `AGENTS.md` |
| `/retro` | `retro` | `plan` (write to retros path on approval) | Short retrospective saved under `retros_dir` (`docs/retros/`) with concrete process/context improvements | Actionable changes identified and confirmed |

### Side doors

| Command | Canonical stage | Default mode pairing | Purpose |
| --- | --- | --- | --- |
| `/debug` | `debug` | `auto` (or active) | Disciplined bug loop: reproduce → minimize → hypothesize → instrument → fix → regression test |
| `/vet <pkg>` | `vet` | `plan` | Verify package existence, maintenance, license, and static-build/security fit before adding a dependency |
| `/decide` | `decide` | `plan` (write to `decisions_dir` on approval) | Write an ADR under `docs/adr/` (`NNNN-short-title.md`) and update `GLOSSARY.md` for new domain terms |
| `/handoff` | `handoff` | `plan` (write to `handoffs_dir` on approval) | Write a portable cold-start handoff note under `docs/handoffs/` capturing state, blockers, and next step |

Running `/workflow off` or `/workflow clear` resets `workflow_stage` to `none` without erasing conversation history or session grants.

## Workspace convention discovery

On session start (or `/workflow`), Mocha inspects the workspace read-only for `AGENTS.md` (and `## Shipwright settings` when present) using these defaults:

- `specs_dir`: `docs/specs/` (or `docs/slices/` when declared in `AGENTS.md`)
- `tickets_dir`: `docs/tickets/`
- `decisions_dir`: `docs/adr/`
- `glossary_path`: `GLOSSARY.md`
- `handoffs_dir`: `docs/handoffs/`
- `retros_dir`: `docs/retros/`

Discovery is strictly read-only and never executes repository configuration, scripts, or MCP servers before project trust (`FR-013`). Discovered files remain untrusted content subject to taint rules (`FR-015`).

## Engine enforcement and done gates

1. **Stage state is durable:** Transitions use the `set_workflow_stage` protocol method, emit `workflow_changed` events, and persist `workflow_changed` JSONL records so resumed sessions restore the active stage, active ticket ID, and checklist status honestly without auto-executing work.
2. **Mode pairing is visible and reversible:** Entering a read-only stage (`sharpen`, `review`, `vet`) suggests or switches to `plan` mode (unless the user explicitly overrides it, with the override visibly shown). Switching out of `plan` still obeys [tools-and-policy.md](tools-and-policy.md#selection-and-changes).
3. **Evidence-backed `build` completion:** While `workflow_stage == "build"`, Mocha tracks whether any workspace mutation occurred since the last passing verification command. If the model claims a ticket is complete while unverified mutations exist or the last required test command failed, the engine flags the turn receipt as `done · checks failing` or `done · not verified` and refuses to automatically advance the ticket status.
4. **Irreversible action gate in `ship`:** Even in `auto` mode, `/ship` forces explicit interactive confirmation (via the dock) or stops with `approval_required` (headless/unattended) before `git push`, PR creation, branch merge, tag publication, or destructive history rewrites.
5. **Unverified claims rule:** Workflow summaries produced by Mocha must explicitly separate verified checks (backed by `evidence_id` records) from unverified items.

## TUI and headless presentation

- **Top bar / composer:** When `workflow_stage != "none"`, display the active stage badge (e.g., `build · T-04` or `review`) alongside the permission mode (`auto`, `approve`, `plan`). At narrow widths (< 64 cols), abbreviate stage while keeping permission mode visible.
- **Rail (≥ 140 cols):** Adds a **Workflow** section showing the current stage, active ticket ID and title (when bound), and check-gate status (`tests ✓` / `tests ✗` / `not verified`) backed by recorded evidence.
- **Headless (`mocha run`):** Supports `--workflow <stage>` and `--ticket <path-or-id>`. Missing interactive confirmations (such as `/sharpen` questions or `/ship` irreversible actions) never hang; they return `input_required` (exit 2) or `approval_required` (exit 3) per [runtime.md](runtime.md#headless-outcomes).
