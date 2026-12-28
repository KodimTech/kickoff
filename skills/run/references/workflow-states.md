# Workflow states

A deterministic model of where a product stands. The state is **derived** each
run from the artifacts in `knowledge-base.md` and the tracker; it is never
stored. "Doc X" below means the `.kickoff/` file or the adopted source that
covers that topic (`knowledge-base.md § Config`); the PRD written by `prd` at
`.shipit/product/prd.md` counts as discovery evidence (sections 1–2) and as
definition evidence (the whole document, its open questions included). Its
"(candidates)" heading means MVP candidates, not unconfirmed requirements.

## Completion predicates

Evaluate each one independently, from the evidence in `context-detection.md`.
Count open questions first (§ Open questions): a nonzero count fails P2
before anything else is weighed.
This table is the only definition of phase completion: a delegated skill's
result, the end of an interview or the conversation never satisfies a
predicate on its own.

| # | Predicate | Required evidence | Approval |
| --- | --- | --- | --- |
| P1 | Discovery complete | The problem (what fails, for whom, with evidence or marked as hypothesis), the primary user or segment, and the current alternative are stated; no open question about them. For `.kickoff/` documents, the `P1:` line of `skills/discovery/scripts/check.py` | None |
| P2 | Definition complete | A falsifiable goal; requirements with acceptance criteria and stable IDs; non-goals; metrics (in `metrics.md` or the PRD's metrics section) not marked `proposed`; no requirement that points to a business rule that is not written down ("per the cancellation policy"); open-question count 0 (§ Open questions); no `conflict` on these docs | None |
| P3 | MVP approved | Doc `mvp` names what is in and out, each in-scope item traced to a requirement ID; current approval per `knowledge-base.md § Status front matter` (including legacy) | **Explicit scope approval** (decision record) |
| P4 | Backlog generated | Backlog with epics and stories covering its `source`. For an MVP approval, every in-scope requirement has a story that covers at least one of its active criteria, when it has any. For a feature approval, require only that feature's coverage. Check every included feature per `knowledge-base.md § Backlog` | None |
| P5 | Backlog reviewed | Backlog `status` is `reviewed` or later and `open_findings` is set | None |
| P6 | Backlog approved | Current approval (as P3) for an approved backlog, or its accepted batch decision for a published backlog; zero findings or remaining findings accepted in that decision | **Batch approval** of the backlog (decision record) |
| P7 | Backlog published | A published batch (current `status: published` or retained per `knowledge-base.md § Backlog`); every non-dropped item in that batch carries a tracker reference; a tracker probe finds them (else "published, unverified") | **Publication authorization** for that batch |
| P8 | Active development | The tracker shows at least one published item, or any item of this product, started or done | None |

### Open questions

An open question is a row in an open-questions section (the PRD's section 8 or
a legacy equivalent), `TBD`, `TODO`, a `(proposed)` item not yet confirmed, an
`(inferred: …)` item not yet confirmed, or a `proposed`
decision. It is resolved only when it is gone from where it was
listed and either its answer is written where it belongs or a working
assumption the user chose is recorded with its risk. A row still listed
counts, whatever it says about an assumption. A requirement that waits on an
open question (an unwritten rule, a missing value) is that question, not a
second gap. A concrete rule stated in an acceptance criterion satisfies
the requirement even without a separate policy document.

For P2, count them across every definition document: the whole PRD, every
section, plus metrics, domain and glossary. Every unresolved one counts. Its
topic, owner, due date, deferral, or a judgment that it is non-blocking or
does not affect the MVP never removes it from the count.

## Derivation

1. **Furthest complete state.** Walk P8 → P1; the first predicate that holds
   gives the state: P8 `ACTIVE_DEVELOPMENT`, P7 `BACKLOG_PUBLISHED`, P6
   `BACKLOG_APPROVED`, P5 `BACKLOG_REVIEWED`, P4 `BACKLOG_GENERATED`, P3
   `MVP_APPROVED`, P2 `DEFINITION_COMPLETE`, P1 `DISCOVERY_COMPLETE`. None holds
   → `UNINITIALIZED`. A new delta does not undo publication. With a
   published batch and a generated delta, report `BACKLOG_PUBLISHED`
   (or `ACTIVE_DEVELOPMENT` if P8 holds) and route the delta to review.
2. **In progress.** If the next phase already has a draft artifact, the state
   is that phase in progress: after `UNINITIALIZED` a draft vision, users or PRD
   → `DISCOVERY_IN_PROGRESS`; after `DISCOVERY_COMPLETE` a draft PRD, metrics or
   domain → `DEFINITION_IN_PROGRESS`.
   When P2 is the furthest complete predicate, check for MVP work before
   reporting the state. An existing MVP, including a legacy candidate such
   as `.shipit/product/mvp.md` **before adoption**, gives `MVP_IN_PROGRESS`.
   For an unadopted MVP, report unknown approval and propose adoption
   separately from scope approval.
   Only an absent MVP leaves the state at `DEFINITION_COMPLETE`.
   P1 and P2 are judged on content alone, legacy or not. The predicates that
   need an approval (P3, P6, P7) fail for a legacy document whose approval is
   unknown (a "Final" label is evidence, not approval); for those phases only,
   it counts as a draft until the user confirms it. A legacy label such as
   "In review" never makes P1 or P2 fail.
3. **Gaps, not regressions.** An earlier predicate that fails while a later
   one holds becomes a `gap` condition (for example: backlog published, no
   metrics). A gap is reported and routed only when it blocks the requested
   action; it never moves the state back. A mature product is not sent to
   discovery because one feature or one document is incomplete.
4. **Conditions** are independent of the state and attach to the topics they
   affect: `conflict`, `stale`, `gap`, `interrupted`, `tracker_unconfigured`,
   `tracker_inaccessible`, `existing_implementation`, `skill_missing`,
   `waiting_on_others`.
   Notable derived ones:
   - A newer approval for the same MVP or feature than the one covered
     by the backlog → `stale` backlog. Never compare unrelated decisions.
     The backlog's own state still comes from its `status`.
   - An accepted decision numbered after the MVP's approval whose
     `Decision:` shows before → after (or dropped, deferred) for an
     in-scope requirement, one of its criteria, or a rule that requirement
     names in `Rules:` → `stale` MVP approval: P3 fails until `mvp`
     re-approves. An ID only mentioned, in `Scope:` or elsewhere, changes
     nothing.
   - A generated batch missing P4 coverage → `interrupted`
     backlog. Keep the furthest complete state, including P7 or P8.
   - Check approval freshness per `knowledge-base.md § Status front matter`.
     P7 records past publication independently of current approval.
   - If an `accepted` replacement names a still-`accepted` decision in
     `supersedes`, report the inconsistency under attention. The accepted
     replacement governs. Proposed or rejected replacements have no effect
     on the prior approval.
   - Product code with no P1/P2 evidence → `existing_implementation`.
   - Split the current phase's open items into user decisions and deferred
     or third-party questions. Count proposed metrics as user decisions even
     when the open-questions table lists only third parties. Set
     `waiting_on_others` only with zero user decisions and at least one wait.
5. **Determinism.** Same artifacts and tracker answers → same state and
   conditions, whether run is starting fresh, returning from a delegation or
   in a dry run. The derivation reads only persisted artifacts and the
   tracker; never a `kickoff-result`, the conversation or an earlier
   derivation. An undecided predicate does not hold: say which one and why;
   never guess upward. P7 "published, unverified" holds; P8 then stays
   undecided until the tracker answers.

## States

| State | Entry condition | Completion criterion | Next skill | Approval needed to leave |
| --- | --- | --- | --- | --- |
| `UNINITIALIZED` | No P1 evidence, no drafts | Discovery started | `discovery` (`define` in adoption mode with `existing_implementation`) | — |
| `DISCOVERY_IN_PROGRESS` | Draft discovery artifacts | P1 | `discovery` | — |
| `DISCOVERY_COMPLETE` | P1 | Definition started | `define` | — |
| `DEFINITION_IN_PROGRESS` | P1 and draft definition artifacts | P2 | `define` | — |
| `DEFINITION_COMPLETE` | P2 and no MVP | MVP drafted | `mvp` | — |
| `MVP_IN_PROGRESS` | P2 and an existing MVP below P3, including unadopted legacy scope | P3 | `mvp` | Scope approval |
| `MVP_APPROVED` | P3 | P4 | `breakdown` | — |
| `BACKLOG_GENERATED` | P4 | P5 | `review` | — |
| `BACKLOG_REVIEWED` | P5 | P6 | `review`, unless it already checked what is saved now; then unaccepted findings → responsible skill; otherwise batch approval (`routing.md § Batch approval`) | Backlog approval |
| `BACKLOG_APPROVED` | P6 | P7 | `publish` | Publication authorization (`routing.md § Publication`) |
| `BACKLOG_PUBLISHED` | P7 | P8 | `status` (`sync` on drift) | — |
| `ACTIVE_DEVELOPMENT` | P8 | — | `status` (`feature`, `sync` on request or drift) | — |

`Next skill` is the last resort. Derive pending work for routing rule 9
independently of product state, including after a restart.

## Resuming

There is no session file. An interrupted workflow is visible in its artifacts:
a draft (including a partial legacy PRD) with open questions, a `proposed`
decision, a backlog below P4's coverage, a backlog `generated` but not
reviewed, an `approved` batch with some of its tickets already in the tracker
(`routing.md § Publication`; it is not P7 until it is whole). A bare invocation
routes per `routing.md § Rules`. For explicit continuation, select the
interruption per `routing.md § Intents`, then route it by the same rules: the
owning skill gets its open questions first, unless all of them wait on others
(rule 8). Never restart a phase whose artifacts
already hold confirmed content.
