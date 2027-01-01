# ADR-0004: Run idea reviews in GitHub Actions in this repo

- **Status:** proposed
- **Date:** 2026-12-30

## Context

A review counts only if code can show who ran it, what the reviewer did and that nobody edited the result. In a trial on 2026-12-30, 12 of 15 reviewers used a shell although their instructions said not to. A reviewer's own report, or a log in a folder that agents can write to, is therefore not enough ([P1](../principles.md), [P4](../principles.md)).

This repo is public, so its Actions logs and artifacts are public too. On public repos, GitHub environments can hold a secret until a named person approves the run.

## Decision

Idea reviews that count run in this repo's `idea-review` workflow, on GitHub-hosted runners, and nowhere else.

- The Claude sign-in token is a secret of the `idea-review` environment. The owner is its required reviewer, only `main` may use it, and administrators can't bypass it.
- Sources are public repos at a pinned commit, or our own notes. Third-party files are not committed here.
- Results are public. Code withholds all of them if they contain a private term or a sign-in token.
- A ledger entry may say `adopt idea` only if GitHub's run list shows a passed review of that idea, or an accepted ADR overrides the block.

### Alternatives considered

- **Reviewers started from a chat session.** Rejected: code can't prove how they ran.
- **A separate private repo.** Deferred: it keeps results private, but it adds a second repo to maintain, and required checks there need a paid GitHub plan.

## Consequences

- Nothing private can be reviewed here. Such an idea needs notes that are safe to publish, or waits.
- The owner approves every run by hand.
- The token gives access to the owner's Claude subscription and lasts one year. If it may have leaked, the owner revokes it.
- Evidence is kept for 90 days. The run list, which the ledger check uses, depends on the runs not being deleted.

**Where the protection stops:** GitHub shows pull requests and approvals made through the owner's account as the owner's, including an agent's. Until agents use their own account and `main` requires an approval, GitHub can't tell the two apart. A reviewer that behaves correctly can still judge wrongly. The private-terms check finds only terms on the list.
