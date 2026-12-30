# Handoff

- **Version:** 1 (2026-12-29). Schema: [`schemas/handoff.schema.json`](schemas/handoff.schema.json).
- **Principles:** [P3, P8, P12, P27](../docs/principles.md).

Every headless job ends by writing a handoff file next to its bundle. The dispatcher validates it; a missing or invalid handoff blocks the job.

## Rules

1. **Stamp first.** Skill, stage, harness version, image version, model and job ID.
2. **Baseline.** The skill's checks run on the untouched base, with results, before any edit.
3. **Checks run.** Every command with its exit code. A required check that was not run is listed in `unverified` with a reason, which means not done.
4. **Deliverable vs notes.** The PR description in `pr.body` contains only what was asked. Concerns, suggestions and caveats go in `notes`.
5. **Usage.** Tokens, wall time and peak memory, so sizing is set from data.
