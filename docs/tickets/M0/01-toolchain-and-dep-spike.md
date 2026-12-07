# 01: Resolve Rust toolchain, workspace Cargo.toml, and static musl spike

Spec: [SLICE-001](../../slices/SLICE-001/spec.md) · [Architecture](../../04-architecture.md#dependency-and-platform-baseline)
Blocked by: none
Size: medium

## Goal

Stand up the minimal Cargo workspace (`mocha-core`, `mocha-proto`, `mocha-engine`, `mocha-tui`, `mocha-code`, `xtask`), commit pinned `rust-toolchain.toml`, `Cargo.lock`, and `deny.toml`, and prove static `x86_64-unknown-linux-musl` compilation and clean licensing before writing application logic.

## Done when

- [ ] `rust-toolchain.toml` and workspace `Cargo.toml` / `Cargo.lock` resolve cleanly without yanked crates or OpenSSL/libdbus dynamic links.
- [ ] Dependency compatibility spike verifies pure-Rust `rustls` (`reqwest` with explicit `webpki-roots` + `SSL_CERT_FILE` support), pure-Rust Secret Service backend (`keyring`), `ratatui` + `crossterm`, `tokio`, `landlock` + `seccompiler`, runtime `tree_sitter::Parser::set_language(&tree_sitter_bash::LANGUAGE.into())` ABI compatibility under musl (not just `cargo check`), and `insta` dev-dependency.
- [ ] `cargo build --release --target x86_64-unknown-linux-musl` produces a statically linked hardened ELF binary (verified via `readelf -d` / `ldd` showing no dynamic libc/libssl/libdbus, plus PIE/NX/RELRO/stack-protector checks and stripped binary size tracking against ≤ 25 MB).
- [ ] Allocator comparison (`mallocng` vs `mimalloc` minimal arena) is measured and recorded in `dep-spike.md` against both streaming CPU/resume throughput and M0 idle RSS (≤ 12 MB).
- [ ] `deny.toml` is configured and `cargo deny check` passes with zero license or advisory violations.
- [ ] Unhappy path handled: any incompatible crate version, C cross-compile failure, or MSRV mismatch is recorded explicitly in `docs/slices/SLICE-001/evidence/dep-spike.md` rather than silently worked around with dynamic linking.
- [ ] `cargo fmt --check`, `cargo clippy --workspace --all-targets -- -D warnings`, and `cargo test --workspace` pass.

## Notes

- Do not create empty placeholder crates for future slices (`mocha-mcp`, `mocha-workflow`, etc.) yet — create crates only when their tickets land.
- Watch out for `tree-sitter` C compilation under `musl` (`CC_x86_64_unknown_linux_musl`) and `keyring` default features pulling `openssl`/`libdbus`.
