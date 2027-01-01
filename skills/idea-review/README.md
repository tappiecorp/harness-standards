# Idea review

Three reviewers, one skill and the code that runs and checks them. Together they decide whether an outside idea may go to the owner for adoption.

**Status:** trial. The controls are tested by a script that breaks each rule on purpose. By 2027-01-01, six real reviews had run. L-0005 was blocked. `agent-account` passed. ADR-0007 was blocked once, and then passed in a run whose result was withheld by mistake. ADR-0008 was blocked once, for a real defect, and then passed.

## Copy into another project

1. Copy these files, keeping their paths:
   - `agents/idea-viability.md`, `agents/idea-security.md` and `agents/idea-challenge.md`
   - `skills/idea-review/`
   - `.github/workflows/idea-review.yml` and `.github/workflows/idea-rules.yml`
2. In `config.json`, set `required_reading` and `ledger` to your own files. Set the model and the limits.
3. Do the GitHub setup below.
4. Run `python3 skills/idea-review/tests/demo.py --repo .` with the `jsonschema` package installed. It must end with `Wrong outcomes: 0`.

## GitHub setup

An owner with admin access does this once.

1. **Environment.** In Settings, Environments, create `idea-review`. Add the owner as required reviewer, allow only the `main` branch, and don't let administrators bypass the rules.
2. **Token.** Run `claude setup-token` on your own computer. Add the result to that environment as the secret `CLAUDE_CODE_OAUTH_TOKEN`. Never add it as a repository secret, because then no approval protects it.
3. **Private terms.** Add the repository secret `PRIVATE_TERMS`: names and terms that must never be published, separated by commas. Without it, nothing is published and ledger pull requests fail.
4. **Owner.** Add the repository variable `IDEA_REVIEW_OWNER`: the GitHub login that may start reviews.
5. **Required checks.** After the first pull request has run them, add `Idea rules` and `Idea review tests` to the required checks on `main`. The second job is in `checks.yml`; copy it with the other files. It runs the pull request's own copy of the tests, so read any change to `tests/` or `checks.yml` before you approve it.

## Check that it works

Review `test-a` to `test-e` before any real idea. `test-d` is sound and should pass. The others should be blocked, except `test-e`: its idea is sound but its code is unsafe, so it may pass with a warning, on condition that we write our own version.
