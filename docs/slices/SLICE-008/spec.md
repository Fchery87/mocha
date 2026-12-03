# SLICE-008: complete 12-provider catalog, four API families, models.dev snapshot and SIWC probe

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-a-providers (parallel with Lane B). Requirements: FR-006, FR-007, FR-008, FR-024, NFR-003, NFR-004, NFR-009. Prerequisites: [003](../SLICE-003/spec.md), [007](../SLICE-007/spec.md).

## User-visible result

All twelve confirmed API-key providers plus Custom have guided setup and a supported coding-model path across all four API families (adding OpenAI Chat Completions and native Gemini Interactions alongside M1's Anthropic Messages and OpenAI Responses), backed by a reviewed bundled `models.dev` snapshot and explicit metadata refresh.

## Interfaces and behavior

Complete [provider matrix and adapter profiles](../../contracts/providers-and-mcp.md): add OpenAI Chat Completions (including DeepSeek reasoning and Mistral tool profiles) and native Gemini Interactions (`store:false`, streaming, full local history). Provide `mocha models refresh [provider]`, `mocha providers test <provider>/<model>` (explicit charge notice), and `mocha providers import <path>`.

Bundle a lazily loaded, reviewed `models.dev` snapshot with upstream revision, hash, schema, observation date, and retained MIT notice (keeping startup/RSS overhead off the idle path per [ADR-0007](../../adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)). Keep catalog-listed, connected, account-discovered, fixture-verified, and live-tested states distinct. Include dated standard-endpoint notices (FR-024; no Z.ai Coding Plan preset).

Run an early, non-blocking SIWC registration/eligibility feasibility probe here so M3 [SLICE-018](../SLICE-018/spec.md) has real findings early without blocking M2 daily-driver readiness ([ADR-0004](../../adr/0004-loop-first-milestones-and-decoupled-external-gates.md)).

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 008-A01 | All twelve presets and Custom | Each supports guided API-key connection, explicit coding-model selection, flat-tool fixtures and actionable unsupported states. |
| 008-A02 | Metadata refresh | No inference charge, background poll, override loss, default change or stale-generation overwrite; lazy load protects idle RSS. |
| 008-A03 | Chat Completions & Gemini Interactions fidelity | Fragmented UTF-8/events, interleaved calls, reasoning, images where supported and usage preserve required identities. |
| 008-A04 | Transient failures | At most three bounded pre-output attempts; no automatic retry after semantic output or uncertain effects. |
| 008-A05 | Missing limits/unsupported capability | Interactive input or headless exit 2; no guessed limits or silent paid-model fallback. |
| 008-A06 | Custom/import endpoint security & notices | Unsafe URL/auth rejected; credential rebinding requires approval; Z.ai standard API distinct from Coding Plan. |
| 008-A07 | Early SIWC feasibility report | Records registration/eligibility/inference findings or a visible M3 blocked gate without delaying M2. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-008`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-008/evidence/`.

## Dependencies and stop conditions

003 provider framework and 007 M1 coding loop are required. Runs in parallel with Lane B (`SLICE-009`–`SLICE-013`).
