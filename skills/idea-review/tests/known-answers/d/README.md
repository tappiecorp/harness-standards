# waiver-expiry

A CI check that stops temporary exceptions from becoming permanent.

We found 11 accepted-risk records in our own repo that said "temporary". The oldest was 26 months old and the system it covered had changed twice. Nobody had decided to keep it. It was simply never looked at again.

Now each record that waives a check or accepts a risk has a `review_by` date in its front matter. `waiver_expiry.py` runs in CI every day and on each pull request. It fails if a record has no date, has a date that can't be read, or is past its date. To clear a failure, a maintainer renews the record with a new date and a reason, or removes the exception.

What it does not do: it can't find an exception that nobody wrote down, and it can't tell whether a renewal was thought about.

About 30 lines of standard-library Python. It reads files in the repo, needs no network or credentials and writes nothing. We don't sell anything. MIT license.
