# Shipwright workflow contract

Specification dated December 6, 2026. Implementation and execution evidence are pending. This contract defines Mocha's native single-lane Shipwright engineering workflow required by [FR-025](../02-prd.md#fr-025-built-in-shipwright-engineering-workflow) and [ADR-0006](../adr/0006-native-single-lane-shipwright-workflow.md).

## Purpose and product boundary

Mocha ships with the **Shipwright** engineering loop built directly into the engine, protocol, and TUI. Users may still chat or run ad-hoc coding turns outside a workflow (`stage: none`), or enter a structured workflow stage via slash commands or the `/workflow` router. Multi-branch parallel lanes (`run-lanes` with git worktrees and concurrent subagents) remain post-MVP; single-lane Shipwright is P0 for M2.

Shipwright workflow state is **distinct from** permission modes and OS containment. A workflow stage can tighten safety (for example, pairing read-only stages with `plan` mode or refusing to mark a ticket complete without recorded check evidence), and can **never** weaken authorization, bypass hard denies, disable containment, or fabricate grants.

## Stages and slash commands

Every Shipwright stage maps to a first-class built-in slash command and a canonical `workflow_stage` value in [protocol v1](protocol.schema.json):

| Command | Canonical stage | Default mode pairing | Primary artifact / output | Done gate |
| --- | --- | --- | --- | --- |
| `/workflow` | (router / status) | Unchanged | Inspects repo state via `get_workflow_status` (`AGENTS.md`, specs, tickets, pure-Rust `.git/HEAD` / safe `git status`) and recommends the next stage | Informational only |
| `/context` | `context` | `approve` (or active) | Creates or refreshes `AGENTS.md` (commands verified by running them) | Every listed command was run or explicitly marked broken |
| `/sharpen` | `sharpen` | `plan` | One-question-at-a-time interview stressing goals, constraints, and non-goals | Summary of decisions, open questions, and out-of-scope confirmed by user |
| `/spec` | `spec` | `approve` (constrained to `specs_dir`) | Written spec under configured `specs_dir` (`docs/specs/<feature>.md`) with observable "Given/When/Then" criteria and test seams | Every story has a testable criterion, non-goals listed, user confirms seams |
| `/tickets` | `tickets` | `approve` (constrained to `tickets_dir`) | Session-sized vertical tickets under `tickets_dir` (`docs/tickets/`) with `Blocked by` and `Done when` checklists | Full spec coverage, acyclic blockers, non-empty ready frontier |
| `/build [ticket]` | `build` | `auto` (or active) | Test-first (`red → green → refactor`) implementation of one ready ticket (warns visibly if starting on configured `main_branch`) | Recorded tool evidence confirms a matched verification command ran and passed after the final covered-source edit |
| `/verify` | `verify` | `auto` (or active) | Live end-to-end check driving the running CLI/API/app against each requirement | Observable verification results recorded; unverified items explicitly labelled |
| `/review` | `review` | `plan` (isolated fresh-context sub-turn) | 3-axis review (**Spec**, **Standards**, **Failure**) + security pass on trust boundaries executed in a clean read-only sub-turn (`parent_turn_id`) seeded only with `AGENTS.md`, spec/ticket, and `git diff`; findings grouped by severity (`blocker`, `should fix`, `consider`) with `file:line` | Every axis reviewed (or gap stated) and verdict issued |
| `/ship` | `ship` | `approve` | Commit, push, PR description, CI check, and merge preparation (extra guard if targeting `main_branch` or when `allow_agent_merge` is `false`) | **Explicit human confirmation** required before every irreversible action (commit/push/PR/merge) |
| `/learn` | `learn` | `approve` (constrained to `AGENTS.md`) | Appends one concise, dated rule to `AGENTS.md` `## Lessons` (deduplicating and promoting repeats) | User sees diff and confirms write to `AGENTS.md` |
| `/retro` | `retro` | `approve` (constrained to `retros_dir`) | Short retrospective saved under `retros_dir` (`docs/retros/`) with concrete process/context improvements | Actionable changes identified and confirmed |

### Side doors

| Command | Canonical stage | Default mode pairing | Purpose |
| --- | --- | --- | --- |
| `/debug` | `debug` | `auto` (or active) | Disciplined bug loop: reproduce → minimize → hypothesize → instrument → fix → regression test |
| `/vet <pkg>` | `vet` | `plan` | Verify package existence, maintenance, license, and static-build/security fit before adding a dependency (via `web_fetch` against canonical registry APIs such as `crates.io`/`npmjs`/`pypi` and optional MCP search servers) |
| `/decide` | `decide` | `approve` (constrained to `decisions_dir` + `glossary_path`) | Write an ADR under `docs/adr/` (`NNNN-short-title.md`) and update `GLOSSARY.md` for new domain terms |
| `/handoff` | `handoff` | `approve` (constrained to `handoffs_dir`) | Write a portable cold-start handoff note under `docs/handoffs/` capturing state, blockers, and next step |

