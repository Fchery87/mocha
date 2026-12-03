# Verification plan

Dated December 3, 2026 (aligned with PRD Revision 6 and Architecture Revision 8). All Rust application checks below are PLANNED. Documentation, slice-graph, permission-matrix, and schema checks establish internal consistency only. The maintainer owns acceptance. Keep commands, raw outputs, build revision, environment, timestamps, and failures under each slice's evidence directory when implemented. Never replace actual output with an agent-written success narrative.

## Requirement coverage (35 requirements)

Each row identifies required evidence. The first applicable slice establishes the check, and later slices rerun it where behavior changes. P0 release gates remain those in the PRD.

| Requirement | Slice | Required evidence |
| --- | --- | --- |
| FR-001 | 001 | Real PTY mock stream, failure/retry, quit, fallback and terminal restoration |
| FR-002 | 004, 005 | State-machine cancellation races under full buffers, 30-second blocked-delivery interruption, step/tool/time limits, informational token usage without a cumulative cap, model request limits, loops, queues and actual child escalation |
| FR-003 | 002, 004, 005 | Real headless stdout/stderr/JSON and every exit code, unavailable approval/input |
| FR-004 | 004, 010 | Harness-owned read ledger (no model-supplied `observation_id`), 1-step atomic new-file creation, flat `bash`/`bash_output`/`bash_status`/`bash_kill`, rich `grep`/`ls`, stale/partial reads, path/link races, atomic per-file publication, second-file patch failure, and M2 approval-gated `web_fetch` |
| FR-005 | 004, 007 | Durable intent/result evidence and independent real verification command |
| FR-006 | 003, 008 | Guided M1 setup (Anthropic + OpenAI Responses + Custom) and M2 12-provider catalog, model/default selection, schema/import, last-good/discovery and missing limits |
| FR-007 | 003, 008, 015 | M1 Anthropic Messages + OpenAI Responses and M2 Chat Completions + Gemini Interactions fixtures for text/tool/reasoning/image/cache/error profiles |
| FR-008 | 008, 018 | Actual Mocha SIWC registration, eligible account inference, refresh, logout/revocation and failure cases (M3 gate) |
| FR-009 | 006, 015 | Effective capacity, compaction failure, manual `/compact` & `/clear`, complete exchanges, switch views and opaque-state isolation |
| FR-010 | 002 | Lock contention, read-only resume, crash boundaries and unknown effects without repeat execution |
| FR-011 | 004, 009 | Scoped grants, persistent per-workspace rules, auto reflection without authority escalation, the four-mode matrix and unattended refusal, explicit-deny priority, headless refusal and hard blocks |
| FR-012 | 004, 012 | Real filesystem/network-off/loopback-only/scoped-network/descriptor/environment escape attempts and unavailable-profile refusal |
| FR-013 | 004, 010 | Untrusted repo cannot execute config; changed trust hashes require renewed approval |
| FR-014 | 011 | Exact coverage/exclusion matrix, external edits, ENOSPC, partial restore and no source-Git changes |
| FR-015 | 012 | Hostile content exercises actual authorization, secret, `web_fetch`, and outbound boundaries |
| FR-016 | 013, 019 | Both revisions × both transports (M2 stdio + static-bearer HTTP; M3 browser OAuth/CIMD/DCR), pagination, cache/schema changes and uncertain remote effects |
| FR-017 | 006 | Global/nested precedence, changes, batch scopes, size and symlink boundaries |
| FR-018 | 007 | Plain TUI PTY, `@` mentions, `!` shell escape, resize, honest progress, color degradation and keyboard cancellation |
| FR-019 | 014 | Scroll anchor, source copy, clipboard fallback, search, `ctrl+g` `$EDITOR`, `/diff`, rail, welcome, themes and keyboard/inline parity |
| FR-020 | 003, 010 | Credential entry/env/keychain, no plaintext fallback, read-only startup and explicit setup writes |
| FR-021 | 007, 020 | Doctor reports actual evidence/capabilities and unavailable checks honestly |
| FR-022 | 001, 002, 005 | Negotiation, correlated event ordering (including live streaming & workflow events), bounded-channel stress and dependency checks |
| FR-023 | 020 | Both static targets (`x86_64` + `aarch64`), clean install, checksums/signatures/provenance and protected publication (M3 gate) |
| FR-024 | 008 | Dated standard-endpoint notices, no Coding Plan preset or unsupported access claim |
| FR-025 | 016, 017 | Built-in single-lane Shipwright commands (`/workflow` through `/retro` + side doors), `AGENTS.md` discovery, mode pairing, evidence-backed `/build` done gates, `/ship` human approval, `/learn` updates, durable stage resume, and Rail/Top-Bar display |
| FR-026 | 003, 004, 005, 006, 007, 010, 014, 015 | System-prompt harness fixtures, Anthropic/OpenAI prompt-cache breakpoints & hit reporting, live `tool_output_delta`/`thinking_delta`/`usage_updated`, `@` mentions, `!` shell escape, `/compact`/`/clear`/`/diff`/`/thinking`, `ctrl+g` `$EDITOR`, loopback containment, `web_fetch`, and terminal file-drop path detection |
| NFR-001 | 001 onward | Raw reproducible performance results with split in-process harness, durable `fsync`, shadow-Git checkpoint, and calibrated RSS budgets |
| NFR-002 | 002, 004, 011 | SIGKILL, torn record, ENOSPC/EIO, effect-before-result, migration/restore failure injection |
| NFR-003 | Every slice | Observed outbound destinations match explicit actions; no telemetry |
| NFR-004 | 001, 020 | Actual resolved feature graph, license/advisory/source checks and clean-room review |
| NFR-005 | 007, 017 | Deterministic mechanics plus separately graded real single-file (M1) and multi-file/workflow (M2) edit-test-repair tasks |
| NFR-006 | 012, 013 | Real enforcement adversarial suite including inherited resources, `web_fetch` SSRF, and hostile MCP |
| NFR-007 | 002, 003 | Versioned fixtures, retained originals, failed/newer schema migration outcomes |
| NFR-008 | 007, 014 | Keyboard, NO_COLOR, reduced motion, 80×24, missing OSC and terminal restoration |
| NFR-009 | 003 onward | Known secrets absent from config/logs/JSON/spill/checkpoints/child environments, including chunk boundaries |

