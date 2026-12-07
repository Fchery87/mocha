# Mocha architecture and build plan

Revision 8, December 6, 2026. Confirmed build baseline aligned with [PRD revision 6](02-prd.md) and ADRs [0004](adr/0004-loop-first-milestones-and-decoupled-external-gates.md)–[0008](adr/0008-linux-containment-mechanisms-and-abi.md). All mechanisms and guards below are proposed until implementation evidence exists.

## Runtime shape

One static Linux executable contains the engine and clients. TUI and headless clients exchange versioned requests/events over bounded in-process channels. A later daemon can replace the transport, but is outside M0–M3. Neither client calls engine internals.

```mermaid
flowchart LR
    TUI --> Protocol
    Headless --> Protocol
    Protocol --> Engine
    Engine --> Workflow
    Engine --> Providers
    Engine --> Policy
    Engine --> Store
    Engine --> Tools
    Engine --> MCP
    Policy --> Containment
    Tools --> Workspace
    Tools --> Containment
    MCP --> Containment
```

The user authorizes actions. Model output, project instructions, tool output, workflow files, and MCP hints cannot grant authority. Built-in file access, approval-gated `web_fetch`, and host HTTP use their own policy boundaries. Shell descendants and local MCP additionally require tested OS containment (network off by default, optional explicit loopback-only profile, or explicit scoped network grant). Remote services are outside local OS containment.

## Module ownership

Create modules as their tickets need them. Ten runtime libraries, one binary package, and an xtask package are the target layout, not existing files.

| Library/package | Responsibility | Internal dependencies |
| --- | --- | --- |
| `mocha-core` | IDs, pure IR, config values/validation, typed errors, redaction transforms | None |
| `mocha-proto` | Requests/events (including live streaming & workflow events) and versioned schemas | `core` |
| `mocha-store` | Durable JSONL records, writer ownership, migrations, spill, checkpoints | `core` |
| `mocha-llm` | Four API-family profiles, prompt caching, mock provider, stream parsing, discovery, auth resolution | `core` |
| `mocha-policy` | Authorization, trust, taint rules, command analysis, containment setup (off/loopback/scoped) | `core` |
| `mocha-tools` | Flat built-ins, harness-owned read ledger, evidence, coordinated mutation, `web_fetch` | `core`, `policy` |
| `mocha-mcp` | Versioned MCP tool client and resource-scoped auth (static + M3 OAuth) | `core`, `policy` |
| `mocha-workflow` | Built-in single-lane Shipwright stage state machine, repo convention discovery, done-gate evaluation, prompt templates | `core`, `policy` |
| `mocha-engine` | Turn state, system-prompt harness, context/compaction, budgets, queues, dispatch ordering, internal `ToolLifecycleHook` seam, isolated read-only sub-turn runner | `core`, `proto`, `store`, `llm`, `policy`, `tools`, `mcp`, `workflow` |
| `mocha-tui` | Widgets, rendering, `@`/`!`/`ctrl+g`/rail/workflow UI, keyboard and terminal lifecycle | `core`, `proto` |
| `mocha-code` binary | CLI, headless protocol client, composition root, doctor | Needed libraries for composition only |
| `xtask` | Build, evidence, benchmark, schema sync, and release automation | No runtime ownership |

`mocha-core` has no IO or async runtime. The binary composition root constructs engine dependencies and gives protocol handles to clients. Its headless handlers cannot bypass the protocol. Enforce the explicit graph, including the composition exception, with `cargo metadata` and source-level dependency checks.

**Idle-memory & startup discipline ([ADR-0007](adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)):** Lazily initialize heavy tables (`models.dev` catalog snapshot, `tree-sitter-bash` parser tables, TLS root store, MCP clients) on first use rather than eagerly at startup so start-to-input-ready (`≤ 20 ms`) and idle RSS remain lean.

## Normative contracts

| Boundary | Contract |
| --- | --- |
| Protocol, keymap, outcomes, budgets, live streaming | [Runtime](contracts/runtime.md) |
| Harness-owned read ledger, flat tools, grants, Linux coverage, trust, `web_fetch` | [Tools and policy](contracts/tools-and-policy.md) |
| Provider matrix, prompt caching, catalog, configuration, auth, MCP revisions | [Providers and MCP](contracts/providers-and-mcp.md) |
| Durability, uncertain effects, retention, rewind, context | [Storage and context](contracts/storage-and-context.md) |
| Built-in single-lane Shipwright stages, commands, mode pairing, done gates | [Shipwright workflow](contracts/shipwright-workflow.md) |
| Version-1 JSON schemas, fixtures, CRC32C format | [Boundary payloads](contracts/boundary-payloads.md) |

Use append-only versioned JSONL and rebuildable JSON indexes, not SQLite for M0–M3. Keep original history independent from the compacted model view. Use a separate shadow Git repository for covered checkpoints. Do not conflate atomic rename with a multi-file transaction or `fsync` with universal power-loss survival.

