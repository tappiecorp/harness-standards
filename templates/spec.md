---
spec_schema: 1
change: CHG-NNNN
adrs: []
status: draft
---

# CHG-NNNN: <title>

## Why

<problem and wanted outcome>

## Requirements

### REQ-AREA-001 <title>
state: enforced
verify: gherkin

```gherkin
@REQ-AREA-001
Scenario: <name>
  Given <context>
  When <action>
  Then <observable result>
```

### REQ-AREA-002 <title>
state: enforced
verify: property
function: <module.function>
requires: <what must be true going in>
ensures: <what must be true coming out>

### REQ-AREA-003 <title>
state: reviewed
verify: review

## Out of scope

- <exclusion>

## Open questions

