# SLICE-016: built-in single-lane Shipwright engineering workflow

Status: specified from PRD Revision 6, [Shipwright workflow contract](../../contracts/shipwright-workflow.md), and [ADR-0006](../../adr/0006-native-single-lane-shipwright-workflow.md); implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-d-shipwright. Requirements: FR-025, FR-011, FR-022, NFR-002, NFR-005, NFR-009. Prerequisites: [009](../SLICE-009/spec.md), [011](../SLICE-011/spec.md), [014](../SLICE-014/spec.md).

## User-visible result

Mocha ships with the **Shipwright** engineering workflow built directly into the engine, protocol v1, session storage, and TUI. Developers drive structured projects end-to-end with `/workflow`, `/context`, `/sharpen`, `/spec`, `/tickets`, `/build [ticket]`, `/verify`, `/review`, `/ship`, `/learn`, `/retro`, and side doors `/debug`, `/vet`, `/decide`, `/handoff` — backed by automatic mode pairing, evidence-gated "done" checks, human approval on irreversible ship actions, durable stage resume, and Rail/Top-Bar visibility.

## Interfaces and behavior

Implement `mocha-workflow` and wire it into `mocha-engine`, `mocha-proto`, `mocha-store`, and `mocha-tui` per [shipwright-workflow.md](../../contracts/shipwright-workflow.md):

1. **Slash commands & headless flags:** Implement all 15 built-in Shipwright commands plus `/workflow off|status` in TUI and `--workflow <stage>` / `--ticket <id-or-path>` in `mocha run`. Freeform usage outside any workflow (`stage: none`) remains unchanged.
2. **Read-only workspace convention discovery:** Parse `AGENTS.md` `## Shipwright settings` (`specs_dir`, `tickets_dir`, `decisions_dir`, `glossary_path`, `handoffs_dir`, `retros_dir`) with canonical defaults without executing repository code or bypassing project trust (`FR-013`). Discovered files taint session context per `FR-015`.
3. **Protocol & durable stage state:** Transitions call `set_workflow_stage`, emit `workflow_changed`, and append durable `workflow_changed` JSONL records. Resuming a session reconstructs active stage, bound ticket, and gate status without auto-executing work.
4. **Stage-aware mode pairing & done gates:**
   - Read-only stages (`/sharpen`, `/review`, `/vet`) default to `plan` mode; explicit user override is visible and reversible.
   - `/build [ticket]` loads the ticket's `Done when` checklist, guides test-first (`red → green → refactor`), and tracks workspace mutations vs. recorded passing check evidence (`evidence_id`). If mutations occurred after the last passing check (or checks failed), Mocha marks the turn receipt `done · not verified` or `done · checks failing` and refuses to mark the ticket done.
   - `/review` structures output across the 3 Shipwright axes (**Spec**, **Standards**, **Failure**) + security pass, grouped by severity (`blocker`, `should fix`, `consider`) with `file:line` citations.
   - `/ship` forces explicit human confirmation via the dock (or stops with `approval_required` exit 3 in headless/unattended) before irreversible operations (`git push`, PR creation, branch merge, tag publish) even when `mode == auto`.
   - `/learn` prepares a concise dated rule for `AGENTS.md` `## Lessons` and shows a diff for confirmation before writing.
5. **TUI presentation:** Top bar/composer displays the active stage badge alongside permission mode; the wide Rail renders the **Workflow** section (stage, bound ticket, live evidence gate status).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 016-A01 | `/workflow` router & convention discovery | Reads `AGENTS.md` settings read-only, detects repo state accurately, recommends next stage without elevating trust. |
| 016-A02 | Mode pairing in `/sharpen` & `/review` | Enters `plan` mode by default; blocks agent mutations unless user explicitly changes mode; override stays visibly labelled. |
| 016-A03 | `/build` evidence-backed done gate | Refuses to report ticket complete when edits occurred after last passing test or tests failed; passes only after recorded passing tool evidence. |
| 016-A04 | `/ship` irreversible human gate | Even in `auto` mode, `git push`/PR/merge requires explicit dock approval interactively and exits 3 (`approval_required`) in headless/unattended. |
| 016-A05 | `/learn`, `/decide` & `/handoff` artifacts | Proposes dated, deduplicated lesson for `AGENTS.md`, numbered ADR under `docs/adr/`, and cold-start handoff note under `docs/handoffs/` with confirmation. |
| 016-A06 | Durable resume & Rail/Top-Bar UI | Reopening a session restores `workflow_stage`, bound ticket, and gate status honestly via protocol v1 with zero automatic execution; Rail/Top Bar display matches at 80×24 and ≥140 cols. |
| 016-A07 | Freeform escape (`/workflow off`) & security boundary | Returning to `stage: none` restores ordinary chat cleanly; no workflow command can bypass hard denies, containment, or credential redaction. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-016`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, PTY workflow tests, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-016/evidence/`.

## Dependencies and stop conditions

009 modes/dock, 011 checkpoints, and 014 full TUI rail are required. Multi-branch parallel `run-lanes` with git worktrees stays post-M3.
