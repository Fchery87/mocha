# SLICE-013: tools-only MCP over stdio and static-bearer Streamable HTTP

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-b-safety. Requirements: FR-016, FR-011, FR-012, FR-013, FR-015, NFR-002, NFR-005, NFR-006, NFR-009. Prerequisites: [012](../SLICE-012/spec.md).

## User-visible result

Users invoke trusted MCP tools over local **stdio** (contained) and remote **Streamable HTTP** with user-scoped static bearer/environment credentials across explicit protocol profiles (`2026-07-28` and `2025-11-25`), with deferred schemas and the same authorization/evidence semantics as built-in tools. Remote browser OAuth/CIMD lands cleanly in M3 [SLICE-019](../SLICE-019/spec.md) without delaying M2 daily-driver readiness.

## Interfaces and behavior

Implement [MCP profile](../../contracts/providers-and-mcp.md#mcp-profile) for tools only over stdio and static-bearer Streamable HTTP, supporting both `2026-07-28` (stateless discovery/requests) and `2025-11-25` (initialize negotiation) proved via `rmcp` fixtures. Enforce 100-page / 10,000-tool / 1 MiB per-schema discovery ceilings, 5-minute (or shorter server TTL) caching, flat cache-safe deferred schema loading via `mcp_search` + `mcp_call` ([tools.schema.json](../../contracts/tools.schema.json)), and immediate grant invalidation on schema/server-identity changes.

Project `.mcp.json` servers require trust (`SLICE-010`). Local stdio servers run inside complete Linux containment (`SLICE-012`). Remote static bearer credentials bind strictly to canonical HTTPS resource/origin without cross-origin forwarding. Unknown MCP effects always require approval (or stop with `approval_required` in headless/unattended); server hints are advisory only; transport disconnect after dispatch records `outcome unknown` and never auto-replays.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 013-A01 | Two revisions × two transports | Independent fixtures prove lifecycle, discovery, call and result behavior for `2026-07-28` and `2025-11-25` over stdio and static-bearer HTTP. |
| 013-A02 | Pagination, cache & schema changes | Bounded discovery, deferred prompt schemas, accurate invalidation, no stale-approved-schema invocation. |
| 013-A03 | Unknown effect or changed server identity | Approval required; `unattended`/headless stops distinctly (exit 3) without execution. |
| 013-A04 | Local stdio containment & project trust | Untrusted `.mcp.json` never starts; trusted stdio servers obey full OS containment and credential isolation. |
| 013-A05 | Static bearer binding & disconnect | No cross-origin token forwarding; disconnect after dispatch records `outcome unknown` with zero auto-replay. |
| 013-A06 | Hostile MCP server & unsupported capabilities | Adversarial server outputs trigger taint/policy checks; unsupported sampling/resources/prompts/elicitation return typed unsupported errors without hanging. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-013`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-013/evidence/`.

## Dependencies and stop conditions

012 containment/injection is required. Remote MCP browser OAuth/CIMD is explicitly decoupled into M3 [SLICE-019](../SLICE-019/spec.md).
