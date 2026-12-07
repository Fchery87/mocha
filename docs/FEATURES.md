# Mocha feature roadmap

Reconciled December 6, 2026. This roadmap summarizes [the PRD](02-prd.md) (Revision 6). It does not add acceptance requirements. Features are planned, not implemented.

## MVP (M0–M2 Daily Driver) and M3 Public Distribution

| Milestone | Capabilities |
| --- | --- |
| **M0** | Mock terminal conversation, versioned protocol v1 (with live streaming & workflow events), dependency/musl spike, measured startup/rendering, initial CI |
| **M1 (loop-first)** | Real coding loop, headless text/JSON (`mocha run` with stdin, CLI overrides & `--output-file`), Anthropic Messages + OpenAI Responses with prompt caching & `/thinking`, harness-owned read ledger & flat tools (`read`/`write`/`edit`/`apply_patch`/`grep`/`glob`/`ls`/`bash`/`bash_output`/`bash_status`/`bash_kill`/`todo`/`ask_user`), source evidence, minimum containment + isolated loopback dev-server option ([ADR-0008](adr/0008-linux-containment-mechanisms-and-abi.md)), cache-stable scoped instructions, compaction + manual `/compact`/`/clear`, durable resume & `reconcile_operation`, `@` mentions, `!` shell escape (`run_user_shell`), bracketed paste, plain TUI |
| **M2 (daily driver)** | Complete 12-provider API-key catalog + Custom + all 4 API families (adding Chat Completions & Gemini Interactions), reviewed models.dev snapshot & discovery, full thinking-level control, image attachments, `read` on local images & terminal file-drop detection, full permission modes (`auto`/`approve`/`plan`/`unattended`) + persistent per-workspace command rules, project trust UI + approval-gated `web_fetch`, bounded checkpoints/rewind, complete Linux containment & taint/injection qualification, tools-only MCP (stdio + static-bearer Streamable HTTP + flat deferred `mcp_search`/`mcp_call`), full TUI (`ctrl+g` `$EDITOR`, `/diff`, search, source copy, rail, redacted prompt history, completion notifications, large-paste collapse, themes), read-only `SKILL.md` progressive disclosure, and **built-in single-lane Shipwright workflow** (with isolated fresh-context `/review` sub-turn) |
| **M3 (external gates & release)** | Native ChatGPT sign-in (SIWC), remote MCP browser OAuth/CIMD (with GitHub Pages metadata publication), verified static Linux `x86_64` and `aarch64` releases, checksums/signatures/provenance, clean `cargo install mocha-code --locked`, complete doctor |

Provider names and adapter profiles live in [the provider contract](contracts/providers-and-mcp.md). A custom endpoint still needs a supported API family and verified capabilities. A catalog entry does not establish account access. Subscription access is distinct from API-key support. No implicit paid-model or cross-provider fallback occurs.

Subprocess networking is off by default; loopback-only (`127.0.0.1` / `::1`) and explicit scoped network grants are distinct user choices. Required containment fails closed. Unknown MCP effects ask, and headless unavailable approval stops. Hard denies apply even in unattended. A user mode cannot disable credential blocks. There is no unsandboxed retry.

Recovery is coverage-limited private plaintext. Ignored/configured sensitive paths are excluded from checkpoints, with explicit approval for uncovered edits. No automatic separate `.env` backup exists. Keep recovery/evidence until explicit previewed deletion. External services are not rewound. See [storage](contracts/storage-and-context.md).

Performance budgets separate in-process harness overhead (`≤ 1 ms`) from honestly measured OS `fsync` and shadow-Git checkpoint latency ([ADR-0007](adr/0007-separate-harness-overhead-from-io-and-checkpoint-budgets.md)).

## Later work (post-M3)

These ideas need separate scope decisions, specifications, and verification before implementation. No version/date commitment is made.

- Multi-lane Shipwright (`run-lanes` with git worktrees and concurrent subagent workers — `parent_turn_id` seam reserved in protocol v1), session `/fork` branching (`parent_session_id` + `forked_at_sequence` reserved in `session.schema.json`), named custom agents, Lead mode, multi-model review, and model routing.
- Lifecycle hooks (`ToolLifecycleHook` internal trait seam reserved in `mocha-engine`), executable packaged skills (read-only `SKILL.md` progressive disclosure IS in M2), custom project slash commands (`.mocha/commands/*.md`), WASM extensions, MCP resources/prompts/sampling, and browser/service integrations.
- Headless `--output-schema`, `--allowed-tools`/`--disallowed-tools`, daemon, multiple attached clients, cross-session search, editor integration through ACP, SDK, macOS, and Windows.
- Repo maps, LSP diagnostics (MCP LSP bridges work in M2), `web_search` (built-in `/vet` uses `web_fetch` against canonical registry APIs + optional MCP search), PDF & `.ipynb` notebook readers, structure-aware search, long-running overnight goals, and richer cross-session memory.
- Binary Wayland/X11 clipboard image paste, Kitty/iTerm2/Sixel image rendering, Focus mode, extra palettes, screen-reader mode, and broader terminal personalization.
- Multiple saved accounts per built-in auth method, credential pools/rotation, fallback chains, local-model-specific workflows, staged tool-result pruning, and spending caps.

Claude subscription sign-in and a Z.ai Coding Plan preset are excluded from MVP/M3. No telemetry, analytics, or automatic crash reporting is planned. Clean-room and dependency-license constraints apply throughout.
