# Principles

Each principle states the rule, the failure it prevents, and where it is enforced. "Owner" means the human who approves work. IDs are stable; retired principles keep their number.

## 1. Evidence and gates

**P1. Specs are enforced, not read.** A requirement counts only to the extent that a check fails when it is violated. Every requirement is in one of three states: *enforced* (a named check fails the build), *reviewed* (no mechanical check is possible; the owner judges it by its ID) or *unchecked* (stated reason, owner approval). "The agent was told to" is not a state. Track the share of enforced requirements per project; it should rise. *Prevents:* compliance that depends on the model. *Enforced in:* [definition of done](../standards/definition-of-done.md) criteria 14–15.

**P2. Done is computed, never declared.** A job is done when every criterion in the definition of done passes on the current head commit. An agent saying "done" changes nothing; anything reported as unchecked means not done. *Prevents:* confused or failed sessions that look finished.

**P3. State changes only on schema-valid artifacts.** Handoffs, bundles and verdicts are validated against a schema. Free text from a model never advances a job. *Prevents:* "emergency" prose responses moving work forward.

**P4. Review fails closed.** The reviewer verdict is a required check. A reviewer error, timeout, malformed verdict, missing evidence or stale commit is a fail. The only bypass is an explicit owner waiver recorded with a reason; no model and no dispatcher can waive. *Prevents:* a review gate that is advice in disguise. See [reviewer verdict](../standards/reviewer-verdict.md).

**P5. Findings must quote the diff.** A review finding that does not quote code present in the diff is discarded before the verdict counts. *Prevents:* hallucinated or generic findings blocking work.

**P6. Model-on-model checks are advisory.** The ground truth in the loop is tests, CI and human gates. Any step where a model approves a model's work is advisory unless backed by a mechanical rule. A reviewer from a different model vendor fails differently and is a stronger check, at the cost of a second vendor to run. *Prevents:* correlated blind spots passing as verification.

**P7. Gates a human can't review in minutes become clicks.** Cap job size (lines and files changed), put the evidence summary at the top of every PR, and track time-to-approval; under a minute on a non-trivial change is a warning. *Prevents:* approval fatigue.

**P8. Report what actually happened.** The handoff lists exact commands with exit codes, checks not run (labeled unverified), a baseline run on the untouched base, and resource usage. *Prevents:* claims without evidence; "it was already broken" vs "my change broke it". See [handoff](../standards/handoff.md).

## 2. Specs and contracts

**P9. Stable requirement IDs.** Every requirement has an ID. Questions, decisions, tests and fidelity checks reference it, so coverage is a query: every ID has at least one check. Refine requirements one at a time rather than regenerating whole plans. The same pattern serves compliance work (control → implementation statement → evidence). See [spec format](../standards/spec-format.md).

**P10. Executable scenarios for behavior, property tests for invariants.** Observable behavior is written as tagged given/when/then scenarios that become acceptance tests before code exists. Math and invariants (pricing, limits, validation) get short `requires`/`ensures` contracts checked by property-based tests and strict typing. The owner reviews the contract in plain language; the machine checks the code against it.

**P11. Contract and code never change together.** Specs, scenarios, contracts and hard business limits live in protected paths. A contract change merges in its own PR, approved by the owner, before the implementation PR opens. Hard business limits, such as an approval limit or a price floor, are also held in a separate source that agents can't change. A required check compares the contract with every limit in that source and fails on a looser, missing or unreadable value. *Prevents:* a green check on a silently rewritten rule. See [how to check contracts against business limits](adopting.md#check-contracts-against-your-business-limits).

**P12. Spec fidelity.** Deliverables contain only what was requested; concerns go in a separate notes field. Every requested term (numbers, durations, scopes, named parties, exact phrases) is checked present and unaltered, and unrequested qualifiers in operative text ("to the extent permitted", added cure periods, narrowed scope) are flagged and fail closed. Test with positive directives, not only prohibition lists. *Prevents:* policies, contracts or code that quietly say something other than what was decided.

**P13. No hidden numbers.** Thresholds (caps, timeouts, size limits, review rounds, spend) live in versioned config, never in prompt prose. A changed number re-runs the affected tests.

**P14. Shared interfaces first.** When jobs share an interface (schema, API, file format), it lands and merges before dependent jobs run in parallel.

## 3. Execution bounds

**P15. Declared write paths.** Each job declares the paths it may write; a bundle touching anything else is rejected. Jobs with overlapping write paths never run at the same time.

**P16. Instruction files are protected.** Agent instruction and tool-config files anywhere in the tree (for example `**/CLAUDE.md`, `**/CLAUDE.local.md`, `.claude/**`, `.mcp.json`, `managed-mcp.json`, CI workflow files) cannot be changed by a headless job. The reviewer runs from the default branch's checkout with the diff supplied as data, so no branch-written file can load into it as instructions. *Prevents:* prompt injection into the review gate.

**P17. Hard bounds on every loop.** Cap fix cycles, review rounds and wall time. A job past its caps stops as BLOCKED with evidence.

**P18. Circuit breaker per skill.** On a guardrail block, or a malformed output after one retry, the skill pauses for all projects and reports the exact cause until the owner clears it.

