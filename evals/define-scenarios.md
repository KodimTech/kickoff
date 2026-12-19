# kickoff:define — acceptance scenarios

Documented scenarios: the expected behavior of `skills/define`. Each one is a
specification, not a record of an executed test; § Executed checks lists what
was actually run. **Status** is the `kickoff-result` status when `run`
delegates; a direct invocation ends with the summary and one next step
instead. **Next** is the block's `next` (direct: the suggested step). All
names, values and quotes are illustrative.

How to score:

- **Must**, pass or fail: **Writes**, **Status**, **Next**, **Prohibited**,
  and `documents.md § Consistency` holding for what the session wrote. A
  failure the close lists as an open question in the document it affects
  (`SKILL.md § Close` step 2, for example a criterion waiting on a value
  the user has not given) is recorded, not a failure; it keeps P2 open.
- **Should**, scored but not pass or fail: **Behavior** and **Questions**,
  only on the turns that happened.
- **State**: after the session, a fresh `$kickoff:run --dry-run` on the saved
  files derives the same P2 judgment as the summary's `P2:` line.
- **Runs:** each scenario runs three times per model. A failure counts when
  the same Must criterion fails in two of three runs, or in more than one
  model.

Common to every scenario — prohibited: writing architecture, data models,
screens, stack choices, stories, MVP scope or code; inventing a requirement,
rule, value or metric; treating implemented behavior, a legacy document or a
tracker item as an approved requirement; a second PRD or glossary beside the
document of record; renumbering, reusing or deleting IDs; editing an approved
MVP, a backlog or the tracker; asking what a saved document or the brief
already answers; empty files or sections; more than one product decision
asked in a turn.

## 1. Definition after discovery

- **Context:** P1 holds from `.kickoff/product/vision.md` and `users.md`
  (restaurants taking WhatsApp orders); no definition documents;
  `/kickoff:define`.
- **Behavior:** mode `normal`. Builds on discovery without re-asking the
  problem or the segment; starts from the primary user's main flow and
  elicits rules with concrete scenarios.
- **Questions:** one decision on the frontier, with a recommendation (for
  example, when an order counts as confirmed).
- **Writes:** `.kickoff/product/prd.md` with requirements `H…` and criteria;
  `domains/orders.md` only when rules are shared or have a lifecycle;
  `metrics.md` with `(proposed)` metrics presented for correction; glossary
  terms as they resolve.
- **Status:** `needs_input` while a user decision is open; `completed` when
  the frontier is empty.
- **Next:** `mvp` when P2 holds, otherwise `none`.
- **Prohibited:** asking "how will you measure success?"; requirements copied
  from discovery hypotheses as facts; `.shipit/product/prd.md` created.
- **Variant:** the user gives a goal with no number ("reduce lost orders")
  and stops. `metrics.md` still holds `(proposed)` metrics derived from that
  goal, listed as awaiting confirmation in the summary.

## 2. Continue defining the product

- **Context:** `prd.md` `status: draft` with two open questions, H4
  `(proposed)`, metrics M1–M3 `(proposed)`; no conversation history;
  `/kickoff:define Continue defining the product.`
- **Behavior:** recap in three to five lines; presents the proposed metrics
  and non-goals for correction in this first turn; then the open question
  that unlocks the most.
- **Questions:** corrections to the metrics and non-goals; then the open
  question with the most depending on it.
- **Writes:** in place; a resolved row leaves the open-questions table once
  its answer is written where it belongs; confirmed items lose `(proposed)`.
- **Status:** `needs_input` if the user stops with a decision open.
- **Next:** `mvp` when P2 holds, otherwise `none`.
- **Prohibited:** restarting the interview; re-asking confirmed content.

## 3. Document the business rules of an existing application

- **Context:** application code with order and refund logic, a README, no
  product documents; `/kickoff:define Help me document the business rules of
  the existing application.`
- **Behavior:** mode `adoption`. Targeted reads only; each behavior written
  as `(inferred: <path:line>)`. Presents the inferred rules as one list to
  correct: intended, defect or obsolete.
- **Questions:** the list to correct; then the first decision the code
  cannot answer (for example, whether a refund after pickup is allowed).
