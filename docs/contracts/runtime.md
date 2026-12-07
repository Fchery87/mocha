# Runtime contract

Specification dated December 6, 2026. Implementation and execution evidence are pending. This contract supplies the shared behavior required by [the PRD](../02-prd.md).

## Protocol v1

The composition root creates the engine and gives clients a protocol handle. Clients cannot import engine internals. Requests carry `protocol_version`, `request_id`, and a tagged `method` with typed parameters. Session requests also carry `session_id`. Version negotiation precedes other requests. Reject duplicate request IDs within a connection.

M0 methods are `initialize`, `create_session`, `submit_prompt`, and `cancel_turn`. M1 adds `resume_session`, `list_sessions`, `get_session_events`, `respond_approval`, `respond_question`, `reconcile_operation`, `run_user_shell`, `queue_followup`, `cancel_queued`, `interject`, `select_model`, `compact_context`, `clear_session`, and `set_thinking_level` (for M1 Anthropic/OpenAI Responses; extended to Chat/Gemini in M2 `SLICE-015`). M2 adds `set_mode`, `preview_rewind`, `rewind`, `get_diff`, `set_workflow_stage`, and `get_workflow_status`. Unsupported methods produce `unsupported_method`. `initialize` advertises only supported methods from the full v1 union. A request gets exactly one accepted or rejected response. Submission acceptance identifies its turn; asynchronous outcomes are separate events. `resume_session` accepts `read_only: boolean` (default `true` for inspection; explicit `false` to acquire the writer lock without auto-executing work), and clients page reconstructed history via `get_session_events`.

Events carry protocol version, session and turn identities where applicable (plus optional `parent_turn_id` reserved for isolated read-only sub-turns such as `/review` and post-M3 subagents), a monotonically increasing session sequence, event type, and payload. The event types include `prompt_accepted`, `text_delta`, `thinking_delta`, `tool_requested`, `approval_required`, `question_required`, `tool_started`, `tool_output_delta`, `tool_result`, `evidence`, `usage_updated`, `compaction_status`, `checkpoint_created`, `todo_updated`, `workflow_changed`, `taint_changed`, `operation_reconciled`, `user_shell_output`, `user_shell_finished`, `thinking_level_changed`, `session_cleared`, `persistence_error`, and `turn_finished`. M0 uses only its applicable subset. Semantic events keep their order. A tool result identifies its matching call. A final event follows all earlier semantic events for its turn. No event can dispatch an operation during replay.

Use a **two-lane bounded delivery queue**: (1) a reserved bounded lane of 256 semantic events (approvals, questions, evidence, workflow, taint, tool lifecycle, terminal outcomes) that never drops or gets starved by text deltas, and (2) a 1 MiB coalescing display lane keyed by `(event_type, call_id, stream)` for adjacent `text_delta`, `thinking_delta`, and `tool_output_delta` chunks, assigning delivery `sequence` at dequeue/emit time. Apply backpressure to provider streaming when full, while **decoupling `bash` stdout/stderr pipe-to-spill draining from client display backpressure** so a stalled client cannot deadlock a 64 KiB pipe (spill drains continuously up to the capture cap while live preview drops/summarizes intermediate chunks if saturated). Client disconnect cancels further dispatch and persists observed outcomes through the engine's independent store path. Event persistence sequence and delivery sequence remain distinguishable on reconnect.

### Cancellation and stalled delivery

Each turn has an independently serviced cancellation signal and dispatch gate. Event delivery, provider streaming, child-output forwarding, and storage waits must not hold the control path. A full display channel pauses production but cannot prevent cancellation, shutdown, or deadline expiry. Blocking stdout/terminal writes run outside the engine's control task.

The 50 ms cancellation acknowledgement means the engine has observed cancellation and closed the dispatch gate. It is distinct from durable cancellation/final-state acknowledgement, which follows the required persistence. Stop provider IO and terminate controlled children independently of draining display events. A store wait can delay durable confirmation but cannot reopen dispatch or delay signalling children.