## Performance protocol

Per [ADR-0007](adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md), interpret MB as 1,000,000 bytes. Candidate reference host is Linux x86_64 with committed calibration manifest recording terminal emulator/version, PTY size, kernel, filesystem/mount options, CPU governor, thermal state, toolchain, and selected features before accepting results. Missing metadata invalidates a run.

Use the release build with declared optimization/LTO settings and the same actual features for comparisons. No provider credentials or paid requests. Warm startup uses 10 warmups and 100 measured launches per batch, three independent batches. Cold launch is reported separately. Measure process launch to the PTY's observable input-ready acknowledgement, not `--version`.

Use a fixed 100×30 PTY. Measure keypress-to-painted-response p99 over 1,000 injected keystrokes after warmup. Idle RSS includes the in-process engine and provider/config state after 30 seconds idle, sampled for 60 seconds (≤ 12 MB target for M0 mock skeleton; empirically calibrated in M1/M2 with lazy loading and ≤ 24 MB hard ceiling). Streaming uses 200 text chunks per second, 8 UTF-8 bytes per chunk, for 60 seconds, with a fixed ten-tool-event script.

The resume fixture contains 10,000 versioned records, with 1 KiB text payloads on text records and a declared 10% tool/evidence record mix. Record exact byte size and fixture hash.

**Split tool-overhead accounting (honest measurement, no hidden I/O):**
1. **In-process harness overhead (p95 ≤ 1 ms):** Policy evaluation, harness read-ledger validation, argument parsing, serialization, and protocol dispatch — excluding OS disk sync, subprocess/git spawn, and intrinsic tool runtime.
2. **Durable mutation persistence overhead (p95 ≤ 15 ms, calibrated M1):** Intent append + `fsync`, result append + `fsync`, and atomic file/dir sync on reference storage.
3. **Covered shadow-Git checkpoint creation (p95 ≤ 75 ms, calibrated M2):** Pre-mutation covered snapshot staging and commit on a fixed 1,000-file reference repository.

All three components are measured and recorded in raw JSON; never drop `fsync` or checkpoints to meet a budget. If valid batch medians differ by more than 10%, investigate and rerun under corrected conditions. Shared-runner CI is functional-only until a stable benchmark runner is calibrated.

## Execution evidence

CI uses deterministic mock providers and isolated loopback fixtures with no external route or credentials. Add bounded fuzzing when untrusted parsers land (60 seconds per target in scheduled CI with seeds and crashing inputs retained). PTY checks drive the actual binary.

Real coding acceptance uses a disposable copy of fixed task repositories (single-file tasks in M1 `SLICE-007`; multi-file refactor + Shipwright workflow tasks in M2 `SLICE-017`). Record task/version, selected model/account profile without credentials, context/tool/time budgets, resulting diff, independent test output, interventions, and outcome. Grade outside the agent-writable environment.

## Documentation and contract checks

Run these checks from the repository root (also executed automatically in `.github/workflows/ci.yml`):

- `python3 scripts/check_docs.py --self-test` — Markdown links/anchors outside `research/`, all 35 PRD headings and verification rows, all 5 normative contracts, and stale-marker detection.
- `python3 scripts/check_slices.py --self-test` — All 20 slice specs, acyclic dependencies, milestone mapping (`M0`–`M3`), parallel lane invariants, acceptance-case structure, and complete 35-requirement coverage.
- `python3 scripts/check_permission_contract.py --self-test` — Four canonical modes (`auto`, `approve`, `plan`, `unattended`) and 44 acceptance fixtures.
- `uv run --no-project --with jsonschema python scripts/check_boundary_schemas.py --self-test` (or `python3` with `jsonschema` installed) — Local Draft 2020-12 JSON schemas, positive/negative protocol/session/tool/config/MCP fixtures, CRC32C log framing, and prepared OAuth client metadata.
- `uv run --no-project --with jsonschema python scripts/check_model_schema.py` — Provider/model schema and 61-entry sanitized legacy fixture.
- `python3 scripts/check_acceptance_corpus.py` (with `rustc` installed) — Verifies fixed coding graders fail broken/stub candidates and pass reference candidates.
- `git diff --check` — Whitespace hygiene.

All of the above validate specification and fixture consistency only, never runtime implementation readiness.
