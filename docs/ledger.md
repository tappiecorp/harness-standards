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
- **Source:** github.com/multica-ai/andrej-karpathy-skills (community project, not by Karpathy). One short instruction file with four behavioral principles.
- **Verdict:** adopt idea (wording only)
- **Idea:** baseline wording for the always-loaded instruction file: state assumptions, prefer simplicity, make surgical changes, work toward checkable goals.
- **Fixes:** nothing mechanical; it is the "told to" state ([P1](principles.md)). Useful as default text within [P36](principles.md).
- **Lands in:** a default instruction-file template.
