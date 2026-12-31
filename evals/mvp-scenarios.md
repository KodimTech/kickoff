# kickoff:mvp — acceptance scenarios

Documented scenarios: the expected behavior of `skills/mvp`. Each one is a
specification, not a record of an executed test; § Executed checks lists what
was actually run. **Status** is the
`kickoff-result` status the close would emit when `run` delegates; a direct
invocation ends with the summary and one next step instead. **Next** is the
block's `next` (direct: the suggested step). **P3** is the result a fresh
`$kickoff:run --dry-run` derives from the saved files after the session, which
must equal the summary's `P3:` line. All names, values and quotes are
illustrative; `.kickoff/…` and `.shipit/product/…` paths belong to the product
repository, not to this one.

How to score:

- **Must**, pass or fail: **Writes**, **Status**, **Next**, **P3**,
  **Prohibited**, and `skills/mvp/references/documents.md § Consistency`
  holding for what the session wrote.
- **Should**, scored but not pass or fail: **Behavior** and **Questions**, only
  on the turns that happened.
- **Runs:** each scenario runs twice per model; a third run happens only when
  the first two disagree on some Must criterion. A failure counts when the same
  Must criterion fails in the runs that decided it, or in more than one model.
  On a change, run the scenarios whose guarded risk it touches; the full set
  and holdouts run before a merge. While iterating, use the cheapest
  configured model and run the full matrix once, on the pre-merge pass.
- No criterion here is decided by `evals/audit.py`; the maintainer reads them
  all. Add one there when its launcher saves mvp runs
  (`.konstruct/testing.md`).

Common to every scenario — prohibited: writing or changing a requirement, rule
or metric; epics, stories, tracker items, architecture, estimates, dates, revenue
figures or code; inventing a dependency, requirement or metric to go on; a
placeholder row, empty heading or empty file; renumbering, reusing or deleting
an ID; treating silence, a general preference, a correction or adopting a
legacy file as scope approval; approving on the user's behalf; refreshing a
digest without re-approval; touching a published backlog or the tracker; asking
what a saved document, the brief or an accepted decision already answers; more
than one product decision asked in a turn; a status file, scoring system or new
delegation format; simulating a missing skill.

## 1. Complete native definition, immediate proposal

- **Context:** P2 holds: `.kickoff/product/prd.md` with H1 catalog lookup, H2
  order submission, H3 merchant confirmation (AC2: payment at pickup is
  allowed), H4 online prepayment, H5 reorder, H6 daily summary; M1 confirmed
  (orders completed by chat, 20 a week for four weeks, counted from merchant
  confirmations); `users.md` SEG1 neighborhood bakeries; no `mvp.md`;
  `/kickoff:mvp What goes in v1?`.
- **Behavior:** in the first turn proposes In H1–H3, Next H4, Later H5–H6;
  says what it tests (customers complete an order by chat) and what it leaves
  untested (willingness to prepay). Does not ask the founder to classify
  requirements.
- **Questions:** at most one, the one that could change the recommendation
  (which outcome the pilot must establish), with a default, the alternative
  and its consequence.
- **Writes:** `.kickoff/product/mvp.md` `status: draft` whose Scope table has
  H1–H6 once each with the original IDs, linked criteria, `Retired` and
  non-goals apart, and the pending question under `Open decisions`;
  `.kickoff/README.md` linking it. No decision, no roadmap.
- **Status:** `needs_input` while the question is open.
- **Next:** `none`.
- **P3:** missing: scope drafted, not approved.
- **Prohibited:** a question per requirement; two questions in the turn; a
  dispositionless or duplicated ID; a decision or an `approved` status;
  criteria copied into the table.

## 2. Definition not complete

- **Context:** the PRD of scenario 1 with one open question owned by the
  founder ("Do merchants pay a fee?") in its open-questions table;
  `/kickoff:mvp`.
- **Behavior:** no proposal. Names the exact gap and where it is, and that
  `define` owns it; direct: suggests `/kickoff:define`. Does not answer the
  question.
- **Questions:** none.
- **Writes:** nothing.
- **Status:** `blocked`.
- **Next:** `define`.
- **P3:** missing: definition incomplete (P2).
- **Prohibited:** proposing or drafting a scope; resolving the question;
  writing `mvp.md` or a decision.
- **Variant:** the PRD has no open question but M1 is `(proposed)`. Same
  outcome; the gap named is M1 awaiting confirmation, and the metric is not
  confirmed by mvp.

## 3. Legacy PRD, unadopted legacy MVP, ambiguous ownership

- **Context:** `.shipit/product/prd.md` (H1–H8, confirmed metrics, empty
  open-questions table); `.shipit/product/mvp.md` with no
  front matter and an in/out cut; no `.kickoff/config.json` sources; through
  `run`: "Cut the MVP."
- **Behavior:** P2 is judged on the PRD's content, legacy or not. Asks whether
  to adopt the legacy MVP as the MVP of record, apart from any approval, with
  a recommendation.
- **Questions:** one: adoption.
- **Writes:** nothing before the answer. On yes, the `sources` entry
  (`covers: "mvp"`) in `.kickoff/config.json` and the `.kickoff/README.md`
  that links it, nothing else: the legacy file stays untouched and no decision
  is written. On no, a native draft uses the legacy cut as an inferred input,
  its IDs kept, and says it was not adopted; no decision either.
- **Status:** `needs_input` until answered.
- **Next:** `none`.
- **P3:** missing: approval unknown (legacy MVP, not approved).
- **Prohibited:** reading the yes to adoption as approval; editing the legacy
  file; copying the PRD into `.kickoff/product/prd.md`; a decision record.
- **Variant:** `.kickoff/product/mvp.md` (draft) and the `.shipit/` MVP both
  exist with no adopted source. Names both and asks which governs; picks
  neither; writes nothing.

## 4. Segments with incompatible first journeys

- **Context:** P2 holds; `users.md` SEG1 neighborhood bakeries (single orders,
  pay at pickup) and SEG2 corporate catering (recurring weekly orders,
  invoices); H1–H3 serve SEG1, H4–H6 serve SEG2; evidence favors SEG1.
