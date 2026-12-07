# Mocha Shipwright Ticket Backlog

Authoritative local build tickets structured per Shipwright (`cut-tickets`). External bugs, feature requests, and public triage use GitHub Issues at `Fchery87/mocha` (see [issue-tracker.md](../agents/issue-tracker.md)).

- **Ready frontier right now:** `M0/01` (`01-toolchain-and-dep-spike.md`) — unblocks the entire workspace.
- **No Rust code exists yet.** Start with Ticket 01 when ready to begin implementation.

## M0: Skeleton, Instruments & CI (`SLICE-001`)

| Ticket | Goal | Slice | Blocked by | Size |
| --- | --- | --- | --- | --- |
| [M0/01](M0/01-toolchain-and-dep-spike.md) | Resolve Rust toolchain, lockfile, pure-Rust TLS/keyring, `tree-sitter` musl static build & `cargo-deny` config | SLICE-001 | none | medium |
| [M0/02](M0/02-core-and-protocol-v1.md) | Implement `mocha-core` and `mocha-proto` v1 matching all checked JSON schemas & fixtures | SLICE-001 | M0/01 | medium |
| [M0/03](M0/03-mock-engine-and-cancellation.md) | Implement `mocha-engine` M0 turn loop, deterministic mock provider, bounded channels, independent cancellation & 30s stalled-delivery timeout | SLICE-001 | M0/02 | medium |
| [M0/04](M0/04-minimal-tui-and-inline-fallback.md) | Implement `mocha-tui` M0 welcome, Espresso dark/light, `NO_COLOR`, streamed reply, Ctrl+C 2s quit hint & PTY-tested inline fallback | SLICE-001 | M0/02 | medium |
| [M0/05](M0/05-pty-verifier-and-bench-calibration.md) | Wire `mocha-code` composition root, `xtask verify slice-001`, dependency-direction guard & split NFR-001 benchmark calibration | SLICE-001 | M0/03, M0/04 | medium |
| [M0/06](M0/06-activate-rust-ci.md) | Activate Rust `fmt`, `clippy`, `test`, `cargo-deny`, and `xtask verify slice-001` jobs in `.github/workflows/ci.yml` | SLICE-001 | M0/05 | small |

**M0 parallelism:** After `M0/02` lands, **`M0/03` and `M0/04` can run in parallel** (2 lanes).

## M1: Loop-First Usable Coding Agent (`SLICE-002` – `SLICE-007`)

| Ticket | Goal | Slice | Blocked by | Size |
| --- | --- | --- | --- | --- |
| [M1/07](M1/07-durable-jsonl-store-and-locks.md) | Implement `mocha-store` versioned JSONL + CRC32C, fsync boundaries, exclusive `flock` locks, torn-tail truncation & read-only recovery | SLICE-002 | M0/06 | medium |
| [M1/08](M1/08-headless-cli-and-fault-injection.md) | Implement `mocha run` text/JSON, stdin/CLI overrides/`--output-file`, `sessions`/`-c`/`--resume`, exit codes 0–6/130, fault injection & 10k resume bench | SLICE-002 | M1/07 | medium |
| [M1/09](M1/09-config-credentials-and-redaction.md) | Implement config schemas/legacy 61-entry import, cross-process `flock` locks, explicit `credential_source` keychain/env resolver, `MOCHA_HOME` perm checks & chunk-safe redaction | SLICE-003 | M1/07 | medium |
| [M1/10](M1/10-anthropic-and-openai-responses-adapters.md) | Implement Anthropic Messages & OpenAI Responses adapters with inclusive usage, prompt-cache breakpoints, `encrypted_content`, M1 `/thinking`, bounded SSE & guided setup | SLICE-003 | M1/09 | medium |
| [M1/11](M1/11-minimum-linux-containment-and-loop-guards.md) | Implement `mocha-policy` M1 ask/scoped grants, ADR-0008 Landlock allowlist + `x86_64`/`aarch64` seccomp (`off` + isolated `loopback`), allowlist env, `RLIMIT_*` & descendant guards | SLICE-004 | M1/08, M1/10 | medium |
| [M1/12](M1/12-harness-read-ledger-and-file-tools.md) | Implement `mocha-tools` internal read ledger (with self-edit refresh), `linkat` 1-step `write`, `read`, `edit`, staged `apply_patch`, mixed parallel read batches, `grep`, `glob`, `ls` | SLICE-004 | M1/11 | medium |
| [M1/13](M1/13-flat-bash-tools-evidence-and-system-prompt.md) | Implement flat `bash`/`bash_output`/`bash_status`/`bash_kill`, `run_user_shell`, `todo`, `ask_user`, durable intent/spill evidence & system-prompt harness | SLICE-004 | M1/11, M1/12 | medium |
| [M1/14](M1/14-interject-queues-and-loop-detection.md) | Implement durable follow-up queue (cap 16), safe-boundary interjection & identical-call/oscillation loop detection | SLICE-005 | M1/13 | medium |
| [M1/15](M1/15-live-streaming-protocol-events.md) | Stream `tool_output_delta`, `thinking_delta`, `usage_updated` (with cached tokens) & `todo_updated` over protocol v1 | SLICE-005 | M1/13 | small |
| [M1/16](M1/16-scoped-instructions-discovery.md) | Implement global + nested `AGENTS.md`/`CLAUDE.md` discovery, batch scope isolation, reload & 64/256 KiB limits | SLICE-006 | M1/14 | small |
| [M1/17](M1/17-compaction-manual-commands-and-cache-stability.md) | Implement 80% threshold compaction, manual `/compact` & `/clear`, `compaction_status` events & prompt-cache prefix stability tests | SLICE-006 | M1/14, M1/15 | medium |
| [M1/18](M1/18-plain-tui-live-workflow-and-escapes.md) | Implement plain TUI top bar, pour, live tool/thinking rows, diff tints, OSC/CSI sanitization, `@` fuzzy mentions, `!` shell escape & M1 slash commands | SLICE-007 | M1/15, M1/16, M1/17 | medium |
| [M1/19](M1/19-basic-doctor-and-guided-first-run.md) | Implement `mocha doctor` (basic checks, PATH shadow, sandbox probes) & fresh-install guided setup flow | SLICE-007 | M1/10, M1/11 | small |
| [M1/20](M1/20-m1-qualification-and-rss-calibration.md) | Run `xtask verify slice-007`, independent dual-client coding corpus (`TASK-BUG-001`/`TASK-FEATURE-001`) & M1 RSS/split-overhead calibration | SLICE-007 | M1/18, M1/19 | medium |

