# 18: Implement plain TUI live workflow, OSC sanitization, @ mentions, ! escape, and M1 slash commands

Spec: [SLICE-007](../../slices/SLICE-007/spec.md) · [DESIGN.md](../../../DESIGN.md) · [Runtime Slash Commands](../../contracts/runtime.md#authoritative-built-in-slash-commands)
Blocked by: M1/15, M1/16, M1/17
Size: medium

## Goal

Build out the plain daily-driver TUI over `mocha-proto`: top bar with live context meter, honest pour progress, live `tool_output_delta` / `thinking_delta` / `usage_updated` rows, diff tints, basic approval prompts, hostile OSC/CSI escape sanitization, `@` fuzzy workspace mentions, `!` user shell escape, and M1 slash commands.

## Done when

- [ ] Top bar displays folder/branch (read via pure-Rust `.git/HEAD` pre-trust; zero `git` spawn in untrusted repos) and live context meter from `usage_updated`; the pour pulses honestly when total work is unknown (zero fabricated percentages) and clears OSC 9;4 progress on every terminal outcome (`007-A03`).
- [ ] Live `tool_output_delta`, `thinking_delta`, tool diffs (full-width `ok_bg`/`bad_bg` tints), and evidence-backed turn receipts (`done · not verified` when no check ran) render cleanly at 80×24, across resize, and under `NO_COLOR` / ASCII; bracketed paste (`DEC 2004`) prevents multiline paste auto-submission, and `Ctrl+J` / `\`+`Enter` provide newline fallbacks alongside `Shift+Enter` (`007-A04`).
- [ ] `@<query>` opens fuzzy workspace file/folder completion backed by `ignore` (respects `.gitignore`, never escapes workspace); `!<cmd>` routes via protocol v1 `run_user_shell` and renders `! USER SHELL` output cleanly distinct from agent tool calls (`007-A02`).
- [ ] Core M1 slash commands (`/model`, `/thinking`, `/compact`, `/clear`, `/cost`, `/resume`, `/sessions`, `/help`) route exclusively through protocol v1 or shared host services.
- [ ] Unhappy paths handled: untrusted model/file/tool/`!<cmd>` bytes AND external display strings (workspace paths, Git branch/repo names, approval previews) containing hostile OSC/CSI/control sequences (including split across stream chunks) or Unicode Bidi overrides are neutralized before rendering so only Mocha controls terminal state (`007-A04`).
- [ ] PTY tests verify rendering, resize, cancellation, approvals, and terminal restoration on all exit paths.

## Notes

- Keep `mocha-tui` strictly isolated from `mocha-engine` internals (enforced by dependency guard).
