# Knowledge base

Where a product's knowledge lives and how every kickoff skill reads and writes
it. Owned by this file; skills point here instead of restating it.

The product repository owns its product knowledge. The kickoff repository owns
skills, templates and rules only: never write product-specific content into it.

## Layout

Default root: `.kickoff/` in the product repository.

| Path | Holds | Written by |
| --- | --- | --- |
| `README.md` | One paragraph: what this folder is, link to each existing doc | the first skill that creates `.kickoff/` |
| `config.json` | Language, tracker, adopted sources (§ Config) | `run`, `publish`; `define` for a definition source the user adopts; `mvp` for an MVP source the user adopts; `breakdown` for a backlog the user adopts |
| `product/vision.md` | Problem (primary, secondary), who feels it, current alternatives, why now, value proposition, vision | `discovery` |
| `product/users.md` | Segments `SEG1…`, roles, who pays and who decides | `discovery` |
| `product/glossary.md` | Domain terms (`domain-model.md`) | any skill, as terms resolve |
| `product/prd.md` | Goal, requirements `H1…` with `AC1…`, non-goals, constraints | `define` |
| `product/mvp.md` | What ships first, what waits, and why | `mvp` |
| `product/metrics.md` | Success metrics, target, how measured | `define` |
| `domains/<domain>.md` | Business rules of one domain, `R1…` | `define` |
| `features/<slug>.md` | One feature after the initial definition, `F1…` | `feature` |
| `decisions/D<n>-<slug>.md` | One material decision or approval (§ Decisions) | the skill that collected it |
| `research/competitors.md`, `hypotheses.md`, `evidence.md`, `validation.md` | Alternatives, hypotheses `HYP1…`, evidence `EV1…`, experiments `EXP1…` and the current assessment | `discovery` |
| `planning/roadmap.md` | Order of releases after the MVP | `mvp` |
| `planning/backlog.md` | Epics `E1…` and stories `S1…` before and after publication | `breakdown`, `review`, `publish` |

- Create a file only when it receives real content. No empty files, no empty
  folders, no placeholder sections.
- One authoritative copy per topic (§ Document of record). When a legacy
  document already covers a topic and is adopted (§ Config `sources`),
  kickoff links to it and does not create its own copy.
- Product only: what and why. No architecture, stack, data models or
  implementation plans; those belong to the engineering toolkit.
- Link related documents (`see ../product/prd.md#h3`) instead of repeating them.
- Before changing an existing document, read it whole. Never overwrite,
  migrate, move or delete a document, legacy or not, without the user's yes.
- Language follows `product-context.md § Language`.

## Document of record

Each topic has one authoritative document, found in this order:

1. The `sources` entry in `config.json` that covers the topic.
2. The native `.kickoff/` file.
3. Written by `prd`: `.shipit/product/prd.md` for `prd`, `.shipit/glossary.md`
   for `glossary`.

- With no adopted source, a native file and its `.shipit/` counterpart both
  present → ownership is unclear: name both and ask; never pick one.
- Any other legacy document on the topic is an inferred input until the
  user adopts it. Before creating a native document for a topic such a
  document covers, propose adopting it.
- The owning skill writes in the document of record, in place, keeping its
  structure, headings and IDs. It never creates a second copy, and never
  restructures, reformats or translates an existing one.

## Status front matter

Every kickoff document whose completion or approval drives the workflow starts
with:

```yaml
---
status: draft          # draft | approved | superseded  (backlog: § Backlog)
approved_on: 2026-12-17 # only when approved
decision: D4            # only when approved: the decision record
---
```

- `draft`: content is still being built or has open questions.
- `approved`: the user approved it explicitly; `decision` names the record.
- `superseded`: replaced; the body links its replacement.
- On approval, finish the approved file (including its status and decision ID),
  then record its repository-relative `path` and `sha256` in the decision's
  front matter. Hash the exact bytes with a tool such as `shasum -a 256`.
  For legacy files without front matter, leave the file untouched.
