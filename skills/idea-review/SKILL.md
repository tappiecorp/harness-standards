---
name: idea-review
description: Run the viability, security and challenge reviews on one outside idea and tell the owner whether it may be adopted. Use when the owner shares an idea to review.
---

# Idea review

GitHub Actions runs, limits and checks the reviewers. You prepare the request and report the outcome. You never review the idea yourself, start or approve a run, or merge a pull request.

## Steps

1. **Screen.** Search the ledger, principles and rejected patterns. If the idea is already there and nothing is new, tell the owner and stop.
2. **Prepare.** Open a pull request that adds `ideas/NAME/idea.json`, with one of:
   - `repo` and `commit`: a public GitHub address and a full commit ID.
   - `local`: a folder in this repo.
   Add a `claim` with three parts: `take` (what we would take from it), `prevents` (which failure it should prevent) and `lands_in` (where it would go in the repo). Draft it, and confirm it with the owner before you open the pull request. No review starts without it, and the pull request check fails. Reviewers test the claim; it never counts as evidence.
   Add `ledger_id` if the idea already has an entry. If the source is not a public repo, write `ideas/NAME/notes.md` in our own words and leave out `repo`, `commit` and `local`. One idea per folder.
3. **Hand over.** After the owner merges it, they open Actions, choose **idea-review**, enter NAME, and approve the run when GitHub asks.
4. **Report.** Give the owner any `WARNING` first, then the idea in two sentences, the results, any disagreement and your recommendation. The run's outcome stands.
5. **Record.** After the owner decides, open a pull request with one ledger entry. If the verdict is `adopt idea`, add `- **Review:** NAME`.
6. **Land.** The change itself is a separate pull request with its own security review.

## What the code can't show

- That a claim is right, or that the owner confirmed it before merging.
- That a reviewer understood what it read, or that its judgment is right.
- That the ledger entry describes the same idea that was reviewed. The owner checks that.
- That a rewrite with new names isn't still a close copy.
- That the owner, and not someone using the owner's account, approved.