Anthropic Messages and OpenAI Responses land in M1 (`SLICE-003`) with explicit prompt caching so Mocha reaches a dogfoodable coding loop by `SLICE-007`. The remaining ten providers and two API families (OpenAI Chat Completions and Gemini Interactions) land in M2 Lane A (`SLICE-008`). Native ChatGPT sign-in (SIWC) and remote MCP browser OAuth/CIMD land in M3 (`SLICE-018`, `SLICE-019`) so external third-party approvals do not block M2 daily-driver readiness.

M1 real tools depend on minimum workspace, credential, and subprocess enforcement (`SLICE-004`). Full permission modes/UI in M2 (`SLICE-009`) build on those controls. There is no temporary uncontained command path.

## Dependency and platform baseline

[Dependency evidence](research/2026-11-14-mocha-dependency-evidence.json) records 22 published version metadata checks. It is not a compiled lockfile or proof of selected features/static linkage. Use it as input to Ticket 01 (`SLICE-001`) dependency & static-musl resolution spike.

Pin the actual resolved Rust toolchain in `rust-toolchain.toml` and `Cargo.lock` in Ticket 01 (candidate baseline Rust `1.100.0`, candidate MSRV `1.90` subject to real Cargo resolution).

Retain researched candidates `ratatui`, `crossterm`, `tokio`, `tokio-util`, `serde`, `serde_json`, `toml`, `reqwest`, `rmcp`, `keyring`, `landlock`, `seccompiler`, `tree-sitter`, `tree-sitter-bash`, `ignore`, `grep-searcher`, `similar`, `thiserror`, `tracing`, plus `insta` (dev-dependency for TUI layout snapshots) and `cargo-deny`/`hyperfine` (tooling). Resolve together in Ticket 01, minimize features, select explicit `rustls` (no OpenSSL), verify pure-Rust Secret Service (`zbus`/crypto-rust, no `libdbus`), and verify `tree-sitter` C cross-compilation for static `musl` targets before committing the lockfile.

Target `x86_64-unknown-linux-musl` (from M0) and `aarch64-unknown-linux-musl` (verified natively in M3). Prove static linkage using ELF inspection and clean environments.

## Delivery dependencies

All 20 slices have [concrete local specifications](slices/README.md) with planned verifier entry points and acceptance/failure cases, and M0–M1 are decomposed into session-sized Shipwright tickets under [docs/tickets](tickets/README.md). The [slice manifest](slices/manifest.json) is the canonical dependency/requirement map.

```mermaid
flowchart TD
    S01[SLICE-001 M0 Skeleton & Spike] --> S02[SLICE-002 M1 Headless & Store]
    S02 --> S03[SLICE-003 M1 Anthropic + OpenAI Responses & Caching]
    S02 --> S04[SLICE-004 M1 Containment, Flat Tools & Harness]
    S03 --> S04
    S04 --> S05[SLICE-005 M1 Queues, Interject & Live Streaming]
    S05 --> S06[SLICE-006 M1 Instructions, Compaction & /compact]
    S06 --> S07[SLICE-007 M1 Plain TUI, @/!, Doctor & M1 Gate]

    S07 --> S08[SLICE-008 M2-A 12 Providers & 4 APIs]
    S03 --> S08
    S08 --> S15[SLICE-015 M2-A Cross-Adapter, Thinking & Attachments]
    S06 --> S15

    S07 --> S09[SLICE-009 M2-B Permission Modes & Persistent Rules]
    S09 --> S10[SLICE-010 M2-B Project Trust & web_fetch]
    S10 --> S11[SLICE-011 M2-B Checkpoints & Rewind]
    S11 --> S12[SLICE-012 M2-B Complete Containment & Injection]
    S12 --> S13[SLICE-013 M2-B Local & Static-Bearer MCP]

    S07 --> S14[SLICE-014 M2-C Full TUI, Search, Copy, Editor & Rail]
    S09 --> S14
    S11 --> S14

    S09 --> S16[SLICE-016 M2-D Built-in Shipwright Workflow]
    S11 --> S16
    S14 --> S16

    S08 --> S17[SLICE-017 M2 Daily-Driver Qualification]
    S12 --> S17
    S13 --> S17
    S14 --> S17
    S15 --> S17
    S16 --> S17

    S08 --> S18[SLICE-018 M3 Native ChatGPT SIWC]
    S15 --> S18
    S13 --> S19[SLICE-019 M3 Remote MCP Browser OAuth/CIMD]
    S17 --> S20[SLICE-020 M3 Verified Static Linux Releases]
    S18 --> S20
    S19 --> S20
```

