# AGENTS.md

Read this first. It is the source of truth for how to work in this repo.

## What this is

Mocha Code (`mocha`) is a planned Rust terminal coding agent (TUI + headless `mocha run`) distributed as a static Linux executable. Its defining differentiator is a **built-in single-lane Shipwright engineering workflow** (`context → sharpen → spec → tickets → build/test-first → verify → review → ship → learn`) paired with OS-level Linux containment, durable recovery, and evidence-backed completion.

Current phase: **specification and Shipwright ticketing complete; zero Rust application code exists yet.** No runtime, benchmark, account-access, or active Rust CI claim follows from these docs.

## Stack

- **Planned runtime:** Rust (pinned via `rust-toolchain.toml` in Ticket 01), `ratatui` + `crossterm` (TUI), `tokio` (async), `reqwest` + `rustls` (HTTP), `landlock` + `seccompiler` (Linux containment), `tree-sitter-bash` (command parsing), `ignore` + `grep-searcher` (workspace search), `rmcp` (MCP tools), `keyring` (OS keychain).
- **Current repo tooling:** Python 3 validation scripts under `scripts/` (with `jsonschema` for JSON Schema Draft 2020-12 checks).
- **Target OS:** Linux (`x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl` in M3).

## Map

- `docs/README.md` — Document authority, reading order, and status.
- `docs/02-prd.md` — Product Requirements (Rev 6): scope, M0–M3 milestones, FR-001–FR-026, NFR-001–NFR-009.
- `docs/04-architecture.md` — Crate graph, ownership, dependency baseline, and 20-slice delivery plan.
- `docs/contracts/` — Normative contracts (`runtime.md`, `tools-and-policy.md`, `providers-and-mcp.md`, `storage-and-context.md`, `shipwright-workflow.md`, `boundary-payloads.md`) + JSON Schemas & fixtures.
- `docs/verification.md` — Requirement-to-evidence map and performance protocol.
- `docs/slices/` — 20 slice specs (`SLICE-001`–`SLICE-020`) and canonical `manifest.json`.
- `docs/tickets/` — Authoritative session-sized Shipwright build tickets (`README.md` + M0/M1 ticket files).
- `docs/adr/` — Architecture Decision Records (`0001`–`0008`).
- `DESIGN.md` — Reconciled TUI visual and interaction reference (Espresso Studio Hybrid).
- `prototypes/` — Non-runtime interactive visual prototypes (`mocha_tui_demo.py`, `showcase.html`) referencing `DESIGN.md`.
- `GLOSSARY.md` — Canonical domain vocabulary.
- `scripts/` — Automated doc, slice, permission, schema, and corpus consistency validators.

## Commands

Every command below was tested in this environment (2026-12-03). Commands requiring tools not installed on the current host are marked honestly.

| Task | Command | Status |
|---|---|---|
| Check docs & links | `python3 scripts/check_docs.py --self-test` | Works |
| Check slice graph & coverage | `python3 scripts/check_slices.py --self-test` | Works |
| Check permission matrix | `python3 scripts/check_permission_contract.py --self-test` | Works |
| Check boundary schemas | `uv run --no-project --with jsonschema python scripts/check_boundary_schemas.py --self-test` | Needs `uv` or Python `jsonschema` (not installed locally; runs in CI) |
| Check model schema | `uv run --no-project --with jsonschema python scripts/check_model_schema.py` | Needs `uv` or Python `jsonschema` (not installed locally; runs in CI) |
| Check coding corpus | `python3 scripts/check_acceptance_corpus.py` | Needs `rustc` (not installed locally; runs in CI) |
| Check whitespace | `git diff --check` | Works |
| Rust build/test/verify | `cargo test --workspace` / `cargo xtask verify slice-NNN` | Not yet created (begins in Ticket 01 / SLICE-001) |

## Conventions

