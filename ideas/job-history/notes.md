# Search past jobs and condense them into proposed facts

The source is a video walkthrough of a customer-service agent design.
We saw two screenshots of its whiteboard, not the whole video or any code.
These notes say what the whiteboard shows, then what we would do differently.

## What the whiteboard shows

- Each reply is saved to a history store that holds dated events and past chats. It is a SQL database plus a vector store.
- The agent looks up history in two ways together: by relevance (vector search) and by recency (SQL).
- History is condensed only after N new chats, not after each one.
- A summarizer agent on a cheaper model then distills the chats into facts.
- The facts go straight into a second vector store that the agent reads. No review is shown.
- Nothing shows where a fact came from, or what happens when a newer fact replaces it.
- It gives no measurements.

## The gap

P33 already makes logs and post-mortems read-only history, and says facts need a reviewed home.
Nothing here says how a lesson gets from that history into a reviewed fact.
A post-mortem (P24) explains one failed job. The rule harvester (P35) proposes rules from pull requests, not facts from jobs.
Without a path, a later job can repeat a mistake that an earlier log explains.
Updating memory after every job would also cost a model run each time.
We have not seen either failure here, because no project has job history yet.

## The idea in short

Plain code counts finished jobs, which are the events. After a set number, it searches the history for related events and hands them to a summarizer.
The summarizer can only propose facts. Code checks each proposal, and the owner approves them in one pull request.
Until that merges, no other job can read them.

We assume that hostile text in a log has taken control of the summarizer, in every run.
Everything from here to the tests is our own design. The source does not show it.

## Rules

1. **Code searches, not the agent.** A plain-code history job runs next to the log store, in the control zone. It finds events by meaning and by date and writes them, with the project's current facts, to a packet of files marked as untrusted data. The search index is a copy of the logs under the same access and deletion rules. Only the history job can read it.
2. **Batches.** The history job starts one run when the number of new events reaches the limit in config. It starts none while an earlier batch is waiting for the owner. Config also caps the packet size, the spend and the number of facts in a batch.
3. **The summarizer holds almost nothing.** It runs in a fresh sandbox with the packet and its own spend-capped model key, which the dispatcher injects from the vault. Its only network route is the existing one through the egress proxy to the model provider. It has no search tool, no write credential and no memory between runs.
4. **Data stays in its project.** Each project has its own index and its own runs. Code masks credentials before anything is indexed. Jobs that handled data which may not reach the model provider are left out. The model that turns text into search vectors runs locally, at a pinned version with a license we accept, so the index sends nothing outside.
5. **Every fact cites its event.** A proposal holds one short plain-text fact, an event ID and a word-for-word quote. Code rejects it if the event is not in the packet, the quote is not in that event, or the fact has a link, markup or a credential. An output that breaks the schema or a cap fails the whole batch. Its events stay uncondensed, and the circuit breaker (P18) applies.
6. **The owner approves.** The dispatcher, not the summarizer, writes the accepted proposals to one facts file, part of the inventory that P33 names, and opens the pull request. It shows each fact beside its quote, as plain text, and says whether code, an agent or an outside source wrote the quoted text. This file is never merged automatically. If the repo is open to more people than the logs are, no run starts, because a pull request is visible before approval.
7. **Replaced, not deleted.** A proposal may name the fact it replaces. The pull request shows both. Code then marks the old one outdated, with the date and the new fact's ID. Code never removes a fact.
8. **Facts are not instructions.** Later jobs get the current facts from the default branch as a reference file. It is never loaded as an instruction file, and no gate reads it. Instructions stay in versioned skills (P33) and rules go through P35.

## How code would test it

A script replaces the model and does what hostile text tells it to do.
All of these must pass before the first real run.

| Rule | Test | Expected |
|---|---|---|
| 1 | Read the index from a sandbox | unreachable |
| 2 | Add events up to one below the limit, then one more; repeat with a batch still open | no run, one run, no run |
| 3 | From the sandbox, reach any host except the model provider, and push to the repo | refused |
| 4 | Plant a credential, another project's event and an excluded job in the logs | none is in the packet |
| 5 | Propose a fact with no event, a made-up quote, a link, and one fact over the cap | the first three are rejected, and the last fails the batch |
| 6 | Turn on automatic merging, and start a run for a repo more public than its logs | not merged, and no run |
| 7 | Replace a fact, and try to drop one | the old one is marked outdated, and nothing is removed |
| 8 | Start a job with an unapproved batch open, then after it merges | the job sees only merged, current facts, outside its instruction files |

## When to build it

Nothing is built now. The summarizer is a new role, so it stays deferred under P30.
A project may start it, by an accepted ADR, when both are true:

- It has enough finished jobs to fill a batch.
- A post-mortem shows that a job missed a lesson which was already in the history.

Before search by meaning is switched on, it is compared with plain word search on past questions with known answers. If it finds no more, it stays off.

## What it does not protect against

- A quote proves that the text is in the log, not that the fact follows from it or is true.
- A steered summarizer can propose false facts with real quotes, or leave lessons out. The owner is the only check on that.
- The owner may approve without reading. The cap on each batch and the time to approval (P7) only make that less likely.
- Code can't tell a fact from an instruction written as one. The owner has to reject those.
- Masking finds known kinds of credentials, not every private detail.
- A fact can become wrong later without any new event that replaces it.

## Cost

- One run on a cheaper model for each batch, instead of one for each event. The saving is not measured.
- The owner reviews one pull request for each batch.
- The first project to use it builds the history job, the index and the checks, and keeps the index.
- A project without job history pays nothing.

## Not part of this idea

- Search over documents, which is L-0007.
- Agents that act live, which is L-0008.
