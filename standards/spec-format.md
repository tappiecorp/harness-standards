# Spec format

- **Schema version:** 1 (2026-12-29). Changes to this format need an ADR.
- **Principles:** [P1, P9–P12](../docs/principles.md).

One spec file per change: Markdown with YAML front matter. Start from [`templates/spec.md`](../templates/spec.md).

## Required structure

| Part | Rule |
|---|---|
| Front matter | `spec_schema`, `change` (ID `CHG-NNNN`), `adrs` (list, may be empty), `status` (`draft`, `approved`) |
| `## Why` | The problem and the outcome wanted. No solution design. |
| `## Requirements` | One `###` heading per requirement: `REQ-<AREA>-NNN <title>`. IDs are unique and never reused. |
| `## Out of scope` | Explicit exclusions. |
| `## Open questions` | Must be empty for the spec to merge as `approved`. |

## Each requirement carries

- `state:` one of `enforced`, `reviewed`, `unchecked`.
- `verify:` one of `gherkin` (behavior), `property` (math and invariants), `check` (a named lint or CI job), `review` (owner judgment), `none`.
- For `gherkin`: one or more fenced `gherkin` blocks; every scenario tagged `@REQ-<AREA>-NNN`.
- For `property`: a contract with `requires` and `ensures` in plain language, and the function it applies to.
- For `unchecked`: `reason:` and the approver.

Example:

````markdown
### REQ-DISP-001 Dispatcher rejects bundles touching protected paths
state: enforced
verify: gherkin

```gherkin
@REQ-DISP-001
Scenario: bundle modifies an agent instruction file
  Given a job bundle that edits a protected path
  When the dispatcher validates it
  Then the job is BLOCKED and no PR is opened
```
````

## Linter (required CI check on spec PRs)

1. All required parts present; front matter valid.
2. Requirement IDs well-formed and unique.
3. Every requirement has a `state` and a `verify` consistent with it (`enforced` needs `gherkin`, `property` or `check`).
4. Every scenario tag refers to an existing requirement ID; every `gherkin` requirement has at least one scenario.
5. Glossary terms used exactly as defined; no unrequested qualifiers ([P12](../docs/principles.md)).
6. `Open questions` empty when `status: approved`.

## Workflow

1. An author agent drafts the spec from the intake interview.
2. The linter runs.
3. A reviewer, in a separate session and read-only, returns a structured verdict on ambiguity, missing edge cases, untestable requirements and scenarios that don't prove their requirement. Advisory ([P6](../docs/principles.md)).
4. At most two author/reviewer rounds; anything unresolved goes to open questions.
5. The owner approves. The spec PR merges before any implementation PR opens ([P11](../docs/principles.md)).
