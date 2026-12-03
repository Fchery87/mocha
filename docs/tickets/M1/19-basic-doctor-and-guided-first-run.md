# 19: Implement basic mocha doctor and fresh-install guided setup

Spec: [SLICE-007](../../slices/SLICE-007/spec.md) · [PRD FR-020/FR-021](../../02-prd.md#fr-021-mocha-doctor)
Blocked by: M1/10, M1/11
Size: small

## Goal

Implement basic `mocha doctor` (reporting real config/model validity, credential availability without secret values, Landlock/seccomp capability probes, required external tools, and PATH shadowing honestly) and the fresh-install guided setup flow for Anthropic, OpenAI Responses, and Custom.

## Done when

- [ ] Fresh non-mock `mocha` launch with no configured provider opens guided setup (choose Anthropic / OpenAI Responses / Custom → masked key entry or env var → explicit coding model → optional saved default) and never presents mock output as a real provider reply (`007-A05`).
- [ ] `mocha doctor` inspects and reports actual version/build info, terminal capabilities, config/model validity, credential presence (zero secret values), Linux Landlock/seccomp probe results (`supported`/`unsupported`/`unverified`), external tools (`git`, etc.), and any shadowing `mocha` binary on `PATH`.
- [ ] Unhappy paths handled: missing capabilities, absent Secret Service, or invalid config appear as explicit failures/unavailable checks — never falsely reported as passed (`007-A05`).
- [ ] Full `cargo test --workspace` and `clippy` pass.

## Notes

- Can run in parallel with `M1/12`–`M1/18` once `M1/10` and `M1/11` land.
