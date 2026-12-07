# SLICE-016: built-in single-lane Shipwright engineering workflow

Status: specified from PRD Revision 6, [Shipwright workflow contract](../../contracts/shipwright-workflow.md), and [ADR-0006](../../adr/0006-native-single-lane-shipwright-workflow.md); implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-d-shipwright. Requirements: FR-025, FR-011, FR-022, NFR-002, NFR-005, NFR-009. Prerequisites: [009](../SLICE-009/spec.md), [011](../SLICE-011/spec.md), [014](../SLICE-014/spec.md).

## User-visible result

Mocha ships with the **Shipwright** engineering workflow built directly into the engine, protocol v1, session storage, and TUI. Developers drive structured projects end-to-end with `/workflow`, `/context`, `/sharpen`, `/spec`, `/tickets`, `/build [ticket]`, `/verify`, `/review`, `/ship`, `/learn`, `/retro`, and side doors `/debug`, `/vet`, `/decide`, `/handoff` — backed by automatic mode pairing, evidence-gated "done" checks, human approval on irreversible ship actions, durable stage resume, and Rail/Top-Bar visibility.

## Interfaces and behavior

Implement `mocha-workflow` and wire it into `mocha-engine`, `mocha-proto`, `mocha-store`, and `mocha-tui` per [shipwright-workflow.md](../../contracts/shipwright-workflow.md):

1. **Slash commands & headless flags:** Implement all 15 built-in Shipwright commands plus `/workflow off|status` in TUI and `--workflow <stage>` / `--ticket <id-or-path>` in `mocha run`. Freeform usage outside any workflow (`stage: none`) remains unchanged.
2. **Read-only workspace convention & `SKILL.md` discovery:** Parse `AGENTS.md` `## Shipwright settings` (`specs_dir`, `tickets_dir`, `decisions_dir`, `glossary_path`, `handoffs_dir`, `retros_dir`, `main_branch`, `allow_agent_merge`) with canonical defaults, validating every path as relative, traversal-free, and symlink-free strictly inside the canonical workspace root (rejecting absolute paths, `..`, `.git/`, `.mocha/`). Also discover read-only Agent Skills (`name` + 1-line `description` + path) from `.agents/skills/*/SKILL.md` and `~/.mocha/skills/*/SKILL.md` (loading full bodies on explicit `read` only, never executing scripts or bypassing trust `FR-013`). Pre-trust branch checks read `.git/HEAD` in pure Rust; host `git` calls pass safe `-c` flags. Discovered files taint session context per `FR-015`.
3. **Protocol & durable stage state:** Transitions call `set_workflow_stage` and status inspection calls `get_workflow_status`, emitting enriched `workflow_changed` (`stage`, `completed_stages`, `ticket_id`, `ticket_title`, `ticket_path`, `gate_status`, `mode_overridden`, `last_check_evidence_id`) and appending durable `workflow_changed` JSONL records. Resuming a session reconstructs active stage, bound ticket, and gate status without auto-executing work.
4. **Stage-aware mode pairing, isolated `/review` & deterministic done gates:**
   - Read-only stages (`/sharpen`, `/review`, `/vet`) default to `plan` mode; artifact-authoring stages (`/spec`, `/tickets`, `/retro`, `/decide`, `/handoff`, `/learn`) pair with `approve` mode plus a pure `PolicyConstraint` tightening hook restricting writes to the stage's validated artifact path; explicit user overrides stay visible (`mode_overridden`) and reversible.
   - `/build [ticket]` warns visibly if starting on `main_branch`, loads the ticket's `Done when` checklist, guides test-first (`red → green → refactor`), and evaluates deterministic verification-command matching against `AGENTS.md` `## Commands` / ticket checks while tracking covered-source mutations (ignoring gitignored build dirs like `target/`). If covered mutations occurred after the last matched passing check (or checks failed), Mocha marks `done · not verified` or `done · checks failing` and refuses to mark the ticket done.
   - `/review` runs in a single-threaded **isolated fresh-context read-only sub-turn** (`plan` mode, `parent_turn_id`) seeded only with `AGENTS.md`, target spec/ticket, and workspace `git diff`, returning 3-axis (**Spec**, **Standards**, **Failure**) + security findings grouped by severity (`blocker`, `should fix`, `consider`) with `file:line` citations.
   - `/ship` forces explicit human confirmation via the dock (or stops with `approval_required` exit 3 in headless/unattended) before irreversible operations (`git push`, PR creation, branch merge, tag publish) even when `mode == auto`, with an extra guard when targeting `main_branch`.
   - `/learn` prepares a concise dated rule for `AGENTS.md` `## Lessons` and shows a diff for confirmation before writing; `/vet <pkg>` uses `web_fetch` against canonical registry APIs (`crates.io`/`npmjs`/`pypi`) + optional MCP search.
5. **TUI presentation:** Top bar/composer displays the active stage badge alongside permission mode; the wide Rail renders the **Workflow** section (stage, bound ticket, live evidence gate status).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 016-A01 | `/workflow` router & convention discovery | Reads `AGENTS.md` settings read-only, detects repo state accurately, recommends next stage without elevating trust. |
| 016-A02 | Mode pairing, artifact constraints & isolated `/review` | `/sharpen`, `/review`, `/vet` enter `plan` mode (`/review` runs in a clean read-only sub-turn with `parent_turn_id`); `/spec`, `/tickets`, `/decide`, `/handoff`, `/retro` enter `approve` constrained to their validated workspace artifact path; path-traversal settings are rejected. |
| 016-A03 | `/build` evidence-backed done gate | Refuses to report ticket complete when edits occurred after last passing test or tests failed; passes only after recorded passing tool evidence. |
| 016-A04 | `/ship` irreversible human gate | Even in `auto` mode, `git push`/PR/merge requires explicit dock approval interactively and exits 3 (`approval_required`) in headless/unattended. |
| 016-A05 | `/learn`, `/decide` & `/handoff` artifacts | Proposes dated, deduplicated lesson for `AGENTS.md`, numbered ADR under `docs/adr/`, and cold-start handoff note under `docs/handoffs/` with confirmation. |
| 016-A06 | Durable resume & Rail/Top-Bar UI | Reopening a session restores `workflow_stage`, bound ticket, and gate status honestly via protocol v1 with zero automatic execution; Rail/Top Bar display matches at 80×24 and ≥140 cols. |
| 016-A07 | Freeform escape (`/workflow off`) & security boundary | Returning to `stage: none` restores ordinary chat cleanly; no workflow command can bypass hard denies, containment, or credential redaction. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-016`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, PTY workflow tests, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-016/evidence/`.

## Dependencies and stop conditions

009 modes/dock, 011 checkpoints, and 014 full TUI rail are required. Multi-branch parallel `run-lanes` with git worktrees stays post-M3.
