# ADR-0007: Every new ADR passes the three reviews before it is accepted

- **Status:** proposed
- **Date:** 2027-01-01

## Context

Outside ideas need a passed [idea review](../../skills/idea-review/README.md) before they can be adopted. Changes to our own rules don't. The [ADR rules](../../standards/adr-rules.md) require only the owner's acceptance, so a weak decision of our own can become a rule without the scrutiny an outside idea gets.

On 2027-01-01 the owner sent ADR-0006 through the three reviews by choice, after accepting it. They passed it with no blocking findings, but their advice changed the setup: a stricter test, a check of the bypass list and a safer response to failure. Nothing in the repo would have required that review.

Code can't judge which ADRs are risky enough to need a review. It can check all of them.

## Decision

Every ADR accepted after this one, and this one itself, must first pass the viability, security and challenge reviews. There are no exceptions.

1. The ADR is merged to `main` as `proposed`, with a claim in `ideas/adr-NNNN/idea.json`. The ADR itself is the source that the reviewers read.
2. The owner starts the review named `adr-NNNN` and approves the run.
3. After a pass, a pull request changes only the status line to `accepted`.

The required `Idea rules` check runs from `main`, so a pull request can't change the check that judges it. It fails a pull request that:

- accepts an ADR when GitHub's run list shows no passed review of that number on `main`
- accepts an ADR whose text, apart from the status line, differs from the text at the commit that was reviewed
- changes an accepted ADR beyond its status line, deletes it, or moves it back to `proposed`
- uses an unknown status, a file name outside the format, or a number that is already taken

### Alternatives considered

- **Keep the owner's acceptance as the only gate.** Simpler, but it is how a weak rule gets in.
- **Review only the risky ADRs.** It costs less, but a person or a model would have to decide which are risky, and code can't check that judgement.
- **Let the owner override a block.** Rejected: an exception that code can't check is a way around the rule.

## Consequences

- Each review can use up to $3 of the owner's plan, within the limits of [ADR-0003](0003-idea-review-spending-limits.md). The first review that ran all three used $0.97.
- An ADR takes at least two pull requests and one run that the owner starts.
- An ADR gets two review rounds. If both are blocked, the decision needs a new ADR with a new number.
- Changing the text after a pass needs another round.
- ADRs 0001 to 0006 stay accepted without this review.
- Accepted ADRs are now locked by code. Until now that was only a written rule.

**Where the protection stops:** A pass means the reviewers found no reason to stop, not that the decision is right. The owner still decides. The reviewers were written for outside ideas, so some questions fit an ADR poorly. The check sees only files in `docs/adr/`, so a decision made without an ADR is not caught. It compares a pull request with `main` when the check runs. An older pull request could pass and then merge after `main` changes, and only the owner's approval stands behind that case. The run list must not be deleted.