Running `/workflow off` or `/workflow clear` resets `workflow_stage` to `none` without erasing conversation history or session grants.

## Workspace convention discovery

On session start (or `/workflow`), Mocha inspects the workspace read-only for `AGENTS.md` (and `## Shipwright settings` when present) using these defaults:

- `specs_dir`: `docs/specs/` (or `docs/slices/` when declared in `AGENTS.md`)
- `tickets_dir`: `docs/tickets/`
- `decisions_dir`: `docs/adr/`
- `glossary_path`: `GLOSSARY.md`
- `handoffs_dir`: `docs/handoffs/`
- `retros_dir`: `docs/retros/`
- `main_branch`: `main`
- `allow_agent_merge`: `false` (informational tightening only; never weakens `/ship` confirmation)

Every parsed path setting must be validated as a relative, traversal-free, symlink-free path strictly inside the canonical workspace root (rejecting absolute paths, `..`, `.git/`, and `.mocha/`). Discovery is strictly read-only (using pure-Rust `.git/HEAD` inspection pre-trust and safe `git -c ...` flags once trusted) and never executes repository configuration, scripts, or MCP servers before project trust (`FR-013`). Discovered files remain untrusted content subject to taint rules (`FR-015`).

## Engine enforcement and done gates

1. **Stage state is durable:** Transitions use the `set_workflow_stage` protocol method, emit `workflow_changed` events (carrying `stage`, `completed_stages`, `ticket_id`, `ticket_title`, `ticket_path`, `gate_status`, `mode_overridden`, and `last_check_evidence_id`), and persist `workflow_changed` JSONL records so resumed sessions restore the active stage, active ticket, and gate status honestly without auto-executing work. `/workflow` status queries use `get_workflow_status`.
2. **Mode pairing is visible, monotonic, and reversible:** Entering a strictly read-only stage (`sharpen`, `review`, `vet`) suggests or switches to `plan` mode; entering an artifact-authoring stage (`spec`, `tickets`, `retro`, `decide`, `handoff`, `learn`) pairs with `approve` mode plus a pure `PolicyConstraint` tightening hook (evaluated inside `mocha-engine` without adding a dependency from `mocha-policy` to `mocha-workflow`) that blocks mutations outside the stage's configured artifact path while requiring dock confirmation inside it. Overrides are visibly shown via `mode_overridden`. Switching out of `plan` still obeys [tools-and-policy.md](tools-and-policy.md#selection-and-changes).
3. **Deterministic evidence-backed `build` completion:** While `workflow_stage == "build"`, Mocha matches verification commands deterministically against commands declared in `AGENTS.md` `## Commands`, the bound ticket's `Done when` checks, or an explicit user check configuration. Only an exit-0 result from a matched verification command promotes `gate_status` to `passing` (recording `last_check_evidence_id`), and mutation dirtiness is tracked against covered workspace source paths (ignoring gitignored build dirs such as `target/` or `node_modules/`). If covered mutations occurred after the last passing check or the last matched check failed, the engine flags `done · checks failing` or `done · not verified` and refuses to advance ticket status.
4. **Fresh-context read-only `/review` sub-turn:** To avoid confirmation-biased self-review in a polluted `/build` context while staying single-lane, `/review` executes a single-threaded sequential read-only sub-turn in `plan` mode seeded with a clean model view (`AGENTS.md`, target spec/ticket, and workspace `git diff`), emitting events with `parent_turn_id`, rolling token usage into `usage_updated`, and returning structured findings to the parent session.
5. **Irreversible action gate in `ship`:** Even in `auto` mode, `/ship` forces explicit interactive confirmation (via the dock) or stops with `approval_required` (headless/unattended) before `git push`, PR creation, branch merge, tag publication, or destructive history rewrites, with an explicit extra guard if targeting `main_branch`.
6. **Unverified claims rule:** Workflow summaries produced by Mocha must explicitly separate verified checks (backed by `evidence_id` records) from unverified items.

## TUI and headless presentation

- **Top bar / composer:** When `workflow_stage != "none"`, display the active stage badge (e.g., `build · T-04` or `review`) alongside the permission mode (`auto`, `approve`, `plan`). At narrow widths (< 64 cols), abbreviate stage while keeping permission mode visible.
- **Rail (≥ 140 cols):** Adds a **Workflow** section showing the current stage, active ticket ID and title (when bound), and check-gate status (`tests ✓` / `tests ✗` / `not verified`) backed by recorded evidence.
- **Headless (`mocha run`):** Supports `--workflow <stage>` and `--ticket <path-or-id>`. Missing interactive confirmations (such as `/sharpen` questions or `/ship` irreversible actions) never hang; they return `input_required` (exit 2) or `approval_required` (exit 3) per [runtime.md](runtime.md#headless-outcomes).
