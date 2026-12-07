# SLICE-011: covered checkpoints, rewind and explicit cleanup

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-b-safety. Requirements: FR-014, FR-010, FR-011, NFR-001, NFR-002, NFR-007, NFR-009. Prerequisites: [010](../SLICE-010/spec.md).

## User-visible result

Authorized covered workspace changes get real shadow-Git recovery points emitting `checkpoint_created` events; users preview and restore code, conversation, or both via `/rewind` or `Ctrl+Z`, and delete retained sessions/evidence only with revision-bound previews.

## Interfaces and behavior

Follow [checkpoint coverage](../../contracts/storage-and-context.md#checkpoints). Maintain one private shadow Git object store per canonical workspace (`0700`/`0600`) with a shadow-Git transaction lock, per-session `GIT_INDEX_FILE`, and per-session refs (`refs/mocha/<session_id>/<checkpoint_id>`) so concurrent sessions never collide on `index.lock` or duplicate objects, with disabled hooks/filters/global config that never touch the user's Git refs, index, or stash. Enforce `limits.checkpoint_max_file_bytes` (default 16 MiB), exclude nested `.git`/submodules explicitly as uncovered, cache `(dev, ino, mtime_ns, size)` clean-scan fingerprints so only new/modified files are byte-scanned before staging, and exclude any file containing known harness credentials (requiring explicit uncovered-file approval; never staging redacted imitations).

Emit `checkpoint_created` protocol events and durable `checkpoint_created` JSONL records before dispatch. `/rewind` and `Ctrl+Z` preview changed paths, detect external edits for conflict review, stage restores atomically per file, invalidate affected read-ledger entries, reload guidance, and keep session taint sticky across all rewind scopes. Provide `mocha sessions delete <id> --preview/--confirm` and `mocha checkpoints delete <id> --preview/--confirm` with live reference checks. Measure shadow-Git checkpoint creation latency independently (`≤ 75 ms` p95 on 1k-file reference repo per [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)) and rerun 009 `auto`-mode protected mutation tests.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 011-A01 | Covered mutation | Checkpoint manifest & `checkpoint_created` event are durable before effect; `auto` mode uses real coverage. |
| 011-A02 | Ignored/sensitive/credential/link targets | Excluded from snapshots; uncovered edit asks explicitly; absolute credential blocks still win. |
| 011-A03 | Code/conversation/both rewind | Accurate preview, original history retained, taint sticky, no provider inference or command replay. |
| 011-A04 | External edits or second-file restore failure | Conflict/partial state reported with changed/pending paths; no blind rollback. |
| 011-A05 | Git absent, ENOSPC/EIO or kill during restore | Protected dispatch fails closed or recovery resumes incomplete, never false complete. |
| 011-A06 | User source Git integrity | Refs/index/stash and normal Git history untouched by checkpoint machinery. |
| 011-A07 | Explicit cleanup | Revision-bound preview, live reference checks, no automatic deletion or dangling evidence. |
| 011-A08 | Calibrated checkpoint performance | Shadow-Git checkpoint creation latency measured honestly in raw JSON separately from ≤ 1 ms harness overhead. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-011`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-011/evidence/`.

## Dependencies and stop conditions

010 trust/storage is required. Completing 011 unblocks Lane C (`SLICE-014` full TUI) and Lane D (`SLICE-016` built-in Shipwright).
