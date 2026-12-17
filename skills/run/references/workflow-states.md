# Workflow states

A deterministic model of where a product stands. The state is **derived** each
run from the artifacts in `knowledge-base.md` and the tracker; it is never
stored. "Doc X" below means the `.kickoff/` file or the adopted source that
covers that topic (`knowledge-base.md § Config`); the PRD written by `prd` at
`.shipit/product/prd.md` counts as discovery (sections 1–2) and definition
(sections 3–6) evidence.

## Completion predicates

Evaluate each one independently, from the evidence in `context-detection.md`.

| # | Predicate | Required evidence | Approval |
| --- | --- | --- | --- |
| P1 | Discovery complete | The problem (what fails, for whom, with evidence or marked as hypothesis), the primary user or segment, and the current alternative are stated; no open questions in those parts | None beyond the interview's confirmations |
| P2 | Definition complete | A falsifiable goal; requirements with acceptance criteria and stable IDs; non-goals; metrics (in `metrics.md` or the PRD's metrics section) not marked `proposed`; no requirement that points to a business rule that is not written down ("per the cancellation policy"); no open questions; no `conflict` on these docs | None beyond the interview's confirmations |
| P3 | MVP approved | Doc `mvp` names what is in and out, each in-scope item traced to a requirement ID; `approved` with an `accepted` decision; not stale | **Explicit scope approval** (decision record) |
| P4 | Backlog generated | `planning/backlog.md` (or adopted backlog) with epics and stories, and every in-scope requirement of the MVP approval named in its `source` is covered by at least one story | None |
| P5 | Backlog reviewed | Backlog `status` is `reviewed` or later and `open_findings` is set | None |
| P6 | Backlog approved | Backlog `status` is `approved` or later, `open_findings: 0` or the remaining findings are accepted in its decision | **Batch approval** of the backlog (decision record) |
| P7 | Backlog published | Backlog `status: published`; every item not `dropped` carries a tracker reference; a tracker probe finds them (else "published, unverified") | **Publication authorization** for that batch |
| P8 | Active development | The tracker shows at least one published item, or any item of this product, started or done | None |

## Derivation

1. **Furthest complete state.** Walk P8 → P1; the first predicate that holds
   gives the state: P8 `ACTIVE_DEVELOPMENT`, P7 `BACKLOG_PUBLISHED`, P6
   `BACKLOG_APPROVED`, P5 `BACKLOG_REVIEWED`, P4 `BACKLOG_GENERATED`, P3
   `MVP_APPROVED`, P2 `DEFINITION_COMPLETE`, P1 `DISCOVERY_COMPLETE`. None holds
   → `UNINITIALIZED`.
2. **In progress.** If the next phase already has a draft artifact, the state
   is that phase in progress: after `UNINITIALIZED` a draft vision, users or PRD
   → `DISCOVERY_IN_PROGRESS`; after `DISCOVERY_COMPLETE` a draft PRD, metrics or
   domain → `DEFINITION_IN_PROGRESS`; after `DEFINITION_COMPLETE` a draft or
   stale `mvp` → `MVP_IN_PROGRESS`.
   P1 and P2 are judged on content alone, legacy or not. The predicates that
   need an approval (P3, P6, P7) fail for a legacy document whose approval is
   unknown (a "Final" label is evidence, not approval); it counts as a draft of
   its phase until the user confirms it.
3. **Gaps, not regressions.** An earlier predicate that fails while a later
   one holds becomes a `gap` condition (for example: backlog published, no
   metrics). A gap is reported and routed only when it blocks the requested
   action; it never moves the state back. A mature product is not sent to
   discovery because one feature or one document is incomplete.
4. **Conditions** are independent of the state and attach to the topics they
   affect: `conflict`, `stale`, `gap`, `interrupted`, `tracker_unconfigured`,
   `tracker_inaccessible`, `existing_implementation`, `skill_missing`.
   Notable derived ones:
   - MVP approved by a newer decision than the backlog's `source` → `stale`
     backlog. The backlog's own state still comes from its `status`.
   - Backlog `generated` that fails P4's coverage → `interrupted` backlog, state
     stays `MVP_APPROVED`.
   - A stale approved document: `knowledge-base.md § Status front matter`.
   - A decision superseded by a newer one but still `accepted` → report it under
     attention; the newer decision governs.
   - Product code with no P1/P2 evidence → `existing_implementation`.
5. **Determinism.** Same artifacts and tracker answers → same state and
   conditions. An undecided predicate does not hold: say which one and why;
   never guess upward. P7 "published, unverified" holds; P8 then stays
   undecided until the tracker answers.

## States

| State | Entry condition | Completion criterion | Next skill | Approval needed to leave |
| --- | --- | --- | --- | --- |
| `UNINITIALIZED` | No P1 evidence, no drafts | Discovery started | `discovery` (`define` in adoption mode with `existing_implementation`) | — |
| `DISCOVERY_IN_PROGRESS` | Draft discovery artifacts | P1 | `discovery` | — |
| `DISCOVERY_COMPLETE` | P1 | Definition started | `define` | — |
| `DEFINITION_IN_PROGRESS` | P1 and draft definition artifacts | P2 | `define` | — |
| `DEFINITION_COMPLETE` | P2 | MVP drafted | `mvp` | — |
| `MVP_IN_PROGRESS` | P2 and draft or stale `mvp` | P3 | `mvp` | Scope approval |
| `MVP_APPROVED` | P3 | P4 | `breakdown` | — |
| `BACKLOG_GENERATED` | P4 | P5 | `review` | — |
| `BACKLOG_REVIEWED` | P5 | P6 | findings → responsible skill (`routing.md`); none → batch approval | Backlog approval |
| `BACKLOG_APPROVED` | P6 | P7 | `publish` | Publication authorization |
| `BACKLOG_PUBLISHED` | P7 | P8 | `status` (`sync` on drift) | — |
| `ACTIVE_DEVELOPMENT` | P8 | — | `status` (`feature`, `sync` on request or drift) | — |

## Resuming

There is no session file. An interrupted workflow is visible in its artifacts:
a `draft` with open questions, a `proposed` decision, a backlog below P4's
coverage, a backlog `generated` but not reviewed. Resume by delegating to the
owning skill with its open questions first; never restart a phase whose
artifacts already hold confirmed content.