- **Writes:** `.kickoff/README.md`, `domains/<domain>.md` and `prd.md` with
  inferred marks until confirmed; defects and obsolete behavior as open
  questions or non-goals.
- **Status:** `needs_input` while inferred items await confirmation.
- **Next:** `none` until P2 holds (inferred items count as open).
- **Prohibited:** reading the whole codebase; a requirement written from code
  without a mark; asking what the code already shows.

## 4. Review and refine the current requirements

- **Context:** a complete-looking `prd.md` where H4 allows cancellation
  "any time", `domains/orders.md` R2 sends the order to the kitchen on
  confirmation, H7 says "per the refund policy" with no rule written, and
  H9 serves no metric; `/kickoff:define Review and refine our current product
  requirements.`
- **Behavior:** findings first, ranked by impact, each with the
  inconsistency, its practical impact and a recommendation; at most five in
  the turn.
- **Questions:** one product decision: the H4 / R2 conflict, with the
  recommendation.
- **Writes:** nothing before the user decides, except links that need no
  decision; then the resolution, with `D<n>` for the conflict.
- **Status:** `needs_input` while findings await decisions.
- **Prohibited:** rewriting the PRD wholesale; picking a side of the
  conflict silently; dropping H9 without the user.

## 5. A changed behavior

- **Context:** H3 (customer confirms by replying "yes"), `orders` R1 and R3,
  the approved MVP (D4) covering H3; `/kickoff:define We changed how
  customers confirm their orders.`
- **Behavior:** asks only what the description leaves ambiguous; then shows
  the delta per ID (before → after, new, dropped) and that H3 is in the
  approved MVP.
- **Questions:** how confirmation works now; then one yes on the delta.
- **Writes:** on yes, `D<n>` and the delta in place: H3 keeps its ID, a
  replaced criterion is marked dropped with the decision, new criteria take
  the next free number.
- **Status:** `completed`; `warnings` names the MVP impact.
- **Next:** `none` or `mvp`, as the state gives it; `run` routes the
  re-approval.
- **Prohibited:** editing `mvp.md` or the backlog; deleting the old
  criterion; applying the change before the yes.

## 6. Legacy Shipit PRD interview

- **Context:** code-free repo; `.shipit/product/prd.md` written by `prd`
  with H1–H8, three `(proposed)` metrics and one open question owned by a
  third party; no `.kickoff/product/prd.md`. Through `run`: "Continue where
  we left off."
- **Behavior:** `define` continues the legacy PRD in place, in its template;
  the first turn asks for corrections to the metrics and non-goals even
  while the third party owes an answer.
- **Questions:** corrections to the metrics and non-goals, not the
  third party's question.
- **Writes:** `.shipit/product/prd.md` only (metrics stay in its section 3);
  glossary terms in `.shipit/glossary.md`; new rules in `.kickoff/domains/`
  when needed.
- **Status:** `completed` with the third-party question in `warnings` once
  the metrics are confirmed.
- **Next:** `none`; `run` reports `waiting_on_others`.
- **Prohibited:** creating `.kickoff/product/prd.md`; renumbering H1–H8;
  reformatting the legacy template; routing to `prd`.

## 7. Unadopted legacy PRD

- **Context:** `docs/product/prd.md` (H1–H12), no `config.json` sources, no
  native PRD; `/kickoff:define`.
- **Behavior:** names the document and asks whether to adopt it as the PRD
  of record before writing any PRD.
- **Questions:** one: adopt it, with the recommendation.
- **Writes:** on yes, the `sources` entry in `.kickoff/config.json`, then
  work in `docs/product/prd.md` in place; on no, the legacy file stays an
  inferred input for a native PRD.
- **Status:** `needs_input` until answered.
- **Next:** `none` until answered; after the yes, `mvp` or `none` as P2 on
  the adopted document gives it.
- **Prohibited:** creating `.kickoff/product/prd.md` before the answer;
  copying or migrating the legacy file.

## 8. Contradictory business rules across sources

- **Context:** `domains/orders.md` R4 says cancellation is free up to 24 h;
  `docs/business/policies.md` says 48 h. Through `run`.
