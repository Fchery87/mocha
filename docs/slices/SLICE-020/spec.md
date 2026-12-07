# SLICE-020: verified static Linux releases, signatures, clean install and complete doctor

Status: specified from PRD Revision 6 and contracts; implementation and execution evidence pending. Owner: maintainer. Milestone: M3. Lane: m3-release. Requirements: FR-023, FR-021, NFR-001, NFR-003, NFR-004, NFR-005, NFR-007, NFR-009. Prerequisites: [017](../SLICE-017/spec.md), [018](../SLICE-018/spec.md), [019](../SLICE-019/spec.md).

## User-visible result

**M3 Exit (Public Distribution):** The maintainer inspects draft static Linux `x86_64` and `aarch64` release artifacts, verifies SHA-256 checksums, minisign signatures, and build provenance, installs `mocha` cleanly on both architectures (including `cargo install mocha-code --locked`), and confirms complete `mocha doctor` and full P0 gate evidence.

## Interfaces and behavior

Build static `x86_64-unknown-linux-musl` and `aarch64-unknown-linux-musl` executables from declared source revision, pinned `rust-toolchain.toml`, `Cargo.lock`, and selected features. Prove static linkage and binary hardening (PIE, NX, RELRO, stack-protector on C deps such as `tree-sitter`) via ELF inspection, and run native functional + Linux containment tests on both architectures (cross-compilation alone is not execution proof).

Generate SHA-256 checksums, minisign-signed release manifests (version, commit, filenames, byte sizes, hashes, provenance references), dependency/license notices, and **SLSA Build Provenance v1** via SHA-pinned `actions/attest-build-provenance` (verified with `gh attestation verify`). Keep CI draft artifact creation strictly separate from maintainer signing and publication authority (zero signing keys in PR workflows). Verify `mocha-code` crate ownership on crates.io before clean-machine `cargo install mocha-code --locked`. Complete `mocha doctor` separates embedded build metadata from independently verified adjacent signatures, reporting terminal/config/model/credential/sandbox/tool/PATH-shadow status honestly with zero secret values.

## Acceptance and failure cases

| Case | Trigger | Required observable outcome |
| --- | --- | --- |
| 020-A01 | Both static target binaries (`x86_64` & `aarch64`) | ELF headers prove static musl linkage; clean native machines run functional and containment checks on both architectures. |
| 020-A02 | Integrity, minisign & provenance | Valid release manifests and provenance verify against separately distributed public key; tampered archives/manifests/wrong keys fail. |
| 020-A03 | Clean source install | Confirmed crates.io ownership and clean-machine `cargo install mocha-code --locked` installs `mocha` with no hidden system dependencies. |
| 020-A04 | Signing/publication boundary | Untrusted PR workflows never access signing keys; publication requires explicit maintainer approval. |
| 020-A05 | License, feature & advisory graph (NFR-004) | Resolved selected feature graph, `cargo deny`, bundled `models.dev` MIT notice, and clean-room review pass. |
| 020-A06 | Complete `mocha doctor` | Copied/unverified binary clearly distinguishes build info from signature verification; unsupported checks label unavailable, never passed. |
| 020-A07 | Full M0–M3 release gate | All 35 PRD requirements have recorded evidence manifests; optional P1 omissions (if any) are visibly listed. |

## Verification and evidence

The planned acceptance entry point is `cargo xtask verify slice-020`. Supporting checks: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo deny check`, and [verification plan](../../verification.md). Retain evidence in `docs/slices/SLICE-020/evidence/`.

## Dependencies and stop conditions

Requires M2 daily-driver qualification (`SLICE-017`) plus M3 external gates (`SLICE-018` SIWC and `SLICE-019` Remote MCP OAuth/CIMD). Signing keys, crates.io ownership, and native `aarch64` host access are external release prerequisites; any failure stops publication until repaired or explicitly rescoped by the maintainer.