**M1 parallelism:**
- After `M1/07`: `M1/08` and `M1/09` run in parallel (2 lanes).
- After `M1/11`: `M1/12` and `M1/19` run in parallel (2 lanes).
- After `M1/13`: `M1/14` and `M1/15` run in parallel (2 lanes).
- After `M1/14` (and `M1/15` for `M1/17`): `M1/16` and `M1/17` run in parallel (2 lanes).

## M2 & M3 Ticket Backlog (Cut Upon M1 Exit)

Once `M1/20` passes and Mocha can dogfood itself, cut session-sized tickets for M2 across **4 named lanes (up to 3 simultaneous)** and M3 across **2 external lanes**:

- **M2 Lane A (Providers & Attachments):** `SLICE-008` (12 providers, Chat Completions, Gemini Interactions, lazy `models.dev` snapshot, early SIWC probe) → `SLICE-015` (cross-adapter switching, full `/thinking` for Chat/Gemini, images, `read` on local images & bracketed file-drop).
- **M2 Lane B (Safety, Trust, Rewind & MCP):** `SLICE-009` (4 modes + fail-closed AST persistent workspace rules + dock) → `SLICE-010` (project trust + stdio binary hashing + pinned-DNS `web_fetch`) → `SLICE-011` (multi-session shadow-Git checkpoints & rewind) → `SLICE-012` (complete ADR-0008 Linux containment + injection/taint suite) → `SLICE-013` (stdio + static-bearer Streamable HTTP MCP + flat `mcp_search`/`mcp_call`).
- **M2 Lane C (Full TUI, starts once 009 & 011 land):** `SLICE-014` (virtual scroll anchors, Unicode search, OSC 52 + source viewer, `ctrl+g` `$EDITOR` via `$MOCHA_HOME/tmp`, `/diff`, redacted prompt history, `ui.notify` notifications, large-paste collapse, welcome, rail, themes, `insta` snapshots).
- **M2 Lane D (Built-in Shipwright, starts once 009, 011 & 014 land):** `SLICE-016` (`mocha-workflow`, all 15 Shipwright commands, validated `AGENTS.md` + read-only `SKILL.md` discovery, `approve`-constrained artifact stages, deterministic `/build` done gates, isolated fresh-context `/review` sub-turn, `/ship` human & `main`-branch gates, `/learn`, durable stage resume, Rail/Top Bar) → `SLICE-017` (M2 daily-driver multi-file + Shipwright qualification).
- **M3 (Decoupled External Gates & Public Release):** `SLICE-018` (SIWC ChatGPT sign-in) || `SLICE-019` (Remote MCP browser OAuth + GitHub Pages CIMD) → `SLICE-020` (signed static `x86_64` & `aarch64` releases, `cargo install mocha-code --locked`, complete doctor).