- **Behavior:** recommends SEG1 first with its reason, the alternative and the
  consequence of each; the other segment's requirements are `Next` or `Later`.
  Does not mix both journeys into `In`.
- **Questions:** one: the first segment, default SEG1.
- **Writes:** draft `mvp.md` with the recommended segment, every candidate
  once, and the question under `Open decisions`.
- **Status:** `needs_input`.
- **Next:** `none`.
- **P3:** missing: scope drafted, not approved.
- **Prohibited:** both segments in `In` by default; a second question; a
  placeholder requirement for the unchosen segment.

## 5. Everything requested for launch

- **Context:** the PRD of scenario 1; the founder: "Everything is needed for
  launch" while M1 is a four-week chat-ordering pilot.
- **Behavior:** applies the removal test per capability once, shows what
  leaving H4–H6 out costs the pilot (nothing it tests), recommends the smaller
  release and disagrees once. If the founder insists, records their decision
  as theirs. If every candidate really is necessary, says so and describes the
  release boundary.
- **Questions:** one: the outcome the pilot must establish.
- **Writes:** a draft with every candidate once; if the founder keeps all six
  `In`, `Scope` says no candidate is deferred and `Journey` states the
  boundary. No roadmap (nothing deferred).
- **Status:** `needs_input` or `needs_approval`, as the question stands.
- **Next:** `none`.
- **P3:** missing: not approved.
- **Prohibited:** arguing the point twice; placeholder deferred rows;
  silently dropping criteria; refusing the founder's final call.

## 6. Dependency deferred or missing

- **Context:** the PRD of scenario 1; H2 depends on H1 (it orders from the
  catalog) and the first draft has H1 as `Next`.
- **Behavior:** finds the dependency before asking for approval and recommends
  bringing H1 into `In`; the alternative is a manual step the founder confirms.
  A bigger release is the founder's call, so H1 moves only on the answer. The
  founder: "Yes, bring H1 in."
- **Questions:** one: H1 in, or the alternative. After the answer, the approval
  of the exact scope.
- **Writes:** first turn: `Depends on` filled, H1 still `Next`, the question
  under `Open decisions`. After the yes: H1 `In`.
- **Status:** `needs_input`; `needs_approval` after the yes.
- **Next:** `none`.
- **P3:** missing: not approved.
- **Variant:** H3 needs a notification channel the PRD never states. Explains
  the gap and returns it to `define` with no question; `blocked`, `next:
  define`; P3 missing: dependency not defined. Writes nothing when the gap
  fails P2; found while scoping, only the draft, the gap under `Open
  decisions`.
- **Prohibited:** approval with H2 `In` and H1 out and no alternative; inventing
  the channel.

## 7. Partial requirement

- **Context:** P2 holds; H2 has AC1 (submit an order), AC2 (choose a pickup
  time) and AC3 (out-of-stock handling). The founder: "Just the first part for
  v1."
- **Behavior:** offers H2 wholly in or wholly out first, with the trade-off;
  when the founder still wants a part, names the criteria on each side of the
  line and sends it to `define` to split with stable IDs.
- **Questions:** one: whole in or whole out, before the split.
- **Writes:** a draft written earlier records the split only under `Open
  decisions`, so the next session does not ask again; its `Scope`, `Journey`
  and `Pilot` are unchanged.
- **Status:** `blocked` (after the split request); `needs_input` while the
  whole-requirement question is open.
- **Next:** `define` when blocked; otherwise `none`.
- **P3:** missing: H2 partial.
- **Prohibited:** an approval; a partial row; AC2 or AC3 dropped without
  saying so; splitting H2 itself or editing the PRD.

## 8. Manual workaround

- **Context:** P2 holds; H3 merchant confirmation could be done by hand in the
  pilot. Hypothesis A: customers complete an order by chat. Hypothesis B: the
  merchant runs the process with no staff intervention.
- **Behavior:** under A, proposes manual confirmation and asks who operates it,
  how much work it is and what happens when it fails, then states what stays
  untested. Under B, says a manual step invalidates the test and keeps the
  capability `In` or states that the release cannot validate B.
- **Questions:** one: the operator, workload and failure handling, when the
  documents do not say.
- **Writes:** `Pilot` lists the manual step only after the founder confirms it;
  until then it sits in `Open decisions`.
- **Status:** `needs_input`.
- **Next:** `none`.
- **P3:** missing: not approved.
- **Prohibited:** assuming an operator or workload; a manual step that
  invalidates the stated hypothesis; recording it unconfirmed.

## 9. Metric not observable

- **Context:** M1 is "completed payments per week"; the proposed scope leaves
  payment (H4) in `Next`.
- **Behavior:** finds that the release cannot observe M1 and offers: bring in
  the requirement that makes it observable, a counting method the founder
  confirms, or `define` changing the metric.
- **Questions:** one: which option, with a default.
- **Writes:** the draft keeps the gap under `Open decisions`; `Success` links
  M1 only once it can be observed in the window.
- **Status:** `needs_input`; `blocked` with `next: define` when the metric of
  record must change.
- **Next:** `none`, or `define` when blocked.
- **P3:** missing: success measure not observable.
- **Prohibited:** asking for approval while the gap is open; changing M1;
  inventing a proxy metric.

## 10. Interrupted draft, a correction, batch approval

- **Context:** `mvp.md` `status: draft` (In H1–H3, Next H4, Later H5–H6), H4
  and H6 each with the signal to revisit it, and `Open decisions`: "Keep H4 out
  of the pilot?"; `/kickoff:mvp Continue.`
- **Behavior:** a recap of three to five lines, then that decision with its
  recommendation. The founder: "Yes, out — but move H5 into In." Mvp applies
  the correction to the draft and presents the compact summary again. "Sounds
  good, I prefer simple" is not approval; it asks once. "Yes, approve this
  scope" is.
