# 0008: Linux containment kernel mechanisms, allowlists, and minimum ABI

Status: accepted
Date: 2026-12-06

## Context

Earlier specifications required `landlock` + `seccompiler` to enforce three Linux subprocess containment guarantees:

1. Denying reads to `~/.mocha`, `~/.ssh`, `~/.aws`, `~/.gnupg`, and `~/.kube` while allowing ordinary developer toolchains to execute.
2. Enforcing `network_profile: "loopback"` (`127.0.0.1` / `::1` only) while blocking external Internet egress and external Unix sockets.
3. Blocking abstract Unix sockets and preventing `setsid` / double-fork descendant escape on standard Linux developer machines and CI runners.

A pre-build security and kernel-mechanism audit identified three hard Linux realities that contradict naive Landlock + seccomp-BPF assumptions:

- **Landlock is strictly allowlist-only:** Landlock has no path denylist rule. Granting read access to `/` or `$HOME` makes it impossible for Landlock to block sandboxed `bash` or stdio MCP children from reading `~/.mocha/sessions/` (plaintext transcripts) or `~/.ssh` / `~/.aws`.
- **Landlock + seccomp-BPF cannot filter by IP address:** Landlock ABI v4 TCP rules filter port numbers only (not IP addresses), and classic `seccomp-bpf` cannot dereference `connect(2)` / `sendto(2)` `struct sockaddr *` pointers. Furthermore, sharing the host's loopback interface exposes arbitrary host daemons (Postgres, Redis, Ollama, Docker, IDE debuggers) and Mocha's own `127.0.0.1:8732` OAuth callback listener to prompt-injected children.
- **Kernel ABI & namespace availability vary across target hosts:** Landlock `LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET` (ABI v6) requires Linux ≥ 6.12 (absent on Ubuntu 24.04 GA / GitHub Actions 6.8 kernels and Debian 12), and unprivileged `CLONE_NEWUSER` is restricted by default on Ubuntu 24.04+ (`kernel.apparmor_restrict_unprivileged_userns=1`) and many containers.

## Decision

Pin the exact Linux kernel enforcement architecture and minimum ABI before implementing `M1/11` (`SLICE-004`) and `SLICE-012`:

1. **Explicit Landlock filesystem read allowlist (never `/` or `$HOME`):**
   - Default child read allowlist covers only system runtime roots (`/usr`, `/lib`, `/lib64`, `/bin`, `/sbin`, explicit non-secret `/etc` entries such as `ld.so.cache`, `resolv.conf`, `ssl/certs`, `nsswitch.conf`, `passwd`, `group`, `localtime`), safe pseudo-devices (`/dev/null`, `/dev/zero`, `/dev/urandom`, `/proc/self`), canonical `<workspace>`, private `$MOCHA_HOME/tmp/<job>` scratch, and explicit read-only developer toolchain roots (`~/.cargo`, `~/.rustup`, configured SDK paths) — **never** `/` or `$HOME` broadly.
   - Default child write allowlist covers only canonical `<workspace>` (excluding `.git/hooks` and `.git/config` unless explicitly approved), private job scratch, and `/dev/null`.
   - `~/.mocha`, `~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.kube`, and sibling home directories remain completely outside the read allowlist and return `EACCES`, verified by negative enforcement tests in `SLICE-004` and `SLICE-012`.

2. **Minimum kernel ABI & `network_profile: "off"` (default):**
   - Minimum baseline requires Landlock ABI ≥ v1 (filesystem allowlist, Linux ≥ 5.13) plus `seccompiler` BPF filters compiled and unit-tested for **both** `x86_64` and `aarch64` from `M1/11`.
   - `network_profile: "off"` blocks `socket(AF_INET)`, `socket(AF_INET6)`, `socket(AF_PACKET)`, `socket(AF_NETLINK)`, `socket(AF_VSOCK)` via seccomp while permitting `socketpair(AF_UNIX)` (needed by Rust/Python/Node runtimes) and confining filesystem Unix sockets via Landlock.
   - Seccomp unconditionally blocks `io_uring_setup`, `io_uring_enter`, `io_uring_register`, `unshare`, `setns`, `ptrace`, `process_vm_readv`/`writev`, and namespace-creating `clone`/`clone3` flags so children cannot bypass syscall filters.
   - Landlock ABI v6 abstract Unix socket scoping (`LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET`, Linux ≥ 6.12) is enabled automatically when supported, probed honestly in `mocha doctor`, and reported clearly on older kernels (never silently claimed active).

