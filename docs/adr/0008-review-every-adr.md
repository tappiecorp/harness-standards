# ADR-0008: Every new ADR passes the three reviews before it is accepted

- **Status:** accepted
- **Date:** 2027-01-01
- **Replaces:** [ADR-0007](0007-review-every-adr.md), which was rejected

## Context

Outside ideas need a passed [idea review](../../skills/idea-review/README.md) before they can be adopted. Until this ADR, changes to our own rules needed only the owner's acceptance. A weak decision of our own could become a rule without the scrutiny an outside idea gets.

No weak decision is known to have become a rule this way. The evidence is two internal cases, and no independent ones. In the first, the owner chose to send the plan behind [ADR-0006](0006-separate-account-for-agents.md) through the three reviews. It passed, and the advice changed the setup. [Ledger entry L-0009](../ledger.md) records the result. Nothing in the repo would have required that review. The second is this ADR. Its first review found that the check on the reviews' limits, merged shortly before, would have treated this ADR as permission to change any limit. That was fixed before this ADR could be accepted.

Code can't judge which ADRs are risky enough to need a review. It can check all of them.

[ADR-0007](0007-review-every-adr.md) proposed the same rule and used up its two review rounds. In the first, two reviewers couldn't see files they needed. In the second, the reviews passed, but a false alarm in the publishing step withheld what they wrote. Leaving that run out of the count would have been an exception to the limit in [ADR-0003](0003-idea-review-spending-limits.md), which only a new ADR can change. So the owner chose to start over under this number.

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
- changes any setting in the review's [`config.json`](../../skills/idea-review/config.json), unless `limits_adr` names a newer ADR that is accepted on `main` and lists exactly the new values in a `review-settings` code block
- uses an unknown status, a file name outside the format, or a number that is already taken

[`demo.py`](../../skills/idea-review/tests/demo.py) breaks each of these on purpose. It runs before every review and on every pull request.

Not every change needs a review:

| Change | What it needs | Enforced by |
|---|---|---|
| Adopting an outside idea | a passed review, or an accepted ADR, and the owner's approval | `Idea rules` and the rules of `main` |
| Accepting an ADR | a passed review of its exact text, and the owner's approval | `Idea rules` and the rules of `main` |
| Changing a review setting: limits, model, tools, questions, required reading or hidden files | an accepted ADR that lists exactly that change, so a passed review too, and the owner's approval | `Idea rules` and the rules of `main` |
| Any other change, including a repair of the review's own code | passing checks and the owner's approval | the rules of `main` |

Repairs don't need a review, because a broken review can't review its own repair.

This ADR lists no setting, so it permits no change to one.

### Alternatives considered

- **Keep the owner's acceptance as the only gate.** Simpler, but it is how a weak rule gets in.
- **Review only the risky ADRs.** It costs less, but a person or a model would have to decide which are risky, and code can't check that judgement.
- **Allow a recorded owner waiver.** [P4](../principles.md) permits one, and code could check that the record exists. Rejected for now, because the owner wants every ADR reviewed and a waiver would be the easy way out. It can be added by a later ADR if the gate blocks sound decisions.

## Consequences

- Each review can use up to $3 of the owner's plan, within the limits of [ADR-0003](0003-idea-review-spending-limits.md).
- An ADR takes at least two pull requests and one run that the owner starts.
- An ADR gets two review rounds. Changing its text after a pass needs another round. If its last round is blocked, it is marked `rejected`, and the decision needs a new ADR.
- [ADR-0004](0004-run-idea-reviews-in-github-actions.md) lets an accepted ADR override a blocked idea. Such an ADR now has to pass a review too.
- ADRs 0001 to 0006 stay accepted without this review.
- Accepted ADRs are now locked by code. Until now that was only a written rule.
- This rule is a trial. The pull request that accepts or rejects an ADR records, for each of its reviews, whether it blocked a real defect, raised a false alarm or gave advice that was used, and what it cost. After five reviewed ADRs, or on 2027-04-01 if that is sooner, the owner looks at those records. If no review blocked a real defect or changed an ADR, or if more than half of the blocks were false alarms, a new ADR narrows or ends the rule.

**Where the protection stops:**

- A pass means the reviewers found no reason to stop, not that the decision is right. The owner still decides, and nothing forces an answer to advice that doesn't block.
- The reviewers were written for outside ideas, so some questions fit an ADR poorly.
- The check sees only files in `docs/adr/`. It doesn't catch a decision made without an ADR, or work that starts from a proposed one. Whether another change needs an ADR is still the owner's judgement.
- A blocked decision can come back under a new number, with two new rounds. This ADR did.
- The check on settings sees only `config.json`. The reviewers' instructions in `agents/`, the workflow and the code that applies the settings can change without an ADR. The tests and the owner's approval stand behind those.
- Nothing enforces the trial's records or reminds the owner of its date.
- The owner alone can mark an accepted ADR `deprecated`, without a review.
- `main` doesn't require branches to be up to date. An older pull request could pass and then merge after `main` changes, and only the owner's approval stands behind that case.
- The check relies on GitHub's run list, so review runs must not be deleted.
