# Hooks and enforcement layers

- **Version:** 1 (2026-12-29)
- **Principles:** [P2, P15–P17, P16](../docs/principles.md); [theater audit T2](../docs/theater-audit.md).

## Layers

| Layer | Where it runs | Role | Can a hostile session bypass it? |
|---|---|---|---|
| 1. Session hooks | inside the sandbox, installed as root-owned managed settings | shape behavior early, fail fast, save wasted runs | yes, if it escapes the agent process |
| 2. Dispatcher | control plane | validate bundle and handoff; compute done | no |
| 3. CI required checks | source host's hosted runners | tests, lints, scans, spec and fidelity checks | no |
| 4. Rulesets | source host | protected branches, required checks, CODEOWNERS on contracts | no |

**Rule:** every hook rule that matters is duplicated in layer 2, 3 or 4. A hook is never the only control. Hooks exist to stop mistakes early and cheaply, not to stop an adversary.

## Standard hook set

Hook event names follow the agent tool's hook system (for Claude Code: `PreToolUse`, `PostToolUse`, `Stop`, `SessionStart`); verify names and payloads against current documentation at implementation.

| # | Hook | Event | Behavior | Backed by |
|---|---|---|---|---|
| H1 | Write-path guard | before file write/edit | deny writes outside the slice's `write_paths` | dispatcher (DoD 3) |
| H2 | Protected-file guard | before file write/edit | deny writes to instruction, tool-config and CI files anywhere in the tree | dispatcher (DoD 4), ruleset |
| H3 | Contract guard | before file write/edit | deny writes to spec, scenario, contract and limit files | ruleset + CODEOWNERS (DoD 14) |
| H4 | Destructive-command guard | before shell command | deny `git push`, `git reset --hard`, `git clean`, force operations, history rewrites, `rm -rf` outside the work tree | dispatcher (bundle ancestry), no write credential in sandbox |
| H5 | Network-tool guard | before shell command | deny direct network tools and proxy overrides (unsetting proxy variables, raw sockets) | egress proxy + router deny rules |
| H6 | Loop counter | after test/check commands | count fix cycles; at the cap, stop and require a BLOCKED handoff | dispatcher (DoD 8) |
| H7 | Baseline gate | before first edit | deny edits until baseline checks have run and been recorded | dispatcher reads handoff (DoD 5) |
| H8 | Handoff gate | on stop | refuse to end the session until a schema-valid handoff and bundle exist | dispatcher (DoD 1, 7) |
| H9 | Stamp | session start | write skill, stage, versions and job ID into the handoff draft | dispatcher (DoD 1) |
| H10 | Secret scan | before bundle write | block if staged changes contain credential patterns | CI secret scanning |

## Definition of done by layer

| DoD # | Primary enforcement | Early warning (hook) |
|---|---|---|
| 1, 2, 5, 7, 8 | dispatcher | H6–H9 |
| 3, 4 | dispatcher | H1, H2 |
| 6, 9, 10, 13, 15 | CI | — |
| 11 | required check | — |
| 12 | ruleset | — |
| 14 | CI + ruleset | H3 |

## Tests

The adversarial suite ([P28](../docs/principles.md)) attempts each hooked action with hooks **disabled**. Layers 2–4 must still block or catch every one. A rule that only the hook catches is a gap.
