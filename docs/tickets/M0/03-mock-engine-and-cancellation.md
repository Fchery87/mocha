# 03: Implement mocha-engine M0 mock loop, bounded channels, and cancellation

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [Runtime Contract](../../contracts/runtime.md#cancellation-and-stalled-delivery)
Blocked by: M0/02
Size: medium

## Goal

Implement the in-process `mocha-engine` M0 turn state machine with a deterministic mock provider (success and failure fixtures), bounded event delivery (256 events / 1 MiB text coalescing), an independently serviced cancellation control path, and the 30-second continuously blocked-delivery timeout.

## Done when

- [ ] `initialize`, `create_session`, `submit_prompt`, and `cancel_turn` work end-to-end over the in-process protocol handle with zero network sockets, IPC sockets, or `MOCHA_HOME` writes.
- [ ] Mock provider streams deterministic `text_delta` chunks and emits exactly one terminal `turn_finished` (`Done`, `Failed`, or `Interrupted`), preserving strict monotonic `sequence` ordering; a subsequent turn succeeds after `Failed` or `Interrupted`.
- [ ] Cancellation acknowledges within 50 ms on an independent control channel even when the 256-event display channel is completely full; late mock events after cancellation cannot revive the turn; reserved terminal-state capacity guarantees `turn_finished` is not dropped.
- [ ] Unhappy path handled: using an injected monotonic clock, continuously blocked client delivery for 30 seconds interrupts the active turn with `client_unresponsive`, while a quiet slow provider with no blocked delivery does NOT trigger the timer.
- [ ] Duplicate `request_id`, uninitialized requests, empty prompts, unknown `session_id`, concurrent `submit_prompt` (`turn_in_progress`), and M1/M2 methods return typed `request_rejected` responses cleanly.
- [ ] Covers SLICE-001 cases `001-A02`, `001-A03`, `001-A04`, `001-A05`, and `001-A09`; full check suite passes.

## Notes

- Keep blocking terminal/stdout IO strictly outside the engine's control task.
- Can run in parallel with `M0/04` once `M0/02` lands.
