# SLICE-004: minimum containment, harness read ledger, flat tools, system prompt and loop guards

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-002, FR-003, FR-004, FR-005, FR-011, FR-012, FR-013, FR-020, FR-026, NFR-001, NFR-002, NFR-005, NFR-009. Prerequisites: [002](../SLICE-002/spec.md), [003](../SLICE-003/spec.md).

## User-visible result

A user authorizes scoped workspace edits and real verification commands in either client. Mocha executes real effects only after minimum Linux containment, harness-owned read-before-write, cancellation, durability, and lifetime guards pass, recording independently observed evidence.

## Interfaces and behavior

Follow [tools and policy](../../contracts/tools-and-policy.md), [tools.schema.json](../../contracts/tools.schema.json), and [ADR-0005](../../adr/0005-harness-owned-read-ledger-and-flat-tool-schemas.md). Before any real command executes, verify independent cancellation/dispatch closure, 30-minute turn deadline, 50 provider-step and 200 tool-call limits, 120-second command timeout, 2-second SIGINT→SIGKILL escalation, descendant control, credential isolation, bounded output/spill (64 MiB capture ceiling, 32 KiB / 500 lines display), and durable intent/result recording.

**Minimum containment & isolated loopback option (FR-012, [ADR-0008](../../adr/0008-linux-containment-mechanisms-and-abi.md)):** Default subprocess profile uses an explicit Landlock read/write allowlist (never `/` or `$HOME`, keeping `~/.mocha`, `~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.kube` returning `EACCES`), allowlist-first child environment scrubbing, `setrlimit` caps (`RLIMIT_NPROC`, `RLIMIT_NOFILE`, `RLIMIT_FSIZE`, memory), `x86_64`+`aarch64` seccomp unit-tested filters blocking `io_uring_*`/namespace escapes and `network_profile: "off"`, and closed non-stdio FDs. Support explicitly granted `network_profile: "loopback"` via isolated `CLONE_NEWUSER|CLONE_NEWNET` private `lo` (or port-scoped host bridge, never blanket host `127.0.0.1:*` or Mocha's OAuth port). Fail closed when required platform capabilities are absent.

**Flat built-in tools & harness read ledger (FR-004, ADR-0005):** Implement `read` (with full-file hash size cap and span merging), `write` (optional `mode`: `0644`/`0755`/`0600`, workspace default `0644`), `edit`, `apply_patch`, `grep` (with `case_insensitive`, `glob`, `context_lines`, `files_with_matches`), `glob`, `ls` (with `max_depth`, `include_hidden`, `max_entries`), flat `bash` (`network_profile: "off" | "loopback" | "scoped"`, `stdin=/dev/null`, concurrent stdout/stderr draining, turn-scoped background jobs), `bash_output` (`offset` + `wait_ms`), `bash_status`, `bash_kill`, `todo`, and `ask_user`. Enforce read-before-write **internally** in the engine read ledger (no model-supplied `observation_id`), refreshing the ledger after Mocha's own built-in edits. Create absent new files atomically in one `write` call via synced sibling temp + `linkat` (or `renameat2(RENAME_NOREPLACE)`); refuse unexpected existing files without mutation. Partition mixed model tool batches into maximal read-only runs (max concurrency 4) separated by serialized mutations while preserving original `call_id` order.

**System-prompt harness (FR-026):** Ship versioned, adapter-aware system prompt templates, concise tool descriptions, and structured tool-error hints (closest-match edit guidance, reread instructions, spill references) in `mocha-engine`. Keep project executable config/MCP disabled until M2 [SLICE-010](../SLICE-010/spec.md). Measure in-process harness overhead (`≤ 1 ms` p95) separately from durable `fsync` persistence overhead (`≤ 15 ms` p95) per [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 004-A01 | No enforcement/no dispatch & Landlock allowlist | Unavailable containment fails closed before any child starts; sandboxed children receive `EACCES` on `~/.mocha`/`~/.ssh`/`~/.aws`; isolated `loopback` blocks external hosts and host OAuth port. |
| 004-A02 | Harness read-before-write, 1-step create & mixed parallel batch | Partial/stale/ambiguous edits, symlink/hard-link mutations, and unexpected existing files never overwrite data; 1-step `write` uses atomic `linkat`; mixed read+mutation batches run contiguous reads in parallel (cap 4), serialize mutations, refresh ledger on own edits, and preserve `call_id` order. |
| 004-A03 | Multi-file patch failure | Second-file failure reports exact changed/failed/pending paths; no false overall success or blind rollback. |
| 004-A04 | Crash before/after effect | Durable intent precedes effect; missing durable result becomes `outcome unknown` and never auto-repeats. |
| 004-A05 | Cancellation & process escape | Dispatch closes promptly, all controlled descendants stop, no overlapping mutation resumes early. |
| 004-A06 | Output/storage exhaustion | Bounded display and redacted spill; ENOSPC/EIO stops unsafe continuation without silently pruning evidence. |
| 004-A07 | Approval/headless denial & flat schemas | Exact grants work; missing approval exits 3; flat tool schemas validate across Anthropic Messages and OpenAI Responses; system-prompt assembly fixtures pass. |
| 004-A08 | Split tool overhead & evidence | Real command exit/output/hash recorded; in-process harness overhead (≤ 1 ms) and durable `fsync` overhead (≤ 15 ms) measured separately in raw JSON. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-004`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-004/evidence/`.

## Dependencies and stop conditions

002 persistence and 003 Anthropic + OpenAI Responses adapters are required. Full 12-provider catalog (`SLICE-008`), M2 modes (`SLICE-009`), checkpoints (`SLICE-011`), and `web_fetch` (`SLICE-010`) are NOT prerequisites here.
