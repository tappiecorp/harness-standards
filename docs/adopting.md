# Adopting these standards

## Import, don't track

1. Fork or copy a **tagged release** into your organization's repo. Don't track `main`.
2. Record the import in an ADR on your side: tag, commit, source URL, license, and why.
3. Keep `LICENSE` and `NOTICE`; mark files you modify, as Apache-2.0 requires.
4. A later release is a new import with a new ADR, reviewed like any other change to agent instructions ([P34](principles.md)).

From the moment of import, your fork is your organization's. Changes you make there stay there unless your organization decides otherwise in writing.

## Give agents their own account

Do this before agents open pull requests in your repo. Otherwise their work shows as yours, and the source host can't tell your approval from theirs ([ADR-0006](adr/0006-separate-account-for-agents.md)). These steps are for GitHub and for sessions you supervise. Headless jobs still go through the dispatcher, with no write credentials in the sandbox ([architecture](architecture.md)).

1. **Create one account** for all agents, with its own email address, a unique password and two-factor sign-in. Create no access tokens or SSH keys. GitHub's terms allow a person one free machine account.
2. **Give it write access** to this repo only. Add it as a collaborator, not as an organization member, and never as an admin.
3. **Connect your agent tool** to GitHub as that account. Have an agent read back its login and permissions. Stop if it has admin rights.
4. **Add `.github/CODEOWNERS`** with one rule that names you for every file: `* @your-login`. Have the agents' account open that pull request, and check that GitHub shows the account as its author.
5. **Merge it, then change the ruleset** on your default branch. Require one approval, review from code owners, and approval of the most recent push. Dismiss stale approvals. Keep your required checks.
6. **Check the bypass list yourself.** It must be empty. An account without admin rights can't see it.
7. **Test it.** Have an agent open a small pull request and wait for every check to pass. GitHub must still block the merge. Approve it, and the block must clear.

If a step fails, pause agent work until it is fixed. Don't go back to an admin connection.

Afterwards:

- Don't push to an agent's pull request. You couldn't then approve it.
- You can't merge pull requests opened from your own account. Have an agent open them.
- Give the account another repo only when that repo has the same rule.

**Where the protection stops:** An agent that can use your own sign-in, for example on your computer, still acts as you. Approval doesn't show that you read the change. The account can push branches, and a workflow on a branch can read repository secrets, so keep secrets in a protected environment. Nothing here detects a later change to the ruleset.

## Start small, earn the rest

A heavy process with nothing shipped through it is theater. Start with a day-one kit and add the rest when volume or a measured failure justifies it ([P30](principles.md)).

| Stage | Adopt | Trigger to move on |
|---|---|---|
| Day one | ADRs ([rules](../standards/adr-rules.md)); issue types and traceability ([rules](../standards/issues.md)); the three requirement states ([P1](principles.md)) for anything AI produces; metric definitions with data-quality checks ([visual spec](../standards/visual-spec.md)); the DevOps practices that double as compliance evidence ([map](devops-practice-map.md)) | AI is producing changes regularly |
| First agent jobs | spec format; definition of done rows that apply; handoff and verdict schemas; protected instruction files; workstation profile ([architecture](architecture.md)), supervised only | jobs run without someone watching |
| Unattended | full runner contract; fail-closed reviewer as a required check; hooks backed by every layer; circuit breakers; alarms on silence | more than one project or slot |
| Scale | promotion ladder and earned autonomy; model tier ladder; rule harvesting; batch merging | measured queueing or cost problems |

Every stage keeps the two owner gates: approve the spec and plan, approve the merge.

## Copy the hidden-numbers check

[`checks/hidden_numbers.py`](../checks/hidden_numbers.py) fails when a skill or agent file states a limit as a number ([P13](principles.md)). It needs only Python.

1. Copy the `checks/` folder and the `hidden-numbers` job from `.github/workflows/checks.yml`.
2. If your files live elsewhere, pass the patterns: `python3 -I checks/hidden_numbers.py '.claude/skills/*/SKILL.md' '.claude/agents/*.md'`. A pattern that matches no file fails.
3. Add `No hidden numbers` to your required checks. Until then it reports but doesn't block a merge.

It matches words, so it can miss a limit phrased in an unusual way. It doesn't check that the number in config is enforced. It runs the pull request's own copy, so read any change to `checks/` before you approve it.
