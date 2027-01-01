---
name: ledger-capture
description: Assess an outside idea (a link, repo, paper, screenshot or post) against this repo's principles and record it in docs/ledger.md. Use when the owner asks "ledger?", "worth stealing?" or "add this to the ledger".
---

# Ledger capture

## Steps

1. **Read the source itself.** Fetch the link. For a repo, read the files that implement the idea (skills, schemas, config), not only the README. If you can't reach a file, say which files you didn't read and set the verdict to `investigate`.
2. **Separate the mechanism from the packaging.** Personas, hype, star counts and claimed speedups are packaging. Keep only the mechanism.
3. **Check it against `docs/principles.md`.** Say which principle it strengthens or contradicts. If it relies on an agent "being told to", say so (P1). If it adds a model-on-model gate, mark it advisory (P6).
4. **Check `docs/rejected.md`.** If it matches a rejected pattern, verdict `reject` and cite the line.
5. **Check maturity and interests.** Note who made it, whether they sell a competing product, what was measured and how.
6. **Agree the claim with the owner.** Ask what we would take, which failure it should prevent and where it would go in the repo. Draft the answers for the owner to confirm. They become the entry's `Idea`, `Fixes` and `Lands in` lines, and the `claim` an [idea review](../idea-review/SKILL.md) needs before it can start. If one has no answer, say so in `Caveats` and don't ask for a review.
7. **Write one entry** using `templates/ledger-entry.md`, with the next free `L-NNNN` ID, at the end of `docs/ledger.md`.
8. **Don't adopt without a review.** `adopt idea` needs a passed [idea review](../idea-review/README.md), named on the entry's `Review` line. Until then, use `investigate`.
9. **Open a PR** containing only that entry. The owner approves; nothing in the ledger changes a standard by itself.

## Rules

- Never copy text from the source beyond a short phrase; describe the idea in our words.
- Never include private details: hostnames, addresses, account or organization names, employer names, or names of private individuals from posts.
- One idea per entry. A source with several ideas gets several entries.
- Do not edit standards, principles or instruction files in the same PR.
