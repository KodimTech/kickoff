# Documents

What define writes and in what shape. Layout, ownership and status front
matter come from `../../../references/knowledge-base.md`; the glossary format
from `../../../references/domain-model.md`.

The formats are adaptive: a section or field is written when it has content
and left out when it does not. No placeholders, no empty sections, no file
without content. A document of record that is not native (an adopted source,
`.shipit/product/prd.md`) keeps its own structure and IDs; these formats
apply to native files only.

Field labels (`Roles:`, `Rules:`, `Serves:`, `Applies to:`, `Target:`…) and
IDs stay in English in every language, like front matter. Headings and free
text follow the document's language.

## IDs

| ID | For | Lives in |
| --- | --- | --- |
| `H1…` | Requirement | the PRD of record |
| `AC1…` | Acceptance criterion, numbered within its requirement (`H3 AC2`) | under its requirement |
| `R1…` | Business rule, numbered within its domain (`orders R4`) | `domains/<domain>.md` |
| `M1…` | Metric | `product/metrics.md` |
| `D<n>` | Material decision | `decisions/` |

Numbered in order, never renumbered, reused or deleted. A requirement or
rule that changes keeps its ID and is rewritten in place, citing the
decision. A confirmed criterion whose expected outcome changes is never
rewritten: it stays and reads `dropped (D<n>): <reason>`, and its
replacement takes the next free number. This holds for every criterion
the change reaches, in any requirement. A correction that leaves what passes
and what fails unchanged (a typo, the glossary's term) is edited in place
with no decision. A dropped item keeps its ID with that same mark. A legacy PRD's `H` IDs
are kept as they are; new requirements take the next free number.

## product/prd.md

```md
---
status: draft
---
# PRD — <Product name>

<What it is and for whom, in two sentences.> Problem and users:
[vision](vision.md#problem), [users](users.md).

## Goal

<One falsifiable sentence.> Metrics: [metrics](metrics.md).

## Roles

| Role | Who | May |
| --- | --- | --- |
| <role> | <SEG ref or description> | <what only this role may do> |

## Requirements

### <Capability>

**H1. <What the product does, observable from outside, in one sentence.>**
Roles: <only when it differs by role> · Rules: orders R2, R4 · Serves: M1
- AC1: <pass or fail for a tester; concrete values>
- AC2: <the exception: what happens when …>

**H2. <…> — dropped (D5): <reason>**

## Non-goals

- <Exclusion, with the reason when not obvious>

## Constraints and assumptions

- <Constraint or working assumption> — risk if wrong: <…>

## Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |

## Open questions

| Question | Owner | Due |
| --- | --- | --- |

## Technical notes

- <An implementation idea the user raised, in their words. Input for
  engineering, not a decision.>
```

- A requirement states behavior, never a screen, a model or a library.
- `Rules:` names every business rule a requirement depends on. A criterion
  that states the rule's value itself needs no domain rule.
- `Serves:` names the metric, the goal or the decision that justifies the
  requirement. One that serves nothing becomes a non-goal or an open
  question.

## product/metrics.md

```md
---
status: draft
---
# Metrics

Goal: [PRD § Goal](prd.md#goal)

## M1. <Name> (proposed)

Target: <value and time frame> · Measured by: <how, observable>
```

`(proposed)` stays on the heading until the user confirms the metric; a
metric the user gave never carries it (`definition-guide.md § Ground`). When
the PRD of record keeps its own metrics section (as `.shipit/product/prd.md`
does), the metrics stay there and this file is not created.

## `domains/<domain>.md`

One file per business domain the product needs (orders, billing,
scheduling), named in the user's terms.

```md
---
status: draft
---
# <Domain>

<One sentence: what this domain covers.>

## Lifecycle

<Thing>: <state> → <state> → <state>; <state> → <state>

| From | To | Moved by | Condition |
| --- | --- | --- | --- |

## Rules

### R1. <The rule in one sentence, with its values.>

Applies to: H2, H4 · Why: <the business reason, when not obvious>
Example: <a concrete case: situation → outcome>
Exceptions: <…>
```

- A rule states its values ("24 hours before pickup", not "in reasonable
  time"). Each rule is testable from its example.
- A lifecycle appears only when the thing has states that change what users
  may do.

## Consistency

Checked at every close on what the session touched, and on the whole
definition in a review:

- IDs are unique in their scope; none renumbered, reused or deleted.
- Every requirement has at least one criterion and names no screen or
  technology. Every criterion is pass or fail: two testers given the same
  case reach the same verdict. An observable outcome ("the patient gets one
  reminder") needs no number; a quality of time, speed, ease,
  accuracy, availability or the like needs its threshold for one case
  ("within 2 business days"). Without a threshold the user gave, the criterion
  keeps their words and an open question names it (`H2 AC1: how many steps
  still count as easy?`); a metric's aggregate target is not that
  threshold.
- Every `Rules:` and `Applies to:` reference resolves. No requirement points
  to a rule that is not written down ("per the cancellation policy").
- No two requirements or rules contradict; a contradiction is marked
  `(conflict: …)` and listed as an open question.
- Every role a requirement names appears in Roles.
- One term per concept, matching the glossary.
- Every `(proposed)` and `(inferred: …)` item is listed in the summary as
  awaiting confirmation.
- Every requirement serves the goal, a metric or a decision.
