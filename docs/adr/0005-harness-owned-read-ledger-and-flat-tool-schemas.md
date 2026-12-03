# 0005: Harness-owned read ledger and flat tool schemas

Status: accepted
Date: 2026-12-03

## Context

Version 1 of `docs/contracts/tools.schema.json` required language models to echo opaque `observation_id` strings on `write` and `edit` calls, pass a `path -> observation_id` map on `apply_patch`, perform a failing `read` (yielding `ENOENT`) before creating any new file, and invoke `bash` via a top-level JSON Schema `oneOf` union (`run` vs. `status|output|kill`). Meanwhile `grep` lacked basic search flags (`case_insensitive`, `glob`, `context_lines`, `files_with_matches`).

In real coding-agent sessions across diverse providers, opaque model-supplied observation tokens cause frequent hallucinated-ID retries; forcing a dummy failing `read` before every new file doubles round trips; and top-level `oneOf` in tool schemas is rejected or degraded by OpenAI strict tool schemas, Gemini function declarations, and several OpenAI-compatible providers.

## Decision

1. **Harness-owned read ledger:** Remove `observation_id` / `observations` from model-supplied arguments on `write`, `edit`, and `apply_patch`. The engine enforces read-before-write, span coverage, redaction-gap protection, and stale-file checks internally using its session read ledger keyed by canonical path, file identity (`dev`/`ino`), and content hash.
2. **One-step atomic new-file creation:** `write` may create a non-existent file in a single call using atomic absent-target creation (`O_CREAT | O_EXCL` semantics or verified absent-before-publish) without requiring a prior failing `read`. Overwriting an *existing* file still strictly requires a current full-file observation in the read ledger.
3. **Flat, provider-compatible tool schemas:** Split `bash` into flat tools (`bash`, `bash_output`, `bash_status`, `bash_kill`) with zero top-level `oneOf` unions.
4. **Daily-driver search & fetch ergonomics:** Add `case_insensitive`, `glob`, `context_lines`, and `files_with_matches` to `grep`; add `max_depth`, `include_hidden`, and `max_entries` to `ls`; add an approval-gated, host-executed read-only `web_fetch` tool in M2.

## Options considered

1. **Harness-owned read ledger + flat tool schemas (chosen):** Preserves identical safety guarantees (no blind overwrites, no stale edits, no placeholder rewrites) while eliminating LLM ID-echo failures and cross-provider JSON Schema incompatibilities.
2. **Keep model-supplied `observation_id` and `bash` `oneOf`:** Makes observation binding visible in raw model tool calls, but severely degrades reliability and latency across frontier and mid-tier models.

## Consequences

- Read-before-write safety remains 100% enforced by the harness; internal `tool_result.read_observation` metadata stays recorded for auditability and replay.
- Tool schemas validate cleanly across Anthropic Messages, OpenAI Responses, OpenAI Chat Completions, Gemini Interactions, and all 12 built-in providers.
- New-file creation drops from 2 model round trips to 1 while still refusing to clobber an unexpected existing file.