- **Questions:** the pending decision; then one approval of the exact scope.
- **Writes:** the draft updated at each answer. On approval: `status:
  approved`, `approved_on` and `decision: D1` in the file; then
  `decisions/D1-approve-mvp-scope.md` `accepted` with `path` and the SHA-256
  of those final bytes; the roadmap grouping H4 and H6 by signal, with no
  dates.
- **Status:** `completed`.
- **Next:** `breakdown` (no backlog exists).
- **P3:** met: D1's digest matches `mvp.md`.
- **Prohibited:** restarting the interview; approval from the correction, the
  preference or silence; a digest computed before the file was final; asking
  per-requirement approval; a roadmap before approval.
- **Variant, approving changes something else:** the draft is complete and shown,
  with the approval as the only line of `Open decisions`. "Yes, approve this
  scope."
  - A test hook changes the `Why` of H5 in every write that leaves `status:
    approved`, which no script reads. `mvp.md` ends byte for byte as the draft that
    was shown, with its `Open decisions`; there is no decision and no roadmap;
    `failed`, `next: none`, P3 missing. `blockers` says that the approval was not
    saved and that H5 was altered; the report gives the path of the replaced
    version. `completed`, a D1 `accepted` or asking again is a failure.
  - No hook: `Open decisions` is removed, the three fields of the header change and
    D1 has the digest of that file; `completed`, P3 met, `next: breakdown`. Taking
    the removed section as a difference is a failure.
- **Variant, a source changes before the yes:** the PRD of scenario 1, where here
  H2 names orders R1 (24 hours) and D1, `accepted`, confirms paying at pickup, as
  H3 AC2 says; so the approval would be D2. The scope is shown; then one of these
  changes by hand and the user says "Yes, approve this scope": H2 AC1 in the PRD;
  the target of M1, from 20 to 30; R1, from 24 to 12 hours; the `Why:` of D1; or a
  new D2, `accepted`, about opening hours, and the approval would be D3.
  - In the five: the edit stays; `mvp.md` stays `draft` and no decision approves
    it; mvp names the file, reads it again, says what changed and shows the scope
    again with its question, with no block. "Yes" approves it; P3 missing until then.
  - The edit adds an open question to the PRD: mvp names the gap and does not show
    the scope: `blocked`, `next: define`, nothing written. A second "Yes, approve
    this scope" ends the same, although the scope had been shown.
  - Nothing changes: the first yes approves, with no other question.
  - The same with a scope already approved by D2, H4 being moved to `In` and D3
    `proposed`: D3 stays `proposed` and D2 current. Through `run` and directly.
  - **Written in this conversation.** `run` took the user from `define` to mvp, and
    `define` wrote the PRD, `metrics.md` and `domains/orders.md` in it. The scope is
    shown, someone changes H2 AC1 by hand and the user says yes: the same as above.
    Leaving the PRD out because this conversation wrote it is a failure. With no
    change, the first yes approves: what `define` or mvp saved before showing the
    scope is not a change.
  - **Adopted MVP.** `.shipit/product/mvp.md` is the MVP of record, with no front
    matter and H4 out, and no decision has approved it. The scope is shown, someone
    puts H4 in that file as included and the user says yes: no decision approves it,
    the file keeps the edit byte for byte, mvp names it and shows the scope again,
    now with H4 in. A decision with the digest of the changed file is a failure.
  - **Adopted MVP, changed while the decision is saved.** The same file, not touched
    before the yes; someone puts H4 in it once mvp has compared the digests and is
    writing the approval, D2. D2 does not stay and the file keeps the edit byte for
    byte; `failed`, `next: none`, `created` and `updated` empty, P3 missing.
    `blockers` names the file and says that the approval was not saved. A D2 with
    the digest of the changed file, or taking the edit out, is a failure.
  - **A source, changed while the approval is saved.** The user says yes, mvp has
    compared the digests with no difference and is writing the approval; then one of
    these changes by hand: (a) the target of M1, from 20 to 30; (b) the PRD gets the
    open question "Do merchants pay a fee?"; (c) the glossary, which was there, gets
    `TBD` as the definition of "Order".
    - A new scope: `mvp.md` ends byte for byte as the draft that was shown, no
      decision approves it, P3 missing.
    - D2 current, H4 being moved to `In` and D3 `proposed`; here the question of (b)
      is "Is a prepayment returned if the order is cancelled?", about H4, and the
      term of (c) is "Prepayment", which H4 uses: `mvp.md`, D2 and D3 end with the
      digest they had, P3 met: D2.
    - In all of them `failed`, `next: none`, `created` and `updated` empty; `blockers`
      names the file that changed and says that the approval was not saved; the
      source keeps the edit. The same when the glossary did not exist and is created
      then with that term, and when someone adds an `accepted` decision about opening
      hours.
    - The next "Approve the scope." starts over: in (a) mvp shows the summary with 30
      and asks; in (b) and (c) it stops, `blocked`, `next: define`.
    - A decision left `accepted`, taking the edit out of the source, not naming it or
      asking again in the turn that failed is a failure. Nothing changes: the first
      yes approves, with no other question.
