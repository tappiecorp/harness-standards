# Architecture: roles, jobs and lifecycle

- **Version:** 0.1 (2026-12-29), reference design.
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

**Deferred until the core loop has run real jobs:** a project Q&A agent, and any new role the metrics don't justify ([P30](principles.md)).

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