3. **Real `network_profile: "loopback"` enforcement:**
   - **Primary mechanism (isolated loopback):** Run the child in an isolated user + network namespace (`CLONE_NEWUSER | CLONE_NEWNET`) with a **private** `lo` interface brought up and zero external routes. Dev servers and test runners started inside the sandbox communicate freely over their private `127.0.0.1` / `::1` while having zero reachability to the Internet or to host local services.
   - **Fallback / host-port mechanism (when userns is restricted or host daemon access is explicitly needed):** Keep the child strictly in `network_profile: "off"` and expose only an explicitly user-approved **specific TCP port** via a host-managed local forwarding bridge (`socketpair`/private Unix socket inside job scratch) — never blanket host `127.0.0.1:*`. Mocha unconditionally refuses to forward or expose its own active OAuth loopback callback port (`127.0.0.1:8732` or SIWC login port), and refuses interactive OAuth login while any host-loopback child grant is active.
   - If neither mechanism is available on the host, `network_profile: "loopback"` fails closed with an actionable diagnostic rather than degrading to unrestricted networking.

4. **Descendant lifecycle & OS resource limits:**
   - Bound every child with `setrlimit` (`RLIMIT_NPROC`, `RLIMIT_NOFILE`, `RLIMIT_FSIZE`, and configurable memory limit) and per-session spill/checkpoint disk budgets.
   - Enforce descendant lifecycle via `CLONE_NEWPID` or delegated cgroup v2 (`cgroup.kill`) where available; on hosts where neither is available (e.g., restricted Ubuntu 24.04 AppArmor or standard containers), enforce `PR_SET_CHILD_SUBREAPER` + process-group signaling + subreaper child-tree verification while blocking namespace escape in seccomp, and verify `setsid` double-fork reaping on Ubuntu 24.04 CI runners.

5. **Allowlist-first child environment scrubbing:**
   - Replace Mocha-only env denylisting with an **allowlist-first** child environment (`PATH`, `HOME`, `USER`, `LANG`, `LC_*`, `TERM`, `TZ`, `NO_COLOR`, private `TMPDIR`, and explicit toolchain vars such as `CARGO_HOME`, `RUSTUP_HOME`, `GOPATH`, `VIRTUAL_ENV`). Ambient host secrets (`AWS_*`, `GH_TOKEN`, `NPM_TOKEN`, `CARGO_REGISTRY_TOKEN`, `DATABASE_URL`, `SSH_AUTH_SOCK`, `DBUS_SESSION_BUS_ADDRESS`, `XDG_RUNTIME_DIR`, `LD_*`) are never inherited unless explicitly passthrough-granted.

## Options considered

1. **Explicit Landlock read allowlist + `CLONE_NEWNET` private loopback / port-scoped bridge + allowlist env + `RLIMIT_*` (chosen):** Matches actual Linux kernel capabilities, works on Ubuntu 24.04 CI and modern kernels without root, and prevents both `$HOME` secret reads and host-loopback SSRF.
2. **Keep claiming Landlock + seccomp enforces IP-based loopback and `$HOME` denylists:** Unimplementable on Linux; forces silent weakening or broken tests in `M1/11`.
3. **Require root / bubblewrap / Docker as external runtime dependencies:** Violates Mocha's single static Linux executable constraint (`NFR-004`).

## Consequences

- `SLICE-004` (`M1/11`) and `SLICE-012` gain concrete, testable kernel invariants with zero unimplementable claims.
- `mocha doctor` reports exact kernel Landlock ABI, seccomp arch, userns/cgroup availability, and abstract-socket scoping status honestly.
- Existing tests and developers running local dev servers inside `bash` get safe isolated loopback (`CLONE_NEWNET`) by default without exposing host databases or Mocha's OAuth callback.
