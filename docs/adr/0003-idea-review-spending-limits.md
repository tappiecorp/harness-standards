# ADR-0003: Spending limits for idea reviews

- **Status:** accepted
- **Date:** 2026-12-30

## Context

An outside idea is reviewed by up to three model-run reviewers: viability, security and challenge. Every review uses paid model time, and nothing in these standards limits it.

No review has run in the pipeline yet, so there is no measured cost. The figures here are:

- **Price:** the default reviewer model, Claude Opus 5.6, costs $4 per million input tokens and $20 per million output tokens (Anthropic's list price, 2026-12-10). Claude Sonnet 5.6 costs half as much.
- **Estimate:** $0.35 to $0.70 per reviewer, or about $1 to $2 for all three. It uses the context sizes of 15 trial reviews on 2026-12-30, with output and caching assumed.

[P13](../principles.md) requires spending limits to live in versioned config, [P17](../principles.md) requires a hard bound on every loop, and [P31](../principles.md) allows a cheaper reviewer only after it catches known-bad ideas in a replay. The [theater audit](../theater-audit.md) (T5) says to set caps from measured usage plus margin.

## Decision

Idea reviews run on the owner's Claude subscription, under limits that code or the provider enforces, not instructions to a model.

| Limit | Starting value | Enforced by |
|---|---|---|
| Use per reviewer | $1, at list price | the command that runs the reviewer; a cut-off review is a block |
| Rounds per idea | 2 | the pipeline, before any reviewer starts |
| Money beyond the subscription | $0 | usage credits stay off in the Claude account, so reviews stop at the plan's limit |

- Only the owner starts a review, and the owner approves each run before a reviewer starts. Re-runs are refused.
- Viability runs first. If it rejects the idea or doesn't finish, the other two reviewers don't start.
- Every run reports the estimated use of each reviewer.
- All three reviewers start on Claude Opus 5.6. A cheaper model may replace it for one reviewer at a time, after a P31 replay. Viability is tried first and security last.

The $1 cap is a starting guess. After the first five reviews, the owner compares it with the reported use. Changing a value needs a new ADR, as the [ADR rules](../../standards/adr-rules.md) require for thresholds.

### Alternatives considered

- **$3 per reviewer.** Rejected: up to $18 per idea, with no evidence that a review needs it.
- **A pay-per-use API key with a monthly limit.** Rejected for now: it adds a separate bill.
- **A cheaper model for every reviewer now.** Rejected: P31 requires the replay first.
- **One reviewer instead of three.** Rejected: security and challenge ask questions that viability does not.

## Consequences

- One round uses about $3 of the plan at most, and one idea about $6 over two rounds. These are list-price values, not charges.
- Reviews share the plan's usage limits with the owner's other work. A review that hits a limit is blocked and still uses up a round.
- A cap set too low also blocks a sound idea. The use report shows when that happens.
- The cap and round limit must be in the pipeline's versioned config, and usage credits must be off, before the first review runs.

**Where the protection stops:** the cap works on an estimate, and a reviewer may finish its current step before it stops. The round limit counts runs by the idea's name, so the same idea under a new name gets a new count. The pipeline can't see whether usage credits are off; the owner checks that. Anyone who can change the pipeline or the account can remove these limits. They cover only the reviews, not the work to prepare a source or build an adopted idea.
