# Scoping guide

How mvp decides what ships first. The stance is
`../../../references/senior-pm.md`; what can be looked up is never asked
(`../../../references/grilling.md § Facts are yours, decisions are theirs`).
Requirements are candidates from the PRD of record: mvp orders them, it never
adds, rewrites or removes one.

## Propose first

Recommend the smallest coherent release in the first turn and save it as a
draft. Answer these from the documents; use the founder's words:

1. **Segment and situation.** Which customer, in which situation, first.
2. **Outcome.** What that customer must reach from beginning to end, and who
   else must act (a merchant, an operator) for the outcome to be real.
3. **Main uncertainty.** The one assumption this release can test, and the
   evidence that would change the founder's decision.
4. **Removal test.** For each candidate: what breaks if it is removed? Keep
   what delivers the outcome, tests the assumption, measures the result or
   satisfies a binding constraint. Everything else is `Next` or `Later`.
5. **Defer, simplify or do by hand.** Prefer deferring a whole requirement;
   simplify only inside what its criteria already allow.

Present the recommendation, the trade-off and what the release can and cannot
validate. Never hand the founder a list to classify.

## Ask

- Ask only when the answer could change the recommendation, one question per
  turn, in the `grilling.md § Questions` format: a default, the alternative and
  its consequence. "Yes" accepts the default.
- Never re-ask what the PRD, the brief, a saved draft or an accepted decision
  already answers.
- The approval request (`SKILL.md § Approval`) is the last question of the
  interview; do not ask it while a scoping question is still open.
- Use constraints only as the founder supplies them (budget, capacity,
  deadline). No estimates, revenue, effort scores or dates of your own.

## Whole requirements

P3 and P4 trace by requirement ID, so a requirement is wholly in or wholly out.
Offer those two first. If the founder wants a part of one, stop: the boundary
needs stable IDs, which only `define` can give. Close `blocked` with `next:
define`, name the requirement and the criteria on each side of the line. Never
drop a criterion without saying so.

## Manual work in the pilot

A manual step can stand in for a deferred capability only when it keeps the
experiment valid. Ask for what the PRD does not say: who operates it, how much
work it is, what happens when it fails, and which assumption the manual step
leaves untested. A material change to operations needs the founder's
confirmation. If the hypothesis is that the process runs without staff
intervention, a manual step invalidates the test: keep the capability in or say
the release cannot validate that hypothesis.

## Safeguards and dependencies

- Never remove a safeguard, a critical exception, a permission or a recovery
  path only to shrink the release.
- A dependency of an `In` requirement is `In` too, or has a manual alternative
  the founder confirmed.
- A dependency the PRD never states, or a metric that must change, is a gap:
  explain it and return it to `define`. Do not invent it. Returning it closes
  the session `blocked` with `next: define` and no question; a draft stays
  saved with the gap under `Open decisions`. A missing capability the founder
  can cover by hand is asked instead (§ Manual work in the pilot); something a
  criterion names and no document defines is always `define`'s.
- The success measure is a confirmed metric of record that this release can
  observe in its window. If it cannot, offer: add the requirement that makes it
  observable, a counting method the founder confirms, or `define` changing the
  metric. No approval request until resolved.

## A cheaper experiment

When a cheaper test could settle the main uncertainty first, say so and let the
founder choose. Record it under `Validates` as an experiment apart from the
release scope.

## Redirects

| Signal | Do |
| --- | --- |
| "Everything is needed for launch" | Disagree once with the removal test and its result; then record their decision. If every candidate is necessary, say so and describe the release boundary. |
| Two segments with incompatible first journeys | Recommend one with a default, the alternative and the consequence; the other segment's requirements are `Next` or `Later`. |
| A change to a requirement, rule or metric | `define`'s; name it and return it. |
| Wants stories, tickets or a publication | `breakdown` and `publish`; scope approval authorizes neither. |
| Asks for architecture, estimates, dates or code | Out of scope; say so. |
| "Do whatever you think" | A general preference is not approval; present the exact scope and ask. |

## Example

Illustrative only; never copy its policies into a product. A founder wants to
test whether customers can order through WhatsApp and merchants confirm. The
PRD allows manual confirmation and payment at pickup.

> I would include catalog lookup (H1), order submission (H2) and merchant
> confirmation (H3), with payment at pickup for the pilot. This tests whether
> customers complete an order by chat; it leaves willingness to prepay
> untested. If prepayment is the main uncertainty I would change the scope.
> Which outcome should this pilot establish?

If the founder already answered, present the recommendation directly. If the
hypothesis were that the merchant runs the process with no staff intervention,
manual confirmation would invalidate it.
