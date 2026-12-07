# Mocha — DESIGN.md

**Status:** Approved AAA TUI design specification (**Espresso Studio Hybrid**), reconciled December 5, 2026. [PRD](docs/02-prd.md) (Rev 6), [runtime contract](docs/contracts/runtime.md), [tools & policy contract](docs/contracts/tools-and-policy.md), and [Shipwright workflow contract](docs/contracts/shipwright-workflow.md) govern scope and behavior. Visual diagrams below define intended components and exact layout contracts, not implemented runtime evidence.

**Scope summary:** Fullscreen with the **Espresso** palette (Espresso Dark + Oat Milk Light) is the default; `--inline` is the fallback. **Built-in single-lane Shipwright workflow (`FR-025`)** with the 1-line pipeline stepper, live streaming (`tool_output_delta`, `thinking_delta`, `usage_updated`), `@` fuzzy workspace mentions, `!` direct user shell passthrough, `ctrl+g` (`$EDITOR`), `/compact`, `/clear`, `/diff`, `/thinking`, checkpoints/`/rewind`, and approval-gated `web_fetch` (`FR-026`) are in M1–M2 MVP scope. Focus mode, multi-agent command center, multi-branch worktree `run-lanes`, custom agents/skills, alternate user palettes, inline pixel image protocols, arbitrary key remapping, and screen-reader mode remain post-MVP unless separately specified. Dark/light themes, full keyboard navigation, `80×24` legibility, reduced motion, ASCII fallback, and `NO_COLOR` are required in MVP.

Interactive visual prototypes of this design live in [prototypes/mocha_tui_demo.py](prototypes/mocha_tui_demo.py) (TrueColor terminal) and [prototypes/showcase.html](prototypes/showcase.html) (browser studio). The [architecture](docs/04-architecture.md) and [Shipwright tickets](docs/tickets/README.md) govern implementation order.

---

## 1. Design Philosophy: Espresso Studio Hybrid

Mocha's interface fuses three complementary disciplines into one unmistakable identity:

1. **Warm Architectural Minimalism *(Espresso Studio soul)*.** Deep roasted-obsidian tonal surfaces (`#110F0E` → `#181513` → `#221E1B`) paired with **crema copper** (`#E5A96A`) in dark mode, and warm **Oat Milk paper** (`#FAF6F1` → `#F2EBE2` → `#E8DFD3`) paired with **roast copper** (`#B36222`) in light mode. Calm, tactile authority — never harsh neon hacker green or generic slate-blue.
2. **Borderless Transcript, Framed Interactions *(Velvet Noir spatial contrast)*.** The conversation transcript uses **tonal elevation bands and 1-cell left rails (`▎`)** with zero outer boxes, so every line of prose, code, and diff copies cleanly without border artifacts. Interactive surfaces that demand attention — the **floating rounded composer card (`╭─╮`)**, **approval dock**, **`@` / `/` pickers**, and **rewind preview** — use crisp rounded frames so your focus snaps immediately to what is interactive.
3. **Industrial Telemetry Clarity *(Carbon Precision discipline)*.** When a Shipwright workflow stage is active, a razor-sharp **1-line Shipwright Pipeline Stepper** docks beneath the header so you see your exact engineering stage and evidence gate (`GATE: TESTS ✓` vs `GATE: NOT VERIFIED`) at a glance. Every tool call reports right-aligned tabular telemetry (`3ms · ledger#14`, `+31 -8 · cp-03 · 11ms`, `ev#09 · 1.8s`).
4. **Nothing That Needs You Can Scroll Away.** Approvals, `/ship` irreversible gates, taint notices, and interactive `ask_user` prompts dock flush above the floating composer until resolved.
5. **Honesty Over Theater.** Unknown completion shows **The Pour** kinetic activity wave — never an invented percentage. Unverified mutations show `done · not verified`, never `done!`. Unresolved crash effects show `outcome unknown`.
6. **Quiet by Default, Detail on Demand.** Thinking traces and read batches collapse cleanly and expand on one key (`ctrl+o`). Nothing animates when idle.
7. **Light Means Light.** Every repaint stays inside the §11 budgets (≤ 8 ms p99 keystroke, ≤ 3% streaming CPU, 0 idle timers).

---

## 2. Screen Anatomy (Full — Espresso Studio Hybrid)

