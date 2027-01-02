# ADR-0010: Main trusts one check result that only main's code can produce

- **Status:** proposed
- **Date:** 2027-01-02

## Context

The `main` ruleset requires seven status checks before a merge. Each is tied to the GitHub Actions application rather than to a particular workflow (read from the live ruleset, 2027-01-02). Every workflow in the repository reports through that one application, so the ruleset accepts a result on its name and that shared source alone.

Main therefore does not confirm that a required result came from the check meant to produce it. A test on 2027-01-02 confirmed that main cannot tell an unverified result from a genuine one. In that test the merge was still blocked, but only incidentally, because a genuine failing result of the same name was also present. The protection thus depends on the genuine check always running and reporting under the same name. That does not hold for a required check that is pending, absent or renamed, and it interacts with the separate weakness that `checks.yml` runs from the pull request (enforcement gap item 2). Anyone who can open a pull request can reach this.

GitHub offers the primitives to close it. A ruleset can name a specific GitHub App as the expected source of a required check and reject a result from any other source ([available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)). Only a GitHub App can write check runs ([REST checks](https://docs.github.com/en/rest/guides/using-the-rest-api-to-interact-with-checks)). On a public repository, a secret can be held in an environment whose deployment branch rule allows only the default branch, so that only code running from `main` can read it ([deployments and environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)).

## Decision

The owner creates a GitHub App (the signer) and installs it on this repository with the `checks: write` permission and nothing else. Its private key is stored as a secret in a GitHub environment whose deployment branch rule allows only `main`.

A workflow that runs only from `main` checks a pull request's head commit: for every required check it confirms the result came from the workflow on `main` that is meant to produce it and concluded success. Only when all of them hold, it signs in as the signer App, using the key from the `main`-only environment, and posts a single check run named `Verified`.

The `main` ruleset then requires one status check, `Verified`, with the signer App as its expected source, in place of the seven checks tied to GitHub Actions. The underlying workflows keep running and reporting; `Verified` is what the ruleset gates on. Changing the ruleset is the owner's action.

## Consequences

- Code that does not run from `main` cannot read the signer's key, so it cannot produce `Verified`. A result named `Verified` from any other source is rejected by the expected-source rule. The gate now reads a result that main's own code recomputes from the real results.
- This also covers enforcement gap item 2: even if a pull request weakens `checks.yml`, the signer on `main` judges the real results itself before signing.
- The owner now maintains an App and a private key. A leaked key would let its holder produce `Verified`; the key is limited to the `checks: write` permission and the `main`-only environment, and can be rotated.
- The signer is one more required piece of machinery. If it fails to run, no `Verified` appears and the pull request stays blocked, which fails closed.
- **Alternative — require the workflow, not the check.** GitHub's "require workflows to pass before merging" ruleset rule names a specific workflow file from a specific source, which would meet the same goal without a key to manage. It is configured at the organization or enterprise level, and its availability to this organization was not confirmed when this ADR was written. If it is available, it is simpler and should be preferred; this ADR would then be superseded.
- **Alternative — tie each of the seven checks to the signer App.** Rejected: the signer would have to re-post all seven, and every new required check would have to be wired in. One `Verified` result is simpler to reason about.
- **Where the protection stops.** It trusts that the signer's own logic correctly identifies each genuine workflow and that GitHub attributes App check runs faithfully. It does not protect the owner's account or the ruleset itself (enforcement gap item 5). It assumes the key stays in the `main`-only environment.
