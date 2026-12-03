# SLICE-009: permission modes, persistent workspace rules and dock approvals

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-b-safety (parallel with Lane A). Requirements: FR-011, FR-002, FR-003, NFR-005, NFR-006, NFR-009. Prerequisites: [007](../SLICE-007/spec.md).

## User-visible result

Users choose `auto`, `approve`, `plan`, or explicitly selected `unattended`, manage persistent user-owned per-workspace command/loopback/network allow rules so routine builds (`cargo test`, `npm test`, local dev servers) run smoothly, and review approvals cleanly in the dock.

## Interfaces and behavior

Implement the exact [mode matrix](../../contracts/tools-and-policy.md#mode-decision-matrix), five tiers, grant scopes, precedence, and [44 acceptance examples](../../contracts/fixtures/permission-decisions.json) against real tool dispatch. Support `--mode`, `/mode`, and `Shift+Tab` cycling `auto → approve → plan` (never cycling into or persisting `unattended` as default).

Add ergonomic **user-owned persistent per-workspace rules** stored strictly under `~/.mocha/` (never inside repository files) binding exact/prefix command scopes and optional `network_profile: "loopback"` or scoped network grants. Auto reflection is limited to one retry per unchanged normalized action and never enlarges scope. Switching into `plan` closes mutation dispatch immediately and cancels running mutating work before confirming completion. Until [SLICE-011](../SLICE-011/spec.md) delivers real checkpoints, checkpoint-dependent automatic mutations fail closed with `recovery_unavailable`.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 009-A01 | All-mode decision table | All 44 acceptance vectors match real dispatch across `auto`, `approve`, `plan`, and `unattended`. |
| 009-A02 | Persistent per-workspace rules | User-owned command/loopback rules authorize matching local work without repeated prompts; repo files cannot write or enlarge rules. |
| 009-A03 | Reflection scope escape or rewording | No new authority, retry reset, unresolved-operation bypass or execution outside coverage. |
| 009-A04 | Unattended missing approval/input | Failed reason, retained prior work, exit 3/2 headless and TUI returns idle without waiting. |
| 009-A05 | Plan switch during mutation | Dispatch closes, incompatible running work stops/reconciles; no false undo claim. |
| 009-A06 | Missing required checkpoint | Automatic protected action refused with `recovery_unavailable`, even in `unattended`. |
| 009-A07 | Hard-deny targets & mode persistence | Every mode blocks hard denies independently of rules; `unattended` never becomes saved default. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-009`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-009/evidence/`.

## Dependencies and stop conditions

007 M1 gate is required. Re-run checkpoint-protected `auto` integration checks once [SLICE-011](../SLICE-011/spec.md) lands.
