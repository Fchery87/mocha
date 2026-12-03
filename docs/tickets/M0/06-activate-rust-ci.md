# 06: Activate Rust CI guards and close M0 gate

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [PRD §8](../../02-prd.md#8-release-gates)
Blocked by: M0/05
Size: small

## Goal

Activate real Rust formatting, clippy, workspace test, `cargo-deny`, dependency-boundary, and `cargo xtask verify slice-001` jobs in `.github/workflows/ci.yml` and update `AGENTS.md` with verified Rust commands to close Milestone M0.

## Done when

- [ ] `.github/workflows/ci.yml` runs `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, `cargo deny check`, and `cargo xtask verify slice-001` alongside all existing doc/schema/slice/corpus checks.
- [ ] At least one deliberate failing-then-passing guard check is recorded in `docs/slices/SLICE-001/evidence/` proving CI catches broken links, boundary violations, or failing PTY checks.
- [ ] `AGENTS.md` `## Commands` table is refreshed with verified Rust commands run in-session.
- [ ] Unhappy path handled: shared-runner CI runs functional checks only and never claims calibrated benchmark certification unless run on a declared reference runner.
- [ ] M0 exit criteria (`FR-001`, `FR-022`, calibrated `NFR-001`) have recorded evidence manifests.

## Notes

- Completing M0/06 closes Milestone M0 and opens `M1/07` (`SLICE-002`).
