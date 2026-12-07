# SLICE-014: full TUI navigation, search, source copy, editor, diff, rail and accessibility

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-c-tui (parallel with Lanes A & B after 009/011). Requirements: FR-019, FR-018, FR-021, FR-026, NFR-001, NFR-008, NFR-009. Prerequisites: [007](../SLICE-007/spec.md), [009](../SLICE-009/spec.md), [011](../SLICE-011/spec.md).

## User-visible result

Users get the complete daily-driver [DESIGN.md](../../../DESIGN.md) terminal interface (Espresso Studio Hybrid): rock-solid scroll anchors, transcript search, truthful source copy, `ctrl+g` (`$EDITOR`), `/diff` viewer, 1-line Shipwright pipeline stepper slot, floating rounded composer & dock cards, wide rail (Workflow, Tasks, Changed, Checkpoints), welcome screen, Espresso dark/light themes, inline parity, and full keyboard/80×24/NO_COLOR/reduced-motion accessibility.

## Interfaces and behavior

Implement full-screen virtual scrollback with stable source-block anchors (new output and resize never jump scrolled-back readers; `End` returns to live edge) plus inline layout parity. Add literal Unicode transcript search (`ctrl+t`, `/` while scrolled) over redacted original source history without blowing idle RSS, source selection excluding gutters/wrap artifacts with truthful OSC 52 status (`copy requested` when unacknowledged; manual source-viewer fallback on unavailable clipboard), and full hostile-escape sanitization.

Add daily-driver ergonomics (FR-026): `ctrl+g` external `$EDITOR` composer editing (safe `0600` temp file in `0700` `$MOCHA_HOME/tmp`, direct exec without `sh -c`, full terminal restore on return), `/diff` grouped full-width tinted diff overlay (`get_diff` protocol method; `d` from dock), redacted `0600` prompt history (`Up`/`Down` + `Ctrl+R`), large-paste collapsing (`[Pasted N lines]` over bracketed paste), attention/completion notifications (`ui.notify`: `auto`/`bell`/`osc9`/`off` on approvals, questions, or turns > 10s), polished `@` fuzzy file/folder picker and `!` local shell passthrough, wide-screen 36-col rail (`alt+r` toggle; Tasks, Changed, Checkpoints, plus Workflow section consumed by [SLICE-016](../SLICE-016/spec.md)), Welcome screen (cup mark with 3s steam, pure-Rust pre-trust branch, trust/connection badges, recent workspace sessions), async 100 ms OSC 11 dark/light detection, reduced motion, ASCII fallback, full OSC/CSI/Bidi sanitization on all external display strings, and `insta` layout snapshots across target widths/heights.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 014-A01 | Scroll while streaming/resize | Same readable source anchor retained until explicit `End` live-edge navigation. |
| 014-A02 | Long log/search | Accurate literal Unicode match navigation over 10k-record resume fixture within bounded memory. |
| 014-A03 | Unicode/wrapped source copy & OSC 52 fallback | Copied source excludes gutters/wraps; unavailable OSC 52 offers truthful status + source-viewer fallback. |
| 014-A04 | `ctrl+g` `$EDITOR` & `/diff` overlay | Composing multi-line prompts in `$EDITOR` restores TUI cleanly; `/diff` renders full-width tinted diffs via protocol v1. |
| 014-A05 | Welcome, rail, keyboard-only & inline parity | All tasks, diffs, checkpoints, approvals and search controls reachable by keyboard at 80×24 and wide widths, in fullscreen and inline. |
| 014-A06 | Dark/light, `NO_COLOR`, ASCII, reduced motion & escape sanitization | Readable without color/motion; idle redraws stop; untrusted OSC/CSI bytes cannot forge UI or control terminal. |
| 014-A07 | Integrated TUI performance | Real full UI meets calibrated p99 keystroke (≤ 8 ms), streaming CPU (≤ 3%), and calibrated RSS ceiling. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-014`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, `insta` snapshot tests, PTY tests, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-014/evidence/`.

## Dependencies and stop conditions

007 plain TUI, 009 modes/dock, and 011 checkpoints are required. Does NOT wait on M3 SIWC (`SLICE-018`) or M3 MCP OAuth (`SLICE-019`).