If delivery remains continuously blocked for 30 seconds, cancel the active turn with `Interrupted` and reason `client_unresponsive`. Measure from the first blocked delivery; reset only when the consumer accepts pending events. A quiet provider or long-running command with no blocked delivery does not start this timer. Client disconnect triggers cancellation immediately.

M1 onward persists observed semantic events and the final outcome through the store path even if the client cannot receive them. Keep undelivered and durably recorded states distinct. Deliver retained events in sequence if the client recovers within the running connection; reopening a session reconstructs durable history without automatically executing work. A failed store follows the existing storage-failure/unknown-effect rules, never a false durable-success claim.

M0 has no persistent store. Reserve terminal-state capacity in its bounded buffer so cancellation can complete without a draining consumer. A disconnected M0 client receives no promise of persistent recovery. In all milestones, never report a final event as delivered merely because it was generated or persisted.

Headless `client_unresponsive` exits 1 when termination completes. Writing a final JSON event remains best effort if stdout is blocked or broken. User SIGINT retains exit 130. Storage failure or unresolved effects take precedence with exit 6 when detected before ordinary termination. Persist final reason and termination evidence when the store is available.

Required cases include cancellation with a full event channel, a blocked stdout writer, stalled provider/child output, slow persistence, consumer recovery before the timeout, continuous blockage past the timeout, disconnect, and final-event ordering. Use an injected monotonic clock for deterministic deadline cases and a real PTY/pipe for integration checks. Runtime enforcement evidence remains pending.

Errors include `protocol_mismatch`, `empty_prompt`, `not_initialized`, `unknown_session`, `turn_in_progress`, `duplicate_request`, `unsupported_method`, `provider_failed`, `approval_required`, `input_required`, `storage_failed`, `client_unresponsive`, and `outcome_unknown`. Diagnostics include actionable context with secrets removed. Unknown enum variants are unsupported-version failures, never guessed actions.

## Turn control

The transition model is Idle → Preparing → Streaming → AwaitingApproval or ExecutingTools → Streaming → terminal. A terminal outcome is exactly one of `Done`, `Failed`, `Interrupted`, or `BudgetExhausted`. Failures include a typed reason. Provider completion alone cannot mark an unfinished tool task Done.

Esc first closes the focused overlay. Otherwise it denies a pending approval or dismisses a question without authorizing an action. Otherwise it cancels an active turn. Ctrl+C cancels active work and arms a two-second quit hint. A second Ctrl+C inside that window exits, regardless of composer content. Other keys do not cancel the hint. Explicit interactive quit exits 0 after terminal restoration.

Cancellation acknowledges within 50 ms on the reference workload and prevents new dispatch. Signal each child process group with SIGINT, wait two seconds, then SIGKILL survivors. Record termination or unknown effects. Do not start an overlapping mutation while the old process can still mutate. Late stream events cannot revive a cancelled turn. Whenever dispatch closes mid-batch (via cancellation, interjection, mode switch to `plan`, or approval denial) after an assistant step emitted multiple tool calls, the turn state machine must emit and persist a paired synthetic terminal `tool_result` (`interrupted` or `failed`/denied) for every remaining unexecuted `call_id` before the next provider step so provider `tool_use` ↔ `tool_result` invariants remain valid.

Ctrl+Enter interjects by cancellation and then submits at the safe boundary. Alt+Enter is the terminal fallback. Tab queues a submitted follow-up for the next idle boundary. Enter during active work queues rather than silently changing already-dispatched work. Queue capacity is 16 messages; overflow leaves composer text intact with an error.

Initial configurable per-turn limits are 50 provider steps, 200 tool calls, and 30 minutes of wall time, including retries and compaction. There is no cumulative token-usage cap, following the maintainer's November 14, 2026 decision. Track provider-reported input/output usage using **inclusive canonical semantics** (`input_tokens` includes `cached_input_tokens` and `cache_creation_tokens`; `output_tokens` includes `reasoning_tokens`), without double counting. Label missing or estimated usage. Usage totals are informational and do not stop work or require a budget extension. The selected model's context and output limits still constrain individual requests. No dollar cap is implied. A third identical tool call with unchanged inputs/state or a second edit/revert cycle produces one nudge. The next repetition stops with `loop_detected`. Exclude `bash_status` and `bash_output` polling on an actively running background job (or when job output/state advances) from the identical-call loop detector.

