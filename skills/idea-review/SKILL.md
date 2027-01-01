---
name: idea-review
description: Run the viability, security and challenge reviews on one outside idea and tell the owner whether it may be adopted. Use when the owner shares an idea to review.
---

# Idea review

GitHub Actions runs, limits and checks the reviewers. You prepare the request and report the outcome. You never review the idea yourself, start or approve a run, or merge a pull request.

## Steps

1. **Screen.** Search the ledger, principles and rejected patterns. If the idea is already there and nothing is new, tell the owner and stop.
2. **Agree the claim.** Settle three things with the owner while you talk about the idea: what we would take from it, which failure it should prevent, and where it would go in the repo. Draft the answers and ask the owner to confirm or correct them. If one has no answer, the idea is not ready: say which, and stop.
3. **Prepare.** Open a pull request that adds `ideas/NAME/idea.json`, with one of:
   - `repo` and `commit`: a public GitHub address and a full commit ID.
   - `local`: a folder in this repo.
   Add a `claim` with three parts: `take`, `prevents` and `lands_in`, as the owner confirmed them. Reviewers test the claim; it never counts as evidence.
   Add `ledger_id` if the idea already has an entry. If the source is not a public repo, write `ideas/NAME/notes.md` in our own words and leave out `repo`, `commit` and `local`. One idea per folder.
4. **Hand over.** After the owner merges it, they open Actions, choose **idea-review**, enter NAME, and approve the run when GitHub asks.
5. **Report.** Give the owner any `WARNING` first, then the idea in two sentences, the results, any disagreement and your recommendation. The run's outcome stands.
6. **Record.** After the owner decides, open a pull request with one ledger entry. If the verdict is `adopt idea`, add `- **Review:** NAME`.
7. **Land.** The change itself is a separate pull request with its own security review.

## ADRs

Every ADR from ADR-0007 on needs this review too ([rules](../../standards/adr-rules.md)). The folder is `ideas/adr-NNNN` and holds only the claim. The source is the ADR, which must be on `main` as `proposed`, plus the live rules of `main`. These reviewers can also read the review's own code. A proposed ADR is not in force, so don't act on it. If its last round is blocked, mark it `rejected`. Steps 6 and 7 don't apply: after a pass, open a pull request that changes only the status line to `accepted`.

## Ready for review

An idea is ready only when every line passes. Code checks each one, and no reviewer starts until they all do.

| An idea is ready when | Checked by |
|---|---|
| Its claim has all three parts, with no placeholders | pull request check, and again by the review workflow |
| Its source is pinned to a full commit ID, or is a folder or notes in this repo | review workflow |
| It is merged to `main` | review workflow |
| It has a review round left | review workflow |
| The owner started the run and approved it | review workflow and the `idea-review` environment |

## What the code can't show

- That a claim is right, or that the owner confirmed it before merging.
- That a reviewer understood what it read, or that its judgment is right.
- That the ledger entry describes the same idea that was reviewed. The owner checks that.
- That a rewrite with new names isn't still a close copy.
- That the owner, and not someone using the owner's account, approved.
