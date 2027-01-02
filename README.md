# harness-standards

Standards for building and running an AI coding-agent harness: the gates, schemas, contracts and operating practices around the model, so that agent-written work can be trusted on evidence instead of on the model's word.

**Status: v0.1.0, design draft (2026-12-29).** Nothing here has run in production yet. Treat every standard as a proposal until a release note says it was exercised.

## The core idea

An agent being told to do something is not a control. A requirement counts only to the extent that a check fails when it is violated. Everything in this repo follows from that:

- "Done" is computed from artifacts by CI and a deterministic dispatcher, never declared by a model.
- Review gates fail closed. An error, timeout or malformed verdict is a fail.
- Specs and contracts merge before the code that implements them, and the implementing agent cannot edit them.
- Metrics are queries over logged data, never a model's opinion of its own work.
- AI drafts, proposes and triages. A pipeline applies the change. A check or a human decides.

## Contents

| Path | What it is |
|---|---|
| [`docs/adopting.md`](docs/adopting.md) | How to import a release, and a staged adoption path from a day-one kit |
| [`docs/architecture.md`](docs/architecture.md) | Components, agent roles, job lifecycle, full and workstation deployment profiles |
| [`docs/principles.md`](docs/principles.md) | The principles, grouped by theme, each with the failure it prevents |
| [`standards/definition-of-done.md`](standards/definition-of-done.md) | The mechanically enforced definition of done |
| [`standards/hooks-and-enforcement.md`](standards/hooks-and-enforcement.md) | Enforcement layers, the standard hook set, and the definition of done mapped to layers |
| [`standards/adr-rules.md`](standards/adr-rules.md) | When an ADR is required, lifecycle, who decides, ADR lint |
| [`standards/issues.md`](standards/issues.md) | Issue types, traceability, what agents may and may not do with issues |
| [`standards/spec-format.md`](standards/spec-format.md) | Spec format, requirement IDs and the three requirement states |
| [`standards/reviewer-verdict.md`](standards/reviewer-verdict.md) | Fail-closed reviewer verdict, with [JSON schema](standards/schemas/reviewer-verdict.schema.json) |
| [`standards/handoff.md`](standards/handoff.md) | What a session must report at the end of a job, with [JSON schema](standards/schemas/handoff.schema.json) |
| [`standards/visual-spec.md`](standards/visual-spec.md) | Platform-wide rules for diagrams, charts and metric definitions |
| [`standards/retrieval.md`](standards/retrieval.md) | Rules for answering users' questions from documents: who may read what a search finds, and a check on every quote |
| [`docs/contracts/runner-contract.md`](docs/contracts/runner-contract.md) | Reference contract for sandboxed, per-job agent runners |
| [`docs/devops-practice-map.md`](docs/devops-practice-map.md) | DevOps practices, where each is covered, and where AI fits |
| [`docs/theater-audit.md`](docs/theater-audit.md) | Controls that look stronger than they are, and what to do about each |
| [`docs/rejected.md`](docs/rejected.md) | Patterns considered and rejected, with reasons |
| [`docs/adr/`](docs/adr/) | Decisions about this repo |
| [`docs/ledger.md`](docs/ledger.md) | Idea ledger: outside ideas assessed before adoption |
| [`checks/`](checks/) | Checks with their tests: [limits written as numbers](checks/hidden_numbers.py) in skills and agent files ([P13](docs/principles.md)), and [one task per pull request](checks/one_task.py), with [a search for overlapping tasks](checks/task_link.py) ([issue rules](standards/issues.md)) |
| [`skills/ledger-capture/`](skills/ledger-capture/SKILL.md) | Agent skill for assessing an idea and adding a ledger entry |
| [`skills/idea-review/`](skills/idea-review/README.md) | Three agent reviews an idea must pass before adoption, run and checked by code (trial) |
| [`agents/`](agents/) | The viability, security and challenge reviewers |
| [`templates/`](templates/) | Spec, slice manifest, ADR, metric, ledger-entry, issue and tool-server list templates |

## Using it

See [`docs/adopting.md`](docs/adopting.md): import a tagged release, record it in an ADR, and start with the day-one kit. Projects may add criteria to the definition of done and the visual spec; they should not remove any.

## Contributions

Not accepted in v0. Issues are welcome. See [ADR-0002](docs/adr/0002-license-and-contributions.md).

## License

Apache-2.0. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