- **Current approval** requires an accepted approval for that scope and path.
  Use the document's linked decision, or for legacy files the latest applicable
  approval by path. Adoption alone grants no approval. Verify the digest even
  before a commit. A mismatch means **stale**. Missing or unverifiable evidence
  means unknown. Neither authorizes progression. Never refresh a digest without
  re-approval. Verify before publishing. Once published, tracker references
  and status change the bytes. Keep the decision as historical evidence only;
  any new batch needs its own approval.

## Backlog

`planning/backlog.md` front matter:

```yaml
---
status: generated      # generated | reviewed | approved | published
source: D4             # MVP approval, or feature approval for a feature-only batch
open_findings: 0       # set by review
decision: D7           # backlog approval, once approved
---
```

Each epic and story keeps its ID forever. After publication each item carries
its tracker reference (`Tracker: LIN-142`). Items are never deleted: a dropped
item is marked `dropped` with the reason and decision.

For a delta, `breakdown` lists the changed IDs and actions in the backlog,
links each feature change to its feature ID and approval decision (e.g.
`F3 / D9`), and sets `source` to the MVP approval if the batch covers MVP
scope. For a feature alone, use its approval (e.g. `source: D9` for F3)
even without a historical MVP. A feature is covered only when every approved
change is traced to a backlog item for that decision. When a later decision
approves it again with no change in behavior, `Re-approved: F3 / D8 → D9` in
the retained batch's line (`Published batches`) covers D9 with the published
stories of D8. Keep those links after publication.

The front matter tracks one batch at a time. When starting a delta, retain
the previous published batch's source, decision, item IDs and tracker
references in the backlog body. Replace the front matter with just
`status: generated` and the new `source`. Remove the old `decision` and
`open_findings` fields, and the section `Review findings`. Review, approve and
publish only the new batch's changes.

**Review findings.** `review` keeps the findings of the current batch in
`## Review findings`, the last section of the backlog, in the shape of
`skills/review/references/findings-format.md`. Only `review` writes in it. When
the batch goes back to `generated`, `breakdown` leaves the section as it is, so
the next review keeps the IDs; it removes it only when another batch starts.

**Accepted findings.** The user may accept a defect instead of correcting it.
`run` records it in a decision at the moment it is given, also when only some
are accepted. It accepts the defect that was shown, whatever the file says by
then, and it does not approve the batch.

- **`Scope:`** names the batch, by its `source` at that moment, and the finding:
  `D3; RV2`. A defect with no ID, from a read-only audit or a conflict the user
  leaves as it is, is named by everything it affects: `D3; S2, orders R1,
  orders R3`. Never invent an `RV` for it.
- **`Decision:`** says what the source says and what the backlog says, and that
  neither changes. Never write it as before → after: that is a change of the
  source, and so is a user saying that the backlog has the right value. It goes
  to the owner of the source (`define` for a rule or criterion).
- **It covers** a defect only when the batch, the finding (its ID, or what it
  affects when the decision has none) and what both sides say all match. S2 at
  2 hours is not the S2 at 12 hours that was accepted. A defect accepted with no
  ID that a later review saves as `RV1` is the same one: still accepted.
- **It stays** in the section, when it has an ID, and in `open_findings`.
- **Never accepted:** a scope approval that is not current or waits for a
  `proposed` replacement, a backlog that follows an earlier approval, a source
  that cannot be read, or P4 missing.
- **Only while the batch waits for its approval**, the first one or a lost one.
  With a current approval, or once published, nothing is recorded: leaving the
  defect as it is needs no permission.
- **An accepted conflict** is still reported, but it does not hold that batch:
  its review or audit, any work on it before it is published (a correction, a
  missing story, a new approval of its scope), its approval, or its publication
  once authorized. It is the same conflict while both rules say what the decision
  recorded, also when that work adds stories the decision does not name; whether
  a defect of those is accepted follows **It covers**. It holds any other action
  that depends on it.