- **Authority order:** `docs/02-prd.md` → `docs/04-architecture.md` → `docs/contracts/*` → `docs/verification.md` → `docs/slices/*` → `DESIGN.md`. Research files cannot expand scope.
- **No planned-as-done claims:** Planned tests, schemas, or `cargo xtask` commands are never execution evidence. Keep failures and `outcome unknown` states visible.
- **Clean-room rule:** Never copy code from Pi, Jcode, Codex, Grok Build, or leaked Claude Code source. Implement independently from public specs and docs.
- **Vocabulary:** Use canonical terms from `GLOSSARY.md` in specs, tickets, code, and tests.
- **Strict module boundaries:** `mocha-core` has zero IO/async. TUI and headless clients talk to `mocha-engine` strictly via `mocha-proto` v1 — never import engine internals.
- **Test-first:** Write failing tests at the highest useful seam before implementation (`build-ticket` + `test-first`).
- **Keep validators green:** Any edit to specs, contracts, schemas, or slices must pass `check_docs.py --self-test`, `check_slices.py --self-test`, `check_permission_contract.py --self-test`, and schema checks in CI.

## Boundaries

Never do these without explicit human approval:

- Merge to `main`, push to a remote, or publish a crate/release binary.
- Start Rust implementation before the maintainer initiates M0 Ticket 01.
- Add, remove, or upgrade a crate dependency without running `vet-dependency` and recording static-musl/license checks.
- Weaken safety, containment, credential hygiene, or durability contracts to hit a performance target.
- Commit secrets, tokens, raw OAuth callback URLs, or personal data.
- Silently drop a P0 requirement or change a milestone gate (record an explicit ADR instead).

## Decisions

Respect these accepted ADRs in `docs/adr/`:

- [0001: Bound local recovery confidentiality and coverage](docs/adr/0001-bounded-local-recovery-storage.md)
- [0002: Separate replay from execution](docs/adr/0002-separate-replay-from-execution.md)
- [0003: Keep authorization and containment distinct](docs/adr/0003-scoped-authorization-and-containment.md)
- [0004: Loop-first milestones and decoupled external gates](docs/adr/0004-loop-first-milestones-and-decoupled-external-gates.md)
- [0005: Harness-owned read ledger and flat tool schemas](docs/adr/0005-harness-owned-read-ledger-and-flat-tool-schemas.md)
- [0006: Native single-lane Shipwright workflow in MVP](docs/adr/0006-native-single-lane-shipwright-workflow.md)
- [0007: Separate harness overhead from I/O and checkpoint budgets](docs/adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)
- [0008: Linux containment kernel mechanisms, allowlists, and minimum ABI](docs/adr/0008-linux-containment-mechanisms-and-abi.md)

## Shipwright settings

- Specs live in: `docs/slices/` (plus PRD/Architecture/Contracts in `docs/`)
- Tickets live in: `docs/tickets/` (authoritative offline build backlog; external bugs/triage use GitHub Issues at `Fchery87/mocha` per `docs/agents/issue-tracker.md` and `docs/agents/triage-labels.md`)
- Decisions live in: `docs/adr/`
- Glossary: `GLOSSARY.md`
- Handoffs and retros: `docs/handoffs/`, `docs/retros/`
- Main branch: `main`
- Sync style: rebase
- Agents may merge their own PRs: no
- Parallel lanes: up to 3 simultaneous (across 4 named M2 lanes A–D once M1 `SLICE-007` completes; M0/M1 tickets run in parallel only where `Blocked by` permits)

## Lessons

- Do not serialize 12 providers ahead of the first working tool loop; get 1–2 primary providers + core tools + plain TUI running in M1 first so Mocha can dogfood itself. (2026-12-03)
- Do not require LLMs to echo opaque `observation_id` tokens or use top-level `oneOf` in tool parameter schemas; enforce read-before-write inside the harness ledger and keep tool schemas flat across providers. (2026-12-03)
- Keep `protocol.schema.json` synchronized with `DESIGN.md` before coding; every TUI indicator (live bash output, thinking, usage, compaction, checkpoints, workflow stage) must have an explicit protocol v1 event or method. (2026-12-03)
- Never combine in-process harness latency (`≤ 1 ms`) with OS `fsync` or shadow-Git checkpoint I/O in a single uncalibrated gate; measure each boundary honestly. (2026-12-03)
- Never specify Landlock as a path denylist or claim Landlock + seccomp-BPF enforces IP-based loopback filtering; use explicit Landlock read allowlists and isolated `CLONE_NEWNET` (or port-scoped bridges) per ADR-0008. (2026-12-06)
- Never mutate the cached system/root instruction prefix when discovering subtree `AGENTS.md` files mid-session; inject dynamic subtree guidance at the turn tail to keep Anthropic/OpenAI KV prompt caches hot. (2026-12-06)
