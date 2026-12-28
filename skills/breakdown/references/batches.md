# Batches

What to do when a backlog already exists. The header follows one batch at a
time (`../../../references/knowledge-base.md § Backlog`); every earlier one stays
in the body. Formats: `backlog-format.md § Changes` and
`§ Published batches`.

An item with a tracker reference is published, whatever the header says: in
every case below, it changes only as § Published, step 3, allows. A broken link
in a published story is a warning, not an error to fix
(`../SKILL.md § Check`, step 1).

**One exception:** `publish` stopped because no line of `Published batches` names
the item. It comes before the cases below, also when § Check reports nothing. Find
out where that `Tracker:` comes from:

- **It is a line of an example** → the item was never published, and it belongs to
  the pending batch. Correct only the example, so that it reads as one code block:
  its opening on a line of its own, or a mark longer than the ones inside it.
- **The reference is real** → retain the batch it was published in (§ Published,
  step 1), or complete the line that batch already has, never with a second one. The
  item is not touched.
- **The files do not say** → ask whether that ticket is the item's, and write nothing
  without an answer. Never remove a reference without knowing: the item would be
  created again. Say in the question that, if it is, `publish` will write nothing in
  that ticket: neither its text, nor its epic, nor its link to the story it depends
  on. And that it has to be in the project where the batch goes, and be the ticket of no
  other item, or the batch stops.
  - **It is not its ticket** → remove that line. The item belongs to the pending batch.
  - **It is its ticket, made by hand** → add a line to `Published batches` with the
    `Source` of the pending batch and that item, without `Decision`: never invent one.
    The item is not touched.

In the first two, and after either answer, the pending batch goes back to `generated`
as in § Correction, to be reviewed and approved again.

## Which case

Compare the saved backlog with the verified approval, by ID and by behavior,
replaced criteria included:

| Found | Do |
| --- | --- |
| Same approval, P4 met, no settled criterion uncovered and nothing for `../SKILL.md § Check` to fix in this batch | Nothing: every file stays byte for byte as it is, IDs, order, manual edits, review status, approvals, dates and references included |
| Same approval, coverage missing or an error to fix | § Interrupted; when the batch is published, a gap is a new story: § Published |
| A finding or correction from `review` | § Correction |
| A new approval of the same scope, batch not published | § Re-approved before publishing |
| A new approval of the same scope, batch published | § Published |
| Another scope, batch published | A new batch: § Published, steps 1, 3 and 4 |
| Another scope, batch not published | Nothing: the pending batch is reported with its status, and the other scope waits |

Two approvals of different scopes are never compared, and neither makes the
other stale.

**What may change** in a save is what the section of the case says and what it
brings with it: the header, `Changes`, the line in `Published batches`, the
`Stories:` of an epic that gets a story and, in the first batch of an adopted
backlog, its header. `Review findings` stays as it is within the same batch, and is
removed when another one starts (§ Published, step 4). Anything else that changed,
such as another acceptance, a manual edit or a published story, is a difference
(`../../../references/knowledge-base.md § Saving`).

## Interrupted

Add only what is missing and fix the errors § Check finds, also when coverage
is already complete. A settled criterion that a story missed goes into that
story, in `Acceptance` and `Covers`, when it only limits or follows from the
behavior the story delivers; it is a new story when `slicing-guide.md §
Stories` would split it. Otherwise existing items keep their ID, text and
place; new ones take the next free number. Do not regenerate to improve the wording.
If a gap needs a decision, save the rest, and report the real P4 and why. A
batch already reviewed or approved goes back to `generated` as in
§ Correction.

## Correction

Change only the items the finding names, and within the approved scope; a
finding that asks for more goes to the skill that owns the scope. The request
carries the finding or names its ID in `Review findings`. When a file
changed, the batch goes back to `status: generated` with its `source` and
without `open_findings` or `decision`, so it is reviewed and approved again. A
finding is never accepted, closed or certified here: `Review findings` stays
as it is (`../../../references/knowledge-base.md § Backlog`).

## Re-approved before publishing

It is still the same batch. Keep every story whose behavior did not change;
add what is new. When the new approval is a feature's, an unchanged story with
no tracker reference only moves its `Covers` from `F3 / D8` to `F3 / D9`; one
with a reference is not edited, and when nothing in the feature changed, its
batch's line gets the pair of § Published, step 2. For the ones that changed or
left the scope:

- **No tracker reference** → update it in place, or mark it dropped with its
  reason and decision.
- **With one**, from an earlier batch → § Published, step 3: a follow-up story,
  or the dropped mark with its line in `Changes`. Its text is not edited.

`Changes` keeps the lines this batch already had. The header goes back to
`status: generated` with the new `source` alone, even when no story changed. In
a batch shared with the MVP, a feature's approval is never the `source`: it
stays the MVP's.

## Published

A published story is history: its outcome, acceptance, `Covers`, IDs and
tracker reference never change, and no ticket is reopened, closed or rewritten
from here.

1. **Retain** the batch under `Published batches`, once: its `source`, decision
   and item IDs as they were published.
2. **Only the approval changed**, no behavior: there is nothing to publish.
   Keep `status: published`, the batch's `decision` and its items; set `source`
   to the new approval, so `run` and `mvp` see it covered. No new story, no
   `Changes`, and stop here. For a feature:
   - The line that retains its batch gets `Re-approved: F3 / D8 → D9`; a later
     one adds its pair, `F3 / D8 → D9, F3 / D9 → D10`. The stories keep citing
     D8, so without the pair P4 is missing for D9. Never write it when any
     behavior changed.
   - `source` changes only when the header's batch is of that feature alone; in
     a batch shared with the MVP it stays the MVP's approval.
3. **Behavior changed.** Reuse the coverage that is still valid. For each change:
   - New behavior → a new story. In an existing epic, only that epic's
     `Stories:` grows.
   - A published story whose behavior changed → a follow-up story whose
     `Outcome` names it (`follow-up of S2`) and says before → after, covering
     the replacement criterion. The old one stays as it was. When the tracker
     shows it not started, its `Changes` line may propose what to do with the
     ticket.
   - Scope removed by the approval → its title gets
     `— dropped (D<n>): <reason>`, the `Changes` line proposes the tracker
     action, and `publish` asks for it apart from any creation.
4. **Start the new batch**: the header becomes `status: generated` and the new
   `source`; `Changes` lists only this batch's items, replacing the previous
   list; the previous batch's `Review findings` are removed.

Never infer that published work was delivered: only the tracker says so, and
when it cannot be read, say that delivery is unverified.
