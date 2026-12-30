# Adopting these standards

## Import, don't track

1. Fork or copy a **tagged release** into your organization's repo. Don't track `main`.
2. Record the import in an ADR on your side: tag, commit, source URL, license, and why.
3. Keep `LICENSE` and `NOTICE`; mark files you modify, as Apache-2.0 requires.
4. A later release is a new import with a new ADR, reviewed like any other change to agent instructions ([P34](principles.md)).

From the moment of import, your fork is your organization's. Changes you make there stay there unless your organization decides otherwise in writing.

## Start small, earn the rest

A heavy process with nothing shipped through it is theater. Start with a day-one kit and add the rest when volume or a measured failure justifies it ([P30](principles.md)).

| Stage | Adopt | Trigger to move on |
|---|---|---|
| Day one | ADRs ([rules](../standards/adr-rules.md)); issue types and traceability ([rules](../standards/issues.md)); the three requirement states ([P1](principles.md)) for anything AI produces; metric definitions with data-quality checks ([visual spec](../standards/visual-spec.md)); the DevOps practices that double as compliance evidence ([map](devops-practice-map.md)) | AI is producing changes regularly |
| First agent jobs | spec format; definition of done rows that apply; handoff and verdict schemas; protected instruction files; workstation profile ([architecture](architecture.md)), supervised only | jobs run without someone watching |
| Unattended | full runner contract; fail-closed reviewer as a required check; hooks backed by every layer; circuit breakers; alarms on silence | more than one project or slot |
| Scale | promotion ladder and earned autonomy; model tier ladder; rule harvesting; batch merging | measured queueing or cost problems |

Every stage keeps the two owner gates: approve the spec and plan, approve the merge.
