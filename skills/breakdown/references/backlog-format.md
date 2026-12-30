# Backlog format

The shape of a native `.kickoff/planning/backlog.md`, which
`../scripts/check.py` reads. Header fields and their owners:
`../../../references/knowledge-base.md § Backlog`.

Field labels, IDs and the heading `## Published batches` stay in English and at
the start of their line in every language; titles and text follow
`../../../references/product-context.md § Language`. A field with no content is
left out: no placeholder, no empty heading, no text in angle brackets. Every
`D<n>` cited has its file in `decisions/`.

## Example

```md
---
status: generated
source: D4
---
# Backlog — Orders

## E1. Take orders without phone calls

Outcome: customers order without calling.
Stories: S1, S2

### S1. See what can be ordered today

Epic: E1
Outcome: a customer who opens the catalog knows what they can order today, so
they do not call to ask.
Acceptance:
- Two products loaded: shows the name and price of each.
- A sold-out product: shown as sold out.
Covers: H1 AC1, H1 AC2
Links: [H1](../product/prd.md#catalog)

### S2. Submit an order

Epic: E1
Outcome: a customer confirms their order and gets a number to pick it up with.
Acceptance:
- An order with one product: it is sent and its number is shown.
- An empty order: it is not sent and the reason is shown.
- A change to a sent order 24 hours before pickup: it is accepted.
- A change to a sent order 23 hours before pickup: it is refused.
Covers: H2 AC1, H2 AC3, orders R1
Links: [H2](../product/prd.md#orders) · [orders R1](../domains/orders.md)
Out of scope: paying in advance.
Depends on: S1 — delivers the chosen product
```

## Header

A generated batch has exactly `status: generated` and `source: D<n>`, the real
approval. Remove `open_findings` and `decision` when a batch starts or goes
back to `generated`; `review` and the backlog approval write them later. The
section `Review findings`, when there is one, belongs to `review` and stays
last (`../../../references/knowledge-base.md § Backlog`).

## Epics

`## E<n>. <title>`, then `Outcome:` and `Stories:` (every `S` ID it holds,
separated by commas, no ranges). `Tracker:`, its reference, is written by
`publish`, as in a story.

## Stories

`### S<n>. <title>`, under its epic:

| Field | Content |
| --- | --- |
| `Epic:` | One `E` ID |
| `Outcome:` | Actor, trigger, observable result and why it matters |
| `Acceptance:` | One pass or fail case per bullet |
| `Covers:` | Comma-separated `H<n>`, `H<n> AC<n>`, `<domain> R<n>` or `F<n> / D<n>`, and nothing else. Name each criterion the acceptance proves. A bare `H<n>` only says which requirement a story serves: alone it does not cover one that has criteria |
| `Links:` | One link per source cited in `Covers`, to its document of record |
| `Out of scope:` | Optional. What a reader could wrongly add |
| `Depends on:` | Optional. All the `S` IDs, then `—`, then what each delivers |
| `Prerequisites:` | Optional. Confirmed external or manual ones, and who acts when the source says so |
| `Planning:` | Optional. Order, priority or size that can be supported; a size is `provisional` |
| `Open question:` | Optional. The missing decision, the behavior it affects, its owner when known |
| `Tracker:` | Written by `publish`: the item's reference |

- **IDs** are numbered in order across the whole file. The next item takes the
  next free number; none is deleted, renumbered or reused.
- **Links** are relative to the backlog and carry an `#anchor` only when a
  heading in the target generates it; a requirement is not a heading in a
  native PRD, so link its capability. Write each one as `[text](address)`, with no
  space after the parenthesis: a definition apart (`[1]: path`) or an HTML link is an
  error, also with a web address, and a sample goes between backquotes.
- **Features.** Each approved change names its feature and its own decision
  (`F3 / D9`); an older decision of that feature does not cover it, unless
  `Re-approved` says that nothing changed (§ Published batches).
- **Dropped.** The title ends in `— dropped (D<n>): <reason>`. The rest of the
  item stays as it was. It covers nothing.
- **Index.** Optional, for a long backlog: a list of epics and their stories
  under a heading of its own, before the first epic.

## Changes

Only in a delta, after the last epic: one line per affected ID and the action
proposed. It is not the whole batch: an unpublished story it does not name
belongs to it too.

```md
## Changes

- S5 — dropped: H5 left the MVP (D8). Proposed for LIN-145: close.
- S9 — new: H13, the deposit (D8).
- S10 — follow-up of S2: H2 AC1 → H2 AC4 (D8). LIN-142 is not edited.
```

## Published batches

One line per published batch, written when the next one starts or its scope is
re-approved, so its origin and its approval survive the new header. The items
stay in their epics, with their tracker references. `Items:` has every ID, separated
by commas, no ranges, as in `Stories:`. `Decision:` is missing only in the line of a
ticket that a person made by hand (`batches.md`, the exception at the top), which is
not the line of its batch: that one is still written.

```md
## Published batches

- Source: D4 · Decision: D7 · Items: E1 (LIN-140), S1 (LIN-141), S2 (LIN-142)
- Source: D8 · Decision: D9 · Items: S4 (LIN-150) · Re-approved: F3 / D8 → D10
```

`Re-approved:` is optional: a later decision approved the feature again with no
change in behavior, so its published stories, which still cite D8, cover D10
too. Each further one adds its pair after a comma, in order:
`F3 / D8 → D10, F3 / D10 → D11`. It counts only in this section and once the
new decision is accepted.

## Adopted backlog

An adopted backlog keeps its structure, labels, ID vocabulary (`US-12`),
language and tracker references exactly. New items copy the shape of the
existing ones and continue their numbering; every row of § Stories still has
its content, in that backlog's own words. The first batch adds the two-field
header on top, because `run` reads the batch's status there; nothing else is
reformatted. The script checks only that it exists: check the rest by reading.
