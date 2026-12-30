# ADR-0002: License and contribution policy

- **Status:** accepted
- **Date:** 2026-12-29

## Context

The standards are meant to be reused by others, including by forking into private repos. Provenance must stay clear for the author and for anyone who imports a release.

## Decision

- License: Apache-2.0, with a NOTICE file. Forks keep the license and NOTICE and mark modified files, as the license requires.
- Releases are tagged. Importers should pin a tag, not track `main`.
- Outside contributions (pull requests) are not accepted in v0. Issues are welcome. Revisit when the standards have been exercised and a contributor agreement is in place.

## Consequences

The public history is a clean, dated record of authorship. Ideas raised in issues are not merged as text; any change is written fresh by the maintainer.
