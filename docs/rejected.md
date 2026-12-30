# Rejected patterns

Considered and rejected. Don't revisit without new evidence.

- **Mid-turn failover between agent vendors.** Resuming half-done work in a different harness is unsafe.
- **Deep coordinator hierarchies** (super-coordinator → orchestrator → workers). Models grading models adds layers without adding ground truth.
- **Persona specialists** ("CEO", "designer", named "laws" stages). Unmeasurable; the value is in the checks, not the role names.
- **Fail-open review.** It makes the gate decorative.
- **Everything on one host,** including secrets and storage tools. The opposite of trust zones.
- **Throughput as a goal** (PRs per week). At high volume no human reviews, so a model reviewer becomes the gate by default.
- **Rules mined and applied automatically** from history, and ignored rules dropped automatically. Rules are approved; ignored rules are escalated ([P35](principles.md)).
- **In-session subagents as gates.** They are model-on-model checks inside the author's own session. Fine as advisory helpers.
- **Discipline enforced only by instruction files** (for example git rules in an agents file). That is the "told to" state; enforce with rulesets and CI ([P1](principles.md)).
- **Installers that rewrite your instruction files,** and **auto-updating skill plugins.** Unreviewed changes to agent instructions ([P34](principles.md)).
- **Agents routing around site blocks, CAPTCHAs or robots.txt** through other services. Egress is fail closed by design; routing around a block is a control failure, and in regulated settings a legal one.
- **Self-scored point systems and motivational framing** in agent prompts. The value is in logging and post-mortems, not in another agent.
- **Agent-writable persistent memory without review** ([P33](principles.md)).
