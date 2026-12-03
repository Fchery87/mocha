# SLICE-004: minimum containment, harness read ledger, flat tools, system prompt and loop guards

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M1. Lane: core-loop. Requirements: FR-002, FR-003, FR-004, FR-005, FR-011, FR-012, FR-013, FR-020, FR-026, NFR-001, NFR-002, NFR-005, NFR-009. Prerequisites: [002](../SLICE-002/spec.md), [003](../SLICE-003/spec.md).

## User-visible result

A user authorizes scoped workspace edits and real verification commands in either client. Mocha executes real effects only after minimum Linux containment, harness-owned read-before-write, cancellation, durability, and lifetime guards pass, recording independently observed evidence.

## Interfaces and behavior

Follow [tools and policy](../../contracts/tools-and-policy.md), [tools.schema.json](../../contracts/tools.schema.json), and [ADR-0005](../../adr/0005-harness-owned-read-ledger-and-flat-tool-schemas.md). Before any real command executes, verify independent cancellation/dispatch closure, 30-minute turn deadline, 50 provider-step and 200 tool-call limits, 120-second command timeout, 2-second SIGINT→SIGKILL escalation, descendant control, credential isolation, bounded output/spill (64 MiB capture ceiling, 32 KiB / 500 lines display), and durable intent/result recording.

**Minimum containment & loopback option (FR-012):** Default subprocess profile is workspace-limited writes and `network_profile: "off"` (denying Internet, UDP, and external Unix sockets, closing inherited non-stdio FDs, sanitizing child env). Support an explicitly granted `network_profile: "loopback"` (`127.0.0.1`/`::1`) for local dev-server testing while still denying external Internet egress. Fail closed when required platform capabilities are absent.

**Flat built-in tools & harness read ledger (FR-004, ADR-0005):** Implement `read`, `write`, `edit`, `apply_patch`, `grep` (with `case_insensitive`, `glob`, `context_lines`, `files_with_matches`), `glob`, `ls` (with `max_depth`, `include_hidden`, `max_entries`), flat `bash`, `bash_output`, `bash_status`, `bash_kill`, `todo`, and `ask_user`. Enforce read-before-write **internally** in the engine read ledger (no model-supplied `observation_id`). Allow `write` to create absent new files atomically in one call (`O_CREAT | O_EXCL` semantics); refuse unexpected existing files without mutation.

**System-prompt harness (FR-026):** Ship versioned, adapter-aware system prompt templates, concise tool descriptions, and structured tool-error hints (closest-match edit guidance, reread instructions, spill references) in `mocha-engine`. Keep project executable config/MCP disabled until M2 [SLICE-010](../SLICE-010/spec.md). Measure in-process harness overhead (`≤ 1 ms` p95) separately from durable `fsync` persistence overhead (`≤ 15 ms` p95) per [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 004-A01 | No enforcement/no dispatch | Unavailable filesystem/network/lifetime containment fails closed before any child starts; `loopback` permits `127.0.0.1` only while blocking external hosts. |
| 004-A02 | Harness read-before-write & 1-step create | Partial/stale/ambiguous edits, symlink/hard-link mutations, and unexpected existing files never overwrite data; creating a brand-new absent file succeeds in 1 `write` call. |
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
