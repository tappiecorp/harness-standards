# ADR-0007: Every new ADR passes the three reviews before it is accepted

- **Status:** rejected
- **Date:** 2027-01-01
- **Outcome:** it used up its review rounds without a published pass. [ADR-0008](0008-review-every-adr.md) proposes the same rule again.

## Context

Outside ideas need a passed [idea review](../../skills/idea-review/README.md) before they can be adopted. Until this ADR, changes to our own rules needed only the owner's acceptance. A weak decision of our own could become a rule without the scrutiny an outside idea gets.

That failure is expected, not seen. The evidence so far is one case. The owner chose to send the plan behind [ADR-0006](0006-separate-account-for-agents.md) through the three reviews. It passed, and the advice changed the setup. [Ledger entry L-0009](../ledger.md) records the result. Nothing in the repo would have required that review.

Code can't judge which ADRs are risky enough to need a review. It can check all of them.

The check and the text in the [ADR rules](../../standards/adr-rules.md) were merged before this ADR was accepted, so that this ADR has to pass its own rule. If it is rejected, both are reverted.

## Decision

Every ADR accepted after ADR-0006, including this one, must first pass the viability, security and challenge reviews. There are no exceptions.

1. The ADR is merged to `main` as `proposed`, with a claim in `ideas/adr-NNNN/idea.json`. A proposed ADR is not in force.
2. The owner starts the review named `adr-NNNN` and approves the run. The source is the ADR file with that number and the live rules of `main`. The workflow refuses a claim file that names any other source. These reviewers can also read the review's own code.
3. After a pass, a pull request changes only the status line to `accepted`.

The required `Idea rules` check runs [`check_change.py`](../../skills/idea-review/scripts/check_change.py) from `main`, so a pull request can't change the check that judges it. It fails a pull request that:

- accepts an ADR when GitHub's run list shows no passed review of that number on `main`, or when GitHub returns an error
- accepts an ADR whose text, apart from the status line, differs from the text at the commit that was reviewed
- changes an accepted ADR beyond its status line, deletes it, or moves it back to `proposed`
- marks an ADR as superseded by one that is not accepted
- uses an unknown status, a file name outside the format, or a number that is already taken

[`demo.py`](../../skills/idea-review/tests/demo.py) breaks each of these on purpose. It runs before every review.

### Alternatives considered

- **Keep the owner's acceptance as the only gate.** Simpler, but it is how a weak rule gets in.
- **Review only the risky ADRs.** It costs less, but a person or a model would have to decide which are risky, and code can't check that judgement.
- **Allow a recorded owner waiver.** [P4](../principles.md) permits one, and code could check that the record exists. Rejected for now, because the owner wants every ADR reviewed and a waiver would be the easy way out. It can be added by a later ADR if the gate blocks sound decisions.

## Consequences

- Each review can use up to $3 of the owner's plan, within the limits of [ADR-0003](0003-idea-review-spending-limits.md).
- An ADR takes at least two pull requests and one run that the owner starts.
- An ADR gets two review rounds. Changing its text after a pass needs another round. If its last round is blocked, it is marked `rejected`, and the decision needs a new ADR.
- A broken review pipeline can be repaired without an ADR, by a normal pull request that the owner approves. Changing its limits still needs one.
- [ADR-0004](0004-run-idea-reviews-in-github-actions.md) lets an accepted ADR override a blocked idea. Such an ADR now has to pass a review too.
- ADRs 0001 to 0006 stay accepted without this review.
- Accepted ADRs are now locked by code. Until now that was only a written rule.
- After five ADR reviews, the owner compares the blocks, the useful advice, the time spent and the plan use, then keeps or changes this rule.

**Where the protection stops:**

- A pass means the reviewers found no reason to stop, not that the decision is right. The owner still decides, and nothing forces an answer to advice that doesn't block.
- The reviewers were written for outside ideas, so some questions fit an ADR poorly.
- The check sees only files in `docs/adr/`. It doesn't catch a decision made without an ADR, or work that starts from a proposed one.
- A blocked decision can come back under a new number, with two new rounds.
- The owner alone can mark an accepted ADR `deprecated`, without a review.
- `main` doesn't require branches to be up to date. An older pull request could pass and then merge after `main` changes, and only the owner's approval stands behind that case.
- The check relies on GitHub's run list, so review runs must not be deleted.
