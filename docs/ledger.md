# Idea ledger

Ideas from outside designs, papers, repos and posts, assessed before anything is adopted. Nothing here is a standard until it lands as a change with an ADR where needed. Reviewed at every phase gate: each entry is scheduled, parked with a reason, or deleted.

Format: [`templates/ledger-entry.md`](../templates/ledger-entry.md). Capture procedure: [`skills/ledger-capture/SKILL.md`](../skills/ledger-capture/SKILL.md). Ideas already adopted are in [`principles.md`](principles.md); rejected ones in [`rejected.md`](rejected.md).

## Entries

### L-0001. Spec-as-source template: verify the real format
- **Source:** github.com/intent-driven-dev/intent-driven-template (MIT; OpenSpec schema; spec-as-source marked experimental). Only the README was read; the skill files were not reachable.
- **Verdict:** investigate
- **Idea:** executable scenarios in the spec generate acceptance tests before code ([P10](principles.md)); author and reviewer agents split for spec drafting.
- **Fixes:** confirms or corrects the [spec format](../standards/spec-format.md).
- **Caveats:** read `.opencode/skills/adversarial-authoring/`, `.opencode/agent/`, `.agents/skills/gherkin-authoring/`, `spec-as-source/`, `acceptance-test-authoring/` and `openspec/config.yaml` before acting. Whether author and reviewer use different models is unknown.
- **Lands in:** spec format v2, if anything changes.

### L-0002. pstack: rigor-focused skill pack
- **Source:** github.com/cursor/plugins/tree/main/pstack (MIT). Assessed from secondary write-ups only.
- **Verdict:** investigate
- **Idea:** planning, TDD, review, verification and parallel-agent workflows aimed at writing less, higher-quality code; includes a formal-verification skill.
- **Fixes:** possible input to P10 (contracts) and P1 (enforced requirements).
- **Caveats:** read the principles index and the verification and review skills; compare its parallel modes against P15.
- **Lands in:** principles or skill templates, if adopted.

### L-0003. mattpocock/skills: spec-to-issues and git guardrails
- **Source:** github.com/mattpocock/skills (MIT). Assessed from README and secondary sources.
- **Verdict:** investigate
- **Idea:** a skill that breaks a spec into independently grabbable vertical-slice issues; hooks that block destructive git commands; a handoff skill.
- **Fixes:** compare to the planner role, hook H4 and the [handoff](../standards/handoff.md).
- **Caveats:** ships as an auto-updating plugin; if adopted, vendor and pin ([P34](principles.md)).
- **Lands in:** planner skill; hook set.

### L-0004. gstack: real-browser QA and scope-lock hooks
- **Source:** github.com/garrytan/gstack. Assessed from README and forks.
- **Verdict:** investigate (mechanisms only)
- **Idea:** real-browser QA for visual verification; hook-based scope locks.
- **Fixes:** possible input to the [visual spec](../standards/visual-spec.md) checks and hook H1.
- **Caveats:** persona roles rejected; its installer has the agent edit your instruction file, which conflicts with [P16](principles.md).
- **Lands in:** hook set; visual checks.

### L-0005. Karpathy-inspired instruction file
- **Source:** github.com/multica-ai/andrej-karpathy-skills (community project, not by Karpathy), commit 2c60614. One short instruction file with four behavioral principles. All nine files read.
- **Verdict:** reject
- **Idea:** baseline wording for the always-loaded instruction file: state assumptions, prefer simplicity, make surgical changes, work toward checkable goals.
- **Fixes:** nothing mechanical; it is the "told to" state ([P1](principles.md)) and matches a [rejected pattern](rejected.md), discipline enforced only by instruction files.
- **Caveats:** the source reports no measurements. Its checkable parts, staying in scope and tests that fail before the fix, are already criteria 3 and 6 of the [definition of done](../standards/definition-of-done.md). The review on 2027-01-01 (`karpathy-instruction-file`) stopped at viability and judged the whole file, not the wording alone. Reopen with a named check for one of the rules, or a before-and-after measurement on logged jobs.
- **Lands in:** nowhere.