- **The approval of the batch** names each acceptance given for it, also those
  an earlier approval of the same batch named: `RV2, D5`;
  `S2, orders R1, orders R3, D6`.
- **Same batch, new `source`.** Approving the scope again before publishing
  changes `source`, not the batch: the acceptance that names the earlier
  approval still holds while the rest matches. It is not edited.
- **Another batch.** `RV` numbers start again, and an acceptance given for a
  published batch covers nothing in the current one. Recognize it because the
  decision that approved that batch, the one in its `Published batches` line,
  names it or is it. Comparing `source` is not enough: a new batch that fills a
  gap may carry the same one. Whether an acceptance holds is checked in the saved
  files, also with a brief: the backlog's header and its `Published batches`
  lines, the full text of the decisions that accept the conflict and of those
  that approved those batches, and what both sides say now. A title, or an ID in
  the brief, is not enough.

## Decisions

`decisions/D<n>-<slug>.md`, numbered in order, never renumbered or reused.

```md
---
status: accepted        # proposed | accepted | rejected | superseded
date: 2026-12-17
supersedes: D2          # when it replaces one
---
# D4. Approve the MVP scope

Decision: <what was decided, one or two sentences>
Scope: <documents, IDs or items it covers>
Why: <the user's reason, in their words>
Alternatives considered: <short list>
```

Only when a replacement becomes `accepted`, mark the decision named by
`supersedes` as `superseded` in the same update. While the replacement is
`proposed`, leave the prior decision and approved document unchanged.
If the user declines, mark only the proposal `rejected`.

Record approvals (MVP, backlog, publication batch), changes to approved scope,
removals, material business rules and resolved conflicts. Not every answer: an
interview answer lives in the document it shaped.

## Classification

Every statement drawn from somewhere other than the user carries its class:

| Class | Meaning | Mark |
| --- | --- | --- |
| Confirmed | Stated by the user or covered by an accepted decision | none |
| Inferred | Read from code, legacy docs or tracker; not confirmed | `(inferred: <source path or ID>)` |
| Proposed | Drafted by kickoff, awaiting the user | `(proposed)` |
| Conflicting | Two sources disagree | `(conflict: <source A> vs <source B>)` |
| Unknown | Asked and unanswered, or source inaccessible | listed under open questions |

Implemented behavior is evidence of what the product does, never proof that it
is an approved requirement. Hypotheses (beliefs to validate) go to
`research/hypotheses.md`; working assumptions the user chose go to the
document's constraints with the risk if false.

## Config

`.kickoff/config.json`, created only when one of its fields has a value:

```json
{
  "version": 1,
  "language": "es",
  "tracker": {
    "provider": "plane", "workspace": "acme", "product": "orders",
    "project": "Store", "project_id": "7c1f…"
  },
  "sources": [
    { "path": "docs/product/prd.md", "covers": "prd" },
    { "path": ".shipit/product/mvp.md", "covers": "mvp" }
  ]
}
```

- `language`: documentation language, when it differs from the repository's.
- `tracker`: provider and where items go. Asked when first needed, never assumed.
  Never a credential. Reading needs `provider` and the project; publishing needs
  every key:
  - `provider`: `plane`, `linear`, `jira`, `shortcut`, `github` or another one.
  - `workspace`: the account, site or owner of the project.
  - `product`: a short stable name of this product. With `project_id` it is part
    of the identity of each ticket: never change it once something is published.
  - `project`, `project_id`: the name people see and the provider's stable
    identifier.
  - `team`: only when the provider needs one.
- `sources`: legacy documents adopted as the authoritative copy of a topic
  (`covers` is a file name from § Layout without extension, or `domain:<name>`).
  Added only on the user's yes. This is the only workflow metadata kickoff keeps;
  every entry is re-checked on read and a missing path is reported, not trusted.
