# 09: Implement config/legacy import, cross-process locking, credentials, and redaction

Spec: [SLICE-003](../../slices/SLICE-003/spec.md) · [Providers Contract](../../contracts/providers-and-mcp.md#connections-and-model-selection) · [Storage Contract](../../contracts/storage-and-context.md#shared-state-across-processes)
Blocked by: M1/07
Size: medium

## Goal

Implement validated user/model configuration loading (including the 61-entry legacy fixture), cross-process revision-checked configuration locks, host credential resolution (OS keychain + env references, zero plaintext fallback), and chunk-boundary-safe secret redaction across every output and persistence sink.

## Done when

- [ ] Loader validates `user-config.schema.json` and `models.schema.json` (including case-insensitive rejection of embedded secret/header keys and `MOCHA_HOME` `uid`/`0700` verification), imports all 61 entries from `docs/contracts/fixtures/models.legacy.sanitized.json` preserving per-model API overrides, warns once on unknown metadata fields, and rejects embedded keys, unsafe URL userinfo/query credentials, or non-HTTPS non-loopback endpoints.
- [ ] Malformed config reports path, line, and problem while preserving the last valid saved snapshot; concurrent config/default edits return explicit `state_conflict` via cross-process `flock(2)` (`O_CLOEXEC`) lock + revision check (with separate refresh lock timeout and two-phase `pending_generation` for auth bundles).
- [ ] Credentials resolve deterministically at the host boundary from each connection's explicit `credential_source` (`keychain:<id>` or `env:<VAR_NAME>`) so ambient env vars never silently shadow keychain entries; wrappers implement redacted `Debug`/`Display` + `zeroize`; unavailable Secret Service keeps env BYOK usable and fails protected-entry clearly with zero plaintext fallback.
- [ ] Redactor scrubs raw, standard Base64, and URL-encoded forms of known harness credentials across TUI, stdout, `--json`, logs, spill files, and diagnostics — proven including credentials split across arbitrary stream chunk boundaries (`003-A05`).
- [ ] Unhappy path handled: changing a provider's endpoint requires explicit reconnection approval before attaching credentials; cross-origin HTTP redirects never forward auth headers (`003-A08`).
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Can run in parallel with `M1/08`.
