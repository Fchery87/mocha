# 0006: Native single-lane Shipwright workflow in MVP

Status: accepted
Date: 2026-12-03

## Context

Mocha's PRD notes that Rust, multi-provider support, MCP, and static Linux distribution are baseline characteristics rather than competitive differentiators. Meanwhile, the maintainer wants Mocha to be a disciplined daily engineering workbench rather than an unstructured chat loop — specifically embedding the **Shipwright** methodology (`context → sharpen → spec → tickets → build/test-first → verify-live → review → ship → learn/retro`, plus side doors `debug`, `vet`, `decide`, `handoff`).

## Decision

Integrate **single-lane Shipwright** natively as a P0 M2 capability (`FR-025`, `SLICE-016`) rather than treating it as ad-hoc user prompts or pulling multi-branch subagents/worktrees into MVP:

1. **First-class workflow slash commands:** `/workflow` (router/status), `/context`, `/sharpen`, `/spec`, `/tickets`, `/build`, `/verify`, `/review`, `/ship`, `/learn`, `/retro`, plus side doors `/debug`, `/vet`, `/decide`, `/handoff`.
2. **Explicit engine-tracked stage & active ticket state:** Tracked via protocol v1 (`set_workflow_stage`, `workflow_changed`) and durable session records (`workflow_changed`), displayed persistently in the top bar and rail.
3. **Stage-aware mode pairing & evidence-backed done gates:**
   - Read-only ideation/spec/review stages (`/sharpen`, `/review`) default to `plan` mode (or read-only guidance) so the agent cannot prematurely mutate code while interviewing or reviewing.
   - `/build` enforces test-first flow and refuses to mark a ticket "done" until recorded tool evidence shows required checks passed (never trusting prose claims).
   - `/ship` enforces explicit human confirmation before irreversible git/remote operations (`commit`, `push`, PR creation, merge).
   - `/learn` appends deduplicated, dated lessons directly to the project's `AGENTS.md` (with user visibility/approval).
4. **Project artifact conventions:** Reads `AGENTS.md` Shipwright settings (defaulting to `docs/specs/`, `docs/tickets/`, `docs/adr/`, `GLOSSARY.md`, `docs/handoffs/`, `docs/retros/`).
5. **Post-MVP boundary:** Multi-branch parallel `run-lanes` (git worktrees + concurrent subagent workers) stays post-MVP alongside subagents and daemon architecture.

## Options considered

1. **Native single-lane Shipwright in M2 (chosen):** Delivers genuine product differentiation, ties directly into Mocha's existing permission modes, durable evidence, and rail UI, and keeps MVP scope bounded.
2. **Prompt-template slash commands only:** Faster to hack together, but provides no persistent stage state, no evidence-backed done gates, and no mode-pairing safety.
3. **Full multi-lane worktree `run-lanes` in MVP:** Prematurely pulls subagents, worktree lifecycle, and multi-session orchestration into M2, ballooning risk.

## Consequences

- Mocha gains a clear, opinionated daily-driver advantage: structured engineering discipline enforced by the harness itself.
- Adds `docs/contracts/shipwright-workflow.md`, `FR-025`, `SLICE-016`, and workflow protocol/session schemas.
- Users who want freeform chat can simply work outside a workflow stage (`workflow: none`); Shipwright guides and gates only when activated.
