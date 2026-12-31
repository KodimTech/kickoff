# Documents

What mvp writes and in what shape. Layout, ownership and status front matter
come from `../../../references/knowledge-base.md`; IDs from
`../../define/references/documents.md § IDs`.

A section is written when it has content and left out when it does not. No
placeholders, no empty headings. Field labels, dispositions and IDs stay in
English in every language; headings and free text follow the document's
language. An adopted or legacy MVP keeps its own structure, vocabulary and IDs
(`knowledge-base.md § Document of record`); these formats apply to native files
only.

A link points at the document of record of its topic, legacy or adopted ones
included, by its path from the file being written; the paths below are the
native ones. It carries an `#anchor` only when a heading in the target
generates it; otherwise it links the file and its text is the ID.

## product/mvp.md

```md
---
status: draft
---
# MVP — <Product name>

<Segment and situation, problem, hypothesis and intended customer outcome, in
two or three sentences.> [Goal](prd.md#goal) · [users](users.md) ·
[vision](vision.md#problem)

## Journey

<The shortest complete path from the customer's trigger to the outcome, one
step per line, including who else acts and each manual handoff.>

## Scope

| ID | Title | Disposition | Why | Depends on |
| --- | --- | --- | --- | --- |
| [H1](prd.md) | Customers see the catalog | In | Delivers the outcome | — |
| [H4](prd.md) | Customers prepay | Next | Prepayment is not what this pilot tests | H2 |

## Retired

- H9 — dropped (D5): <reason>

## Non-goals

- [PRD non-goals](prd.md#non-goals); <exclusion this release adds, with the reason>

## Pilot

- <Manual step the user confirmed: operator, workload, how failures are handled.>
- <Assumption, limit or remaining risk.>

## Success

Measured by [M1](metrics.md) · Window: <period> · Target: <value> ·
Informs: <the decision the result drives>

## Validates

Can validate: <…> · Cannot validate: <…>. Cheaper experiment: <only when one
exists, apart from the scope>.

## Open decisions

- <The one pending decision. Draft only; removed on approval.>
```

- `Scope` holds each active candidate requirement of the PRD of record exactly
  once, with its original ID; the one exception is in § Consistency. Acceptance
  criteria and rules are linked (`[H2](prd.md)`), never copied. `Depends on` lists
  requirement IDs or a confirmed manual alternative.
- `Retired` keeps every dropped ID and its decision. A retired ID never returns
  to `Scope`.
- Non-goals stay apart from `Next` and `Later`: a non-goal is out for good, a
  deferred item is not.
- If every candidate is `In`, `Scope` says so in one line under the table and
  `Journey` states the release boundary. No placeholder requirement.
- Front matter on approval, finished before its digest is taken; what else may
  change then is in `../SKILL.md § Approval`, step 5:

  ```yaml
  status: approved
  approved_on: 2026-12-17
  decision: D4
  ```

## Dispositions

| Disposition | Meaning |
| --- | --- |
| `In` | In this release |
| `Next` | Outside it; revisit after a named signal or prerequisite |
| `Later` | Outside it; no delivery commitment |

A native file uses these. An adopted legacy MVP keeps its vocabulary and
structure; mvp maps it to in or out. A revision edits it in place, keeping
that vocabulary and structure (`knowledge-base.md § Document of record`).

## planning/roadmap.md

Written only on approval. Created only when `Next` or `Later` rows exist that
have a signal or prerequisite to revisit them. An existing roadmap is
reconciled on every approval: rows whose IDs are no longer `Next` or `Later`
are removed; with none left it keeps only its heading and `Release scope`
line. No front matter: it governs nothing
(`knowledge-base.md § Status front matter`).

```md
# Roadmap

Release scope: [mvp.md](../product/mvp.md#scope). Order follows outcome,
dependency and evidence, never dates.

## <Outcome the group serves>

- H4, H5 — <why together>. Revisit when: <signal or prerequisite>. Depends on:
  <IDs>
```

The roadmap links to the scope table instead of repeating it. It is not a
second backlog and no authority to change the approved MVP.

## Approval record

`decisions/D<n>-approve-mvp-scope.md`; `D<n>` is the next free number, never
reused (`knowledge-base.md § Decisions`).

```md
---
status: accepted
date: 2026-12-17
path: .kickoff/product/mvp.md
sha256: <64 hex characters of the final file bytes>
---
# D4. Approve the MVP scope

Decision: In: H1, H2, H3 · Next: H4 (after <signal>) · Later: H5, H6
Scope: .kickoff/product/mvp.md — H1–H6
Why: <the user's reason, in their words>
Alternatives considered: <short list>
```

- An adopted legacy MVP is approved by path: `path` names that file, which
  gets no front matter.
- Scope approval covers scope only: never the backlog, its approval or any
  publication.

## Replacement proposal

A change to approved scope is a decision with `status: proposed` and
`supersedes: D<current>`, written when the delta is shown:

```md
---
status: proposed
date: 2026-12-18
supersedes: D4
---
# D7. Revise the MVP scope

Decision:
- Added to In: H4 (was Next) — <why>
- Removed from In: H3 → Later — <why>
- Added to Later: H7 (was not in the scope) — <why>
- Retired: H6 (was Later) — dropped (D6)
- Changed: H2 — <before → after>
Impact: <published backlog items for these IDs, or none>
Scope: H2, H3, H4, H6, H7
```

What happens on yes and no: `../SKILL.md § Changes to approved scope`.

## Consistency

Checked before asking for approval, on the whole scope and again when
`../SKILL.md § Approval`, step 2, says so, and at every close on what the session
touched:

- Every active candidate requirement has exactly one disposition; none is
  missing or repeated. No requirement was invented for the table. The exception:
  with an approved MVP, a requirement that the scope leaves out and whose own P2
  gap `../SKILL.md § Workflow`, step 2, lets through. Name it and its gap before
  asking for the approval; it has no disposition until `define` completes it, and
  does not stop the request.
- IDs exist in the PRD of record; none is renumbered or reused. Dropped IDs are
  in `Retired`.
- No requirement is partial: each is wholly in or wholly out.
- Every `In` requirement's dependencies are `In` or have a confirmed manual
  alternative. A dependency missing from the PRD is a gap for `define`.
- No two dispositions or sources conflict; a conflict is named, not picked. An
  accepted one that `../SKILL.md § Workflow`, step 2, lets through is named, and
  neither stops the approval request nor goes to `Open decisions`. Two
  dispositions for one requirement are never that.
- The success measure links a confirmed metric of record that the release can
  observe in its window.
- Non-goals are apart from deferred work.
- Every link opens an existing file and, with an anchor, an existing heading.
- Roadmap rows only repeat IDs that are `Next` or `Later`.
- Labels, dispositions and IDs are in English; no empty heading.
