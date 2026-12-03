# 0007: Separate harness overhead from I/O and checkpoint budgets

Status: accepted
Date: 2026-12-03

## Context

PRD Revision 5 required per-tool overhead `≤ 1 ms` while explicitly including durable `fsync()` calls (dispatch intent, tool result, file and directory sync), Landlock/seccomp setup, and shadow-Git checkpoint creation — with no amortization or subtraction. It also set an uncalibrated `≤ 12 MB` idle RSS target for an all-in-one static binary bundling `tokio`, `reqwest`/`rustls`, `ratatui`, `tree-sitter-bash`, `rmcp`, `keyring`, and provider metadata.

On real Linux ext4 storage, a single `fsync()` routinely takes 1–10 ms and a shadow-Git snapshot takes 15–100+ ms. Keeping a physically impossible composite budget as a hard release gate would either stall delivery indefinitely or create pressure to weaken durability/safety.

## Decision

Keep strict, honest measurement of **all** safety and persistence costs, but split NFR-001 tool latency into three transparent, independently tracked budgets instead of one impossible composite number:

1. **In-process harness overhead (p95): `≤ 1 ms`** — policy evaluation, read-ledger checks, argument validation, serialization, queue/protocol dispatch (excluding OS disk sync, subprocess/git spawn, and intrinsic tool runtime).
2. **Durable mutation persistence overhead (p95): measured & calibrated in M1 (initial target `≤ 15 ms` on reference ext4 SSD)** — intent + result append + `fsync` + atomic file/dir sync.
3. **Covered shadow-Git checkpoint creation (p95): measured & calibrated in M2 (initial target `≤ 75 ms` on reference 1k-file repo)** — pre-mutation covered snapshot staging and commit.
4. **Idle RSS:** Target `≤ 12 MB` for M0 mock skeleton; calibrate the full M1/M2 integrated target empirically in `SLICE-001`/`SLICE-007` (hard ceiling `≤ 24 MB` unless revised explicitly) with lazy-loading of heavy optional tables (tree-sitter grammars, catalog metadata, MCP clients) so idle memory stays genuinely lean.

## Options considered

1. **Split harness overhead from OS `fsync` and shadow-Git checkpoint budgets (chosen):** Preserves 100% visibility into durability and safety costs while making every CI gate physically realistic and honest.
2. **Keep single `≤ 1 ms` composite gate:** Guaranteed to fail on real ext4 storage unless durability (`fsync`) or checkpoints are silently bypassed.
3. **Drop tool-overhead budgets entirely:** Loses regression control over harness bloat.

## Consequences

- Every safety, `fsync`, and checkpoint cost remains measured and stored in raw benchmark JSON; nothing is hidden.
- CI performance gates can actually pass reliably without weakening NFR-002 durability or FR-014 checkpoints.
- Lazy initialization of `models.dev` snapshot, `tree-sitter-bash`, and MCP clients becomes an explicit architectural guideline to protect startup time and idle RSS.
