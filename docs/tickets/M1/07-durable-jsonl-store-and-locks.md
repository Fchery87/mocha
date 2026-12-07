# 07: Implement mocha-store durable JSONL, CRC32C, fsync boundaries, and writer locks

Spec: [SLICE-002](../../slices/SLICE-002/spec.md) · [Storage Contract](../../contracts/storage-and-context.md#durability) · [Boundary Payloads](../../contracts/boundary-payloads.md#record-serialization-and-checksum)
Blocked by: M0/06
Size: medium

## Goal

Create `mocha-store` implementing version-1 append-only JSONL session persistence with Castagnoli CRC32C checksums, required `fsync` boundaries, exclusive OS writer locks, read-only reconstruction, and forward-safe migration scaffolding.

## Done when

- [ ] Serialized records match `docs/contracts/session.schema.json` (including `assistant_step` with opaque reasoning, optional `turn_id` on `context_compacted`, `operation_reconciled`, `approval_decided`, `policy_denied`, `user_shell_executed`, `session_cleared`, `thinking_level_changed`, `usage_recorded`, `todo_updated`, and optional `parent_session_id`/`parent_turn_id`) and round-trip `docs/contracts/fixtures/session.valid.jsonl` with exact CRC32C (`123456789` → `e3069283`, strict trailing `,"checksum":"[0-9a-f]{8}"}` validation).
- [ ] Startup, listing, and read-only resume write nothing under `MOCHA_HOME`; first accepted prompt verifies `MOCHA_HOME` `uid`/permissions (`0700`) and creates the private `0700` session dir, `0600` log, and synced durable header.
- [ ] Accepted prompts, dispatch intent (with authorization provenance), tool results, and terminal outcomes `fsync` before durable acknowledgement; text deltas batch at 250 ms or 4 KiB.
- [ ] Exclusive Linux `flock(2)` (`O_CLOEXEC`) writer lock rejects a second concurrent writer visibly; process death releases lock without repeating unfinished work.
- [ ] Unhappy paths handled: torn final record is dropped in memory on read-only resume with a recovery notice and **`ftruncate`d + `fsync`ed** before the first write-mode append; corruption in an earlier record halts recovery for explicit repair with original bytes intact; `dispatch_intent` without `tool_result` reconstructs as `outcome unknown` until `reconcile_operation` persists `operation_reconciled`; unsupported newer schema versions fail read-only without rewriting.
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Completing `M1/07` unblocks `M1/08` and `M1/09` to run in parallel.
