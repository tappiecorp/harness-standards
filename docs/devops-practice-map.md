# DevOps practice map and where AI fits

- **Version:** 0.1 (2026-12-29)
- **Governing rule:** AI writes, drafts, triages and proposes. A deterministic pipeline applies the change, and a check or the owner decides. AI is never the gate and never holds production write credentials ([P21](principles.md)).

| Practice | Minimum standard | AI role |
|---|---|---|
| Version control for everything | Code, config, docs, diagrams and metric definitions in git; decisions as ADRs | drafts changes as PRs |
| CI with required checks | The [definition of done](../standards/definition-of-done.md) as required checks | writes pipelines and tests; never the gate |
| Infrastructure as code | Hosts, network and services declared in configuration management or IaC, linted in CI | writes modules and playbooks; plan output reviewed by the owner |
| Drift detection | Scheduled comparison of declared vs actual (check mode, plan); a non-empty result opens a ticket | explains the drift and drafts the fix as a PR |
| Change management | Every change is a PR with an impact note; baselines and approvals recorded so the same record serves compliance | drafts change descriptions and impact notes |
| Release and rollback | Every deploy has a rollback that has been exercised | drafts release notes from merged PRs |
| Dependencies and supply chain | Scheduled update PRs, an SBOM per build, vulnerability scanning as a required check, third-party skills pinned ([P34](principles.md)) | opens and explains update PRs; CI decides |
| Secrets | Vault-held, rotated on a schedule, rotation tested | no secret access; may draft rotation runbooks |
| Observability | Logs off-box, metrics as queries ([P22](principles.md)), SLOs per service with alerts tied to them, alarms on silence ([P26](principles.md)) | summarizes logs and correlates events during triage |
| Incident response | Severity scale, incident runbook, post-mortem for every incident ([P24](principles.md)) | drafts the timeline and post-mortem; the owner approves findings |
| Delivery metrics | Deploy frequency, lead time, change failure rate, time to restore, MTBF and MTTR, each defined as a [metric](../templates/metric.md) | none in the numbers; may summarize trends |
| Backup and DR | Scheduled restore test with a recorded result; a failed restore alerts | drafts DR runbooks from the as-built |
| Runbooks | Written in controlled English ([P37](principles.md)) and validated by execution, not by reading | drafts from IaC and as-builts; a person or a test run validates |
| Shift-left security | Static analysis, secret scanning and IaC scanning as required checks | triages findings and proposes fixes; the scanner decides |

## Highest-value AI uses

1. Writing and maintaining IaC and pipelines.
2. Triage and log summarization during incidents.
3. Post-mortem and runbook drafting.
4. Dependency-update PRs with explanations.

Each produces a reviewable artifact.

## Compliance carry-over

In regulated environments, change management, backup testing, secrets handling and logging map directly to common control families (for example NIST SP 800-171 configuration management, media protection and incident response, identification and authentication, audit and accountability). One practice then produces both stability and assessment evidence.
