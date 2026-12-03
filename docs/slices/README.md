# MVP and M3 slice specifications

All 20 planned slices (`M0`–`M3`) have local specifications aligned with [PRD revision 6](../02-prd.md), [Architecture revision 8](../04-architecture.md), and [ADR-0004](../adr/0004-loop-first-milestones-and-decoupled-external-gates.md). The [manifest](manifest.json) is the machine-readable identity, lane, dependency, and requirement map. Session-sized Shipwright build tickets live under [docs/tickets](../tickets/README.md). These files are implementation inputs, not claims of completed code, passed Rust CI, working accounts, or published artifacts.

## Specification index

| Slice | Milestone | Lane | Specification | Blocked by |
| --- | --- | --- | --- | --- |
| SLICE-001 | M0 | Foundation | [mock walking skeleton, dep spike, protocol v1 and calibration](SLICE-001/spec.md) | None |
| SLICE-002 | M1 | Core Loop | [headless turns and durable recovery](SLICE-002/spec.md) | SLICE-001 |
| SLICE-003 | M1 | Core Loop | [provider setup, credentials, prompt caching, Anthropic and OpenAI Responses](SLICE-003/spec.md) | SLICE-002 |
| SLICE-004 | M1 | Core Loop | [minimum containment, harness read ledger, flat tools, system prompt and loop guards](SLICE-004/spec.md) | SLICE-002, SLICE-003 |
| SLICE-005 | M1 | Core Loop | [interjection, queued work, loop control and live streaming](SLICE-005/spec.md) | SLICE-004 |
| SLICE-006 | M1 | Core Loop | [scoped instructions, compaction, manual compact/clear and cache stability](SLICE-006/spec.md) | SLICE-005 |
| SLICE-007 | M1 | Core Loop | [plain terminal daily workflow, @/! escapes, basic doctor and M1 qualification](SLICE-007/spec.md) | SLICE-006 |
| SLICE-008 | M2 | Lane A | [complete 12-provider catalog, four API families, models.dev snapshot and SIWC probe](SLICE-008/spec.md) | SLICE-003, SLICE-007 |
| SLICE-009 | M2 | Lane B | [permission modes, persistent workspace rules and dock approvals](SLICE-009/spec.md) | SLICE-007 |
| SLICE-010 | M2 | Lane B | [project trust, layered configuration and approval-gated web_fetch](SLICE-010/spec.md) | SLICE-009 |
| SLICE-011 | M2 | Lane B | [covered checkpoints, rewind and explicit cleanup](SLICE-011/spec.md) | SLICE-010 |
| SLICE-012 | M2 | Lane B | [complete Linux containment, descendant coverage and injection qualification](SLICE-012/spec.md) | SLICE-011 |
| SLICE-013 | M2 | Lane B | [tools-only MCP over stdio and static-bearer Streamable HTTP](SLICE-013/spec.md) | SLICE-012 |
| SLICE-014 | M2 | Lane C | [full TUI navigation, search, source copy, editor, diff, rail and accessibility](SLICE-014/spec.md) | SLICE-007, SLICE-009, SLICE-011 |
| SLICE-015 | M2 | Lane A | [cross-adapter continuation, thinking effort, image attachments and file-drop](SLICE-015/spec.md) | SLICE-006, SLICE-008 |
| SLICE-016 | M2 | Lane D | [built-in single-lane Shipwright engineering workflow](SLICE-016/spec.md) | SLICE-009, SLICE-011, SLICE-014 |
| SLICE-017 | M2 | M2 Gate | [M2 daily-driver multi-file coding and Shipwright workflow qualification](SLICE-017/spec.md) | SLICE-008, SLICE-012, SLICE-013, SLICE-014, SLICE-015, SLICE-016 |
| SLICE-018 | M3 | External A | [native ChatGPT connection and account lifecycle (SIWC)](SLICE-018/spec.md) | SLICE-008, SLICE-015 |
| SLICE-019 | M3 | External B | [remote MCP browser OAuth, CIMD publication and protected token lifecycle](SLICE-019/spec.md) | SLICE-013 |
| SLICE-020 | M3 | Release | [verified static Linux releases, signatures, clean install and complete doctor](SLICE-020/spec.md) | SLICE-017, SLICE-018, SLICE-019 |

## Completion contract

Each slice is an end-to-end milestone capability; [docs/tickets](../tickets/README.md) splits slices into session-sized Shipwright tickets without removing acceptance/failure cases or rewriting blocking relationships without review. The owner is the maintainer.

Before implementing a public boundary, use the [checked payload schemas](../contracts/boundary-payloads.md), compatible adapters, and failure semantics. Planned verifier entry points are `cargo xtask verify slice-NNN`; none exists yet. Each verifier runs the declared acceptance/failure cases and emits a result manifest recording case ID, pass/fail/blocked/not-applicable with reason, command/fixture hashes, build revision/features, environment, evidence references, and observed effects. Missing evidence is blocked, never passed.

The evidence directory is `docs/slices/SLICE-NNN/evidence/` unless large machine-readable artifacts live in an immutable CI run linked from that directory. Keep credentials and raw authentication URLs out of committed evidence.

Run `python3 scripts/check_slices.py --self-test` from the repository root for spec existence, acyclic graph, milestone/lane checks, requirement coverage (35 IDs), and acceptance-case validation.
