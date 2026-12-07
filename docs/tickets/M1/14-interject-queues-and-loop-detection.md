# 14: Implement durable follow-up queues, safe interjection, and loop detection

Spec: [SLICE-005](../../slices/SLICE-005/spec.md) · [Runtime Contract](../../contracts/runtime.md#turn-control)
Blocked by: M1/13
Size: medium

## Goal

Implement durable queued follow-ups (`queue_followup`, `cancel_queued`, capacity 16), safe-boundary `interject` (Ctrl+Enter / Alt+Enter), and repeated-call / edit-revert loop detection with one nudge before `loop_detected`.

## Done when

- [ ] `queue_followup`, `cancel_queued`, and `interject` persist `queue_added`, `queue_cancelled`, and `queue_activated` with stable `queued_message_id` before acknowledgement; each ID activates at most once and crash recovery never auto-submits pending items.
- [ ] Queue capacity is enforced at 16 messages; overflow returns an actionable error leaving composer text intact (`005-A03`).
- [ ] Interjecting, cancelling, switching to `plan`, or denying approval mid-batch waits for bounded child termination/reconciliation before starting a new mutation AND emits/persists paired synthetic terminal `tool_result` records for every unexecuted `call_id` so subsequent provider steps never fail `tool_use`↔`tool_result` validation (`005-A02`).
- [ ] Third identical tool call with unchanged inputs/state or second edit/revert oscillation injects one nudge; the next repetition stops with `loop_detected` (excluding `bash_status`/`bash_output` polling on actively running background jobs) (`005-A06`).
- [ ] Operational limits (50 steps, 200 tool calls, 30 min wall time) stop with `BudgetExhausted` naming the exhausted limit (exit 4 headless), while high cumulative token usage alone never halts a turn (`005-A05`).
- [ ] Unhappy path handled: late stream events after cancel/interject never revive the previous turn (`005-A01`).

## Notes

- Can run in parallel with `M1/15`.
