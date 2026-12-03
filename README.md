# Mocha

A planned Rust coding agent with a terminal UI, a headless interface, and a **built-in single-lane Shipwright engineering workflow**, distributed as a static Linux executable.

The repository is in the specification and Shipwright ticketing phase. No application code or release binary exists yet. The current build specification covers:

- **M0:** Measured mock walking skeleton, dependency/musl spike, protocol v1, and CI.
- **M1 (loop-first):** Real coding loop with Anthropic Messages & OpenAI Responses (with prompt caching), harness-owned read ledger & flat tool schemas, Linux containment (with optional loopback-only dev-server profile), durable sessions, `@` file mentions, `!` shell passthrough, and plain TUI.
- **M2 (daily driver):** Complete 12-provider catalog + 4 API families, permission modes, project trust, approval-gated `web_fetch`, checkpoints/rewind, local/static-bearer MCP tools, full TUI, and **built-in Shipwright workflow** (`/workflow`, `/sharpen`, `/spec`, `/tickets`, `/build`, `/verify`, `/review`, `/ship`, `/learn`, `/debug`, `/decide`, `/handoff`).
- **M3 (external gates & release):** Native ChatGPT sign-in (SIWC), remote MCP browser OAuth/CIMD, and verified static Linux `x86_64` / `aarch64` releases.

Start with [AGENTS.md](AGENTS.md), [the documentation index](docs/README.md), [the PRD](docs/02-prd.md), [the architecture](docs/04-architecture.md), and [the Shipwright ticket backlog](docs/tickets/README.md).

Prompts and code go to selected providers. Authorized tools can reach granted services. History and covered checkpoints use private, unencrypted local storage; provider/login credentials use environment references or the OS keychain. Recovery and safety claims are bounded by the contracts and require implementation evidence.

Run `python3 scripts/check_docs.py --self-test`, `python3 scripts/check_slices.py --self-test`, and `python3 scripts/check_permission_contract.py --self-test` to validate documentation structure and contracts. This does not test application behavior.

[MIT](LICENSE) © 2026 Fchery87.