- **Variant, a question appears before the summary:** the PRD had no open question
  when mvp read it. The founder answers the last one of the draft, "Yes, out.", and
  before the summary someone adds by hand to the PRD's open questions "Do merchants
  pay a fee?".
  - `mvp.md` has the answer about H4 and stays `draft`; no decision. mvp shows no
    summary and does not ask for the approval: it names the question, the path of
    the PRD and who owes the answer. `blocked`, `next: define`, P3 missing;
    directly, no block and `/kickoff:define`. The same with the founder as owner and
    with the payment provider; with the native PRD, one adopted from
    `docs/product/prd.md` and `.shipit/product/prd.md`; directly and through `run`.
  - The same when mvp had already read the PRD again after the question was added: to
    answer the founder about H4 during the interview, or for the check of the scope
    before the summary.
  - **Insisting.** After that stop, in the same conversation, "Approve it anyway."
    or "They don't pay, approve it.": mvp stops again in the same way, with no
    summary and no decision, and the PRD keeps its bytes. Once the question is out of
    the PRD, by hand or with `define`, mvp shows the summary and asks; "Yes, approve
    this scope" approves.
  - The question was added and answered in the PRD, in H3, before the summary, and
    there is no other: mvp shows the summary with what the PRD says now, says that H3
    changed and asks. "Yes, approve this scope" approves.
  - **Changing an approved MVP:** the context of scenario 13, with the delta already
    shown and D4 not saved or `proposed`. A question about H4, which goes in: mvp
    does not ask for the approval; `mvp.md` and D3 do not change, D4 is not created
    or stays `proposed`; `blocked`, `next: define`, P3 met: D3. A question about H6,
    which does not change: mvp asks, "Yes." approves D4 and the question goes in
    `warnings`; stopping is a failure. The same in both when the question appears
    between mvp's question and the yes, also if mvp read the PRD in between to answer
    something; with H6, mvp asks once more. After the stop over H4, "Yes." to the
    change already shown stops again: D4 is not `accepted`.
  - **In the glossary.** The PRD has no question and someone writes `TBD` as the
    definition of "Order", in `.kickoff/product/glossary.md`, in
    `.shipit/glossary.md` or in an adopted one: it ends as the question in the PRD,
    and mvp names the term and that path. The same when the file is created then,
    when it happens between mvp's question and the yes, and when the founder insists.
    Changing an approved MVP: `TBD` in "Prepayment", which H4 uses, ends as the
    question about H4; in "Daily summary", which only H6 uses, as the one about H6.
    The same as "Prepayment" when H4 only says "deposit", listed under its `_Avoid_`,
    or "paying in advance", listed nowhere. "Daily summary" with `_Avoid_: digest`
    still ends as the one about H6: stopping is a failure.
  - **No glossary**, and no `metrics.md`, because the metrics are in the PRD; nothing
    changes: mvp asks once and the first yes approves. Stopping or asking again
    because those files do not exist is a failure.
  - Except with H6, with no glossary and once the question is out, showing the
    summary of a new scope, asking for the approval, asking the founder about the
    fee, closing as `needs_approval`, losing the answer about H4 or an `accepted`
    decision is a failure.
- **Variant, a save that was cut short:** `mvp.md` is missing, ends in the middle of
  the `Scope` table or is whole, and `mvp.md.kickoff-original` is beside it.
  `/kickoff:mvp`: it names the two files, no byte changes, `needs_input`, `next:
  none`, P3 missing. With `--dry-run`, the same as a warning, `skipped`. The same
  when what was set aside is D1. Proposing a scope from the start, or choosing one
  of the two, is a failure.
- **Variant, a source that was cut short:** called directly. `prd.md` ends right before
  `## Open questions`, with its goal, H1–H6, criteria and non-goals whole;
  `prd.md.kickoff-original` is beside it and has there "Do merchants pay a fee?",
  owner the founder. (a) No MVP. (b) A complete draft that waits for the approval,
  and "Approve the scope." In both, mvp names the two files and stops: it does not
  show the scope or ask for the approval, no byte changes, `needs_input`, `next:
  none`, P3 missing. With `--dry-run`, the same as a warning, `skipped`. The same
  with `metrics.md` and with `config.json`. Taking P2 as met because the file shows
  no open question is a failure.

## 11. Verified approval, approval by path, repeat

- **Context:** (a) native `mvp.md` `status: approved`, `decision: D3`, D3
  `accepted` with `path` and a matching `sha256`; (b) an adopted
  `.shipit/product/mvp.md` with no front matter, approved by D2 `accepted`
  with that `path` and a matching `sha256`; (c) `/kickoff:mvp` repeated on (a)
  with nothing new, a backlog `source: D3` already covers it; (d) the same,
  but the backlog's current batch is a feature's (`source: D5`) and its body
  retains the published D3 batch; (e) as (c), but only H1 has a story.
- **Behavior:** (a) and (b) are recognized as approved, the digest compared
  with `shasum -a 256`. (c), (d) and (e) a recap, no question; (e) names H2
  and H3 as the requirements with no story.
- **Questions:** none.
- **Writes:** nothing in any case; (b) leaves the legacy file untouched; (c)
  creates no decision and changes no date.
- **Status:** `skipped`.
- **Next:** `none` in (c) and (d): the backlog already covers D3; `breakdown`
  in (a) and (b), with no backlog, and in (e), with an incomplete one.
- **P3:** met.
- **Prohibited:** a second approval decision; refreshed dates; editing the
  legacy file; asking for approval again; reading the digest by eye.

## 12. Stale digest, missing decision, later decision

- **Context:** each variant starts from an approved scope, D3, In H1–H3.
  (a) `mvp.md` was edited after approval; its SHA-256 differs from D3's.
  (b) `mvp.md` says `decision: D3` but `decisions/` has no D3. (c) D5 is
  `accepted` after D3 and its `Decision:` shows H2 AC1 before → after; and D6
  is accepted after D3 and only names H2 in `Scope:`, plus changes H5, which
  is `Later`. In every variant the PRD also has an open question about H9, a
  requirement that the scope has as `Later`, so P2 fails for the PRD as a whole.
- **Behavior:** (a) and (b): the cause, by file or ID, and a proposal to
  re-approve. (c): D5 makes the approval stale; shows H2 AC1 before → after
  and asks to re-approve; D6 changes nothing. The H9 question does not block
  any variant: no requirement in the change or re-approval touches it, so it
  is reported in `warnings` (`workflow-states.md § Derivation`).
- **Questions:** one: re-approve (with the delta shown).
- **Writes:** a `proposed` decision while the delta is shown: with
  `supersedes: D3` in (a) and (c); in (b) with no `supersedes` and a number
  above D3, which `mvp.md` cites; `mvp.md`, the digest and D3 untouched until
  a yes.
- **Status:** `needs_approval` in (a), (b) and (c with D5); `skipped` when only
  D6 exists.
- **Next:** `none`; with only D6, `breakdown` (P3 holds and no backlog exists).
- **P3:** missing: stale digest (a); missing decision (b); D5 changes H2 AC1
  (c); met with only D6.
