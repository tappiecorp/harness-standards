# Continue a long job in a fresh session, from saved notes

This idea is our own. It came from a discussion with the owner about long agent jobs.
No outside project or code is behind it.
The facts about Claude Code come from its public documentation, read on 2027-01-02.
We have not run any of this.

## The gap

A model can hold only so much conversation. When a long job comes near that size, the agent tool can compact it: it replaces the conversation with a summary.
Claude Code then [reloads the main instruction files from disk](https://code.claude.com/docs/en/context-window.md#what-survives-compaction). A decision or a failed attempt survives only if the summary mentions it.

- **Expected, not seen:** the agent loses a decision, then contradicts it or repeats a failed attempt. No long unattended job has run here.
- **Seen in the repo:** nothing here says what happens when a job's conversation fills up. The [handoff](../../standards/handoff.md) is written at the end, and has no required place for decisions or failed attempts.

Small jobs are still the first defense. This idea is for a job that outgrows its conversation anyway.

## The idea in short

An unattended job never compacts. The agent keeps a notes file as it works.
When the conversation reaches a set size, plain code ends the session and starts a new one in the same sandbox.
The new session gets the job's original input, the files as they are, and the notes.

Only the conversation is replaced. The job, the attempt, the sandbox and the limits stay the same.
Live work with the owner may still compact.

## Rules

1. **No compaction.** The job's managed settings turn off all compaction, and a hook blocks it as a second layer. Both also cover helper agents. The dispatcher blocks a job whose transcripts show that a compaction happened.
2. **Notes have a fixed form.** The file has three required lists: decisions with reasons, failed attempts with what happened, and next steps. An empty list must say "none". Code checks the form and a size cap from config. The file is outside the repo's work tree, so it can't enter the bundle.
3. **Code watches the size.** A small program outside the agent, the session supervisor, reads the token counts that the agent tool reports after each model call. Config holds two sizes, both well below the model's limit, and a cap on the size of one tool result.
   - At the first size, a hook tells the agent to update its notes.
   - At the second size, the supervisor ends the session between tool calls, along with anything the session left running.
4. **No valid notes, no new session.** The supervisor starts the next session only if the notes are valid and changed after the first size was reached. Otherwise the job stops as BLOCKED, and its transcript is kept.
5. **The new session starts clean.** It gets the same instructions, model and tools, the original job input from the dispatcher's copy, and the notes marked as unverified advice. Notes are never loaded as an instruction file. Where the notes and the job input disagree, the job input wins.
6. **Limits belong to the job, not the session.** Fix cycles, time and spend continue from the earlier sessions, and the supervisor keeps the counts where the agent can't write. Config also caps the number of sessions. Past a cap, the job stops as BLOCKED (P17).
7. **Notes prove nothing.** No code reads them to decide whether a step is done. The last session must run every required check again on the final files. Done is still computed (P2), and only a valid handoff moves the job forward (P3).
8. **Notes end with the job.** When the job ends, code saves the notes and every session's transcript as job artifacts, with the same access and deletion rules as the logs. No other job and no later attempt gets the notes (P33). They are never copied into a pull request.

## When the job itself stops

If the sandbox is lost or the job is stopped, this idea does not restart it.
The saved job state idea (`job-state`) decides where a stopped job starts again. Its draft discards work that has no valid handoff.
It may point to the saved notes by ID and hash, so that the owner can find them.
The two ideas are separate. This one works without the other, because a fresh session in the same sandbox is not a restart of the job.

## How code would test it

A script replaces the model. All of these must pass before the first real run.

| Rule | Test | Expected |
|---|---|---|
| 1 | Ask for a compaction in the main session and in a helper, first with the setting on, then with only the hook; put a compaction marker in a transcript | none happens; the dispatcher blocks the job |
| 2 | Leave out a list; leave one blank; go over the size cap; write notes inside the work tree | invalid each time; the dispatcher rejects the bundle |
| 3 | Pass each size; return one very large tool result; leave a process running at the second size | reminder, then stop; the result is cut at its cap; the process is ended |
| 4 | Reach the second size with missing, invalid or unchanged notes | BLOCKED, and the transcript is kept |
| 5 | Write notes that change the task or the write paths | the new session gets the original input, and the dispatcher still rejects files outside the paths |
| 6 | Use up part of each limit, then change session; try to edit the counts as the agent; go past the session cap | the counts continue; refused; BLOCKED |
| 7 | Write "all checks passed" in the notes while a check fails | the job is not done |
| 8 | Start another job, and a second attempt of the same job | neither can read the notes |

Before building it, compare both ways on the same long tasks: count the decisions contradicted and the failed attempts repeated with compaction, and then with fresh sessions.
If fresh sessions are not better, drop this idea.

## What Claude Code offers today

- [`DISABLE_COMPACT`](https://code.claude.com/docs/en/env-vars.md) turns off all compaction, including the manual command.
- A [`PreCompact` hook](https://code.claude.com/docs/en/hooks.md#precompact) can block a compaction. If the model service has already refused the request as too long, blocking makes that request fail. That is why the size in rule 3 must come earlier.
- Helper agents [can compact too](https://code.claude.com/docs/en/sub-agents.md#auto-compaction), and a compaction leaves a `compact_boundary` entry in the transcript.

The documentation does not say outright that `DISABLE_COMPACT` covers helper agents. The test for rule 1 must show it.

## Why not something smaller

- **Only turn compaction off.** A long job then fails when it is full, and everything in the conversation is lost.
- **Improve the summary instructions.** The summary is still written once, by a model, when the conversation is already full. Nothing checks what it left out.
- **Write notes, but still compact.** This is the closest alternative. It keeps the notes but leaves the agent with both a summary and the notes, and no rule for when they disagree.
- **Only make jobs smaller.** This is better where it works. Nobody can know a job's size exactly in advance.

## What it does not protect against

- Code can check that the notes are there, not that they are true or complete. An agent can leave out a decision. The transcript keeps it, but the new session doesn't read the transcript.
- Hostile text that reached the first session can reach the next one through the notes. The old conversation would have carried it too. The sandbox, the write paths and the dispatcher are the real limits.
- A session that takes control of its sandbox could change the supervisor, the counts or the transcript. The hard time limit, the spend cap on the key and the dispatcher's checks still hold.
- Notes can contain anything the agent saw, including private data, so they need the same care as transcripts.

## Cost

- One small program, one hook, a form for the notes and the tests. No new agent, credential or network route.
- Each new session pays to read the job input, the notes and some files again. Writing notes also costs tokens. Neither is measured.
- The owner looks at jobs that stop because of bad notes or the session cap.

## Not part of this idea

- Prompt caching rules. They save money and don't protect context.
- Where a stopped job restarts. That is the `job-state` idea.
- Learning from finished jobs, which is L-0006.

Nothing is built now. The standards would describe the design, and a project would build it with its dispatcher.
