# Inspection guide

How review compares a batch with its approved sources, and what counts as a
finding.

## Order

1. **Rebuild the expected results from the sources first**, before reading what
   the stories say: each active criterion of the scope, each rule its
   requirement names with values and exceptions, each approved change of a
   feature, confirmed manual steps, and the measurements the release must
   observe. Name each by its full ID: `H5 AC2`, `cart R1`, `F3 / D9`.
2. **Then find the acceptance that proves each one**: same actor, conditions,
   result and behavior on failure. Read every story of the batch and the ones
   it links or depends on before you say that something is missing.
3. **Then read the batch as a whole**: contradictions, duplicates and
   dependencies between stories.

**What is in the batch.** Every item that is not retained in `Published batches`,
whether or not `Changes` names it: when a scope is approved again before
publishing, `Changes` has only what that approval touched. Add the lines of
`Changes` about published items, and the effect of the batch on stories, rules
and prerequisites that did not change. A dropped item owes only its mark, with
the decision and the reason. In a delta on an adopted backlog, an item with a
tracker reference and no line of its own in `Changes` is older work: when
`Published batches` does not name it either, say by ID, in `Not verified` and in
`warnings`, that it was not inspected. It is not a finding. Older work, and
published and retained work of another batch, is context: it covers what it
covered, it is not reopened, and its own old defects are warnings at most. A
published story the batch leaves wrong is a finding about the follow-up that is
missing, never about its text.

**Auditing a `published` batch.** The batch is the one in the header, and every
item of it is inspected, also when it is already retained: approving the scope
again with no change retains a batch that is still the current one.

- **Its items**, when it is retained, are those of the `Published batches` line
  whose `Decision` is the header's `decision`. Do not match by `source`: that
  approval changes it in the header and not in the line. When it is not
  retained, they are the ones of the paragraph above.
- **Its defects** are defects, with their owner, never old history. The
  correction is a follow-up story: the published one and its ticket are not
  edited. When the approval of its scope has a gap, what counts as one is in
  `../SKILL.md § Workflow`, step 2.
- **Not a defect:** a broken link in a published story, which is a warning, and a
  story that still cites `F3 / D8` when its line has the `Re-approved` pair.

## What to check

| Dimension | A finding when |
| --- | --- |
| Coverage | No acceptance proves an active criterion, a rule or an approved change; `Covers` cites what the story does not describe; a story cites something retired, or delivers something outside the scope |
| Consistency | Two stories, or a story and its source, disagree on a permission, a limit value, a state change, an exception, an operating restriction or a manual step; an approved pilot measurement that nothing observes |
| Testability | A new reader could not tell pass from fail, or would have to choose business behavior to build it |
| Context | A link of the batch is broken, or does not lead to the document of record of what it cites |
| Dependencies | One is missing, in a cycle, on itself, on dropped work, or not needed. Show the chain and what each prerequisite delivers. Two stories offered as parallel that are not: only with evidence |
| Size and duplicates | Two stories deliver the same result or contradict each other; one joins independent results so that neither can be delivered safely: say the consequence |

## What is not a defect

- A criterion split over several stories, or proved with other words.
- Concise acceptance; no template is required. No limit on length, criteria or
  files.
- A limit the approved scope sets on purpose, or a risk it accepts. A defect that
  a decision accepts for the batch is still a finding
  (`findings-format.md § Reviewing again`).
- A manual step the source confirms.
- An improvement the approved sources do not ask for: at most a warning. An
  excluded feature is never a missing story.
- Something outside the repository that cannot be verified: a warning.

## One finding per defect

Symptoms of the same defect are one finding that names every story and source
affected; an error of the script and what you read about the same problem are
also one. Two defects in one story are two findings. A finding needs a quote or
an ID from both sides, what was approved and what the story says; without them
it is not one.

## Owner

One skill per finding: the one that must act first.

| Cause | Owner |
| --- | --- |
| A settled criterion or rule left out, a wrong story, a bad link, a duplicate, a wrong dependency | `breakdown` |
| A requirement, criterion, rule or metric that is missing, lacks its value or contradicts another, including a cycle the sources themselves state | `define` |
| The limit of the MVP or the approval of its scope, including an included requirement that needs excluded work | `mvp` |
| The limit of a feature or its approval | `feature` |

When the source already settles the result there is no question for the user.
When it does not, the finding carries the smallest question that settles it,
the sources in conflict and the stories affected. Never choose an answer.

## Example

Illustrative; never copied into a product. `H5 AC1`: adding an available item
puts it in the cart. `H5 AC2`: adding an unavailable one leaves the cart as it
was and tells the customer. S7 cites both, and its acceptance only describes
successful additions.

P4 is met and the script reports nothing uncovered. The review records **one**
finding on S7 and `H5 AC2`: the failure result is missing, whoever builds it
would have to invent it, and the correction is one acceptance case. Owner:
`breakdown`; no question, because the source settles the result.

If S9, "See why an item cannot be added", proves that result, there is no gap:
the whole map counts, not one story.
