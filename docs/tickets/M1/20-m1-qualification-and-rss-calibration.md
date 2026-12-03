# 20: Run M1 dual-client coding qualification and empirical RSS/overhead calibration

Spec: [SLICE-007](../../slices/SLICE-007/spec.md) · [PRD §8 M1 Gate](../../02-prd.md#8-release-gates) · [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)
Blocked by: M1/18, M1/19
Size: medium

## Goal

Implement `cargo xtask verify slice-007`, execute independent edit-test-repair qualification in both headless and plain TUI against the frozen coding corpus, calibrate M1 idle RSS and split harness/I/O overhead, and close Milestone M1.

## Done when

- [ ] `TASK-BUG-001` and `TASK-FEATURE-001` from `docs/fixtures/coding-acceptance.json` pass independent out-of-workspace grading in both `mocha run` and plain TUI with recorded model profile, budgets, resulting diffs, verification command output, and interventions (`007-A01`).
- [ ] Deterministic replay verifier reconstructs mechanics with zero live tool execution and exercises fuzz/malformed stream, patch, and config fixtures (`007-A06`).
- [ ] Raw benchmark JSON calibrates M1 warm startup (≤ 20 ms), keystroke p99 (≤ 8 ms), streaming CPU (≤ 3%), in-process harness overhead (≤ 1 ms), durable `fsync` overhead (≤ 15 ms), and full M1 idle RSS (≤ 24 MB ceiling, lazy-loading verified) (`007-A07`).
- [ ] Unhappy path handled: any failed check or budget miss stays visibly recorded as `failed`/`blocked` in `docs/slices/SLICE-007/evidence/` rather than being silently waived.
- [ ] `cargo xtask verify slice-007` passes all `007-A01`–`007-A07` cases, closing Milestone M1 and unblocking M2 parallel lanes A and B (`SLICE-008` and `SLICE-009`).

## Notes

- Real paid model calls for `007-A01` are deliberate maintainer actions outside CI; CI uses deterministic loopback fixtures only.
- Once M1/20 closes, use Mocha itself to cut and build M2 parallel-lane tickets!
