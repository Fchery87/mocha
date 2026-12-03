# 13: Implement flat bash tools, durable intent/spill evidence, and system-prompt harness

Spec: [SLICE-004](../../slices/SLICE-004/spec.md) · [ADR-0005](../../adr/0005-harness-owned-read-ledger-and-flat-tool-schemas.md) · [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)
Blocked by: M1/11, M1/12
Size: medium

## Goal

Complete `SLICE-004` by adding flat `bash`, `bash_output`, `bash_status`, `bash_kill`, `todo`, and `ask_user`, wiring durable `dispatch_intent` + bounded redacted spill storage (64 MiB cap / 32 KiB display), shipping the versioned system-prompt harness, and proving split harness vs. `fsync` overhead budgets.

## Done when

- [ ] Flat `bash`, `bash_output`, `bash_status`, `bash_kill`, `todo`, and interactive `ask_user` (omitted from headless tool list) match `docs/contracts/tools.schema.json` with zero top-level `oneOf` unions and validate across both Anthropic Messages and OpenAI Responses serializers.
- [ ] Every side-effecting tool writes and `fsync`s `dispatch_intent` before execution and `tool_result` + `evidence` after; storage failure (ENOSPC/EIO) before intent prevents dispatch, and after effect marks `outcome unknown` (`004-A04`, `004-A06`).
- [ ] Command output caps display at 32 KiB / 500 lines, streams redacted remainder to private spill up to 64 MiB (terminating and marking `output_truncated=true` at ceiling), and caps live background jobs at 4 per engine.
- [ ] Versioned system-prompt harness in `mocha-engine` assembles concise tool descriptions and structured error-recovery hints, covered by deterministic prompt-assembly fixtures.
- [ ] Benchmark measures in-process harness overhead (`≤ 1 ms` p95) separately from durable mutation `fsync` overhead (`≤ 15 ms` p95) in raw JSON (`004-A08`).
- [ ] `cargo xtask verify slice-004` passes all `004-A01`–`004-A08` cases.

## Notes

- Completing `M1/13` unblocks `M1/14` and `M1/15` to run in parallel.
