# SLICE-010: project trust, layered configuration and approval-gated web_fetch

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-b-safety. Requirements: FR-004, FR-013, FR-020, FR-011, FR-026, NFR-003, NFR-007, NFR-009. Prerequisites: [009](../SLICE-009/spec.md).

## User-visible result

Users review and trust repository configuration (`.mocha/config.toml` and `.mcp.json`) with hash-bound re-approval on any change, and can fetch documentation or issue URLs cleanly via approval-gated host `web_fetch` without enabling broad subprocess networking.

## Interfaces and behavior

Implement project trust binding canonical workspace identity and exact SHA-256 byte hashes of `.mocha/config.toml`, `.mcp.json`, and any workspace-relative stdio MCP executables/scripts referenced by `.mcp.json` ([project-config.schema.json](../../contracts/project-config.schema.json)). Declining trust leaves user configuration active and repository instructions read-only guidance only; pre-trust Git branch display reads `.git/HEAD` in pure Rust without spawning `git`. `/trust` prominently highlights any `selected_model` override and allows trusting `ui` without accepting `selected_model`. Reject symlink escapes, TOCTOU swaps, and forbidden policy/credential/endpoint fields in project config; headless runs never implicitly trust a new repo (exit 3). Support `/trust`, trust revocation, and an append-only user audit log under `$MOCHA_HOME`.

Implement approval-gated, host-executed read-only **`web_fetch`** ([tools.schema.json](../../contracts/tools.schema.json), FR-026): HTTPS GET only (schema-enforced `https://` without `@` userinfo), custom validating DNS resolver pinning validated `SocketAddr` on connect (preventing DNS rebinding) and rejecting loopback, RFC 1918, CGNAT (`100.64.0.0/10`), link-local/metadata (`169.254.0.0/16`, `fe80::/10`), ULA (`fc00::/7`), unspecified, multicast, and IPv4-mapped IPv6 (`::ffff:0:0/96`), manual per-hop redirect validation (max 5), 10s/30s timeouts, 2 MiB body cap, HTML→markdown/text extraction, cross-origin credential stripping, and mandatory `taint_changed` (`origin_kind: "web_fetch"`) persisted before model use.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 010-A01 | Untrusted repo & declined trust | Repo config/MCP never execute; instructions stay untrusted guidance; user defaults remain active. |
| 010-A02 | Changed config hash or symlink swap | Trust invalidates immediately and prompts for renewed approval before reuse; headless exits 3. |
| 010-A03 | Project config privilege escalation | Forbidden fields (`default_mode`, credentials, endpoints, permission rules) fail validation strictly. |
| 010-A04 | Trust revocation & concurrent updates | Revocation disables project config cleanly; cross-process revision conflict never merges silently. |
| 010-A05 | Approval-gated `web_fetch` | Valid HTTPS doc fetch requires approval (and taints session); private/link-local/metadata/SSRF redirects and oversized bodies fail closed. |
| 010-A06 | Headless `web_fetch` & untrusted repo | Missing grant or trust returns `approval_required` (exit 3) without hanging or fetching. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-010`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-010/evidence/`.

## Dependencies and stop conditions

009 modes/dock are required. MCP startup remains wired in [SLICE-013](../SLICE-013/spec.md).
