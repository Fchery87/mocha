# SLICE-019: remote MCP browser OAuth, CIMD publication and protected token lifecycle

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M3. Lane: m3-external-b (decoupled from M2 daily driver per ADR-0004). Requirements: FR-016, FR-011, FR-020, NFR-002, NFR-003, NFR-006, NFR-009. Prerequisites: [013](../SLICE-013/spec.md).

## User-visible result

Users authenticate to OAuth-protected remote MCP servers via explicit browser consent (`mocha mcp login/logout/auth status <server>`) with PKCE, resource/issuer binding, published GitHub Pages Client ID Metadata Document (CIMD), pre-registration, and DCR fallback — without OAuth consent ever bypassing independent tool authorization.

## Interfaces and behavior

Implement [remote MCP authentication](../../contracts/providers-and-mcp.md#remote-mcp-authentication) atop M2's MCP client ([SLICE-013](../SLICE-013/spec.md)): S256 PKCE, state/redirect validation, **RFC 9207 `iss` mix-up checks**, **RFC 8707 `resource` on authorize, token, and refresh requests**, protected-resource/authorization-server/OIDC metadata discovery over HTTPS, SSRF/redirect/private-IP validation (with DNS IP pinning) on discovered URLs, pre-registration first → CIMD (`https://fchery87.github.io/mocha/oauth-client.json`, exact callback `http://127.0.0.1:8732/oauth/mcp/callback` accepting a single `Host`/`Origin`-checked `GET` and refusing login while any host-loopback child grant is active) → DCR fallback.

Verify live GitHub Pages publication returns HTTP 200 with `application/json`, exact `client_id`/body matching [docs/oauth-client.json](../../oauth-client.json), and no redirects before accepting CIMD support. Store tokens exclusively in protected per-resource/issuer/profile keychain bundles with cross-process generation locking for refresh/logout. Headless/Unattended stop with `approval_required` (exit 3) when fresh browser consent is needed; browserless login commands return `input_required` (exit 2).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 019-A01 | CIMD, pre-registration & DCR across both MCP revisions | Published metadata URL matches checked JSON with HTTP 200 and no redirects; all three registration paths pass fixtures. |
| 019-A02 | Wrong/missing state, PKCE, issuer or resource mismatch | Fails closed without storing tokens or sending credentials to mismatched origins. |
| 019-A03 | Discovered URL SSRF / unsafe redirect | Rejects userinfo, link-local/metadata/private destinations and cross-origin token forwarding. |
| 019-A04 | Refresh/save/logout races & missing refresh token | Serialized generations prevent stale-token resurrection; missing refresh token prompts cleanly; logout separates local deletion from remote revocation. |
| 019-A05 | Headless/unattended consent & busy callback port | Never launches a browser in headless/unattended (exit 3); busy callback port returns `callback_unavailable` without silent redirect substitution. |
| 019-A06 | Successful OAuth then forbidden tool | Valid OAuth authentication never overrides independent tool approval, taint rules, or absolute denies. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-019`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-019/evidence/`.

## Dependencies and stop conditions

013 M2 stdio/static-bearer MCP client is required. GitHub Pages CIMD publication and SDK OAuth conformance are explicit M3 release gates, never blocking M2 daily-driver readiness.
