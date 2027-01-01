# ADR-0005: Require an idea's claim in the definition of done

- **Status:** proposed
- **Date:** 2027-01-01

## Context

The first real idea reviewed in the pipeline, L-0005, was blocked on 2027-01-01. The owner wanted only its wording, but the reviewers were not told that, so they judged the whole file.

An idea's claim says what we would take from the source, which failure it should prevent and where it would go in the repo. The claim is kept in the idea's `idea.json`.

The [definition of done](../../standards/definition-of-done.md) has 15 criteria and none covers ideas. It accepts only criteria that can be checked mechanically, and the [ADR rules](../../standards/adr-rules.md) require an ADR to add one.

## Decision

Add criterion 16 to the definition of done:

| # | Criterion | Checked by | Principle |
|---|---|---|---|
| 16 | Every outside idea the job adds or changes has a complete claim: what we would take, which failure it should prevent and where it would go (jobs that touch `ideas/`) | CI | P1, P4 |

The `Idea rules` check enforces it. A missing part, an empty part or a placeholder fails the check. Test ideas are exempt, because their reviews can't be used to adopt anything.

## Consequences

- The check must be on `main` and required before the criterion is added.
- A job that touches no idea passes this criterion without doing anything.
- Projects that copy the definition of done but not the idea review have no `ideas/` folder, so the criterion does not affect them.
- Ideas added before this rule need a claim the next time their `idea.json` changes, or before another review.
- The protection stops at presence. Code can't tell whether a claim is right, or whether the owner confirmed it before merging.

## Alternatives considered

- **Keep the rule only in the review workflow.** Simpler, but an idea without a claim could be merged and count as done.
- **Require a claim for every job, not only ideas.** Most jobs already state their purpose and write paths in the job itself, so this would repeat them.