## Headless outcomes

`mocha run` text mode sends the final answer to stdout and progress to stderr. `--json` emits one protocol event per line, with no escape sequences. A rejected request emits a typed rejection; an accepted turn emits one `turn_finished` before normal process exit. Abrupt termination cannot promise delivery of that final event.

`mocha run` supports stdin composition (`git diff | mocha run "review this"` or `mocha run -`, bounded by the 1 MiB submission cap), explicit headless continuation (`mocha run --resume <id> "<followup>"` and `mocha run -c "<followup>"`), `--output-file <path>` (writes the final assistant answer atomically without ANSI styling), and per-invocation CLI overrides (`--model <provider/model>`, `--thinking <off|low|medium|high>`, `--max-steps <n>`, `--max-tool-calls <n>`, `--timeout <secs>`, `--cwd <dir>`).

| Exit | Meaning |
| --- | --- |
| 0 | Done |
| 1 | Task or tool failure |
| 2 | Invalid configuration, usage, or required input unavailable |
| 3 | Required approval or trust unavailable |
| 4 | BudgetExhausted |
| 5 | Provider or authentication failure |
| 6 | Storage failure or unresolved effect preventing continuation |
| 130 | Interrupted by SIGINT |

A headless process never waits for an absent interactive approval channel. Its authorization policy is the same as the TUI's.

Permission modes follow the [policy matrix](tools-and-policy.md#mode-decision-matrix). Unattended mode never waits for approval or required user input, including in the TUI. It returns the same typed approval/input-required outcomes and headless codes documented here.


## Boundary and queue limits

The [version-1 schemas and semantics](boundary-payloads.md) define complete request/event/log payloads and queued-message persistence. Submissions are at most 1 MiB of UTF-8 text plus validated attachment references. Per-message attachment limits are shared by all interfaces. Queue capacity remains 16, with stable cancellation/activation identities. Durable queue acceptance cannot precede persistence, and recovery never auto-submits pending text.

Method-tagged acceptance responses require the method-specific correlation identities in the boundary schema. Turn-scoped durable records always require turn_id. Runtime versions declare the full schema union; an engine advertises only supported methods and cannot silently claim future slice capability.

## Authoritative built-in slash commands

TUI slash commands map deterministically to engine protocol methods or shared host services (no ad-hoc UI-only engine bypass):

- **Core session & model (M1):** `/model`, `/thinking <off|low|medium|high>`, `/compact`, `/clear`, `/cost`, `/resume`, `/sessions`, `/help`
- **Review, modes, trust & recovery (M2):** `/mode <auto|approve|plan|unattended>`, `/diff`, `/rewind [n]`, `/trust`, `/attach <path>`, `/mcp`
- **Built-in Shipwright workflow (M2, [shipwright-workflow.md](shipwright-workflow.md)):** `/workflow [off|status]`, `/context`, `/sharpen`, `/spec`, `/tickets`, `/build [ticket]`, `/verify`, `/review`, `/ship`, `/learn`, `/retro`, `/debug`, `/vet <pkg>`, `/decide`, `/handoff`
- **Direct composer escapes:** `@<query>` fuzzy workspace file/folder mention (M1); `!<cmd>` explicit user-initiated local shell command routed through protocol v1 `run_user_shell` and recorded cleanly in transcript (M1); `ctrl+g` edit composer buffer in `$EDITOR` via `$MOCHA_HOME/tmp` without shell interpolation (M2). Bracketed paste (`DEC 2004`) is mandatory from M1 so pasted text never auto-submits; `Ctrl+J` and trailing `\` + `Enter` provide universal newline fallbacks alongside `Shift+Enter`.
