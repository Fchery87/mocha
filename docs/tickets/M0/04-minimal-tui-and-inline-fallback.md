# 04: Implement mocha-tui M0 welcome, Espresso palette, quit hint, and inline fallback

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [DESIGN.md](../../../DESIGN.md)
Blocked by: M0/02
Size: medium

## Goal

Implement the minimal `mocha-tui` client talking exclusively to `mocha-proto` (zero `mocha-engine` dependency): Espresso dark/light palettes, `NO_COLOR`, minimal welcome with visible mock badge, floating rounded composer, streamed reply, non-color error markers, 2-second Ctrl+C quit hint, and automatic inline fallback on fullscreen failure.

## Done when

- [ ] `mocha-tui` depends only on `mocha-core` and `mocha-proto` (zero import of `mocha-engine`).
- [ ] `--theme dark|light` overrides `MOCHA_THEME`; unsupported `--theme` values or `ui.palette` names (anything other than `espresso`) fail cleanly with a typed configuration error before entering alternate screen.
- [ ] Minimal welcome renders cleanly at 80×24 with explicit mock-provider label, accepts typed input, streams `text_delta`, renders non-color failure markers on `Failed`, and preserves readability across terminal resize and `NO_COLOR`.
- [ ] First `Ctrl+C` shows a quit hint; a second `Ctrl+C` within 2 seconds exits 0 and restores terminal state; unrelated keys do not cancel the armed quit hint.
- [ ] Unhappy path handled: injected fullscreen/alternate-screen setup failure restores terminal state and falls back cleanly to usable inline operation.
- [ ] Covers SLICE-001 cases `001-A01`, `001-A06`, `001-A07`, `001-A08`; snapshot and unit tests pass.

## Notes

- Can run in parallel with `M0/03` once `M0/02` lands (use a fake protocol handle in unit/widget tests).
- Never use periodic repaint timers while idle (0 repaints when nothing changes).