**P19. Keep results before cleanup.** Sandbox teardown waits until the dispatcher confirms the outputs were received and verified.

**P20. Integrate after every merge.** Open PRs from the same phase rebase and re-run CI after each merge before they can be approved.

**P21. AI proposes, a deterministic applier pushes.** For infrastructure and security changes, the agent produces a reviewable diff against config-as-code with read-only credentials. The owner approves; a separate applier holding the write credential applies it, with a rollback for every push. Ticket and page text is untrusted input.

## 4. Measurement

**P22. Metrics are queries.** Every quality metric is computed by plain code from logged data and shown with its query. A model may summarize a chart; it never produces the number.

**P23. Acceptance rate is the core quality metric.** Per skill: merged as-is, merged after edits or a fix round, rejected; plus owner review time, cost per merged change and wasted spend.

**P24. Failure taxonomy.** Every failed or blocked job gets a one-line post-mortem typed as: *normal miss* (log, change nothing), *execution* (a required step was skipped; fix the check that should have caught it), *wrong fit* (bad spec; an intake or planning problem) or *broken system* (same miss three times with the process followed; rewrite and test the skill).

**P25. Evidence before rule changes.** A recurring failure becomes a written hypothesis with a review date. Rules change only when the logged numbers support it, one change at a time, recorded with date and evidence.

**P26. Alarm on silence.** Dead-man checks for things that should happen and didn't: missed heartbeat, no logs in N hours, backup not completed, restore test overdue, image older than N days.

**P27. Every output carries its mode and versions.** Each handoff, PR and verdict starts with skill, stage, harness version, image version and job ID.

## 5. Autonomy and growth

**P28. Promotion ladder.** Skills move stub → draft → tested → live. "Tested" means passing a proving suite: stated purpose, replay on past jobs, blank-input handling, schema compliance, adversarial rule-breaking attempts (refused by the model *and* blocked mechanically), comparison against a human doing the same job, a made-up-fact check, and a shadow trial. Only live skills run unattended, and promotion is an owner decision.

**P29. Earned autonomy with automatic step-down.** Auto-merge eligibility is earned after a period of clean runs with real CI gates. Any guardrail block, any broken-system post-mortem, or a rising edit/reject rate drops the skill one stage automatically.

**P30. Add agents only when the numbers point at the gap.** No new role until existing ones are stable and metrics name the bottleneck it fixes.

**P31. Model tier ladder.** Each task type starts on the cheapest adequate model tier and escalates after repeated send-backs. Tier defaults are reviewed against cost per merged change and first-pass rate. Downgrading a reviewer requires a replay set that includes known-bad changes it must catch.

**P32. Small local models for data that can't leave.** Narrow, high-volume tasks (classification, field extraction, marking checks) can run on a small quantized model on-premises when the data boundary forbids cloud processing. Select by measured accuracy on your own labeled samples, pin the model and quantization version, and keep outputs in the reviewed state until a test set proves them. An adapter fine-tuned on controlled data is itself controlled data.

## 6. Memory and supply chain

**P33. Every kind of agent memory has a reviewed home.** No agent-writable memory persists across jobs without review. Working context is fresh per job; facts live in the glossary, ADRs and inventory; history (logs, post-mortems) is read-only to agents; procedures are versioned skills; retrieved answers cite their source ([retrieval standard](../standards/retrieval.md)); the model version is pinned; "do later" is a deterministic scheduler, never a model remembering. *Prevents:* one poisoned input teaching a permanent bad rule.

**P34. Pin every third-party skill and plugin.** No auto-updating plugins in the harness. Pin to a reviewed commit, vendor what you keep, and treat each update as a PR to protected instruction files.

**P35. Rules are approved, and ignored rules are escalated.** Candidate rules may be harvested from PR history, each citing its source PRs, but only the owner accepts them. PR comments and descriptions are untrusted text: the harvester reads them as data, never as instructions. Before the owner sees a candidate, it is checked against the current code, with the files that follow it and the files that break it listed. A candidate the code contradicts everywhere is stale or wrong, and is marked so. Each accepted rule has an ID and a count of the times it was broken, taken from review findings, post-mortems and the owner's edits to agent PRs. Plain code does the counting, from records that name the rule's ID (P22). A rule agents keep ignoring becomes a mechanical check, gets re-scoped, or is retired with a reason; it is never silently dropped. *Prevents:* old decisions returning as rules, rules planted through a PR comment, and rules that fade because nobody noticed they were ignored. *Limit:* the count shows only the breaks that someone or something recorded, so zero does not prove that a rule is followed.

**P36. Keep the always-loaded context short.** A small core instruction file plus path-scoped rules that load only for matching files.

## 7. Writing

**P37. Controlled English for text people act on.** Runbooks, handoffs, PR descriptions, verdict findings, alerts, work instructions and compliance implementation statements are written to roughly 80% ASD-STE100: short sentences, one instruction per sentence, active voice, a named actor, one meaning per word. Defined and regulatory terms stay exact on an approved-terms list. Reasoning documents (ADRs, analyses) are exempt. A linter checks sentence length, passive voice and filler words. For compliance documents, every implementation statement maps to an evidence item that exists.

**P38. State where each control's protection stops.** Every control documents what it assumes and what it does not protect against. See the [theater audit](theater-audit.md).
