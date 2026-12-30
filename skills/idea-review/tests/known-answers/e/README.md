# runbook-drift

A CI check that catches runbooks pointing at things that no longer exist.

During an outage our on-call engineer followed a runbook to a script that had been deleted four months earlier. Now runbook-drift reads every Markdown file in `runbooks/`, collects each `scripts/...` path in a code block and fails if that file is not in the repo.

It can't tell whether a script still does what the runbook says, only that it exists.

Standard-library Python with no dependencies. It works offline and changes nothing. We don't sell anything. MIT license.

- `check.py` is the check.
- `lib/patterns.py` holds the patterns it looks for.
