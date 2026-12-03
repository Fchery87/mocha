# 11: Implement mocha-policy M1 minimum containment, loopback option, and loop guards

Spec: [SLICE-004](../../slices/SLICE-004/spec.md) · [Tools and Policy](../../contracts/tools-and-policy.md#execution-coverage)
Blocked by: M1/08, M1/10
Size: medium

## Goal

Create `mocha-policy` implementing M1 minimum authorization (`ask`, `--allow-writes`, `--allow-command <exact>`), Linux Landlock + seccomp containment (`network_profile: "off"` default + explicit `"loopback"` dev-server option), FD/env sanitization, hard denies, and pre-tool turn/timeout/descendant guards.

## Done when

- [ ] Linux capability probe checks Landlock and seccomp before spawning any child; unavailable enforcement fails closed immediately with an actionable diagnostic and zero unsandboxed retry (`004-A01`).
- [ ] Default child profile (`network_profile: "off"`) denies writes outside workspace/private scratch, closes non-stdio FDs, strips harness credentials from child env, and blocks Internet, UDP, and external Unix sockets; explicit `"loopback"` permits `127.0.0.1`/`::1` TCP only while continuing to block external hosts.
- [ ] Hard denies block writes to `~/.mocha/`, credential extraction, and workspace escapes regardless of flags; repository config/MCP stays completely disabled in M1.
- [ ] Before any real command runs, turn deadline (30 min), step limit (50), tool-call limit (200), command timeout (120s), 2-second SIGINT→SIGKILL process-group escalation, and descendant reaping are tested against real child processes (`004-A05`).
- [ ] Unhappy paths handled: missing approval in headless mode exits 3 without dispatching; `--allow-writes` never grants shell commands or sensitive-path edits; `--allow-command` binds exact command and cwd without enabling network.
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Completing `M1/11` unblocks `M1/12` and `M1/19` to run in parallel.