```text
 ◈ MOCHA │ mocha main                               AUTO   sonnet-4 · ▓▓▓░░░ 42% · 84% cache    ← Header (1)
 SHIPWRIGHT  ✓ context ─ ✓ sharpen ─ ✓ spec ─ ✓ tickets ─ ● BUILD T-04 ─ ○ verify ─ ○ ship  GATE: TESTS ✓  ← Stepper (0–1)
──────────────────────────────────────────────────────────────────────────────────────────────── ← Hairline (1)
▎ Implement atomic O_EXCL new-file creation in write tool & add stale-hash guard     14:22 │  WORKFLOW          FR-025
                                                                                           │  Stage   build (auto)
  ◌ Thinking (medium · 1.2s) Read ledger tracks canonical path + blake3 hash…              │  Ticket  T-04 Read ledger
                                                                                           │  Gate    ✓ tests passing
▎ ✓ read  crates/mocha-tools/src/write.rs (lines 1-142)                   3ms · ledger#14  │          ev#09 · 18/18
▎ ✓ edit  crates/mocha-tools/src/write.rs                            +31 -8 · cp-03 · 11ms │
▎   - let mut f = File::create(&canonical)?;                                               │  TASKS                 3/4
▎   + let mut f = OpenOptions::new().write(true).create_new(true).open(&canonical)?;       │  ✓ Failing stale-edit test
▎   + f.sync_all()?; sync_parent_dir(&canonical)?;                                         │  ✓ Canonical path ledger
                                                                                           │  ● Atomic write O_EXCL
▎ ⠸ bash  cargo test -p mocha-tools -- --nocapture                  live · 1.8s · net-off  │  ○ Verify workspace suite
  ┃   Compiling mocha-tools v0.1.0 (/workspace/crates/mocha-tools)                         │
  ┃ test write::tests::creates_brand_new_file_without_prior_read ... ok                    │  CHANGED           3 files
  ┃ test write::tests::rejects_stale_observation_after_external_edit ... ok                │  engine/ledger.rs  +48 -12
                                                                                           │  tools/edit.rs    +19 -4
  Updated write.rs to create brand-new targets atomically via create_new(true) + fsync.    │  tools/tests.rs   +62 -0
                                                                                           │
   EVIDENCE  18 passed · 0 failed · write.rs sha:9f4c2b · durable fsync 6ms   ev#09 · 1.8s │  CHECKPOINTS        Ctrl+Z
                                                                                           │  ◆ cp-03 pre-edit ledger
  ∙∘●∘∙·· Running cargo test -p mocha-tools · 1.8s      Esc stop · Tab queue · ^⏎ interject│  ◇ cp-02 red baseline
                                                                                           │  Sandbox net-off · trusted
  ╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
  │ ❯ Queue a follow-up (Tab) or interject (Ctrl+Enter)…█                                                            │
  │ ◈ build · T-04   auto   sandbox:net-off   sonnet-4 [med]                         @file · !sh · ^G editor · ^Z cp │
  ╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

**Regions, top to bottom:**

| Region | Height | Visibility & Purpose |
|---|---|---|
| **Header Bar** | 1 | `Surface` band. Left: `◈ MOCHA`, workspace name & branch (plus stage pill when stepper is hidden/narrow). Right: permission mode badge (`AUTO`/`APPROVE`/`PLAN`/`UNATTENDED`), active model, segmented context meter, prompt cache hit rate. |
| **Shipwright Stepper** | 0–1 | `Well` band. Shown **only** when `workflow_stage != "none"` and width ≥ 80 cols. Displays the live single-lane Shipwright loop (`context → sharpen → spec → tickets → build → verify → review → ship`) and right-pinned **Gate** badge (`GATE: TESTS ✓` / `GATE: NOT VERIFIED` / `GATE: FAILING`). Absent in freeform sessions (`stage: none`). |
| **Hairline** | 1 | Crisp 1-cell horizontal divider (`─`) separating top chrome from the scrollable workspace. |
| **Transcript + Rail** | Fills | Borderless `Canvas` scrollback with `▎` rails and tonal prompt bands. On widths ≥ 140 cols (`ui.rail = "auto"`), a borderless 36-col `Surface` **Inspector Rail** sits on the right separated by a single dim `│` (toggleable anytime via `alt+r`). |
| **Dock** | 0–6 | Rounded floating card (`╭─ ... ─╮`) anchored directly above the composer whenever Mocha needs you: permission approvals, `/ship` irreversible gates, `ask_user` questions, `@` file picker, `/` command palette, or `ctrl+z` rewind preview. Absent when idle. |
| **The Pour** | 1 | Kinetic copper-dot shimmer (`∙∘●∘∙··`) + honest activity verb + elapsed timer + live turn hints (`Esc stop · Tab queue · Ctrl+⏎ interject`). Blank hairline or collapsed when completely idle. |
| **Floating Composer Card** | 4+ | Rounded `╭─╮` card with two internal bands: (1) upper `Surface` input row (`❯`) that grows cleanly for multi-line prompts, and (2) lower `Elevated` unified status strip carrying active Shipwright stage, permission mode, containment profile (`net-off` / `loopback` / `net-on`), model + thinking level, and contextual key hints. |

**Fullscreen default & Inline fallback:**
- **Full (`ui.layout = "full"`):** Runs in the terminal alternate screen. Mocha owns virtual scrollback, anchor stability, transcript search, and source-clean OSC 52 selection. On normal exit, Mocha prints a concise one-line receipt to normal scrollback:
  `◈ mocha · s-9a2f · 2 turns · +129 -16 · tests ✓ (ev#09) · resume: mocha --resume s-9a2f`
- **Inline (`--inline` or `ui.layout = "inline"`):** Renders the exact same transcript rows, evidence receipts, dock decisions, and composer directly into native terminal scrollback. Omits the right rail and fixed top bar (status/mode/stage remain visible inside the composer's bottom strip). Fullscreen initialization failure automatically restores terminal state and falls back to inline mode (`FR-001`).

---

## 3. Visual Language

### 3.1 Color Tokens (`espresso` — Required MVP Palette)

Every color token is paired for **Espresso Dark** and **Oat Milk Light**, with deterministic 256-color and 16-color degradations:

| Token | Espresso Dark | Oat Milk Light | 256 / 16 Fallback | Semantic Role |
|---|---|---|---|---|
| `canvas` | `#110F0E` | `#FAF6F1` | 233 / default | Primary terminal canvas Mocha paints |
| `surface` | `#181513` | `#F2EBE2` | 234 / default | Header bar, right rail, user prompt band, composer input well |
| `elevated` | `#221E1B` | `#E8DFD3` | 235 / reverse | Composer bottom chrome strip, active dock body, hovered picker rows |
| `well` | `#0B0A09` | `#EFE8DF` | 232 / default | Recessed wells: Shipwright stepper bar, live `bash` & `!` shell output |
| `hairline` | `#362E28` | `#D5C8B8` | 237 / bright black | Structural hairlines (`─`, `│`), composer card frame, empty meter segments |
| `text` | `#F3EDE5` | `#221C18` | 255 / default | Primary prose, code, active targets, headings (bold `text`) |
| `secondary` | `#B8ADA2` | `#574D44` | 249 / default | Secondary labels, tool verbs, reasoning prose, completed tasks |
| `muted` | `#7D736A` | `#8A7E72` | 243 / bright black | Timestamps, tabular telemetry (`ms`, `ev#`), inactive pipeline nodes, hints |
| `accent` | `#E5A96A` | `#B36222` | 179 / yellow | **Crema Copper** — brand `◈`, `❯`, active stage, Pour wave, active focus |
| `accent2` | `#D48C56` | `#8C4A18` | 173 / yellow | **Roast Copper** — secondary brand highlights, queued badge, subtle tags |
| `accent_bg` | `#2E2218` | `#F2E1CE` | 58 / reverse | Active stage pill tint, selected picker/checkpoint row background |
| `ok` | `#7EC692` | `#226E3F` | 114 / green | **Matcha Sage** — verified evidence, `✓`, passed tests, `+` diff lines, `AUTO` |
| `ok_bg` | `#16261B` | `#E1F1E6` | 22 / — | Added diff line tint, `EVIDENCE` & `GATE: TESTS ✓` pill backgrounds |
| `bad` | `#E27067` | `#B43830` | 174 / red | **Burnt Terracotta** — errors, `✗`, denials, hard blocks, `-` diff lines |
| `bad_bg` | `#2A1716` | `#F8E1DF` | 52 / — | Removed diff line tint, failure banner background |
| `warn` | `#ECB95F` | `#9B6309` | 215 / yellow | **Amber Crema** — approval dock border/badge, `APPROVE`, taint, `not verified`, `outcome unknown` |
| `warn_bg` | `#2D2312` | `#F7EBD7` | 58 / — | Dock header band, taint banner, held done-gate banner |
| `info` | `#7EB9C9` | `#206B80` | 109 / cyan | **Slate Cyan** — containment profile (`net-off`/`loopback`), `PLAN`, `! USER SHELL`, diff hunk headers |
| `info_bg` | `#152328` | `#E0EFF3` | 23 / — | `! USER SHELL` header badge, diff hunk header tint |
| `badge_fg` | `#14100D` | `#FAF6F1` | 232 / black | High-contrast ink inside solid status pills (`EVIDENCE`, `APPROVE`, `! USER SHELL`) |

**Strict color & contrast rules:**
- **Color is never the sole carrier of meaning.** Every status pairs color with a distinct glyph or word (`✓`, `✗`, `⚠`, `●`, `○`, `+`, `-`, `TAINTED`, `EVIDENCE`, `outcome unknown`).
- **Contrast targets:** `text` vs `canvas` and `surface` meets APCA ≥ 75 in both Espresso Dark and Oat Milk Light; `accent` on `canvas` meets APCA ≥ 60; `muted` metadata meets APCA ≥ 45.
- **Dark/light detection:** Explicit `--theme dark|light` overrides `MOCHA_THEME`, which overrides `ui.theme` in config. In `auto` mode, Mocha renders Espresso Dark immediately (zero startup block) and probes OSC 11 asynchronously with a 100 ms timeout; if a light terminal background is detected, it switches smoothly to Oat Milk Light.
- **Degradation:** TrueColor (`COLORTERM=truecolor|24bit`) → 256-color → 16-color (bands use reverse video; diff tints drop to `+`/`-` prefixes) → `NO_COLOR` (zero ANSI color escapes; structure preserved via glyphs, bold, dim, and reverse-video badges).
- **Alternate palettes** (such as Carbon Precision or Velvet Noir) remain post-MVP; MVP ships and tests **Espresso** dark + light, `NO_COLOR`, and ASCII only.

### 3.2 Brand Mark & Welcome Cup

- **Compact brand mark (header & exit receipt):** `◈ MOCHA` (`* MOCHA` in ASCII mode).
- **Welcome cup mark (heights ≥ 22 rows):** Clean single-width geometric cup drawn in `accent` (`#E5A96A` / `#B36222`) with gentle 3-second rising steam on fresh open (static under reduced motion):
  ```text
    ) (
   ╭────╮╮   MOCHA CODE
   │▓▓▓▓├╯   Terminal Coding Workbench · Built-in Shipwright
   ╰────╯    v0.1.0 · Static Linux Rust · Protocol v1
  ```
- Single-width glyphs guarantee zero East Asian / ambiguous-width misalignment across every Linux terminal emulator.

### 3.3 Glyph Set & ASCII Fallback (`ui.ascii = true`)

| Role | Unicode | ASCII | Role | Unicode | ASCII |
|---|---|---|---|---|---|
| Brand / stage | `◈` | `*` | Active / pending | `●` / `○` | `*` / `o` |
| Left rail (prompt/tool) | `▎` | `\|` | Live output well rail | `┃` | `\|` |
| Pass / fail / warn | `✓` / `✗` / `⚠` | `+` / `x` / `!` | Thinking trace | `◌` | `o` |
| Collapsed / expanded | `▸` / `▾` | `>` / `v` | Checkpoint (latest/old) | `◆` / `◇` | `*` / `o` |
| Composer prompt | `❯` | `>` | Context meter | `▓` / `░` | `#` / `.` |
| Floating card corners | `╭ ╮ ╰ ╯` | `+ + + +` | Horizontal / vertical | `─` / `│` | `-` / `\|` |
| Pour wave | `∙∘●∘∙··` | `.o*o...` | Return / keycap hint | `⏎` | `CR` |

---

## 4. Core Components & Protocol v1 Binding

Every visual element binds strictly to a [Protocol v1](docs/contracts/protocol.schema.json) event or method — `mocha-tui` never imports `mocha-engine` internals.

### 4.1 Header Bar & 1-Line Shipwright Pipeline Stepper

- **Header (`usage_updated`, `set_mode`, `select_model`):**
  - Left: `◈ MOCHA │ <repo> <branch>` (plus `build · T-04` badge if width < 80 or stepper hidden).
  - Right: `[MODE]` badge (`AUTO` ok, `APPROVE` warn, `PLAN` info, `UNATTENDED` accent), active model (`sonnet-4`), context meter (`▓▓▓░░░ 42%`), and prompt cache hit rate (`84% cache`) when reported by the provider.
  - Usage distinguishes provider-reported tokens from planning estimates; no fake billing guarantees or cumulative token caps (`FR-002`, `FR-007`).
- **Shipwright Pipeline Stepper (`workflow_changed`):**
  - Shown automatically whenever `workflow_stage != "none"`.
  - Full width (≥ 122 cols): `SHIPWRIGHT  ✓ context ─ ✓ sharpen ─ ✓ spec ─ ✓ tickets ─ ● BUILD T-04 ─ ○ verify ─ ○ review ─ ○ ship` + right-aligned evidence gate badge (`GATE: TESTS ✓`, `GATE: NOT VERIFIED`, or `GATE: FAILING`).
  - Standard width (80–121 cols): collapses completed predecessors (`SHIPWRIGHT  ✓×4 ─ ● BUILD T-04 ─ ○ verify ─ ○ review ─ ○ ship`) + gate badge.
  - Side doors (`/debug`, `/vet`, `/decide`, `/handoff`) display `SHIPWRIGHT  ◆ DEBUG` (etc.) in `accent_bg` alongside the active mode pairing.

### 4.2 Transcript Blocks (Borderless & Source-Clean)

1. **User Prompts (`prompt_accepted`):** Full-width `Surface` tonal band with a 1-cell `accent` left rail (`▎`) and right-aligned timestamp (`14:22`). Zero box borders.
2. **Direct User Shell Passthrough (`!<cmd>`, `FR-026`):** Distinct `info` (`! USER SHELL`) badge + `Well` output block tagged `user-initiated · exit 0 · 14ms` so user commands are never mistaken for agent tool calls.
3. **Thinking Trace (`thinking_delta`):** Subtle italic 1-line collapsible summary (`◌ Thinking (medium · 1.2s) …`); `ctrl+o` expands full streamed reasoning.
4. **Tool Calls & Tabular Telemetry (`tool_requested`, `tool_started`, `tool_result`):**
   - Single-line row with `▎` status rail + glyph (`✓` / `✗` / `⚠` / spinner) + tool name + concise target + right-aligned tabular telemetry (`3ms · ledger#14`, `+31 -8 · cp-03 · 11ms`).
   - Built-in edits (`edit`, `write`, `apply_patch`) show up to 3 inline tinted diff lines (`ok_bg` / `bad_bg`) with `ctrl+o` or `/diff` to view full hunks.
   - Live `bash` (`tool_output_delta`) streams inside a bounded `Well` block with a `┃` copper rail (auto-caps visible preview lines, spilling oversized logs with a readable path reference per `FR-009`).
5. **Evidence Receipts & Done Gates (`evidence`, `turn_finished`):**
   - Every completed turn with tool/check evidence ends with a crisp `EVIDENCE` strip backed by real `evidence_id` records (`18 passed · 0 failed · sha:9f4c2b · durable fsync 6ms   ev#09 · 1.8s`).
   - In Shipwright `build` stage, if edits occurred after the last passing check, Mocha renders an amber `DONE GATE HELD · done · not verified` banner (`FR-025`).
   - On resumed interrupted operations lacking durable results, Mocha renders `⚠ outcome unknown` (`FR-010`, `NFR-002`).
6. **Compaction Divider (`compaction_status`):** Clean horizontal rule (`── compacted 148k → 24k · original history preserved above ──`). Original history stays scrollable in the TUI; taint and permissions never reset.
7. **Scroll Lock:** Scrolling away from the live edge pins the exact source block anchor (new streaming chunks and terminal resizes never yank the reader) and displays a floating pill (`↓ 14 new lines · End`).

### 4.3 The Pour (Honest Activity Strip)

Sits directly above the floating composer card while a turn is active:
- **Unknown completion:** Warm copper shimmer wave (`∙∘●∘∙··`) + active verb/target + live elapsed seconds (`Running cargo test -p mocha-tools · 1.8s`). Never invents a percentage.
- **Measured progress** (e.g., multi-file patch staging or known test count): displays exact ratio (`18/24 tests`).
- **Terminal progress mirror:** Emits OSC 9;4 indeterminate/determinate progress when supported and **always clears** on `Done`, `Failed`, `Interrupted`, `BudgetExhausted`, and exit (`FR-018`).
- **Queued follow-up pill (`queue_followup`):** When messages are queued (up to 16), displays `QUEUED 1/16  "<preview>"  [Ctrl+X cancel]` directly above The Pour.

### 4.4 Floating Rounded Composer Card

A softly framed `╭───╮` / `╰───╯` card anchored at the bottom:
- **Top band (`Surface`):** `❯` copper caret + multi-line text buffer (`Shift+Enter`, `Ctrl+J`, or trailing `\` + `Enter` newline; `Enter` send/queue; `ctrl+g` open in `$EDITOR` via safe `0600` temp file in `$MOCHA_HOME/tmp` invoked without `sh -c`). Bracketed paste (`DEC 2004`) is mandatory from M1 so pasted text never auto-submits; M2 collapses oversized pastes into expandable `[Pasted N lines]` chips. Supports `@<query>` workspace mentions, `!<cmd>` user shell escape (`run_user_shell`), `/<cmd>` slash commands, and terminal file-drop path detection.
- **Bottom unified chrome band (`Elevated`):** Compact, scannable single line showing:
  - Left: `◈ <stage>` (or `freeform`), permission mode, containment profile (`net-off` / `loopback` / `net-on`), model + thinking level (`sonnet-4 [med]`).
  - Right: contextual shortcuts (`@file · !sh · ^G editor · ^Z rewind`).
- **2-second Ctrl+C quit arming:** Pressing `Ctrl+C` cancels active work and replaces the bottom chrome with `Press Ctrl+C again within 2s to quit (other keys keep armed)` in `warn` contrast (`FR-001`).

### 4.5 The Dock (Approvals, `/ship` Gate, Questions, Pickers & Rewind)

Docked flush above the floating composer in a matching rounded frame (`╭─ ... ─╮`) so it can never scroll out of view:
- **Permission & `/ship` Approval (`approval_required` → `respond_approval`):**
  - Header band in `warn_bg` with `⚠ APPROVAL REQUIRED`, tier/reason (`/ship irreversible action`, `uncovered path (.env)`, or `tainted session`), and `Esc deny`.
  - Body shows exact effective command/arguments, target paths, containment profile, and remote destination — **never** secrets (`NFR-009`).
  - Tactile keyboard options: `[Y] Approve once` · `[S] Session grant` · `[P] Persistent rule` (when eligible) · `[D] Inspect diff` · `[N] Deny` (plus `1`–`5` / arrow keys + `Enter`).
  - In `unattended` mode, Mocha **never** opens a waiting dock; it stops cleanly with a typed `approval_required` explanation (`FR-011`).
- **Interactive Question (`question_required` → `respond_question`):** Same rounded dock frame with selectable options or freeform input; `Esc` dismisses without authorizing.
- **Rewind Preview (`ctrl+z` → `preview_rewind` / `rewind`):** Lists shadow-Git checkpoints, lets user choose `[1] Code + Chat`, `[2] Code only`, or `[3] Chat only`, and explicitly discloses **Covered** files vs **Excluded** paths (`.env`, `target/`, gitignored files) and non-reversible external effects (`FR-014`).
- **Fuzzy `@` Mention & `/` Command Pickers:** Anchor cleanly above the composer; `@` respects `.gitignore` via `ignore` and never escapes the workspace (`FR-026`).

### 4.6 Wide Inspector Rail (`≥ 140 cols`, `alt+r`)

Borderless 36-col `Surface` column on the right with four MVP sections separated by crisp hairlines:
1. **WORKFLOW (`FR-025`):** Active stage, paired mode, bound ticket ID & title, live evidence gate (`✓ tests passing` / `⚠ not verified` / `✗ checks failing`) + latest `evidence_id`.
2. **TASKS (`todo_updated`):** Live checklist (`✓` done, `●` active, `○` pending) with completion ratio (`3/4`).
3. **CHANGED:** Modified workspace files with `+added` / `-removed` line stats (`Enter` opens `/diff` focused on that file).
4. **CHECKPOINTS (`checkpoint_created`):** Latest shadow-Git checkpoints (`◆ cp-03` with `Ctrl+Z` hint), active containment profile (`net-off` / `loopback` / `net-on`), and workspace trust badge (`trusted` / `untrusted`).

*(Note: No "Agents" section is shown in MVP because multi-agent orchestration is post-M3 per PRD §3.2.)*

---

## 5. Screens Beyond the Conversation

### 5.1 Welcome & First-Run Guided Setup (`FR-006`, `FR-020`)

- **Configured workspace:** Displays the Espresso cup mark, workspace path + Git branch (read via pure-Rust `.git/HEAD` pre-trust; never spawning `git` in an untrusted repo) + trust state (`trusted ✓` / `untrusted`), active provider connection + model (`Anthropic · claude-sonnet-4 · keychain ✓`), active Linux containment probe (`Landlock + seccomp active · net-off`), Shipwright repo status (`AGENTS.md detected · 3 ready tickets · /workflow`), and up to 3 recent sessions (`[1]`–`[3]` to resume).
- **Fresh install (no provider connected):** Opens the guided **Provider Catalog** flow directly inside the TUI (Anthropic, OpenAI Responses, Custom in M1; full 12-provider catalog in M2) — secure API key input (masked, stored in OS keychain or named env var, never plaintext config), explicit coding-model selection, and optional saved default. Never displays a mock reply as a connected provider response.
- **M0 walking skeleton (`FR-001`):** Displays an unmistakable `MOCK PROVIDER` badge so synthetic replies are never confused with real inference.

### 5.2 Full-Width `/diff` Overlay (`get_diff`, `FR-026`)

- Opens from `/diff`, `d` inside an approval dock, or selecting a file in the Rail.
- Full-width header shows changed file count and `+N -M` totals, interactive file switcher tabs (`[1] ledger.rs`, `[2] edit.rs`), cyan hunk headers (`info_bg`), and full-width `ok_bg`/`bad_bg` unified diff lines without wrapping borders so source lines copy cleanly.
- Keys: `j`/`k` or arrows scroll, `Tab`/`1`–`9` switch file, `c` copy hunk/file source, `Esc` return.

### 5.3 Transcript Search (`ctrl+t` or `/` while scrolled, `FR-019`)

- Literal Unicode search over the redacted original source history (streamed/paged from session log so 10k-entry sessions stay inside idle RSS budgets).
- Displays match count & index (`3 of 19`), highlights hits with high-contrast `accent_bg`, and navigates with `n`/`N` or `Enter`/`Shift+Enter`; `Esc` returns while keeping reading position.

---

## 6. Keymap (Authoritative MVP Bindings)

| Key | Context / Action |
|---|---|
| `Enter` | Send prompt (idle) · queue follow-up (working) · confirm focused dock/picker option |
| `Shift+Enter` (`Ctrl+J` / `\`+`Enter` fallback) | Insert newline in composer (bracketed paste `DEC 2004` inserts newlines without submitting) |
| `Ctrl+Enter` (`Alt+Enter` fallback) | Interject now: cancel at safe boundary and submit composer text |
| `Tab` / `Shift+Tab` | In open dock/picker: navigate options. In composer: `Tab` queues follow-up (up to 16); `Shift+Tab` cycles `auto → approve → plan` (`unattended` requires explicit `/mode unattended`) |
| `Esc` | Priority chain: (1) close focused overlay/picker → (2) deny pending approval or dismiss question without authorizing → (3) cancel active turn (≤ 50 ms ack) |
| `Ctrl+C` | Cancel active work + arm 2-second quit banner; second `Ctrl+C` within 2s exits 0 and restores terminal (other keys do not cancel the armed hint) |
| `Ctrl+O` | Expand/collapse latest thinking trace, tool batch, or inline diff preview |
| `Ctrl+T` | Open transcript search (`/` also opens search when scrolled back) |
| `Ctrl+G` | Edit composer buffer in external `$EDITOR` (safe `0600` temp file in `$MOCHA_HOME/tmp`, direct exec without `sh -c`; full terminal restore on return) |
| `Ctrl+Z` | Open latest checkpoint rewind preview (explicit confirmation required; `/rewind` picks older points) |
| `Ctrl+R` / `Up`/`Down` | Resume session picker (when idle) · redacted prompt history search/cycling (persisted `0600` under `$MOCHA_HOME`) |
| `Ctrl+X` | Cancel queued follow-up message |
| `Alt+R` (`Esc r` fallback) | Toggle 36-col wide inspector rail |
| `PgUp` / `PgDn` / Wheel / `End` | Scroll transcript with locked source anchor; `End` jumps back to live edge |
| `Ctrl+L` | Full clean redraw |
| `?` | Shortcuts overlay (lists only implemented MVP bindings for the current milestone) |
| `1`–`9`, `y`/`s`/`p`/`d`/`n` | Direct decision keys when Approval/Rewind Dock owns focus |

**Mouse (`ui.mouse = true` default; disableable for SSH/tmux):** Wheel scrolls; clicking toggles collapsed groups or opens rail diffs; drag selects clean source text (copied via OSC 52); `Shift+drag` falls through to native terminal selection.

---

## 7. Responsive Behavior (`80×24` Minimum to Wide Desktop)

| Width | Header & Stepper | Transcript & Rail | Tool Telemetry & Diffs | Dock & Composer |
|---|---|---|---|---|
| **≥ 140 cols** | Full header + full 8-stage Shipwright stepper + gate badge | Transcript + 36-col **Inspector Rail** (`alt+r`) | Full right-aligned telemetry (`ms · diff · sha · ev#`) + 3 inline diff lines | Horizontal dock options; full unified composer bottom strip |
| **122–139 cols** | Full header + full 8-stage Shipwright stepper + gate badge | Transcript only (`alt+r` overlays/toggles rail) | Same | Same |
| **80–121 cols** | Header drops cache `%` below 90; stepper compacts completed stages (`✓×4 ─ ● BUILD T-04 ─ …`) | Transcript only | Telemetry compacts (`11ms · cp-03`); paths middle-truncate (`crates/…/write.rs`) | Dock wraps cleanly; composer bottom strip keeps stage, mode, sandbox & key hints |
| **< 80 cols (graceful floor)** | Single compact header (`◈ MOCHA · build · AUTO · 42%`); stepper merges into stage badge | Transcript only | Minimal status + target; inline diffs collapsed (`ctrl+o`) | Stacked dock options; minimal 3-row composer. If terminal is too tiny for input + pending approval, displays explicit resize notice without hiding the decision. |

**Height breakpoints:** `≥ 22` rows shows welcome cup mark; `< 22` rows uses text-only welcome; `< 16` rows folds The Pour into the composer's bottom strip to maximize transcript rows.

**Layout invariants:**
- Middle-truncate long file paths (`crates/…/write.rs`), never clip the filename.
- Right-aligned non-essential telemetry drops before colliding with left labels; active **permission mode**, **taint status**, and **pending approval action** never vanish.
- Live `SIGWINCH` resize reflows in one frame while preserving the exact source-block scroll anchor.

---

## 8. Motion & Reduced Motion

All animations share a single **~14 fps clock** that runs **strictly while work is active** and stops immediately when idle (zero idle wakeups):

| Element | Full Motion (`ui.motion = "full"`) | Reduced Motion (`ui.motion = "reduced"` or `REDUCE_MOTION`) |
|---|---|---|
| **The Pour** | Copper-dot wave (`∙∘●∘∙··`) + live elapsed timer | Static `●` activity marker + 1-second elapsed timer |
| **Running tool spinner** | Braille spinner (`⠋⠙⠹⠸⠼⠴`) | Static `●` (or `*` in ASCII) |
| **Welcome cup steam** | Gentle 3-second rise, then stops | Static steam |
| **Streaming text** | Coalesced up to ≤ 30 repaints/s | Same coalesced text updates |

---

## 9. Voice, Copy & Honest Receipts

- **Concise, concrete, technical:** `edited 3 files (+129 -16)`, never "I have successfully completed modifying your files!".
- **Numbers and IDs over adjectives:** `18 passed · 0 failed`, `42.1k/200k`, `84% cache`, `ev#09`, `cp-03`.
- **Truthful outcomes only:**
  - Unverified post-edit state: `done · not verified`
  - Unconfirmed interrupted tool effect: `outcome unknown`
  - Unacknowledged OSC 52 copy: `copy requested` (never falsely claiming `copied`; offers plain source-viewer modal when clipboard is unavailable)
- **Dock explains *why*:** Always states the policy trigger (`tainted session`, `/ship irreversible action`, `uncovered path (.env)`).
- **Zero emoji in UI chrome:** Crisp typographic glyphs only.

---

## 10. Accessibility & Terminal Security

- **Color independence & `NO_COLOR`:** Every state is distinguishable by glyph, prefix, weight, or reverse-video badge with color stripped.
- **Keyboard-first parity:** Every transcript group, diff file, rail item, search match, picker item, and dock action is reachable with keyboard alone.
- **Hostile escape sanitization (`NFR-008`, `SLICE-007`):** Untrusted model output, file contents, command stdout/stderr, `!<cmd>` output, MCP tool names/results, workspace paths, Git branch/repo names, and approval previews can **never** emit raw terminal control sequences or spoof text direction. Mocha routes every external display string through a single sanitizer stripping hostile OSC, CSI, DCS, C0/C1 control bytes (including split-chunk sequences) and Unicode Bidi overrides (`U+202A`–`U+202E`, `U+2066`–`U+2069`) before rendering, while preserving original redacted source in session storage. Only Mocha-owned chrome emits cursor, title, OSC 52, OSC 9;4, or attention-notification (`BEL`/`OSC 9`) sequences.
- **Attention & completion notifications (`ui.notify`, M2 `SLICE-014`):** When `ui.notify != "off"`, emits terminal attention signals (`BEL` or `OSC 9`) on `approval_required`, `question_required`, or completed turns exceeding 10 seconds so developers working across tmux panes notice blocked/finished work immediately.
- **Credential redaction (`NFR-009`):** Known provider/MCP credentials are redacted before persistence or display, including chunked outputs and approval previews.

---

## 11. Rendering & Performance Rules (`NFR-001`)

| Metric | Target |
|---|---|
| Start to input ready (warm p95) | ≤ 20 ms |
| Keystroke to paint (p99) | ≤ 8 ms |
| Streaming render CPU (200 chunk/s mock workload) | ≤ 3% of one core |
| Streaming repaint rate | Coalesced ≤ 30/s |
| Animation timer when idle | 0 timers / 0 periodic repaints |
| Idle RSS | ≤ 12 MB M0 mock skeleton; calibrated empirically in M1/M2 (hard ceiling ≤ 24 MB, [ADR-0007](docs/adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)) |
| Resume 10k-entry session log (p95) | ≤ 100 ms |

- **Synchronized output:** Uses DEC mode `2026` synchronized updates where supported to prevent tearing, with clean fallback.
- **O(visible) virtual scrollback:** Per-block rendered line caches invalidate only on resize or expand; full history stays on disk in JSONL.
- **Explicit canvas paint:** Every cell paints `canvas` background so dark/light contrast stays predictable across custom/transparent terminals.
- **Grapheme-accurate width:** All layout math uses Unicode grapheme display widths, verified with CJK and multi-byte snapshot tests.
- **tmux / screen / SSH:** Detects OSC passthrough and `Tc`/`RGB` color capability honestly; never assumes unsupported terminal features.

---

## 12. Settings (`~/.mocha/config.toml`)

```toml
schemaVersion = 1
revision = 0

[ui]
layout = "full"         # full | inline
theme = "auto"          # auto | dark | light
palette = "espresso"    # required MVP palette (Espresso Dark + Oat Milk Light)
rail = "auto"           # auto | always | never
notify = "auto"         # auto | bell | osc9 | off
motion = "full"         # full | reduced
mouse = true
ascii = false
```

`--theme dark|light` overrides `MOCHA_THEME`, which overrides `ui.theme`. Unsupported palette names produce a clear typed configuration error (`FR-001`).

---

## 13. UI Verification & Testing (`SLICE-001`, `SLICE-007`, `SLICE-014`, `SLICE-016`)

- **Snapshot tests (`insta`):** Every component and screen (Welcome, Active Loop, Shipwright Stepper & Done Gate, Approval/Taint Dock, `/diff` Overlay, `@`/`!` Ergonomics, Rewind Preview, Wide Rail) snapshotted at `80×24`, `100×30`, `120×34`, `140×40`, and `180×48`, across Espresso Dark, Oat Milk Light, `NO_COLOR`, and ASCII.
- **Real PTY integration tests (`vt100`):** Exercise fullscreen launch, streaming `tool_output_delta`, scroll-anchor stability during resize, `Esc` 50 ms cancellation, `Ctrl+C` 2-second quit arming, terminal restoration on exit and fullscreen-setup failure fallback to inline, hostile split-chunk OSC/CSI sanitization, and exit receipt output.
- **Performance harness:** Drives the 200 chunk/s mock workload and asserts p99 keystroke latency, streaming CPU, idle timer absence, and RSS against §11.
- **Visual design prototypes:** Maintained under `prototypes/` (`mocha_tui_demo.py`, `showcase.html`) as living design references during implementation; prototypes are never treated as Rust runtime execution evidence.

---

## 14. Design Evolution Record

| Iteration | Exploration | Decision |
|---|---|---|
| Legacy v1–v5 | Boxed layouts, narrow inline variants, Volt lime palette with flat composer band | Replaced — felt dated and visually generic relative to Mocha's brand identity and Shipwright workflow. |
| AAA Studio Round (Dec 2026) | Prototyped 3 distinct directions: **Espresso Studio** (warm architectural minimalism), **Carbon Precision** (Swiss technical instrument + 1-line Shipwright stepper + tabular telemetry), and **Velvet Noir** (editorial spatial canvas + floating rounded composer card) | **Approved Hybrid:** Espresso Studio palette, tonal transcript, left rails, & Pour + Carbon Precision's 1-line Shipwright Pipeline Stepper & tabular tool telemetry + Velvet Noir's floating rounded composer & dock cards. |
