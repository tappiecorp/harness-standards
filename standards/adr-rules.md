# ADR rules

- **Version:** 2 (2027-01-01)
- **Principles:** [P25, P35, P38](../docs/principles.md). Template: [`templates/adr.md`](../templates/adr.md).

## When an ADR is required

- Adding, removing or changing a definition-of-done criterion, hook, schema, spec-format rule or visual-spec rule.
- Changing a metric definition or threshold. For every setting in the idea review's [`config.json`](../skills/idea-review/config.json), the `Idea rules` check enforces this. `limits_adr` must name a newer accepted ADR, and that ADR must list exactly the new values in one code block that starts with ` ```json review-settings `. A mention of the file is not permission.
- Choosing or changing a model vendor, model tier default, hosting boundary, or deployment profile.
- Accepting a residual risk, a weaker isolation option (for example containers instead of VMs), or a requirement left `unchecked`.
- Importing an outside release, skill or plugin (record tag, commit and license).
- Any decision someone would otherwise have to re-derive from chat or PR history.

Not required: routine changes covered by an existing ADR.

## Format and lifecycle

1. File: `docs/adr/NNNN-short-title.md`, numbered sequentially, never reused.
2. One decision per ADR.
3. Status: `proposed` → `accepted` or `rejected`; later `superseded by ADR-NNNN` or `deprecated`.
4. **Immutable once accepted.** The only allowed edit is the status line. A change of mind is a new ADR that names the one it supersedes; the old one's status is updated to point to it.
5. Context states facts with sources. Consequences state what must now be true and where the decision's protection stops.
6. Written for a reader who wasn't there: no "as discussed".

## Who decides

- Agents may draft ADRs (for example from PR history at a phase gate) and open them as PRs with status `proposed`. Only the owner sets `accepted`.
- An ADR PR contains only the ADR (and the superseded ADR's status line). Its review claim, `ideas/adr-NNNN/idea.json`, may come with it.

## Review before acceptance

From ADR-0007 on, an ADR must pass the [idea review](../skills/idea-review/README.md) before it is accepted:

1. Merge the ADR as `proposed`, with a claim in `ideas/adr-NNNN/idea.json`: what it decides, which failure it prevents and where it goes.
2. The owner starts the review named `adr-NNNN` and approves the run.
3. After a pass, open a PR that changes only the status line to `accepted`. If the text has to change, review it again first.

A proposed ADR is not in force. If its last review round is blocked, mark it `rejected`. An ADR may become `superseded by ADR-NNNN` only when that ADR is accepted.

## Linking

- Specs list their ADRs in front matter (`adrs:`); PRs that implement a decision cite its ID.
- Every `unchecked` requirement and every accepted residual risk cites the ADR that accepted it.

## ADR lint (required CI check)

The `Idea rules` check enforces 4, the valid status and unique numbers in 1 and 2, and the review above. The rest is not enforced yet.

1. File name and number match; numbers unique and sequential.
2. Required sections present; status is a valid value.
3. Supersession is two-way: the new ADR names the old, and the old's status names the new.
4. An accepted ADR's body is unchanged from its accepting commit (only the status line may differ).

## Review

At each phase gate, list ADRs still `proposed` and any decision made in the phase without one.
