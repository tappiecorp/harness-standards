# A second operator sets up the release before it is published

The source is a one-page infographic about running many agents, made with an AI tool.
It has no code, no detail and no measurements. We saw nothing else from its author.
These notes say what it shows, then what we would do differently.

## What the infographic shows

- One table lists three milestones for a whole system. Each is pass or fail.
- "Engine works": a fresh intake runs, tool choices pass, and a retest confirms fixes.
- "Ready to operate": a second operator completes 5 pilots without altering source code.
- "Commercially proven": a paid client accepts a live installation with a positive margin.
- It gives no reason for the number 5, and it does not say who counts as a second operator.

We take only the second milestone. Everything from "The idea in short" on is our own design.

## The gap

This repo exists to be copied into other projects. Nothing here shows that a copy works for anyone but the owner.
The promotion ladder (P28) tests one skill at a time. The definition of done covers one job at a time.

- **Seen:** `.github/workflows/recheck-tasks.yml` contains the owner's GitHub login. In a copy, another owner's issues do not start that job until the owner edits the workflow file. The setup steps in `docs/adopting.md` do not say so.
- **Expected:** other steps or values that only the builder knows. Nobody else has set up this harness yet, so we have not seen them.

## The idea in short

Before a release is called ready for others, an operator who did not build it sets it up twice. The operator gets the release and its public docs, and nothing else.
Plain code then checks the two repos. An agent's report that the setup worked does not count (P2).

## Rules

1. **The operator is new.** It is a person who did not build the harness, or a fresh AI session with no memory, notes or files from this project. It starts with the address of the tagged release.
2. **Two setups.** One is in an empty repo and one is in a repo that already has code and a workflow. Both are throwaway repos with no private content and no secrets that are used elsewhere.
3. **The owner only clicks.** An agent never gets admin rights (ADR-0006), so it cannot change GitHub settings. It names the step in the docs, and the owner does exactly that step. If the docs do not cover something, the setup fails. The owner does not explain.
4. **No harness file is edited.** The release contains a list of its files with a hash for each, and a list of settings files that an adopter must fill in, such as `CODEOWNERS`. Code compares each copied harness file with the release. A changed or missing file fails the setup, unless it is on the settings list. A workflow or a script can't be on that list.
5. **Good work passes.** A clean pull request passes every check that the docs say to require, and it can be merged after the owner approves it.
6. **Bad work is blocked.** Each of those checks gets one pull request with a planted violation for it. That check must fail, and it must be a required check in the repo. A block for another reason, such as a missing approval, does not count.
7. **The code that judges comes from the release.** The owner runs it, not the operator. It reads the two repos and never runs their content. If it can't read something, the setup fails.
8. **Pass is 2 of 2, with 0 edited files.** After a failure, the harness or its docs are fixed, a new release is tagged, and both setups start again in new repos.
9. **Every attempt is recorded.** The record holds the release tag, the commit of each repo, the pull request numbers, the result of each check, the kind of operator and the number of earlier attempts. Code writes the results.
10. **The release says what was shown.** If the operator was an AI session, the release notes say so. They do not say that other people have used it. A person repeats the test later.

## How code would test it

These tests use made-up repo data. All of them must pass before the first real setup.

| Rule | Test | Expected |
|---|---|---|
| 4 | Change one character in a copied script; delete one harness file | fails; fails |
| 4 | Fill in `CODEOWNERS`; put a workflow on the settings list | passes; refused |
| 5 | Make one required check fail, or leave it out, on the clean pull request | fails |
| 6 | Let a planted violation pass its check | fails |
| 6 | Make the check fail, but don't require it | fails |
| 6 | Block the pull request only with a missing approval | fails |
| 7 | Make the source host return an error | fails |
| 8 | Give one good setup and one bad one | fails |

## Why not something smaller

- **Search the files for the owner's login.** It finds the one problem that we already know. It can't find a missing step in the docs. It is worth having as well, because it is cheap.
- **Copy the files into a temporary folder in CI.** It tests the files, but not the docs or the GitHub settings. The checks block nothing until those settings are made.
- **Ask the operator if it was easy.** That is an opinion, and P22 asks for a count.

## Why two setups and not five

An empty repo and an existing repo can fail in different ways. More setups of the same kind add cost, and we know of no different failure that they would find. If a later adopter finds one, add that kind of repo to the test.

## What it does not protect against

- Help that nobody records. Code can't tell if the owner explained a step.
- Blind spots that an AI operator shares with the AI that helped to write the docs. A person may still get stuck where a session did not. That is why a person repeats the test.
- Problems that appear after setup, or in a kind of repo that was not tried.
- Damage to the existing repo's own files. The setup tool needs its own test for that.
- A planted violation shows that a check catches one example, not every violation.
- A weak harness. The test shows that it can be set up and that its checks block, not that the rules are good.

## Cost

- No new agent role, standing credential or service. A fresh session is an ordinary session.
- Someone writes the comparison code and its tests, and the release needs the two lists.
- The owner makes two throwaway repos and changes their settings by hand, for each attempt.
- Each attempt uses one or two AI sessions. We have not measured that.

## Not part of this idea

- The setup tool itself.
- The other two milestones in the table.
- The quality metrics in P23.

Nothing is built now. Until the comparison code exists, each rule is *unchecked* under P1.