| Slice | Milestone | Lane | Observable result and dependency |
| --- | --- | --- | --- |
| SLICE-001 | M0 | Foundation | [Mock walking skeleton, dep/musl spike, protocol v1, calibration & CI](slices/SLICE-001/spec.md); no blockers |
| SLICE-002 | M1 | Core Loop | [Headless turns, durable JSONL store, read-only resume & fault injection](slices/SLICE-002/spec.md); depends on 001 |
| SLICE-003 | M1 | Core Loop | [Provider setup, credentials, redaction, prompt caching, Anthropic Messages & OpenAI Responses](slices/SLICE-003/spec.md); depends on 002 |
| SLICE-004 | M1 | Core Loop | [Minimum containment (+ loopback option), harness-owned read ledger, flat tools, system-prompt harness, evidence & minimum loop guards](slices/SLICE-004/spec.md); depends on 002, 003 |
| SLICE-005 | M1 | Core Loop | [Interjection, queues, loop detection & live tool/thinking/usage streaming](slices/SLICE-005/spec.md); depends on 004 |
| SLICE-006 | M1 | Core Loop | [Scoped instructions, compaction, manual `/compact` & `/clear`, cache stability & spill](slices/SLICE-006/spec.md); depends on 005 |
| SLICE-007 | M1 | Core Loop | [Plain TUI (`@` mentions, `!` shell escape), basic doctor & M1 dual-client edit-test-repair qualification](slices/SLICE-007/spec.md); depends on 006 |
| SLICE-008 | M2 | Lane A | [Complete 12-provider catalog, Chat Completions, Gemini Interactions, models.dev snapshot & early SIWC probe](slices/SLICE-008/spec.md); depends on 003, 007 |
| SLICE-009 | M2 | Lane B | [Four permission modes (`auto`/`approve`/`plan`/`unattended`), persistent workspace rules, command analysis & dock approvals](slices/SLICE-009/spec.md); depends on 007 |
| SLICE-010 | M2 | Lane B | [Project trust, layered config & approval-gated host `web_fetch`](slices/SLICE-010/spec.md); depends on 009 |
| SLICE-011 | M2 | Lane B | [Covered shadow-Git checkpoints, rewind, conflict review & explicit cleanup](slices/SLICE-011/spec.md); depends on 010 |
| SLICE-012 | M2 | Lane B | [Complete Linux containment (off/loopback/scoped), descendant coverage & injection/taint regression qualification](slices/SLICE-012/spec.md); depends on 011 |
| SLICE-013 | M2 | Lane B | [Tools-only MCP over stdio and static-bearer Streamable HTTP (`2026-07-28` & `2025-11-25`) with flat deferred `mcp_search`/`mcp_call`](slices/SLICE-013/spec.md); depends on 012 |
| SLICE-014 | M2 | Lane C | [Full TUI: virtual scroll, search, source copy, inline parity, `ctrl+g` `$EDITOR`, `/diff`, prompt history, notifications, large-paste collapse, welcome, rail, themes & accessibility](slices/SLICE-014/spec.md); depends on 007, 009, 011 |
| SLICE-015 | M2 | Lane A | [Cross-adapter continuation, full `/thinking` effort control, image attachments, `read` on local images & terminal file-drop path detection](slices/SLICE-015/spec.md); depends on 006, 008 |
| SLICE-016 | M2 | Lane D | [Built-in single-lane Shipwright workflow engine, slash commands, mode pairing, deterministic `/build` done-gates, isolated `/review` sub-turn, read-only `SKILL.md` discovery, `AGENTS.md` learning & rail integration](slices/SLICE-016/spec.md); depends on 009, 011, 014 |
| SLICE-017 | M2 | Gate | [M2 daily-driver qualification across multi-file coding & Shipwright end-to-end tasks](slices/SLICE-017/spec.md); depends on 008, 012, 013, 014, 015, 016 |
| SLICE-018 | M3 | External A | [Native ChatGPT sign-in (SIWC registration, eligible inference & lifecycle)](slices/SLICE-018/spec.md); depends on 008, 015 |
| SLICE-019 | M3 | External B | [Remote MCP browser OAuth, GitHub Pages CIMD publication, pre-reg/DCR & protected refresh/logout](slices/SLICE-019/spec.md); depends on 013 |
| SLICE-020 | M3 | Release | [Verified static `x86_64` & `aarch64` Linux releases, minisign/provenance, `cargo install`, complete doctor & public release acceptance](slices/SLICE-020/spec.md); depends on 017, 018, 019 |

## Guards and evidence status

Doc/schema/slice/permission CI guards are defined in `.github/workflows/ci.yml`. Every Rust runtime guard is PROPOSED until Ticket 01 lands and runs real failing/passing tests in CI.

Current durable decisions are [0001](adr/0001-bounded-local-recovery-storage.md) through [0008](adr/0008-linux-containment-mechanisms-and-abi.md).