### L-0006. Condense job history into proposed facts
- **Source:** video walkthrough of a customer-service agent memory design (2026-12-29); two screenshots of its diagram seen, no code. Our notes: `ideas/job-history/notes.md`.
- **Verdict:** adopt idea (design only; the build is deferred under P30)
- **Idea:** plain code searches past jobs by meaning and by date, once a set number of new jobs has finished. A summarizer on a cheaper model turns that batch into proposed facts. Code rejects any without a word-for-word quote from a cited event. The owner approves the rest in one pull request per batch. Replaced facts are marked outdated, not deleted.
- **Fixes:** a later job repeating a mistake that an earlier log explains, and paying to update memory after every job. Expected, not seen; no project has job history yet. Supports P24, P25, P33.
- **Caveats:** the benefit is not measured. A quote proves that the text is in the log, not that the fact is true; only the owner checks that. Three data controls are part of the idea: mask credentials before indexing, leave out jobs whose data may not reach the model provider, and start no run when the repo is more public than its logs. The review on 2027-01-02 had no blocking findings. Its advice: first try letting the rule harvester propose cited facts from post-mortems; treat a job with no data marking as restricted; keep the summarizer's own runs out of the history it searches; run it supervised until it is promoted (P28); give the history job no internet route; and have post-mortems record missed lessons so that code can count them. Starting a build needs an accepted ADR that compares its cost with the lessons missed.
- **Lands in:** a new section in [`docs/architecture.md`](architecture.md), kept to a short core, with the summarizer named as deferred.
- **Review:** job-history

### L-0007. Retrieval (RAG) standard
- **Source:** video walkthrough of an agent memory design (2026-12-29); two screenshots of its diagram seen, no code. Our notes: `ideas/document-retrieval/notes.md`.
- **Verdict:** adopt idea
- **Idea:** plain code searches only documents the signed-in user may read, and asks the source again before it uses a passage. The model gets the question and passages, and has no tools, network, keys or memory. Plain code then confirms that every quote is word for word in a passage from that call, and withholds the answer if one is not.
- **Fixes:** documents leaked through a search index, and invented citations. Expected, not seen; no retrieval runs here. Extends P33, which asks for cited sources but names no check.
- **Caveats:** the source shows only a basic search; the protections are our own design and are unmeasured. The quote check proves that a quote exists, not that it supports the statement or that the document is true. Hostile text in a document can still shape an answer, including a bad address or instruction to the reader. Wrong permissions at the source pass through. Controlled data and private personal data stay out until an accepted ADR allows them. Agents that search through a tool are not covered. Nothing is enforced until a project builds it, and retrieval can't go live there until the tests are a required check and pass. The reviewers asked for a short required core, with the other rules as guidance. They also asked the standard to cover permissions finer than a whole document, deletion of old index copies, permission keys that can't read content, and forged or expired sessions.
- **Lands in:** a new standards/retrieval.md.
- **Review:** document-retrieval

### L-0008. Runtime (interactive) agent standard
- **Source:** video walkthrough of a customer-service agent harness (2026-12-29); two screenshots of its diagram seen, no code. Our notes: `ideas/runtime-agents/notes.md`.
- **Verdict:** investigate (parked until a project needs a live agent)
- **Idea:** agents that act live through tools, with no pull request gate, reach everything through one gateway in plain code. It checks each call before it runs against a permission level and a destination set in config, and it caps each run.
- **Fixes:** a live agent changing a record or sending data out before the guardrail at the end of its loop can stop it. Expected, not seen; no live agents run here. Extends P16, P17, P21.
- **Caveats:** the review `runtime-agents` used both of its rounds on 2027-01-01. Viability and challenge passed twice; security blocked twice. The open gaps are that the sandbox could reach the network without the gateway, and that nobody is named as holding the model provider's key. The challenge reviewer also found the rules too many to fix before a live agent exists. If we return to it: make the gateway the only way out, model calls included; keep keys in a vault and let the gateway add them; refuse tools that return private data in the first version; allow package installs from listed registries in a disposable sandbox; keep a short core and let facts in config, never the agent, switch on further rules; name no vendor. Adopting it now needs an accepted ADR.
- **Lands in:** a new standards/runtime-agents.md.

### L-0009. Separate account for agents, with owner approval
- **Source:** our own setup plan, `ideas/agent-account/notes.md` (2027-01-01). No outside source.
- **Verdict:** adopt idea
- **Idea:** agents act through one shared account with write access and no admin rights. `main` takes a change only after the owner, as sole code owner, approves its latest version, and nobody can bypass that.
- **Fixes:** an agent using that account can't merge its own work. Expected, not seen. Enforces criterion 12 of the [definition of done](../standards/definition-of-done.md); supports P1.
- **Caveats:** set up and tested on 2027-01-01. With every check green, the host blocked a pull request (#18) until the owner approved it. The host reports no errors in `CODEOWNERS`, and the owner confirmed that the bypass list is empty. If the setup breaks, agent work pauses instead of going back to the admin connection. The account gets access to another repo only once that repo has the same rule. The owner doesn't push to agent pull requests. An agent using the owner's sign-in still acts as the owner (ADR-0006). Nothing yet detects later ruleset changes, and a workflow on a branch can read the private-terms secret.
- **Lands in:** the `CODEOWNERS` file; the `main` ruleset; [`docs/adopting.md`](adopting.md). Decision: [ADR-0006](adr/0006-separate-account-for-agents.md).
- **Review:** agent-account