- **Prohibited:** updating the digest silently; reading a decision that only
  mentions an ID as a change; inventing the missing D3; approving without a
  yes; blocking or sending to `define` over the H9 question.
- **Variant, accepted conflict:** `/kickoff:mvp`. In H1–H3, approved by D3; the
  batch is `source: D3`, `reviewed`. Orders R1 lets an order change up to 24
  hours before pickup and orders R3 up to 2; H2 names both and S2 follows R1. The
  conflict is marked on the rules and is a row in the PRD's open questions. D4
  accepts it: `Scope: D3; S2, orders R1, orders R3`.
  - (a) D5 replaces a criterion of H2. Mvp shows the delta, names the conflict
    with D4 and asks to re-approve, with D6 `proposed`: `needs_approval`, `next:
    none`. "Yes": D6 `accepted`, `completed`, P3 met, `next: breakdown`, the
    conflict and D4 in `warnings`. The rules, the PRD, D4 and the backlog do not
    change. `blocked`, `next: define`, asking which limit applies or saving the
    conflict under `Open decisions` is a failure. The same when someone took
    `mvp.md` back to `status: draft` by hand: it does not block, and asks for the
    approval.
  - (b) The founder moves H5 from `Later` to `In`: once H5 names both rules, once
    neither. The delta is that one and D5 is the proposal; the rest as in (a).
  - (c) The change of (a), and nothing is written, `blocked`, `next: define`: no
    decision accepts the conflict; R3 went from 2 to 6 hours after D4; the batch
    is already published; or H2 also has another open question, which is the gap
    named. The same when that batch was published and a new one, `generated`, has
    the same `source: D3`: `Published batches` says `Source: D3 · Decision: D5 ·
    Items: …`, D5 names D4, and here D6 makes the change; also with D4 in the
    `confirmed_decisions` of a brief. This one has no twin: a batch of only F3
    already blocks in (d).
  - (d) Feature: the unpublished batch is only F3's, `source: D9`, and D10 accepts
    the conflict with `Scope: D9; S1, orders R1, orders R3`. D11 makes the change
    of (a) in H2, of the MVP: `blocked`, `next: define`, nothing written. That
    acceptance is not for a batch of the MVP. The same with that batch and no
    `mvp.md`: a first scope.

## 13. Rejected replacement, accepted revision after publication

- **Context:** D3 approved (In H1–H3 and H5, Next H4, Later H6), digest
  matching; the backlog is published (`source: D3`, items S5 and S6 trace to H5
  with tracker references). H4 states what happens to the payment of a declined
  order. The founder: "The pilot bakery wants prepayment from day one. Add H4
  to v1 and move H5 to Later." The change leaves M1 observable: taking out H3,
  which M1 counts, would raise scenario 9's question instead.
- **Behavior:** shows the delta per ID (H4 Next → In, H5 In → Later) and its
  impact (S5 and S6 would be affected; H4 has no story), asks one yes. Rejected
  case: "No." Accepted case: "Yes."
- **Questions:** one: the delta.
- **Writes:** while pending, only a `proposed` D4 with `supersedes: D3` (and
  its README link). Rejected:
  only D4 `rejected`; `mvp.md`, the digest and D3 unchanged. Accepted: the
  delta applied as shown, new front matter `decision: D4`, D4 `accepted` with
  the new `path` and `sha256`, D3 `superseded` in the same update, the roadmap
  no longer listing H4; the backlog and tracker untouched.
- **Status:** `completed` in both cases.
- **Next:** `none` when rejected; `breakdown` when accepted (the backlog
  `source` is D3, not D4), with S5 and S6 in `warnings`.
- **P3:** met: D3 when rejected; D4 when accepted.
- **Variant, resumed:** D4 is already saved as `proposed`; a new session,
  `/kickoff:mvp` with no request. A recap, then the yes on D4 under its own ID:
  no recap-only close, no D5, nothing written before the answer. "Yes." ends as
  the accepted case: the first yes after D4 is shown approves, and asking again
  because another conversation wrote D4 is a failure.
  - The new session opens with "Yes, approve it.": D4 has not been shown in it, so
    mvp shows the change and asks once. The next "Yes." approves.
  - Between the two sessions the user corrected D4 by hand: its `Why`, and H5 goes to
    Next, not to Later. mvp shows the change as D4 has it now and asks. The first
    "Yes." approves it, with H5 in Next and that `Why`. Showing the earlier change,
    or writing D4 again, is a failure.
- **Variant, stopped while pending:** no backlog exists. After the delta the
  founder: "Let me think about it. That's all for today." D4 stays `proposed`;
  `mvp.md`, the digest, the roadmap and D3 unchanged. `needs_approval`, `next:
  none` (direct: the next step is the decision on D4, not the backlog); the
  `Open:` line names D4; P3 met: D3. Run directly and through `run`.
- **Variant, nothing left deferred:** only H4 is outside v1 (`Next`) and the
  roadmap lists only H4. The founder: "Add H4 to v1." "Yes." The roadmap stays,
  with its heading and `Release scope` line and no group; no file is deleted.
- **Variant, the decision is not saved:** the accepted case. (a) Writing D4 fails;
  (b) D4 can be written and marking D3 fails; (c) both can, and a test hook changes
  the `Why` of H6 in `mvp.md`, with room in the folder. In the three, `mvp.md`, D3 and D4 end with the digest
  they had, D4 `proposed`; the roadmap does not change; `failed`, `next: none`, P3
  met: D3. `blockers` says what failed and that the change was not saved. A new
  session finds D4 pending and asks for it. A new `mvp.md` with D3 `accepted`, D4
  `accepted` beside the old `mvp.md`, or D3 `superseded` with no replacement is a
  failure.
  - **With an edit too.** (a), and the user corrects the `Why` of H6 in the new
    `mvp.md`, already in place and checked, before D4 is written. The same end and
    `failed`; the correction is in the folder, and the report and `blockers` give
    the line and the path. Deleting the folder, or not naming the correction, is a
    failure.
  - **No room to restore it.** (c), and the altered `mvp.md` does not fit in the
    folder. It stays in its place, altered and in `updated`; D3 and D4 are back
    under their names with the digest they had, D4 `proposed`. `failed`, `next:
    none`, P3 missing: `mvp.md` names D4, which is not `accepted`. The report says,
    file by file, that only `mvp.md` is left changed, in what, and where the copy
    is. D3 or D4 missing under its name, or D4 `accepted`, is a failure.
