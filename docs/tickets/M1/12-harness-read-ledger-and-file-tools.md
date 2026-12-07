# 12: Implement mocha-tools harness-owned read ledger and file/search tools

Spec: [SLICE-004](../../slices/SLICE-004/spec.md) · [Tools and Policy](../../contracts/tools-and-policy.md#file-observations-and-patches) · [ADR-0005](../../adr/0005-harness-owned-read-ledger-and-flat-tool-schemas.md)
Blocked by: M1/11
Size: medium

## Goal

Create `mocha-tools` implementing the engine-internal read ledger (zero model-supplied `observation_id`), 1-step atomic new-file `write`, `read`, `edit`, staged multi-file `apply_patch`, enriched `grep`, `glob`, and `ls` matching `docs/contracts/tools.schema.json`.

## Done when

- [ ] `read`, `write` (optional `mode`: `0644`/`0755`/`0600`, workspace default umask `0644`), `edit`, `apply_patch`, `grep` (`case_insensitive`, `glob`, `context_lines`, `files_with_matches`), `glob`, and `ls` (`max_depth`, `include_hidden`, `max_entries`) validate strictly against `docs/contracts/tools.schema.json` with zero model-supplied `observation_id` fields.
- [ ] Harness read ledger records canonical path, `dev`/`ino`, SHA-256 hash (with 16 MiB full-file hash cap), merged observed spans, and redacted ranges internally; overwriting an existing file requires a current full read; targeted `edit` requires observed spans; **creating a brand-new absent file via `write` succeeds in 1 call** via synced sibling temp + atomic `linkat` (or `renameat2(RENAME_NOREPLACE)`); built-in `write`/`edit`/`apply_patch` **refresh** (rather than self-invalidate) the ledger on success.
- [ ] Built-in file mutations publish atomically per file (temp + preserve mode + file & directory `fsync`), reject symlink/hard-link/binary targets without mutation, and partition mixed model tool batches into maximal contiguous read-only runs (max concurrency 4) separated by serialized mutations while preserving original `call_id` order (`004-A02`).
- [ ] `apply_patch` validates and stages all targets first, then publishes atomically per file; on second-file failure it reports exact changed, failed, and pending paths + hashes with zero false success or blind rollback (`004-A03`).
- [ ] Unhappy paths handled: stale files return `stale_observation` + reread instruction; absent/ambiguous `edit` returns closest-match + whitespace hint without mutating; redacted full-file views block blind overwrites (`004-A02`).
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Keep `tool_result.read_observation` populated in protocol/log records for auditability even though models never pass `observation_id` back.
