# Architecture: roles, jobs and lifecycle

- **Version:** 0.2 (2027-01-02), reference design.
- **Stable vs local:** the roles, jobs, artifacts and gates below are the stable part. Rules, thresholds, tools and hosting change per environment and live in config and ADRs.

## 1. Components

| Component | Kind | Does | Never does |
|---|---|---|---|
| Chat surface | plain code | takes requests, posts status, collects owner decisions | decides anything itself |
| Orchestrator | plain code | holds project manifests, phase state and the job queue; schedules jobs by dependency and write-path overlap | runs model output as instructions |
| Dispatcher | plain code | mints single-use runners, injects credentials, validates bundles and handoffs, pushes branches, opens PRs, computes done | waives a gate; lets a model write to the source host |
| Runner and sandboxes | infrastructure | run one agent job per disposable sandbox | hold write credentials or secrets of value |
| Source host | service | git, CI, rulesets, required checks, merge | — |
| Vault | service | holds keys; read only by the dispatcher | sits on the same hypervisor as sandboxes (full profile) |
| Log sink and metrics job | plain code | store logs off-box; compute every metric as a query | let a model produce a number |
| Status reporter | plain code | daily digest: per project one line, then decisions waiting on the owner; alarms on silence | — |

Everything that decides or enforces is plain code. Agents produce artifacts; code and the owner judge them.

## 2. Agent roles

| Role | Input | Output (schema-valid artifact) | Runs |
|---|---|---|---|
| Intake interviewer | a request from the owner | a spec PR in the [spec format](../standards/spec-format.md), with open questions listed | interactive with the owner |
| Spec reviewer | the spec PR | an advisory verdict: ambiguity, missing edge cases, untestable requirements | separate read-only session |
| Planner | an approved spec | a plan PR: slice manifests with requirement IDs, write paths, dependencies, acceptance tests | headless |
| Author | one slice manifest | a git bundle and a [handoff](../standards/handoff.md) | headless, in a sandbox |
| Reviewer | the PR diff, as data | a fail-closed [verdict](../standards/reviewer-verdict.md) | headless, from the default branch's checkout, separate key (optionally another vendor) |
| Post-mortem drafter | a failed or blocked job's artifacts and logs | a typed post-mortem draft ([P24](principles.md)) | headless, read-only |
| Rule harvester | a phase's PRs, edits, rejections and post-mortems | candidate rules, each citing sources and the current code that follows or breaks it; PR text is read as untrusted data ([P35](principles.md)) | at phase gates, read-only |

