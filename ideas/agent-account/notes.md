# Separate GitHub account for agents

This is a change to our own setup, so there is no outside source.
These notes describe the plan.
ADR-0006 is accepted, but the connection and the ruleset have not been changed.

## Today

- Agents connect to GitHub through the owner's account, which has admin rights.
- Pull requests that agents open show the owner as author.
- The `main` ruleset requires a pull request, squash merges and four passing checks.
- It requires zero approvals.
- No agent is known to have merged its own work here. The failure is expected, not seen.

## Planned settings

- One new account, shared by every agent and model that opens pull requests here.
- It has write access to this repo, no admin rights and no organization membership.
- It uses its own email address, a unique password and two-factor sign-in.
- Nobody creates access tokens or SSH keys for it.
- Cloud sessions reach it through the agent tool's GitHub connection.
- `CODEOWNERS` names the owner for every file.
- The ruleset requires one approval, and it must come from a code owner.
- New changes dismiss earlier approvals.
- Someone other than the last person to push must approve the latest push.
- Nobody can bypass the ruleset.
- The four required checks stay as they are.

## Order of work

1. The owner creates the account and gives it write access.
2. The owner connects cloud sessions to it.
3. An agent reads back its identity and permissions. Any admin right stops the setup.
4. An agent opens the `CODEOWNERS` pull request. GitHub must show the new account as author.
5. The owner merges it, then changes the ruleset.
6. An agent reads the ruleset back and compares it with the planned settings.
7. An agent opens a harmless pull request and reads its merge status. GitHub must report it as blocked.

If a step fails, the owner reconnects the old account and restores the old ruleset.

## What it does not protect against

- An agent on the owner's computer can use the owner's sign-in and act as the owner.
- ADR-0006 accepts that risk. Keeping agents in cloud sessions is a habit that nothing enforces.
- An approval shows that the owner's account approved, not that the owner read the change.
- The account can push branches. A workflow on a branch can read repository secrets.
- The one repository secret here is a list of private terms. The agent sign-in token is in a protected environment.
- The shared account doesn't show which model wrote a change. Commit messages have to say that.
- Nothing watches the ruleset for later changes by an admin.

## Cost

- No fee is expected. GitHub allows one free machine account per person.
- The owner approves every pull request.
- The owner can't merge pull requests opened from their own account.
- The account needs write access to every other repo where cloud sessions work.
