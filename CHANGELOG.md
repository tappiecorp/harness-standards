# Changelog

## Unreleased

- Idea review (trial): viability, security and challenge reviewers, run in GitHub Actions and checked by code. Ledger entries can say `adopt idea` only with a passed review or an accepted ADR. Outcomes so far are in the idea-review README.
- New check, `One task` (issue rules version 2): every pull request names one open issue that the owner opened. It fails if it writes an ADR which that issue's title doesn't name. It can't judge whether other changes belong to the task.
- New issue form for tasks (issue rules version 3): what is wanted, why, when it is done and what is out of scope. GitHub requires the first three in the form.
- Tasks link themselves (issue rules version 4): a task with `[PR 51]` in its title is the task for pull request 51, and a new workflow, `recheck-tasks`, runs the `One task` check again when one of the owner's issues changes. That workflow has write access to GitHub Actions, and to nothing else.
- The `One task` check also reads the task's description (issue rules version 5). It fails if a required field is empty, if a "Done when" line doesn't end with `review` or a check that `main` requires, or if someone other than the owner edited the description last. It can't judge whether the results were reached. An edit to the task's text runs the check again.
- Overlapping tasks are caught by code (issue rules version 6): a task names its idea and the files it will change. A second open task for the same idea fails, one that shares a file waits for the older task to close, and a pull request may change only the files its task lists. `checks/task_link.py` looks for overlap before the owner gets a link. It can't catch two tasks with the same goal but no shared idea or file.
- Idea review: every real idea needs a claim that says what we would take, which failure it should prevent and where it would go. Without one, the pull request check fails and no review starts.
- ADR rules version 2: every ADR from ADR-0007 on must pass the three reviews before it is accepted, and accepted ADRs are locked. The `Idea rules` check enforces both. Reviewers of an ADR can read the review's own code and the live rules of `main`.
- Idea review: a run that stops before any reviewer starts no longer uses up a review round.
- Idea review: results are withheld for a whole sign-in token, not for text that only mentions one. The old check withheld every ADR review that included the review's own code.
- Definition of done version 2: criterion 16, every outside idea has a complete claim (ADR-0005).
- New check, `No hidden numbers`: a pull request fails when a skill or agent file states a limit as a number, such as a timeout, a round count or a spend cap (P13). Other projects can copy it from `checks/`.
- Agents use their own account, and `main` needs the owner's approval as code owner (ADR-0006, ledger L-0009). The adoption guide has the setup steps.
- Principle P35: candidate rules are checked against the current code, PR text is treated as untrusted, and plain code counts how often each accepted rule is broken. Nothing enforces this yet, because the rule harvester and the metrics job are not built.
- The idea review's rule-breaking test runs on every pull request, not only before a review.
- Idea review: only the latest review of an idea or ADR counts, and only if it ran on a commit of `main`. A rejected ADR can't be reopened or deleted. The ADR-0008 review found all three gaps.
- Idea review: no setting in its `config.json` (limits, questions, required reading and hidden files) can change without a newer accepted ADR that lists exactly the new values. ADR-0003 already said so for the limits. The `Idea rules` check now enforces it.
- P11: contract values are compared with business limits held where agents can't change them. The adoption guide says how to check it. This repo has no such limits, so nothing here enforces it.
- Architecture 0.2: a job history section, design only (ledger L-0006). Code selects past jobs, an agent only proposes facts with a quoted source, and the owner approves them. The history summarizer is named as deferred; the rule harvester is tried first.
- Runner contract 0.2: agent sessions load tool (MCP) servers only from a fixed list that the branch can't change. The list is empty by default, and there is a template for it.
- New standard, [answering questions from documents](standards/retrieval.md) (ledger L-0007): code checks the user's permission on every search and checks every quote before an answer is shown. It applies only once a project adds such a feature. Nothing here enforces it, and the design has not been built yet.

## v0.1.0 — 2026-12-29

First public release. Design draft; not yet exercised in production.

- Architecture (components, agent roles, lifecycle, full and workstation profiles) and slice manifest template.
- Hooks and enforcement layers: standard hook set H1–H10, each backed by a dispatcher, CI or ruleset control.
- ADR rules (when required, immutability, ADR lint) and issue rules (types, traceability, agent limits), with issue templates.
- Adoption guide: release import and a staged path from a day-one kit.
- Idea ledger (five entries to investigate or adopt), ledger-entry template and `ledger-capture` skill.
- Principles, definition of done (15 criteria), spec format with requirement states, fail-closed reviewer verdict and handoff schemas, visual and metric spec, reference runner contract, DevOps practice map, theater audit, rejected patterns.
- ADR-0001 (record decisions as ADRs), ADR-0002 (license and contribution policy).
