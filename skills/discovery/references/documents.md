# Documents

What discovery writes and in what shape. Layout, ownership and status front
matter come from `../../../references/knowledge-base.md`.

The formats are adaptive: every section and field below is written when it
has content and left out when it does not. No placeholders, no empty
sections, no file without content. A small product may never need
`competitors.md` or `EXP` entries.

## IDs

| ID | For | Lives in |
| --- | --- | --- |
| `SEG1…` | Customer segment | `product/users.md` |
| `HYP1…` | Hypothesis | `research/hypotheses.md` |
| `EV1…` | Evidence entry | `research/evidence.md` |
| `EXP1…` | Validation experiment | `research/validation.md` |
| `D<n>` | Material decision | `decisions/` (`knowledge-base.md § Decisions`) |

Numbered in order, never renumbered or reused; a retired entry keeps its ID.
Problems, jobs and competitors have no ID: point to them by heading
(`vision.md#problem`) until something needs to reference one of several.

## product/vision.md

Holds P1's problem and current alternative, so `run` can judge P1 from it.

```md
---
status: draft
---
# <Product name>

<What it is and for whom, in two sentences.>

## Problem

**Primary.** <What fails, for whom, when, how often, what it costs them, what happens if it stays unsolved.> <EV or HYP refs>

Today: <current workflow and alternatives, doing nothing included; detail in ../research/competitors.md>

Root cause: <when it differs from the symptom first described>

**Secondary.** <Another problem worth tracking: who has it, its refs. One paragraph each, only when relevant.>

## Why now

## Value proposition

For <segment> who <problem>, <product> helps them <outcome> through <approach>.

- Better than today's alternative because: <…>
- Unproven claims: <claim> → HYP<n>

Business model (preliminary): <who pays, why, how; any price or willingness to pay is a hypothesis>

## Vision

<Long-term customer and business outcome.>

Principles: <…> · Non-goals: <…>

## Constraints

- <A product constraint the user stated, with the risk if it is wrong>

## Success signals

- <Early measurable signal> — <how it would be observed>

## Ideas raised

- <A feature or technical idea, in the user's words. Input for definition, not a requirement.>

## Open questions

| Question | Owner | Due |
| --- | --- | --- |
```

Only the sections that have content appear. Statements carry the marks of
`knowledge-base.md § Classification`; a legacy source that already covers a
section is linked there instead of restated.

## product/users.md

```md
---
status: draft
---
# Users

## SEG1. <Segment name> (primary)

Who: <the behavior and context that set them apart; no invented demographics>
Context: <B2B: industry, size, workflow, tools, purchasing authority, budget · B2C: habits, motivation, context, how they buy>
Roles: user <…> · buyer <…> · decides <…> · administers <…>
Jobs: When <situation>, I want to <motivation>, so I can <outcome>.
Adoption barriers: <…>
Hypotheses: HYP<n>, …

## SEG2. <Segment name> (secondary)

## Ideal customer profile

<The first customers to serve: the SEG1 traits that predict pain and reach.>

## Open questions

| Question | Owner | Due |
| --- | --- | --- |
```

After repositioning, the earlier primary keeps its ID and reads
`(former primary, D<n>)`.

## research/hypotheses.md

```md
# Hypotheses

## HYP1. <Testable statement: who does or believes what, observably.>

Category: <desirability | viability | feasibility | usability | risk: <kind>> · Segment: SEG1
Impact: <high | medium | low> · Uncertainty: <high | medium | low> · Status: <open | supported | contradicted | inconclusive | retired>
Basis: <founder statement | (inferred: source)>
For: EV<n> · Against: EV<n>
If wrong: <what changes>
Validate: <EXP<n>, or a one-line method>
History:
- <YYYY-MM-DD> — <old status> → <new status>, <EV or D ref>
```

## research/evidence.md

One entry per interview, observation, data point or source; several
observations can share one entry.

```md
# Evidence

## EV1. <Short title> — <YYYY-MM-DD>

Type: <behavior | interview | source | founder> · Segment: SEG1
Source: <role and context, e.g. "owner, two-location taqueria, in person"; for a published source its name, URL and access date>
Observations:
- <what was seen or told: past events before opinions>
Supports: HYP<n> — <which observation>
Contradicts: HYP<n> — <which observation>
Related: HYP<n>
Limitations: <sample size, self-report, stated intent, leading question, age of the source>
```

No names, contact details, quotes that identify a person, or raw
transcripts. If the user shares a file with personal data, summarize it here
and leave the file outside the repository.

## research/validation.md

```md
# Validation

## Assessment — <YYYY-MM-DD>

Evidence strength: <none | limited | strong> — <why, in one line>
Critical hypotheses: HYP<n>, …
Main risks: <one line each, with HYP refs>
Ready for significant investment: <yes | no — what must hold first>
Recommendation: <outcome> — <the evidence behind it>. The owner decides.

## EXP1. <Name> — tests HYP<n>

Status: <proposed | agreed | running | done | dropped>
Objective: <what we want to learn>
Audience: <who> · Recruitment: <how to reach them>
Method: <…> · Effort: <time and cost>
Pass if: <…> · Fail if: <…> · Inconclusive if: <…>
Collect: <evidence to record as EV>
Then: pass → <…>; fail → <…>; inconclusive → <…>
Result: <YYYY-MM-DD, EV refs, conclusion>
```

The assessment is rewritten at each close; earlier ones live in git history.
Experiments are updated in place, never deleted.

## research/competitors.md

```md
# Competitors and alternatives

Researched: <YYYY-MM-DD> · Gaps: <what could not be researched, and why>

## <Name> — <direct | indirect | substitute | workaround | doing nothing>

For: <audience> · Offers: <relevant capabilities>
Pricing: <as published, with its source> | not public
Strengths: <…> · Limits: <…>
Switching: <cost or barrier for our segment>
Sources: [<name>](<url>), accessed <YYYY-MM-DD>
Our reading: <interpretation, labeled as ours>
```
