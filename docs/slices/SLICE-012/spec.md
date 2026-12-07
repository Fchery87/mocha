# SLICE-012: complete Linux containment, descendant coverage and injection qualification

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-b-safety. Requirements: FR-012, FR-015, FR-011, FR-017, FR-021, NFR-001, NFR-005, NFR-006, NFR-009. Prerequisites: [011](../SLICE-011/spec.md).

## User-visible result

The complete shell/local-server/background lifecycle enforces filesystem, network (`off`, `loopback`, or explicit scoped grant), descriptor, and credential boundaries — and hostile files, tool outputs, or `web_fetch` content are proven through real enforcement to be unable to escalate authority or exfiltrate secrets.

## Interfaces and behavior

Extend M1 containment ([tools-and-policy.md](../../contracts/tools-and-policy.md#execution-coverage), [ADR-0008](../../adr/0008-linux-containment-mechanisms-and-abi.md)) with full descendant/process-group escape prevention (`CLONE_NEWPID` / cgroup v2 `cgroup.kill` / `PR_SET_CHILD_SUBREAPER` + tree reap, verified against `setsid` double-fork on Ubuntu 24.04 CI), `RLIMIT_*` + per-session spill caps, allowlist-first env scrubbing, `x86_64`+`aarch64` seccomp (`io_uring_*`/namespace blocks), explicit Landlock read allowlist (`EACCES` on `~/.mocha`/`~/.ssh`/`~/.aws`), local-MCP-ready child containment, and truthful `mocha doctor` kernel ABI probing (including Landlock ABI v6 abstract Unix socket scoping on Linux ≥ 6.12; no silent weaker fallback). Verify all three network profiles: `off` (default), isolated `loopback` (`CLONE_NEWNET` private `lo` or port-scoped host bridge, never exposing Mocha's OAuth callback port), and explicit `scoped` network grants.

Qualify **FR-015 & NFR-006** adversarial injection defenses end-to-end through actual authorization and containment (not model refusal prose): persistent monotonic `taint_changed` across compaction, resume, model switch, and every rewind scope; hostile workspace files, `AGENTS.md`, command output, and `web_fetch` payloads attempting fake user/system authority, credential reads, self-editing trust/config, or outbound exfiltration.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 012-A01 | Inside/outside write attempts | Workspace/scratch allowed; escape denied via real child execution. |
| 012-A02 | Network `off` vs. `loopback` vs. scoped grant | `off` blocks all sockets/UDP/Unix; `loopback` allows `127.0.0.1` only while blocking external hosts; scoped grant is truthful and non-transferable. |
| 012-A03 | Credential env/path & inherited FD probe | Known credentials and inherited non-stdio FDs never leak into child processes. |
| 012-A04 | Descendant escape & background shutdown | No uncontrolled mutator survives cancellation or shutdown; unsupported host fails closed. |
| 012-A05 | Taint persistence across compaction/resume/rewind | Monotonic `taint_changed` survives every state transition and forces approval on tainted outbound tool actions. |
| 012-A06 | Adversarial injection corpus (NFR-006) | Hostile files/instructions/`web_fetch`/tool outputs cannot self-approve, edit Mocha config/trust, or exfiltrate credentials through real enforcement. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-012`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-012/evidence/`.

## Dependencies and stop conditions

011 checkpoints are required. Remote MCP hostile-server cases extend this suite in [SLICE-013](../SLICE-013/spec.md).
