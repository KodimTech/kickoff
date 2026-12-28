# Findings format

The shape of a saved review in the backlog of record. Who writes the section,
when it is removed and what an accepted finding is:
`../../../references/knowledge-base.md § Backlog`.

Field labels, IDs, the heading `## Review findings` and the mark `— resolved`
stay in English and at the place shown in every language; titles and text
follow `../../../references/product-context.md § Language`.

## Example

```md
---
status: reviewed
source: D4
open_findings: 1
---
# Backlog — Store

## Review findings

### RV1. S7 does not say what an unavailable item does

Affects: S7, H5 AC2
Expected: adding an unavailable item leaves the cart as it was and tells the
customer (H5 AC2).
Observed: S7 cites H5 AC2 and its acceptance only describes successful
additions.
Impact: whoever builds S7 has to invent the failure, and nobody can test it.
Correction: add to S7 the case of an unavailable item, as H5 AC2 states it.
Owner: breakdown
Closes when: an acceptance case proves both results of H5 AC2.

### RV2. S8 depends on a story that delivers nothing it needs — resolved

Affects: S8, S5
Expected: S8 shows the cart, which S7 delivers.
Observed: S8 depends on S5, which creates the account.
Impact: S8 waits for work it does not use.
Correction: make S8 depend on S7 instead of S5.
Owner: breakdown
Closes when: S8 no longer depends on S5.
```

The epics and stories of the batch go between the title and the section; the
example leaves them out.

## Header

`status: reviewed`, the `source` it already had and `open_findings`: the number
of findings without `— resolved`, `0` included. No `decision`. Other fields an
adopted backlog has in its header stay as they are.

## Section

- `## Review findings`, always level 2 and the last section of the file. Inside
  `Published batches`, a quoted `F3 / D8 → D9` would count as a re-approval.
- Only the current batch. No findings → no section: `open_findings: 0` says it.
- The same section goes at the end of an adopted backlog, with that backlog's
  own item IDs in `Affects`.

## Findings

`### RV<n>. <the defect in one sentence>`, then every field, each at the start
of its line:

| Field | Content |
| --- | --- |
| `Affects:` | The stories and the sources, by full ID |
| `Expected:` | What the approved source says |
| `Observed:` | What the backlog says, or does not |
| `Impact:` | What goes wrong if it is approved like this |
| `Correction:` | The minimum change |
| `Owner:` | Exactly one of `breakdown`, `define`, `mvp`, `feature` |
| `Closes when:` | A condition someone can verify |
| `Question:` | Only when a business decision is missing: the smallest question that settles it |

- **IDs** are numbered in order within the batch, never renumbered or reused.
  In a first review, order by the first story affected, then by source; later
  ones go at the end.
- **Headings:** only `## Review findings` and the `### RV<n>.` titles, and no
  title starts like an item (`S7. …`). The script would read any other as part of
  the backlog.
- **No Markdown links and no code blocks** in the section. Quote a broken target
  as code (`../product/prd.md#catalog`), without the `](` form: the script checks
  the links of the whole file, inside code too.

## Reviewing again

Check each saved finding against the saved files, then what its correction
touched: dependencies, neighbouring stories, coverage. Then look for new ones.

| Found | Do |
| --- | --- |
| The same defect | Leave its text and ID exactly as they are |
| `Closes when` holds, or what it affects left the approved scope | Add `— resolved` at the end of its title; keep the rest |
| A resolved defect that is back | Remove the mark; it keeps its ID |
| A different problem in the same place | Write a new finding with the next ID; the old one is resolved only when it is gone |
| Accepted by a decision, same evidence | Leave it: it is still counted, and it is not raised again |
| New here, and a decision accepted it with no ID | Give it the next ID and count it: it is accepted, not raised again |
| Accepted, and the problem changed in substance | The accepted one is gone: mark it resolved and write a new finding. The acceptance does not move to the new ID |

- A finding is resolved only by what the files say now, never because its owner
  ran or said so. Accepted is not resolved.
- The text of an accepted finding is what the user accepted: never reword it.
- Which decisions accept a finding of this batch, with or without its ID, also
  after the scope is approved again: `../../../references/knowledge-base.md § Backlog`.
