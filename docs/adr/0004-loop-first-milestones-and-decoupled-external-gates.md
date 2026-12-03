# 0004: Loop-first milestones and decoupled external gates

Status: accepted
Date: 2026-12-03

## Context

The previous 19-slice specification sequenced all twelve built-in providers and all four API families (`SLICE-004`) *before* the first real file/shell tools (`SLICE-005`), forming a 16-slice serial dependency chain. It also hard-blocked the M2 daily-driver release on external third-party dependencies outside Mocha's control: OpenAI Sign in with ChatGPT (SIWC) open-source registration and eligibility, remote MCP browser OAuth with GitHub Pages CIMD draft-03 deployment, and native arm64 hardware execution.

This structure delayed a usable coding loop until SLICE-008, prevented parallel work across Shipwright lanes, and exposed the core daily-driver milestone to indefinite third-party schedule blocks.

## Decision

Restructure Mocha's delivery into four milestones (`M0`–`M3`) and 20 slices (`SLICE-001`–`SLICE-020`):

1. **M0 (`SLICE-001`)**: Walking skeleton, dependency/static-musl spike, protocol v1, calibration, and active CI.
2. **M1 (`SLICE-002`–`SLICE-007`) — Loop-First Usable Agent**: Durable headless turns, **two primary API families** (Anthropic Messages and OpenAI Responses) with prompt caching, contained core tools with evidence, interjection/queues/live streaming, scoped instructions/compaction, and plain TUI daily workflow (`@` mentions, `!` shell escape, basic doctor).
3. **M2 (`SLICE-008`–`SLICE-017`) — Full Daily Driver + Built-in Shipwright**: Fans out into parallel lanes immediately after M1:
   - Lane A: Remaining 10 built-in providers, OpenAI Chat Completions, Gemini Interactions, models.dev catalog (`SLICE-008`), cross-adapter continuation & attachments (`SLICE-015`).
   - Lane B: Permission modes (`SLICE-009`), project trust & `web_fetch` (`SLICE-010`), checkpoints/rewind (`SLICE-011`), complete Linux containment & injection qualification (`SLICE-012`), local/static-bearer MCP tools (`SLICE-013`).
   - Lane C: Full TUI, search, source copy, `$EDITOR`, `/diff`, rail, themes & accessibility (`SLICE-014`).
   - Lane D: Native single-lane Shipwright workflow (`SLICE-016`) and M2 daily-driver qualification (`SLICE-017`).
4. **M3 (`SLICE-018`–`SLICE-020`) — External Third-Party Gates & Public Distribution**: Native ChatGPT sign-in (`SLICE-018`), remote MCP browser OAuth/CIMD (`SLICE-019`), and signed multi-arch (`x86_64` + `aarch64` musl) public releases (`SLICE-020`).

## Options considered

1. **Four milestones (`M0`–`M3`) with loop-first M1 and parallel M2 lanes (chosen):** Delivers a dogfoodable coding agent in 7 slices, enables 2–3 parallel Shipwright lanes in M2, and keeps third-party gates visible without blocking daily use. Cost: adds one milestone boundary and updates slice numbering.
2. **Keep `M0`–`M2` and demote SIWC/MCP-OAuth to P1:** Simpler milestone count, but blurs the distinction between a complete local daily driver and public multi-arch/OAuth release commitments.
3. **Retain the 16-slice serial chain:** Preserves existing numbering, but guarantees slow delivery and high risk of stalling before the first real edit-test loop works.

## Consequences

- Mocha becomes usable for real daily coding work on its own repository at M1 (`SLICE-007`), cutting time-to-first-useful-loop dramatically.
- Shipwright `run-lanes` can run 2–3 independent branches in parallel throughout M2 and M3.
- SIWC, remote MCP browser OAuth/CIMD, and `aarch64` native release verification remain confirmed P0 gates for **M3 public release**, never silently dropped, while no longer blocking M2 daily-driver readiness.
