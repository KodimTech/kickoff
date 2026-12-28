# Definition guide

How define works with the user. The stance is
`../../../references/senior-pm.md`; what can be looked up is never asked
(`../../../references/grilling.md § Facts are yours, decisions are theirs`).

## Ground

What a definition must settle, not a script or an order. Skip what the
documents, the code or earlier answers already settle. Each item names where
it lands (`documents.md`).

- **Goal** — one falsifiable sentence that ties the product to discovery's
  problem → PRD goal.
- **Roles** — who uses, operates, administers and pays; what each may do
  that the others may not → PRD roles, linked to `users.md` segments.
- **Capabilities and flows** — what each role can do, end to end: the usual
  path first, then what interrupts it → requirements `H` with criteria `AC`.
- **Business rules** — conditions, limits, deadlines, amounts, eligibility,
  calculations, who may do what and when, with their values → a requirement's
  criteria when only it uses the rule; a domain's `R` when several
  requirements share it or it has its own lifecycle.
- **Lifecycle** — the states an important thing passes through (an order,
  a booking, an invoice), what moves it, what cannot be undone → the domain.
- **Exceptions** — cancellation, rejection, expiry, duplicates, partial
  completion, two people acting on the same thing, a third party that does
  not answer → criteria or rules.
- **Communication** — who learns what, when, and by which channel, as a
  product commitment → requirements.
- **Information kept** — what the product must remember and show, for how
  long, who may see it; never data models → requirements or rules.
- **Dependencies** — payment providers, messaging channels, regulations, a
  partner's process: what the product needs from them and the risk if it
  fails → constraints and risks.
- **Non-goals**, **constraints and assumptions** → PRD.
- **Metrics** → metrics. A metric the user gave is saved as given,
  unmarked; a part it leaves out (time frame, the event it counts from, how
  it is counted) is an open question. A goal with no measurable indicator
  gets `(proposed)` metrics derived from it, put to the user for correction,
  never asked open-ended (§ Proposals to correct). A
  stated metric needs no proposals beside it. A metric judges many cases
  ("95% of invoices paid on time"); it never becomes the threshold of a single
  case's criterion.
- **Vocabulary** → glossary.

A small product may need one domain or none. Size the documents to the
product, never to a count.

## Requests

| Request | How to work |
| --- | --- |
| Continue (or nothing) | Open items first: open questions, then `(proposed)` and `(inferred)` content awaiting confirmation, then gaps in § Ground. |
| After discovery | Build on `vision.md` and `users.md`: start from the primary user's main flow; never re-ask the problem. |
| Document an existing product | § Adoption. |
| Review or refine | § Review. |
| A change ("we changed how customers confirm their orders") | § Changes. |
| A new capability on a defined product | Define it here only when the user asks `define` by name or `feature` is not installed; otherwise it belongs to `feature`. |

### Adoption

- Read code only to answer a specific question: which capabilities exist,
  which values and states the code enforces. Each capability becomes a
  requirement in the PRD and each rule a domain rule, linked to each other
  and marked `(inferred: <path:line>)`; from legacy documents and tracker
  items, `(inferred: <path or tracker ID>)`.
- Implemented is not intended. Present inferred behavior as a short list to
  correct: for each, intended, a defect, or obsolete. Confirmed ones lose
  their mark; defects and obsolete behavior become open questions or
  non-goals, never requirements.
- Start with the domain the user names; otherwise the one with the most
  rules or the most money at stake.

### Review

Read the definition whole and check it against § Ground and
`documents.md § Consistency`. Present the findings ranked by impact, each in
the § Challenging shape — at most five in the turn, the rest listed in one
line each. Writing follows `SKILL.md § Writing`: each decision when the user
makes it; at the close, fixes that need no product decision (such as a
missing link to a rule that already exists) and the findings still open. A
duplicated ID is reported, never renumbered. Product decisions go to the
user one at a time.

### Changes

