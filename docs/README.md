# Mocha documentation

Current baseline: December 6, 2026 (PRD Revision 6, Architecture Revision 8, post-review hardened contracts & ADR-0008). The repository is in specification and Shipwright ticketing work; zero Rust application code exists yet. The maintainer confirmed the loop-first M0–M3 milestone restructure, harness-owned tool schemas, daily-driver ergonomics, built-in single-lane Shipwright workflow, and pre-build security/harness hardenings. All 20 slices have local specifications and M0–M1 are cut into session-sized Shipwright tickets under [docs/tickets](tickets/README.md). No runtime, benchmark, account-access, or active Rust CI claim follows from these documents.

## Authority and reading order

1. [AGENTS.md](../AGENTS.md) is the Shipwright entry point for commands, boundaries, decisions, and lessons.
2. [PRD revision 6](02-prd.md) defines scope, M0–M3 milestones, requirements (`FR-001`–`FR-026`, `NFR-001`–`NFR-009`), accepted decisions, and release gates.
3. [Architecture revision 8](04-architecture.md) defines crate ownership, dependency baseline, and parallel delivery lanes.
4. [Runtime](contracts/runtime.md), [tools and policy](contracts/tools-and-policy.md), [providers and MCP](contracts/providers-and-mcp.md), [storage and context](contracts/storage-and-context.md), [Shipwright workflow](contracts/shipwright-workflow.md), and [boundary payloads](contracts/boundary-payloads.md) define shared engineering behavior.
5. [Verification](verification.md) maps every requirement to evidence and fixes calibrated benchmark rules.
6. [The slice index](slices/README.md) links all 20 local specifications and their parallel dependency graph. [The ticket index](tickets/README.md) breaks M0 and M1 into session-sized Shipwright tickets starting with [Ticket 01](tickets/M0/01-toolchain-and-dep-spike.md).
7. [UI design](../DESIGN.md) supplies reconciled visual interactions within the PRD scope. [Feature roadmap](FEATURES.md) separates MVP from later ideas.

The [glossary](../GLOSSARY.md) defines terms. [ADRs](adr/0001-bounded-local-recovery-storage.md) (`0001`–`0008`) record costly tradeoffs. Research explains evidence and uncertainty; it cannot expand scope or override current contracts. Conflicts require updating the owning specification and affected references before implementation.

## Settled handoff

- **M0 (`SLICE-001`):** Measured mock skeleton, dependency/static-musl spike, protocol v1, and CI.
- **M1 (`SLICE-002`–`SLICE-007`):** Loop-first usable coding agent — headless + plain TUI, durable sessions, Anthropic Messages + OpenAI Responses with prompt caching, minimum containment (with optional loopback-only profile), harness-owned read ledger & flat tool schemas, live streaming, compaction, `@` file mentions, and `!` shell escape.
- **M2 (`SLICE-008`–`SLICE-017`):** Full daily-driver workbench (executed across parallel lanes) — complete 12-provider catalog + 4 API families, permission modes (`auto`, `approve`, `plan`, `unattended`), project trust + approval-gated `web_fetch`, covered checkpoints/rewind, complete Linux containment + injection regression, local/static-bearer MCP tools, full TUI (`ctrl+g`, `/diff`, search, source copy, rail, themes), and **built-in single-lane Shipwright workflow**.
- **M3 (`SLICE-018`–`SLICE-020`):** External third-party gates and public distribution — native ChatGPT sign-in (SIWC), remote MCP browser OAuth/CIMD, and verified static Linux `x86_64` + `aarch64` signed releases.

Retention is explicit, recovery coverage is bounded, history/checkpoints are private plaintext, known harness credentials stay protected, and uncertain effects never blindly replay. Headless missing approval/input stops distinctly. Performance budgets separate in-process harness overhead (`≤ 1 ms`) from honestly measured OS `fsync` and shadow-Git checkpoint I/O.

## Research provenance

[Market/build-readiness report](research/2026-11-14-mocha-market-and-build-readiness.md), [source inventory](research/2026-11-14-mocha-research-sources.json), and [dependency metadata](research/2026-11-14-mocha-dependency-evidence.json) distinguish dated publications, mutable documentation, registry checks, and untested assumptions. The [November 10 blueprint](research/2026-11-10-mocha-engineering-blueprint.md) is historical.

Run `python3 scripts/check_docs.py --self-test`, `python3 scripts/check_slices.py --self-test`, and `python3 scripts/check_permission_contract.py --self-test` for structural documentation, slice-graph, and mode checks. Run `check_boundary_schemas.py --self-test`, `check_model_schema.py`, and `check_acceptance_corpus.py` in CI or a host with `jsonschema` and `rustc`. Semantic review and implementation verification remain separate.
