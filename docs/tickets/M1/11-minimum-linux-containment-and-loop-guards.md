# 11: Implement mocha-policy M1 minimum containment, loopback option, and loop guards

Spec: [SLICE-004](../../slices/SLICE-004/spec.md) · [Tools and Policy](../../contracts/tools-and-policy.md#execution-coverage) · [ADR-0008](../../adr/0008-linux-containment-mechanisms-and-abi.md)
Blocked by: M1/08, M1/10
Size: medium

## Goal

Create `mocha-policy` implementing M1 minimum authorization (`ask`, `--allow-writes`, `--allow-command <exact>`), Linux Landlock explicit read/write allowlists + `x86_64`/`aarch64` seccomp containment (`network_profile: "off"` default + isolated `"loopback"` per ADR-0008), allowlist-first env scrubbing, `RLIMIT_*`, hard denies, and pre-tool turn/timeout/descendant guards.

## Done when

- [ ] Linux capability probe checks Landlock ABI (reporting ABI v6 abstract-socket scoping honestly) and seccomp before spawning any child; unit tests compile and assert seccomp filter rules for **both** `x86_64` and `aarch64` (blocking `io_uring_*`, `unshare`, `setns`, `ptrace`, and namespace `clone3`); unavailable enforcement fails closed immediately with zero unsandboxed retry (`004-A01`).
- [ ] Default child profile (`network_profile: "off"`) uses an explicit Landlock read allowlist (never `/` or `$HOME`, verified with `EACCES` tests on `~/.mocha`, `~/.ssh`, and `~/.aws`), restricts writes to workspace/private job scratch, closes non-stdio FDs, uses an **allowlist-first** child environment, enforces `setrlimit` (`RLIMIT_NPROC`, `RLIMIT_NOFILE`, `RLIMIT_FSIZE`, memory), and blocks Internet/UDP/netlink/vsock sockets; explicit `"loopback"` uses isolated `CLONE_NEWUSER|CLONE_NEWNET` private `lo` (or port-scoped host bridge, never exposing host `127.0.0.1:*` or Mocha's OAuth callback port).
- [ ] Hard denies block writes to `~/.mocha/`, credential extraction, and workspace escapes regardless of flags; repository config/MCP stays completely disabled in M1; `approval_decided` and `policy_denied` persist durably.
- [ ] Before any real command runs, turn deadline (30 min), step limit (50), tool-call limit (200), command timeout (120s), 2-second SIGINT→SIGKILL escalation, and descendant lifecycle reaping (`CLONE_NEWPID` / cgroup v2 `cgroup.kill` / `PR_SET_CHILD_SUBREAPER` verified against `setsid` double-fork) are tested against real child processes (`004-A05`).
- [ ] Unhappy paths handled: missing approval in headless mode exits 3 without dispatching; `--allow-writes` never grants shell commands or sensitive-path edits; `--allow-command` binds exact command and cwd without enabling network.
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Completing `M1/11` unblocks `M1/12` and `M1/19` to run in parallel.
