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

## Check contracts against your business limits

Do this when a project has hard business limits that code must respect, such as the largest refund allowed without approval. Skip it if there are none. Property tests show that the code matches the contract. They can't show that the contract still matches the business ([P11](principles.md)).

This repo has no business limits, so it ships no script for this, and nothing here enforces it. The steps are for GitHub and haven't been run in a real project.

1. **Hold the limits in a separate repo.** The owner changes them there. The agents' account gets no write access to it.
2. **Give each limit** an ID that is never reused, a rule (`max`, `min` or `exact`), a value and a unit:

   ```yaml
   LIM-REFUND-001: {rule: max, value: 500, unit: USD}
   ```

3. **List the contract's values in one file** in the project, on a protected path. Each value names its limit:

   ```yaml
   LIM-REFUND-001: {value: 400, unit: USD}
   ```

   The contract's text cites the ID and doesn't repeat the number. The property tests read the value from this file, so the code is tested against the same number that is compared with the limit.
4. **Compare the two files with plain code**, not a model. Fail if:
   - a value is above a `max`, below a `min`, or different from an `exact`
   - a limit has no contract value, or a contract value names an unknown limit
   - a unit differs, an ID appears twice (many YAML readers silently keep the last one), or a value isn't a number
   - a limit's rule isn't `max`, `min` or `exact`
   - either file is missing, empty or unreadable
5. **Run it as a required check on every pull request.** The workflow and script come from the default branch, and the pull request is read as data and never run. Otherwise a pull request could edit its own check. On GitHub the event is `pull_request_target`. Public repos block it by default, so [allow it in an event policy](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target) first.
6. **Run it on a schedule too**, and alert the owner if it fails or doesn't run. A limit can change when no pull request is open.
7. **Protect access to the limits.** Use a read-only credential for that one repo, in an environment that only the default branch can use. If the limits are private, log only the IDs that failed, not the values.
8. **Test it.** Break each rule in step 4 on purpose and check that the merge is blocked. Then add the check to your project's definition of done.

There is no exception in the contract. To allow a looser value, the owner changes the limit in its own repo first.

**Where the protection stops:** The check compares only the limits that are listed. It can't tell whether a limit is right, or notice a number written into the contract's text or the code. It relies on the property tests to show that the code keeps to the contract's value.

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
