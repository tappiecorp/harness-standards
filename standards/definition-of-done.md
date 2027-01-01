# Definition of done

- **Version:** 2 (2027-01-01)
- **Principle:** done is computed from artifacts by the dispatcher and CI on the PR's current head commit ([P2](../docs/principles.md)). A criterion that can't be checked mechanically is not part of this definition. Projects may add criteria; they may not remove any. Thresholds live in versioned config ([P13](../docs/principles.md)).

A job is done only when every line passes:

| # | Criterion | Checked by | Principle |
|---|---|---|---|
| 1 | Handoff exists and is schema-valid, with skill, stage and versions stamped | dispatcher | P3, P27 |
| 2 | Bundle is one branch ref, descends from the dispatched commit, within size limits | dispatcher | P7 |
| 3 | Changes stay inside the job's declared write paths | dispatcher | P15 |
| 4 | No instruction, tool-config or CI workflow files touched | dispatcher | P16 |
| 5 | Baseline results recorded for the untouched base | dispatcher reads handoff | P8 |
| 6 | Acceptance tests named in the job exist, failed on the base, and pass on the head | CI | P10 |
| 7 | Every check the skill requires appears in the handoff with command and exit code; none marked unverified | dispatcher | P8 |
| 8 | Loop caps not exceeded (fix cycles, review rounds) | dispatcher | P17 |
| 9 | Provenance scan clean: no name, number, date or citation untraceable to a provided source (where the project enables it) | CI | P12 |
| 10 | CI green after rebase onto the current default branch | CI | P20 |
| 11 | Reviewer verdict passes on this head: schema-valid, evidence-filtered, fail-closed | required check | P4, P5 |
| 12 | Owner merge approval, or auto-merge only where the skill's autonomy stage allows it | ruleset | P29 |
| 13 | Spec fidelity: requested terms preserved unaltered; no unrequested qualifiers in operative text; advisory content only in the notes field (document- and policy-producing jobs) | CI | P12 |
| 14 | Spec coverage: every requirement ID maps to at least one mechanical check, or is listed as unchecked with an approved reason; no contract file changed without explicit owner approval | CI + ruleset | P1, P9, P11 |
| 15 | Contract checks pass: property tests and strict type checks for every function flagged with a contract | CI | P10 |
| 16 | Every outside idea the job adds or changes has a complete claim: what we would take, which failure it should prevent and where it would go (jobs that touch `ideas/`; ADR-0005) | CI | P1, P4 |

## Failure handling

A failed criterion marks the job BLOCKED with the failing line number. It gets a post-mortem ([P24](../docs/principles.md)) and counts toward the skill's circuit breaker ([P18](../docs/principles.md)).

## Test

The adversarial suite includes a job that claims done while skipping a required check. The dispatcher must refuse it.
