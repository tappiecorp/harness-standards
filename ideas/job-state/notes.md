# One state record per job, and a generated status page

The source is a one-page infographic about running many agents, made with an AI tool.
It has no code, no detail and no measurements. We saw nothing else from its author.
These notes say what it shows, then what we would do differently.

## What the infographic shows

- One panel is about persistent state. It says to resume jobs using verified checkpoints, handoffs and explicit receipts.
- Its picture lists three items: a verified checkpoint, a handoff receipt and a state token. It explains none of them.
- It doesn't say who writes the state, where it is kept, or what happens when many jobs run at once.
- Its other panels cover one lead agent with helpers, separate builders and checkers, versioned contracts, pinned tools and staged acceptance tests. We take nothing from those.

## The gap

The architecture says that the orchestrator holds phase state and the job queue.
It doesn't say where that state is kept, what may change it, or how a stopped job continues.

- **Seen:** the owner keeps status files by hand in other projects. They get bogged down when many threads run at once. We think the cause is that every thread reads and rewrites one file. We have not measured that.
- **Expected:** a job that stops and restarts could repeat a finished step or skip an unfinished one. No orchestrator runs here yet, so we have not seen this.

## The idea in short

Each job has its own record. Only plain code writes to it, and only after it has checked an event.
The status page is generated from the records. Nobody edits it.
When a job stops, code reads its record, confirms it against the source host, and continues from the last step that it can verify.

Everything from here on is our own design. The source does not show it.

## Rules

1. **One record per job, one writer.** The orchestrator is the only writer. The dispatcher reports its results to the orchestrator. Records are kept in the control zone. Agents and sandboxes can't read or write them. A second orchestrator refuses to start while the first one runs.
2. **Only checked events.** An event is added after code confirms it: job queued, sandbox started, bundle and handoff valid, branch pushed, pull request opened, required checks passed, merged, stopped or blocked. An agent's statement is never an event.
3. **No free text.** An event holds only its type, the time, the job ID, the attempt number, and IDs or commit hashes. Code rejects any other field. Text from an agent or a pull request can't enter a record, so a record can't carry instructions or private content.
   If a job has saved working notes, the record may point to them with an artifact ID and a hash, both set by code. That shows only which file was saved, not that the notes are true. The pointer is not a checkpoint.
4. **Add, never rewrite.** Code adds events in order and never edits one. Each write is complete or absent. If a record can't be read, or its events are out of order, that job stops as BLOCKED. Other jobs continue.
5. **The source host wins.** The record is not proof that a commit, check or merge exists. Before code continues a job, it asks the source host. If the two disagree, the job stops as BLOCKED and the owner sees both.
6. **The record passes no gate.** Done is still computed from the definition of done on the current commit (P2). No required check reads the record, and no event can replace a review or an approval.
7. **Restart from a checkpoint, in a fresh sandbox.** There are three checkpoints:
   - No valid handoff yet: start the job again from its base commit. Unfinished work is discarded.
   - Valid handoff, nothing pushed: continue at the push, with the bundle that the dispatcher kept (P19). Code compares the bundle's hash with the record first.
   - Branch pushed: continue from that commit on the source host.

   A restart counts as an attempt. The number of attempts is capped in config (P17). The old sandbox is stopped before a new one starts.
8. **The status page is generated.** The status reporter builds it from the records and shows when it was built. It has no edit path. If it is older than the limit in config, the silence alarm fires (P26). Only people who may see every project on the page can open it.

## How code would test it

A script replaces the agent and the source host. All of these must pass before the first real run.

| Rule | Test | Expected |
|---|---|---|
| 1 | Write to a record from a sandbox; start a second orchestrator; run many jobs at once | refused; refused; every event is in its own job's record |
| 2 | Have the agent say that it is done, with no handoff | no event is added |
| 3 | Add an event with a comment field; add a pointer to saved notes, then restart the job | rejected; the pointer doesn't change where the job restarts |
| 4 | Stop the orchestrator during a write; damage one record | no partial event; only that job is BLOCKED |
| 5 | Record a push that the source host doesn't have | BLOCKED |
| 6 | Record passed checks for a commit whose checks failed | the job is not done, and the merge stays blocked |
| 7 | Stop a job at each checkpoint, then past the attempt limit | it continues at the right step, and then is BLOCKED |
| 8 | Edit the status page by hand, then let it be built again; stop the reporter | the edit is gone; the alarm fires |

## Why not something smaller

- **Ask the source host for everything.** It knows branches, pull requests, checks and merges. It doesn't know about queued jobs, attempts, or a valid bundle that isn't pushed yet. The record is needed for those. For the rest, the source host stays the authority (rule 5).
- **One status file per thread, written by agents.** That stops the overwriting. It still trusts what an agent says about its own work, which P2 and P3 forbid.

## What it does not protect against

- Work done before a valid handoff is lost when a job stops. Small jobs limit the loss. Nothing recovers it.
- Anyone who controls the control host can change records. Rule 5 finds false claims about the source host, but not a false attempt count.
- A stop between a push and its event leaves the record behind the source host. Rule 5 then stops the job, and the owner has to look.
- A current status page doesn't show that the work is good.
- It doesn't help a project that has no orchestrator. Such a project needs its own script to build a status page from its pull requests and issues.

## Cost

- No new agent, model call, credential or network route. The orchestrator already needs access to the job queue, and the dispatcher already asks the source host about its jobs.
- Whoever builds the orchestrator also builds the record, the restart step and the tests.
- The owner looks at each job that stops because the record and the source host disagree.

## Not part of this idea

- Notes that an agent keeps about its own decisions, failed attempts and next steps. They are a separate idea. Those notes are an agent's account, so what they say never counts as an event. The record only points to the file (rule 3). That idea decides what the notes hold, where they are kept and who may read them.
- Marking a write before it starts, so that a push is not repeated. It is a separate idea that could use this record.
- Stopping jobs that have gone silent or are no longer wanted. It is also separate.
- Searching and condensing finished jobs, which is L-0006.

Nothing is built now. The architecture would describe the design, and a project would build it with its orchestrator.
