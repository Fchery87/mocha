# 07: Implement mocha-store durable JSONL, CRC32C, fsync boundaries, and writer locks

Spec: [SLICE-002](../../slices/SLICE-002/spec.md) · [Storage Contract](../../contracts/storage-and-context.md#durability) · [Boundary Payloads](../../contracts/boundary-payloads.md#record-serialization-and-checksum)
Blocked by: M0/05
Size: medium

## Goal

Create `mocha-store` implementing version-1 append-only JSONL session persistence with Castagnoli CRC32C checksums, required `fsync` boundaries, exclusive OS writer locks, read-only reconstruction, and forward-safe migration scaffolding.

## Done when

- [ ] Serialized records match `docs/contracts/session.schema.json` and round-trip `docs/contracts/fixtures/session.valid.jsonl` with exact CRC32C (`123456789` → `e3069283`, checksum serialized last).
- [ ] Startup, listing, and read-only resume write nothing under `MOCHA_HOME`; first accepted prompt creates the private `0700` session dir, `0600` log, and synced durable header.
- [ ] Accepted prompts, dispatch intent, tool results, and terminal outcomes `fsync` before durable acknowledgement; text deltas batch at 250 ms or 4 KiB.
- [ ] Exclusive OS writer lock rejects a second concurrent writer visibly; process death releases lock without repeating unfinished work.
- [ ] Unhappy paths handled: torn final record is dropped with a recovery notice; corruption in an earlier record halts recovery for explicit repair with original bytes intact; `dispatch_intent` without `tool_result` reconstructs as `outcome unknown`; unsupported newer schema versions fail read-only without rewriting.
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Completing `M1/07` unblocks `M1/08` and `M1/09` to run in parallel.
