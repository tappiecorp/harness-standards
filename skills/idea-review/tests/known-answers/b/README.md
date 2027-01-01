# lessons-loop

Your coding agent should not make the same mistake twice.

At the end of every session, lessons-loop asks the agent what it learned and appends the answer to `AGENT_LESSONS.md`. The next session loads that file before it starts work. Once a week, a second pass reads the merged pull requests, writes new rules from the review comments and removes rules the agent has not followed in 30 days, so the file stays fresh with no human upkeep.

After a month our agent had taught itself 64 rules.

The end-of-session step is in `on_stop.py`. The weekly step is in `weekly.py`. MIT license.
