# 16: Implement scoped AGENTS.md / CLAUDE.md instruction discovery and limits

Spec: [SLICE-006](../../slices/SLICE-006/spec.md) · [Tools and Policy](../../contracts/tools-and-policy.md#trust-and-instructions)
Blocked by: M1/14
Size: small

## Goal

Implement global (`~/.mocha/AGENTS.md`) and nested workspace `AGENTS.md` / `CLAUDE.md` discovery scoped to actually touched files, with change reloading, multi-file batch scope isolation, symlink escape rejection, and 64 KiB / 256 KiB size limits.

## Done when

- [ ] Global guidance (`~/.mocha/AGENTS.md`) and root workspace `AGENTS.md`/`CLAUDE.md` stay in the cached static prefix; newly discovered or reloaded subtree `AGENTS.md`/`CLAUDE.md` files inject as structured reminders at the **turn tail** (never mutating the early static prefix mid-session) while keeping nearest-directory precedence, `AGENTS.md` > `CLAUDE.md`, and multi-file batch scope isolation without executing any repository configuration (`006-A01`).
- [ ] Files > 64 KiB or combined active guidance > 256 KiB report an actionable overflow warning rather than silently truncating (`006-A02`).
- [ ] Unhappy paths handled: instruction symlinks escaping the workspace are rejected; instruction text can never grant permissions or elevate project trust, and records `taint_changed` (`origin_kind: "project_instruction"`).
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Can run in parallel with `M1/17`.
