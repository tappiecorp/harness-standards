# Visual and metric spec

- **Version:** 1 (2026-12-29). Projects may extend this spec; they may not override it.
- **Principles:** [P1, P22](../docs/principles.md).

## Content comes from the source of truth

- Diagrams are generated from the source of truth (inventory, network config, job-state definitions, a C4 model kept as code next to the ADRs), or checked against it in CI: every node exists in the source, and every source item in scope appears. A mismatch fails the build.
- Hand-drawn diagrams are labeled as illustrations, not documentation.

## Color semantics

Fixed meanings, used everywhere:

| Meaning | Use |
|---|---|
| good | passing, healthy, within threshold |
| warning | approaching threshold, degraded |
| failure | failing, breached, down |
| stale | data-quality check failed or data older than its freshness limit |
| neutral | everything else |

- Each trust zone has one fixed color on every diagram.
- The palette is colorblind-safe; a linter rejects inline colors outside the theme file.
- Color never carries meaning alone; pair it with a label, icon or pattern.

## Chart conventions

- Units on every axis.
- Thresholds drawn as labeled lines, with the value.
- A data-freshness timestamp on every chart.
- One standard **stale** rendering: when a data-quality check fails, the chart shows the stale state instead of the number.

## Diagram grammar

- One shape per component type, defined in the theme.
- Solid lines for data flow, dashed for control flow; arrows show direction.
- Node labels use the inventory ID.

## Metrics

Every metric is defined with [`templates/metric.md`](../templates/metric.md): an ID, a written definition, the query, units, and the data-quality checks that must pass before it renders. Definitions change only through an ADR.