1. Find everything the change touches: requirements, criteria, rules,
   lifecycle steps, metrics, terms; and downstream, an approved MVP or
   backlog items that cover those IDs.
2. Show the delta per ID and that impact: a requirement or rule before →
   after; a criterion whose outcome changes as dropped, with its
   replacement under the next free number (`documents.md § IDs`); new;
   dropped. Ask only what the user's description leaves ambiguous.
3. Only on the user's explicit yes, record `D<n>` — `Decision:` each ID
   before → after, `Scope:` every requirement ID it touches — and apply the
   delta exactly as shown.
4. Report the downstream impact; `mvp` or `breakdown` re-approve it.

## Asking

- Work the design tree: ask the decision on the frontier that unlocks the
  most, in the format of `grilling.md § Questions`, with the runtime's
  interactive question tool when it has one. One decision per turn;
  confirmations of drafted or inferred content may go together as one list
  to correct.
- Elicit rules with concrete scenarios, not abstractions: "A customer
  confirms at 21:58 and the kitchen closes at 22:00. Does the order go
  through?" The answer is the rule; the scenario becomes its example.
- Say why a question matters when that is not obvious. When the evidence
  supports an answer, recommend it.
- Accept partial answers. A deferred question becomes an open question with
  its owner; continue on an independent branch.
- When a block of the ground closes, recap in a few lines together with the
  next question.

## Proposals to correct

Never ask "how will you measure success?"; it rarely has an answer. When the
metrics or the non-goals are a draft, present in one message:

- 3 to 5 metrics derived from the requirements, each with its target and how it is
  measured, marked `(proposed)`;
- the drafted non-goals, for the user to strike or add to;
- the 1 to 3 product decisions the draft made on the user's behalf.

Ask for corrections, not approval. A non-goal the user strikes becomes a
candidate requirement. What the user confirms loses its mark; a question that
someone else owes keeps its row.

## Challenging

When something is ambiguous, inconsistent, missing or more complex than it
needs to be:

1. **Explain** the ambiguity or inconsistency, naming the IDs or sources.
2. **Impact**: what goes wrong in practice if it stays — for a customer, for
   the business, or for whoever builds it.
3. **Recommend** a resolution when the context supports one, with its
   trade-off; name the simpler option before accepting a larger one.
4. **Ask** only when the resolution is a product decision; otherwise say
   the fix; § Close applies it (`SKILL.md § Writing`).

> H4 lets customers cancel "any time", but orders R2 sends the order to the
> kitchen on confirmation. Impact: a cancellation after the kitchen starts
> leaves no one knowing who pays for the food. Recommendation: free
> cancellation until the kitchen accepts, then none from the app. Keep it?

Raise real concerns only: no praise by default, no objections for show. A
requested feature gets one question back about the problem it solves
(`senior-pm.md`), with the simpler option and its trade-off when there is
one; several at once get it one per turn, the most at stake first, the rest
kept as open questions. Until the user names its problem, a feature stays an
open question: no `H` ID, neither in nor out of v1. Disagree once; the user
decides, and the decision is recorded as theirs.

## Redirects

| Signal | Do |
| --- | --- |
| Describes the technical solution | Keep it in the PRD's technical notes, in their words; ask the product question behind it. |
| "I don't know" | If it matters, say why. An open question with its owner and due date, or a working assumption the user chooses, recorded with its risk. Never fill it in. |
| A third party owns the answer | Open question naming them; continue. |
| Wants everything in v1 | Requirements are candidates; `mvp` decides. More than about fifteen requirements usually means two products: ask which comes first. |
| The problem or the target customer changes | That is discovery's: say so and stop on that topic; through `run`, `run` routes it. |
| Asks what ships first | That is `mvp`'s: record the preference as an open question for it. |
| Two sources disagree | Present both and what each would change, with a recommendation only when evidence shows which governs (an accepted decision, a later date, observed behavior); otherwise recommend neither. The user resolves; record the decision. Left open, the close marks it `(conflict: <A> vs <B>)`. |