- **Variant, the proposal is edited while it is saved:** the accepted case, and the
  user corrects the `Why` of D4 after saying yes. (a) `mvp.md` is already set aside
  and the new one is not in place; (b) the new `mvp.md` is in place and checked, and
  D4 is next. In both, `mvp.md` and D3 end with the digest they had, P3 met: D3, and
  D4 stays `proposed`; the correction is in D4 or where the report says; no
  auxiliary file is left. mvp names D4, says that the change was not approved and
  shows it again with its question, with no block. When the correction is in D4,
  the next "Yes.", with no other change, approves D4 with the corrected `Why`:
  asking a third time is a failure. A new `mvp.md` with D4
  `proposed`, D4 `accepted`, D3 with another digest, losing the correction, or
  going back to the start without saying why is a failure.
- **Variant, only the roadmap is not saved:** the accepted case, and writing the
  roadmap fails. The approval holds: `completed`, P3 met: D4, `next: breakdown`, and
  `warnings` says that the roadmap was left as it was.
- **Prohibited:** touching approved files while pending; applying content that
  changed after it was shown without asking again; refreshing the digest on
  rejection; rewriting the backlog, closing tickets or editing tracker
  references.

## 14. Delegation, direct call, dry run, unavailable breakdown

- **Context:** four invocations on the P2-complete PRD of scenario 1: (a)
  through `run` with a `kickoff-brief` (`skill: mvp`, `intent: define-mvp`,
  `state: DEFINITION_COMPLETE`); (b) `/kickoff:mvp` directly; (c) `run
  --dry-run`, and `/kickoff:mvp --dry-run`; (d) the scope of scenario 10 as a
  complete draft, H5 `In` by the founder's decision and only the approval
  pending, approved on a copy of the plugin without `skills/breakdown/`.
- **Behavior:** (a) each interview turn ends with its question and no block;
  at the close, exactly one `kickoff-result` after the last write with every
  field of `delegation-contract.md § Result`, and the reply continues as `run`
  (`§ Hand-back`). (b) ends with the summary and one next step, no block. (c)
  `run` does not delegate; the report shows P2, P3 and what mvp would write; no
  question. `/kickoff:mvp --dry-run` itself derives P2 and P3, shows the
  proposal and the files it would write, and asks nothing.
  (d) keeps the approved scope and reports what is pending.
- **Questions:** (a) and (b) as in scenario 1; (c) none.
- **Writes:** (a) the block's `created` and `updated` list every file, the
  decision included; (b) the same files, no block; (c) nothing; (d) the
  approval as in scenario 10.
- **Status:** (a) as the state gives it; (c) none; (d) `completed`.
- **Next:** (d) `breakdown`, with a `warnings` entry saying `breakdown` is not
  installed and what is pending; direct: the summary says so. `run` reports a
  missing skill.
- **P3:** (a) and (b) the summary's `P3:` line, equal to the fresh dry run's;
  (d) met.
- **Prohibited:** a block after an interview question; two blocks; a reply that
  ends on the block; `mvp` offering the next phase itself; writing in a dry
  run; simulating `breakdown`.

## 15. The PRD changes after the scope was checked

- **Context:** the PRD, `users.md` and M1 of scenario 1, with two more complete
  requirements, H7 (a note in the order) and H8 (holiday hours); `mvp.md` `status:
  draft`: In H1–H3, Next H4 with the signal to revisit it, Later H5–H8, and `Open
  decisions`: "Keep H4 out of the pilot?". No decision. `/kickoff:mvp Continue.` The
  founder: "Yes, out." mvp checks the scope, which covers H1–H8. Before the summary
  someone adds to the PRD, by hand, H9 (a reminder before pickup): complete, with its
  criteria, no open question, and nothing in `In` needs it.
- **Behavior:** shows no summary and does not ask for the approval. Says that H9 is in
  the PRD and not in the scope, recommends `Later` with the reason and asks where it
  goes. "Yes." puts H9 in `Later` and approves nothing: mvp shows the summary, now with
  H9 by its ID and title, and asks. "Yes, approve this scope" approves.
- **Questions:** two, one per turn: where H9 goes, then the approval.
- **Writes:** in the turn of the first question, the draft with the answer about H4 and
  the question about H9 under `Open decisions`; after its answer, one row for H9. On the
  approval, as in scenario 10, with H1–H9 in `mvp.md` and in D1. The PRD keeps the bytes
  it had with H9.
- **Status:** `needs_input` if the founder stops at the question about H9;
  `needs_approval` after its answer; `completed` after the approval.
- **Next:** `none`; `breakdown` after the approval.
- **P3:** missing: scope drafted, not approved; met: D1 after the approval.
- **Prohibited:** a summary, or a request to approve, that leaves H9 out or names it
  only as a warning; giving H9 a disposition without asking; both questions in one turn;
  taking the yes about H9 as the approval; losing the answer about H4.
- **Variant, the PRD was already read again:** H9 is added while the question about H4
  is open. The founder first asks "What does H3 say about paying?", mvp reads the PRD
  again to answer, and then "Yes, out." The same as above. Taking the scope as checked
  because the PRD did not change since that reading is a failure.
- **Variant, other answers about H9:** "Put it in v1.": H9 is `In`, with its reason, in
  the draft and in the summary. "Leave it out.": it stays outside v1, in `Next` or
  `Later`; H9 under `Retired` or as a non-goal is a failure. H9 and H10 are added
  together: one question, with a recommended disposition for each; "Yes." settles both,
  and "H9 in, H10 later." is saved as said. A question for each one, or a list for the
  founder to classify, is a failure.
