# ADR-0001: Record decisions as ADRs

- **Status:** accepted
- **Date:** 2026-12-29

## Context

Decisions about a harness get made in reviews, chats and notes, then forgotten and re-litigated. Agents need one place to read why something is the way it is.

## Decision

Every durable decision gets a numbered ADR in `docs/adr/` using [`templates/adr.md`](../../templates/adr.md). An accepted ADR is never edited except to mark it superseded; a change of mind is a new ADR that names the one it supersedes. Agents may propose ADRs; only the owner accepts them.

## Consequences

Changes to standards in this repo that alter behavior (a new definition-of-done criterion, a schema change, a metric definition change) need an ADR.
