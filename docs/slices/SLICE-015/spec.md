# SLICE-015: cross-adapter continuation, thinking effort, image attachments and file-drop

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M2. Lane: lane-a-providers. Requirements: FR-007, FR-009, FR-010, FR-026, NFR-002, NFR-005, NFR-009. Prerequisites: [006](../SLICE-006/spec.md), [008](../SLICE-008/spec.md).

## User-visible result

Users switch models cleanly across any of the four API families mid-session without forwarding foreign reasoning signatures or replaying uncertain operations, control reasoning effort via `/thinking <off|low|medium|high>`, and attach images via `--image`, `/attach <path>`, or terminal file-drop path detection.

## Interfaces and behavior

Implement cross-adapter continuation ([storage-and-context.md](../../contracts/storage-and-context.md#context)): construct a compatible model view before the first request on a switched model, strip foreign opaque reasoning/signature blocks while retaining them in original durable history, preserve complete tool call/result pairs, and explain any compaction required for a smaller context window before incurring inference.

Extend `set_thinking_level` / `/thinking <off|low|medium|high>` (landed for M1 Anthropic/OpenAI Responses in `SLICE-003`/`005`/`007`) to Chat Completions and Gemini Interactions mapped through each model's declared `thinkingLevelMap` in `models.json` (with sparse override defaults for `reasoning: true` models), persisting `thinking_level_changed` and rejecting unsupported levels visibly.

Enforce shared image attachment limits across `--image <path>`, `/attach <path>`, **terminal file-drop path detection** (detecting bracketed-pasted/dropped local image paths in the composer without auto-submitting and validating them identically to `/attach`), and **local workspace image reading via `read`** (`.png`/`.jpg`/`.jpeg`/`.webp`): formats `image/png`, `image/jpeg`, `image/webp`; max 10 MiB per image; max 4 images per message; max 4096×4096 pixels; immutable SHA-256 content hash identity; conservative vision-tile token accounting; explicit error (never silent paid-model switch) when the active model lacks vision support.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 015-A01 | Cross-adapter switch (4 families) | Foreign reasoning signatures never forwarded; complete tool exchanges and original history preserved. |
| 015-A02 | Switch to smaller context window | Explains required compaction before paid inference; preserves taint and grants. |
| 015-A03 | `/thinking` effort mapping | Valid levels serialize per adapter; null/unsupported model mappings fail explicitly without silent fallback. |
| 015-A04 | Image attachments, `read` on local images & terminal file-drop | Valid PNG/JPEG/WebP within byte/pixel/count limits attach via CLI, `/attach`, `read`, or bracketed dropped path; oversized/unsupported/non-vision models fail clearly. |
| 015-A05 | Switch with unresolved operation | Switching models never clears `outcome unknown` or authorizes replay of an uncertain side effect. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-015`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-015/evidence/`.

## Dependencies and stop conditions

006 compaction and 008 all four API families are required. Binary Wayland/X11 clipboard image paste and Kitty/Sixel graphics remain post-M3.