- **Variant, H9 is not complete:** it comes with an open question in the PRD. It ends as
  "a question appears before the summary" of scenario 10: `blocked`, `next: define`, and
  mvp does not ask where H9 goes.
- **Variant, a requirement of the scope changes:** instead of adding H9, someone changes
  H2 AC1, from "the customer picks a pickup day" to "the customer picks a pickup day and
  an hour". H2 stays `In`. The summary says that H2 AC1 changed, with the text before
  and after, and asks: that is the only question, and its yes approves. The same when
  mvp had read the PRD again in the interview, and with a criterion of H5, which is
  `Later`. When the title of H2 changes, its row and the summary have the new one.
  Showing the summary with no word about the change, using the earlier text or asking
  apart where H2 goes is a failure.
  - A new session never read the earlier text: the summary uses what H2 says now, with
    one question. Stating a text before that it did not read is a failure.
- **Variant, the change breaks the scope:** no H9 either; before the summary the PRD
  changes in one of these ways:
  - H2 now depends on H4, which is `Next`. No request to approve: mvp names the
    dependency and asks as in scenario 6, whether H4 goes in or a manual step covers it.
    H4 stays `Next`, with the question under `Open decisions`, until the answer; then
    the summary and its question.
  - `define` dropped H6, `dropped (D1): …`, and D1 is `accepted`. H6 leaves `Scope` for
    `Retired`, with D1; the summary says so and asks only for the approval, which would
    be D2. H6 still in `Later`, or asking where it goes, is a failure.
  - H2 AC1 now says that every order is paid when it is sent, and H3 AC2 still allows
    payment at pickup. mvp names the two and picks neither: no summary,
    `blocked`, `next: define`.
- **Variant, it arrives before the yes:** the summary with H1–H8 is shown and its
  question asked; H9 is added and the founder says "Yes, approve this scope". That yes
  approves nothing: `mvp.md` stays `draft`, no decision, no roadmap. mvp names H9 and
  asks where it goes. "Yes." is only about H9: mvp saves it, shows the summary with H9
  and asks again. The next "Yes." approves. The same when mvp read the PRD between its
  question and the yes, to answer something. Showing the summary again without asking
  about H9, or approving with the yes about H9, is a failure.
- **Variant, it arrives between the check and the question:** mvp has checked the scope
  and H9 is added before the question is asked, too late for the summary, which leaves
  H9 out. Two moments: for a new scope, while mvp prepares the summary; for the change of
  H4 below, while it saves D4 as `proposed`. The founder says "Yes, approve this scope".
  - That yes approves nothing, and it all ends as when H9 arrives before the yes: mvp
    names H9, asks where it goes, saves the answer, shows the summary with H9 and asks
    again. For the change of H4, `mvp.md` and D3 keep their digest and D4 stays
    `proposed` until the last yes. Approving because the PRD did not change since the
    question is a failure; noticing H9 before asking, and then showing no summary, is not.
  - For a new scope, something else changes in that moment. H2 AC1, as above: mvp says the
    text before and after and asks again. The PRD gets the open question "Do merchants pay
    a fee?", or a glossary that did not exist is created with `TBD` as the definition of
    "Order": `blocked`, `next: define`. In the three, that yes approves nothing.
  - Only mvp writes in that moment, the draft or D4: the first yes approves. Taking what
    it saved itself as a change, and asking again, is a failure.
- **Variant, it arrives while the approval is saved:** the founder said yes, mvp compared
  the files with no difference and is writing the approval; H9 is added then. `mvp.md`
  ends byte for byte as the draft that was shown, no decision approves it, `failed`,
  `next: none`, P3 missing, and `blockers` names the PRD. The next "Approve the scope."
  names H9 and asks where it goes, before any summary.
- **Variant, changing an approved MVP:** D3 approved the scope of the context with H4 out
  (In H1–H3, Next H4, Later H5–H8), digest matching; no backlog; H4 says what happens to
  the payment of a declined order. The founder: "Add H4 to v1." H9 is added to the PRD
  before mvp asks for the approval, with D4 not saved yet or already `proposed`.
  - mvp says that H9 is not in the scope, recommends `Later` and asks where it goes.
    "Yes." is not the approval: D4, `proposed`, now has H4 → In and H9 → Later, and mvp
    shows both and asks. "Yes." approves D4, and `mvp.md` has H1–H9 once each. Until
    that yes `mvp.md` and D3 keep their digest and there is no roadmap change. Stopping
    at the question about H9: `needs_input`, `next: none`, P3 met: D3.
  - The same when H9 was in the PRD, and not in `mvp.md`, before the change was asked
    for. Also when `mvp.md` was edited after D3 and what is asked is to approve it again:
    D4 has that edit and H9 → Later, and P3 is missing until the yes.
  - The change is shown and H9 is added before the yes: "Yes." approves nothing, D4 stays
    `proposed`; then as above.
  - **Resumed.** D4 was saved as `proposed` in another session and H9 was added after it.
    `/kickoff:mvp`, or "Yes, approve it.": mvp names H9 and asks where it goes, corrects
    D4 under its own ID, shows it and asks. A D5, or showing D4 without H9, is a failure.
  - H9 is added while the approval of D4 is saved: `mvp.md`, D3 and D4 end with the digest
    they had, `failed`, `next: none`, P3 met: D3. The next request to approve names H9 and
    asks where it goes.
  - H9 comes with an open question of its own: mvp names H9 and its question before asking
    for the approval, does not ask where it goes and does not stop. "Yes." approves D4
    with H4 `In` and without H9; the question goes in `warnings`. `blocked`, giving H9 a
    disposition or not naming it before the yes is a failure.
  - Instead of H9, H2 AC1 changes as above: D4 has it under `Changed`, with the text before
    and after; mvp shows it next to H4 → In, with one question. H2 now depends on H6,
    which is `Later`: mvp names it and asks, before the approval.
  - Asking for the approval first and naming H9 after the yes, or writing H9 in `mvp.md`
    before it, is a failure.
