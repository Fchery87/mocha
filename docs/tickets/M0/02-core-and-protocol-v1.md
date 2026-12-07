# 02: Implement mocha-core and mocha-proto v1 matching checked schemas

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [Runtime Contract](../../contracts/runtime.md#protocol-v1) · [Boundary Payloads](../../contracts/boundary-payloads.md)
Blocked by: M0/01
Size: medium

## Goal

Implement IO-free `mocha-core` (typed IDs, errors, IR, redaction helpers) and `mocha-proto` (full protocol v1 request, acceptance/rejection, and event types including live streaming and workflow events), proven by round-trip fixture tests against `docs/contracts/protocol.schema.json`.

## Done when

- [ ] `mocha-core` has zero IO or async runtime dependencies (enforced by test/cargo metadata check) and defines opaque safe IDs (max 80 chars, UUIDv7 session IDs), typed error codes (`protocol_mismatch`, `empty_prompt`, `not_initialized`, `unknown_session`, `turn_in_progress`, `duplicate_request`, `unsupported_method`, `provider_failed`, `client_unresponsive`, etc.), and basic redaction primitives.
- [ ] `mocha-proto` serializes/deserializes every method, `request_accepted`, `request_rejected`, and event in `docs/contracts/protocol.schema.json` (including all 24 v1 methods in `initialize.supported_methods`, `reconcile_operation`, `run_user_shell`, `get_workflow_status`, `get_session_events`, boolean `resume_session.read_only`, optional `parent_turn_id`, and all live streaming/audit/workflow events) while advertising only M0-supported methods during `initialize`.
- [ ] Duplicate JSON object keys, JSON nesting depth > 64–128, and unknown enum variants/methods are rejected at the deserialization boundary without panicking.
- [ ] Round-trip tests deserialize every entry in `docs/contracts/fixtures/protocol.valid.json` and reject every negative case tested by `scripts/check_boundary_schemas.py`.
- [ ] Unhappy path handled: wrong `protocol_version` returns `protocol_mismatch` naming both client and engine versions; missing correlation IDs fail deserialization.
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Test seam: `mocha-proto` integration test suite reading `docs/contracts/fixtures/protocol.valid.json` directly so Rust types can never drift from JSON Schema.
