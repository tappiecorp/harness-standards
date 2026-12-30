# Reviewer verdict

- **Version:** 1 (2026-12-29). Schema: [`schemas/reviewer-verdict.schema.json`](schemas/reviewer-verdict.schema.json).
- **Principles:** [P4–P6, P16](../docs/principles.md).

## Rules

1. The verdict is a required status check on the PR's current head commit.
2. **Fail closed.** Any of these is a fail: reviewer error, timeout, output that is not schema-valid, `head_sha` not equal to the PR head, a blocking finding that survives the evidence filter.
3. **Evidence filter.** Before the verdict counts, every finding's `quote` is checked to appear verbatim in the diff. Findings that fail the check are dropped and logged.
4. **Isolation.** The reviewer runs from the default branch's checkout. The diff is supplied as data. No file from the branch is loaded as instructions.
5. **One fix round per review.** A fix produces a new head and a new review.
6. **Waiver.** Only the owner can waive, recorded on the PR with a reason. The dispatcher and models cannot waive.
7. `contract_changed` must be `true` if the diff touches any protected contract, spec or limit file; such a PR also needs explicit owner approval of that diff ([P11](../docs/principles.md)).

## Outcome

`result` is `pass` only when `findings` contains no `blocking` item after the evidence filter. `advisory` findings never block.