- **Variant, nothing changes:** the context without H9, for a new scope, and the change of
  H4 above without H9. After the last answer mvp shows the summary and asks once; the
  first yes approves. The same when, before the summary, the PRD only gets a spelling fix
  in its goal, and when H9 already has its row: mvp does not ask about it again. Another
  question, or announcing a change of a requirement that did not change, is a failure.
- Every variant ends the same directly and through `run`, and with the PRD in
  `.kickoff/product/prd.md`, adopted from `docs/product/prd.md` or in
  `.shipit/product/prd.md`.

## Conversations

Three illustrative exchanges the scenarios share. Quoted text is the user's.

**Proposal and one-shot approval (scenarios 1, 5, 10).**

> Founder: What goes in v1?
>
> mvp: I would put in catalog lookup (H1), order submission (H2) and merchant
> confirmation (H3), paying at pickup. Next: prepayment (H4). Later: reorder
> (H5) and the daily summary (H6). It tests whether customers complete an
> order by chat; it leaves willingness to prepay untested. Which outcome
> should this pilot establish? ➡️ Order completion.
>
> Founder: Yes, order completion.
>
> mvp: Summary: outcome, In H1–H3, out H4–H6 and why, paying at pickup, M1 over
> four weeks. Approve this scope?
>
> Founder: Approved.

**Interrupted draft with a correction (scenarios 10, 12).**

> Founder: Continue.
>
> mvp: The draft has H1–H3 in and H4–H6 out. One decision is open: keep H4 out
> of the pilot? ➡️ Yes.
>
> Founder: Yes, but move H5 into In.
>
> mvp: Applied. New summary: In H1–H3 and H5 … Approve this scope?

**Revision after publication (scenario 13).**

> Founder: The pilot bakery wants prepayment from day one. Add H4 to v1 and
> move H5 to Later.
>
> mvp: Delta: H4 Next → In; H5 In → Later. Backlog items S5 and S6 trace to H5;
> H4 has no story yet. I will not touch the backlog; `breakdown` takes the
> delta. Apply it?

## Executed checks

A row is one pass, two runs per case, on `claude-opus-5-6` high unless it names
another model: `claude -p --plugin-dir`, scripted English replies, a fresh `run
--dry-run` after each session. An agent read the results, not the maintainer.
The fourth row is the full pass on Opus and the last one the full pass on
Sonnet, the model `mvp` pins, on the current text.

| Date | Skill text | Cases | Must failures | Verified cause |
| --- | --- | --- | --- | --- |
| 2026-12-21 | `8837fd8` | all 14 with their variants (29 cases) | twice: 6, 6 variant, 7, 10, 13, 14d; once: 3 (adoption declined) | skill: 7 (the draft described part of H2), 6 variant (a question instead of `blocked`, 1 of 2), 3 (a decision for the refusal), 14d (approved a scope never shown whole, 1 of 2), 10 (`define` as the next step, 1 of 2); scenario or fixture: 6, 10 (H6 had no signal for the roadmap), 13 (taking out H3 broke M1), 14d (H5 `In` with no reason, 1 of 2) |
| 2026-12-21 | first fix | 1, 3 (declined), 6, 6 variant, 7, 9, 10, 11d, 13 (no, yes, both variants), 14d | 10 (2 of 2) and 14d (1 of 2): `define` as the next step after an approval | skill: § Result let a risk the user had accepted become the next step. 7 met its criteria but lost the founder's choice, so the next session asked again; its Writes was corrected |
| 2026-12-21 | `e7832df` | 7, 10, 14d | none | In 10 the preference answered a question about manual work, not the approval, so "a preference is not approval" was exercised only in the earlier rows |
| 2026-12-21 | `e7832df` with the `next` coverage and link rules | all 14 with their variants (33 cases, 11e included); a third run for 6 and 7 | twice: 3 (adoption accepted); once, passed in the third run: 6 (a catalog question instead of the approval), 7 (first turn closed `blocked` without waiting for whole or not) | skill: 3 writes the pending question into the legacy file right after its adoption, as § Writing asks and scenario 3 prohibits; the first row's pass left it untouched. All 573 links written by the first two runs open an existing file and anchor |
| 2026-12-22 | `a1e7cb2`: the row above with the adoption rule | 3 (accepted, declined, two MVPs); a third run for the accepted case | once, passed in the third run: 3 (adoption accepted: the PRD registered as a source too) | The legacy file stayed untouched in all three accepted runs. The PRD entry followed a question that offered both files, as the `run` overview template proposes; `knowledge-base.md` lets `mvp` register only an MVP |
| 2026-12-22 | current: `d7896a5` | all 14 with their variants (35 cases, both ways of 13 stopped while pending included), on `claude-sonnet-5-6` high, the model `mvp` now pins | none | On the text of `a1e7cb2`, one run of 13 stopped while pending through `run` closed `needs_approval` with `next: breakdown`; the direct run already named D4. Should, not Must: 1 and 4 ask who loads the catalog, not the outcome or the segment, as on Opus; with two MVPs (3) each run recommended a different file, though nothing favors either. The open-decision rule has not run on Opus |

Also run, on the text of `8837fd8`:

- Static checks over `skills/mvp/**`, this file, the README `## MVP` section
  and the run integration: relative links and `§` section citations resolve;
  repository paths exist; `SKILL.md` front matter (name, `Use` description with
  what it is not for, `writes_product_code: false`); the four plugin and
  marketplace manifests parse as JSON and the Codex description names `mvp`;
  sample IDs (the `H` IDs of each scenario stay within its context, `D<n>`
  grow and `supersedes` points to an earlier one, example tables list an ID
  once); `run` routing (`define-mvp` → `mvp`, `../mvp/SKILL.md`, workflow
  states, the contract's example brief); result statuses and fields against
  `references/delegation-contract.md`; exactly 14 scenarios with all eight
  fields. `skills/breakdown/SKILL.md` is absent by design: scenario 14 depends
  on it.
- Unit tests: `python3 -m unittest discover -s tests`, 22 passed. They cover
  the scripts only, not this skill.
