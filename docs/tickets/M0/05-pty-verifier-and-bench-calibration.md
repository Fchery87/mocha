# 05: Wire composition root, PTY verifier, boundary guard, and NFR-001 calibration

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [Verification](../../verification.md#performance-protocol) · [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)
Blocked by: M0/03, M0/04
Size: medium

## Goal

Assemble the `mocha-code` binary (`mocha --mock`), implement `cargo xtask verify slice-001` driving the real binary under a PTY, enforce module dependency boundaries via `cargo metadata`, and run initial M0 benchmark calibration emitting raw JSON + environment metadata.

## Done when

- [ ] `mocha --mock` starts cleanly in an isolated empty `MOCHA_HOME` with zero credentials, zero network/IPC sockets, and zero filesystem writes.
- [ ] `cargo xtask verify slice-001` executes real PTY tests for all 11 cases (`001-A01`–`001-A11`) and writes a machine-readable result manifest under `docs/slices/SLICE-001/evidence/`.
- [ ] Dependency-direction guard (`001-A10`) proves via `cargo metadata` + source scan that `mocha-tui` cannot depend on or call `mocha-engine`, and a deliberate violation fails the guard.
- [ ] `cargo xtask bench` measures warm startup (≤ 20 ms p95), M0 idle RSS (≤ 12 MB), keystroke-to-paint (≤ 8 ms p99), streaming CPU (≤ 3% of one core at 200 8-byte chunks/s), and stripped binary size (≤ 25 MB), emitting raw JSON + host calibration manifest (`001-A11`); inapplicable M1/M2 tool/checkpoint budgets are labelled `pending`, never `passed`.
- [ ] Unhappy path handled: unstable batches (>10% median variance) or missing host metadata invalidate the benchmark run visibly instead of silently passing.
- [ ] Full workspace tests and `cargo xtask verify slice-001` pass.

## Notes

- Keep raw benchmark JSON and sanitized PTY captures under `docs/slices/SLICE-001/evidence/`.
- Use `portable-pty` or raw Linux `openpty` in `xtask` so PTY tests drive the actual compiled binary.
