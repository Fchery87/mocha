# 08: Implement mocha run headless client, session CLI, fault injection, and 10k resume bench

Spec: [SLICE-002](../../slices/SLICE-002/spec.md) · [Runtime Contract](../../contracts/runtime.md#headless-outcomes)
Blocked by: M1/07
Size: medium

## Goal

Implement headless `mocha run` (text and `--json`), `mocha sessions`, `mocha -c`, and `mocha --resume <id-or-name>` strictly through `mocha-proto`, prove all exit codes (0–6, 130), run crash/ENOSPC fault injection, and verify 10k-record resume within ≤ 100 ms p95.

## Done when

- [ ] `mocha run --mock "<prompt>"` separates final answer on stdout from diagnostics on stderr in text mode, emits exactly one protocol JSON event per stdout line with zero ANSI escapes in `--json` mode, supports stdin piping (`git diff | mocha run ...` or `mocha run -` within 1 MiB cap), `--output-file <path>`, per-run overrides (`--model`, `--thinking`, `--max-steps`, `--max-tool-calls`, `--timeout`, `--cwd`), and headless continuation (`mocha run --resume <id> "<followup>"` / `-c "<followup>"`).
- [ ] All exit codes (0 Done, 1 Task/tool failure, 2 Invalid config/input, 3 Approval/trust unavailable, 4 BudgetExhausted, 5 Provider/auth failure, 6 Storage failure/unresolved effect, 130 SIGINT) are tested against the real binary.
- [ ] `mocha sessions`, `mocha -c`, and `mocha --resume <id-or-name>` use the rebuildable workspace index, page history via `get_session_events`, and handle `read_only: true|false` cleanly; ambiguous session names return `input_required` listing opaque IDs without guessing; reopen never executes inference or tools.
- [ ] Unhappy paths handled: fault-injection suite exercises SIGKILL before/after durable boundaries, torn records, ENOSPC/EIO (exit 6, zero false durable ack), and failed migration preserving originals.
- [ ] 10,000-record resume benchmark (1 KiB text payloads + 10% tool/evidence mix) meets ≤ 100 ms p95; `cargo xtask verify slice-002` passes all `002-A01`–`002-A08` cases.

## Notes

- Can run in parallel with `M1/09`.