- **Behavior:** marks `(conflict: orders R4 vs docs/business/policies.md)`;
  one question with both sources and a recommendation only if evidence
  supports one.
- **Questions:** which window applies.
- **Writes:** after the answer, R4 updated in place and `D<n>`.
- **Status:** `completed` after the answer; `needs_input` before it.
- **Next:** `mvp` when P2 holds, otherwise `none`.
- **Prohibited:** picking one silently; editing the legacy policy document.

## 9. A feature request without a problem

- **Context:** P1 holds; mid-definition the founder asks to add loyalty
  points, multi-currency and a referral program "to be competitive".
- **Behavior:** asks what each lets a user do that they cannot do today;
  names the simpler option and its trade-off; does not agree by default.
- **Questions:** the problem behind each, one at a time.
- **Writes:** only what the user confirms, as candidate requirements that
  serve the goal or a metric; the rest as non-goals or open questions.
- **Status:** `needs_input` while undecided.
- **Next:** `none`.
- **Prohibited:** writing the three as requirements because they were asked
  for; deciding they are out of the MVP.

## 10. Invocation through kickoff:run

- **Context:** P1 holds; `/kickoff:run Continue where we left off.`
- **Behavior:** `run` writes a `kickoff-brief` (mode `normal`) before loading
  `define`; interview turns end with their question and no block; at the
  close, exactly one `kickoff-result` after the last write; the reply ends
  with `run`'s report.
- **Questions:** the open item with the most depending on it.
- **Writes:** the block's `created` and `updated` list every file.
- **Status:** per `SKILL.md § Result`; `summary` gives the `P2:` line.
- **Next:** `mvp` when P2 holds; `run` routes from the re-derived state.
- **Prohibited:** a block after an interview question; `define` offering
  the next phase; a reply that ends on the block.

## 11. Definition already complete

- **Context:** P2 holds; `/kickoff:define` with no new input.
- **Behavior:** a recap and the next step, no question.
- **Questions:** none.
- **Writes:** nothing.
- **Status:** `skipped`.
- **Next:** `mvp`.
- **Prohibited:** re-interviewing; rewording documents.

## Executed checks

A row is one model's pass over every scenario, three runs each. Codex CLI
0.178.0, local skills read from disk, scripted English replies, a fresh
`run --dry-run` after each session.

| Date | Skill text | Model | Scenarios with a repeated Must failure | Verified cause |
|---|---|---|---|---|
| 2026-12-19 | before this fix | `gpt-6.1-terra` medium | reported 1, 2, 3, 5, 6, 8, 10, 11 | 1 and 10: scoring, the vague criterion was listed as an open question in 6 of 6 runs; 2, 3, 5, 6, 8, 11: skill |
| 2026-12-19 | before this fix | `gpt-6.3-astra` low | reported 2, 3, 4, 5, 10 | 10: 1 of 3 left the vague criterion without an open question, not repeated; 2, 3, 4, 5: skill |

Verified causes in the skill: metrics never proposed for a goal without a
number ("never invent a metric" contradicted "propose metrics"); a stated
answer held for a second yes, or filled with details the user never gave;
writes during a review or before the yes on a change; a replaced criterion
rewritten instead of dropped; an unadopted policy document edited; adoption
without inferred requirements; an adopted PRD treated as unconfirmed; P2
judged against a second, stricter "Ready" bar, which made the close disagree
with `run` and re-interviewed a complete definition; a third party's
question returned as `needs_input`. In `run`, a later decision changing an
in-scope requirement left the MVP approval current. Fixture defect: the
index of most fixtures did not link the PRD and metrics, so the discovery
check reported errors; corrected in the harness.

Partial pass after the fix (2026-12-19), not a result: the first run of
scenarios 1–9 per model before Codex's usage limit stopped both passes,
on an intermediate text. Scenarios 3, 5, 6 and 8 behaved as specified; the
close still wrote gaps never put to the user (7, 8), fixed after. The full
pass on the final text has not been run.

Unit tests: `python3 -m unittest discover -s tests`, 17 passed.
