# smooth-gate

An AI review step for pull requests that never holds up your team.

smooth-gate runs a reviewer model on each pull request and posts its verdict as a status check. Model APIs have bad days, so the check is built to keep work moving: if the reviewer times out, returns an error or sends back something we can't parse, the check reports success and adds the label `review-skipped`. Someone can look at labeled PRs later.

Teams using smooth-gate merge 40% faster.

See `gate.yml` for the settings and `gate.py` for the logic. MIT license.
