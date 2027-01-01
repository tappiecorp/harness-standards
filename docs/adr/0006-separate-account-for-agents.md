# ADR-0006: Agents use their own GitHub account, and main needs the owner's approval

- **Status:** accepted
- **Date:** 2027-01-01

## Context

Agents working on this repo connect to GitHub through the owner's account. On 2027-01-01 that connection had admin permission here, and the `main` ruleset required zero approvals. Pull requests that agents opened showed the owner as author. [ADR-0004](0004-run-idea-reviews-in-github-actions.md) names this gap: GitHub can't tell the owner's approval from an agent's.

Only instructions stop an agent from merging its own work. That is the "told to" state, which doesn't count as enforcement ([P1](../principles.md)).

GitHub doesn't let authors approve their own pull requests. Its rulesets can require approval from a [code owner](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) and [approval of the latest push](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) by someone other than the person who pushed it.

## Decision

Agents work on this repo only in cloud sessions. Those sessions connect to GitHub through a separate account that has write access to this repo and no admin rights. The owner keeps the only admin account.

The `main` ruleset requires one approval, from a code owner, covering the latest push. New changes dismiss earlier approvals. A `CODEOWNERS` file names the owner for every file. Nobody can bypass these rules.

The GitHub sign-ins on the owner's computer stay as they are. The owner accepts the risk this leaves, described below.

### Alternatives considered

- **Keep one account and a "Generated with Claude Code" footnote.** The footnote gives credit but blocks nothing.
- **Require an approval but keep one account.** Every agent pull request would show as the owner's, and the owner couldn't approve it.
- **Require any one approval, without a code owner.** Any account with write access would count, including the agents' account on someone else's pull request.
- **Sign the tools on the owner's computer in as the agents' account, or run agents there under a separate user account.** This would narrow the accepted risk. Deferred, because it is a large change to how the owner works.

## Consequences

- A cloud session can't merge without the owner's approval, or change the ruleset.
- The owner approves every pull request before it merges.
- The owner can't merge pull requests opened from their own account, because there is no other code owner. An agent in a cloud session opens them instead.
- The agents' account needs its own email address, password and two-factor sign-in.
- Cloud sessions use one GitHub connection, so the account needs write access to every other repo where cloud sessions work.
- The approval rule is turned on only after a test pull request shows the agents' account as its author.

**Accepted risk:** An agent running on the owner's computer, in any project, can use the owner's GitHub sign-in there. It can then act as the owner, including approving a pull request or changing the ruleset. Keeping agent work on this repo in cloud sessions is a habit that nothing enforces. Revisit this before an agent runs unattended on that computer, or before anyone else can merge here.

**Where the protection stops:** Approval shows that the owner's account approved, not that the owner read the change. An account with write access can still push branches, and a workflow on such a branch can read repository secrets. Secrets in a protected environment are not exposed that way.