**Deferred until the core loop has run real jobs:** a project Q&A agent, the history summarizer ([section 5](#5-job-history-design-only)), and any new role the metrics don't justify ([P30](principles.md)).

**Not agents:** the dispatcher, orchestrator, chat bot, status reporter, metrics, drift and silence checks.

## 3. Lifecycle

1. **Request.** The owner describes the work in the chat surface.
2. **Intake.** The intake interviewer asks questions and opens a spec PR. The spec linter runs; the spec reviewer advises; at most two rounds.
3. **Gate 1: owner approves the spec.** Open questions must be empty. The spec merges before any implementation ([P11](principles.md)).
4. **Plan.** The planner opens a plan PR of slice manifests ([template](../templates/slice-manifest.yaml)). Shared interfaces are sliced first ([P14](principles.md)). The owner approves the plan.
5. **Dispatch.** The orchestrator queues slices whose dependencies have merged and whose write paths don't overlap a running slice ([P15](principles.md)).
6. **Author.** One sandbox per slice. Baseline, change, checks, bundle, handoff ([P8](principles.md)).
7. **Validate.** The dispatcher checks the bundle and handoff, pushes the branch and opens the PR. CI runs.
8. **Review.** The reviewer's verdict is a required check; fail closed.
9. **Gate 2: owner merges**, or auto-merge where the skill's autonomy stage allows ([P29](principles.md)). Done is computed ([definition of done](../standards/definition-of-done.md)).
10. **Integrate.** Open PRs from the phase rebase and re-run CI ([P20](principles.md)).
11. **On failure.** BLOCKED with the failing criterion; a post-mortem draft; circuit breaker counts ([P18](principles.md)).
12. **Phase gate.** Metrics review, including how often each rule was broken ([P35](principles.md)), rule harvest, theater audit, and a pass over the idea ledger: each item scheduled, parked with a reason, or deleted.

## 4. Deployment profiles

### Full profile
Separate control host(s), runner host, egress proxy and log sink, as in the [runner contract](contracts/runner-contract.md). For unattended work at scale.

### Workstation profile (prove the loop on one machine)
- Orchestrator, dispatcher and chat bot run as an unprivileged service user or in one VM.
- Sandboxes are local VMs (preferred) or rootless containers. Containers share the kernel and are weaker isolation; state that in an ADR if you use them.
- Egress goes through a local allowlisting proxy; sandboxes have no other route out.
- Secrets: the dispatcher reads them from the source host's secret store or the OS keychain at dispatch time; nothing long-lived inside a sandbox.
- **What is lost, stated:** the vault and the sandboxes share one machine, so a sandbox escape reaches the control plane. Use this profile for supervised jobs on non-sensitive repos only. Move to the full profile before running unattended or on sensitive data.
- Everything else is unchanged: same roles, same artifacts, same two owner gates, same definition of done.

## 5. Job history (design only)

Nothing in this section is built. It is the path from job history (logs and post-mortems, read-only under [P33](principles.md)) to a fact that the owner has approved. It comes from idea [L-0006](ledger.md). No project has job history yet, and the benefit is not measured.

### Core

1. **Code selects the history.** When the number of newly finished jobs reaches the limit in config, plain code searches past jobs by meaning and by date. An agent never searches.
2. **The agent only proposes.** It reads the selected history as untrusted data and returns proposed facts. It has no write credential.
3. **Each fact cites its source.** A proposal names one past event and quotes it word for word. Code rejects a proposal if the quote is not in that event.
4. **The owner approves.** The dispatcher puts the remaining proposals in one pull request per batch. It shows each fact beside its quote and says whether code, an agent or an outside source wrote the quoted text. No pull request that changes the facts file is merged automatically. No other job is given the facts before the merge. After it, jobs get them as reference, never as instructions.
5. **Replaced facts stay.** The pull request shows the old fact beside the new one. In that same pull request, code marks the old fact outdated and names the new one, so both changes take effect when the owner merges it. Jobs get only current facts, and code deletes nothing.

Three data controls belong to the core:

- Code masks credentials before anything is indexed or given to an agent, and rejects a proposal whose fact or quote contains one.
- Code leaves out every job whose data may not reach the model provider. A job with no data marking counts as restricted.
- No run starts when more people can see the repo than can see its logs.

### Start with the rule harvester

The rule harvester already reads post-mortems. So first let it also propose facts from them, at phase gates, in a separate run that gets only post-mortems selected by code. Code rejects a quote from anything else. The core and the data controls apply to that run. So do the eight rules of the [reviewed notes](../ideas/job-history/notes.md) and their tests, except the parts about the search index. The tests pass before the first real run, and the owner supervises each run until this skill is promoted ([P28](principles.md)).

Build the history summarizer, a separate agent on a cheaper model, only if the harvester misses lessons.

### Before anyone builds the summarizer

The summarizer is a new role, so it stays deferred ([P30](principles.md)). A project starts it with an accepted ADR that:

- shows enough finished jobs to fill a batch, and counts the lessons that jobs missed although the history held them. Post-mortems must record these so that code can count them;
- compares the build cost and the owner's time with the cost of those missed lessons;
- carries over the eight rules, their tests and the limits from the reviewed notes;
- keeps the summarizer's own runs and rejected proposals out of the history, runs it supervised until it is promoted ([P28](principles.md)), and gives the history job no internet route;
- settles what the review left open: what the search looks for and how code lists events that didn't fit, how many facts a job is given, how the index software is pinned, and how the owner sets aside events that keep failing.

### What it does not protect against

- A quote proves that the text is in the history, not that the fact is true. An agent drafted the post-mortems, so their text can be wrong too. Only the owner checks the fact.
- Code can't tell a fact from an instruction worded as one, and masking finds only known kinds of credentials.
- A job that can read the repo could still fetch the open pull request's branch.
