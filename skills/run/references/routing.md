# Routing

From the user's request and the derived state to the next skill, and how far to
go without stopping.

## Intents

| Intent | Typical request | Skill |
| --- | --- | --- |
| `start-product` | An idea, in an empty or code-free repo | `discovery` |
| `resume` | No arguments | default progression (§ Rules) |
| `continue` | "Continue", "pick up where we left off" | interrupted work (§ Intents) |
| `adopt-product` | Existing code, no product docs, "document this product" | `define`, mode `adoption` |
| `refine-definition` | "Change the target users", "rewrite the goal" | `define` (`discovery` if the problem itself changes) |
| `define-mvp` | "What goes in v1", "change the MVP" | `mvp` |
| `new-feature` | "I want to support X" on a defined or existing product | `feature` |
| `modify-feature` | "Change how X works" | `feature`, mode `delta` |
| `remove-feature` | "Drop X", "defer X" | `feature` (`mvp` if X is in the approved MVP) |
| `generate-backlog` | "Break it down", "create the stories" | `breakdown` |
| `review-backlog` | "Is the backlog ready?" | `review` |
| `publish-backlog` | "Publish", "push to Linear" | `publish` |
| `sync-knowledge` | "Update the docs", "the tracker changed" | `sync` |
| `inspect-status` | "Where are we?", "where were we?", "what's pending?" | `status` |

Detection, in order:

1. `--dry-run` (or "don't change anything", "just look") sets dry-run mode. It
   combines with any intent.
2. A named workflow or skill wins: the user asked for it.
3. A capability ("support X", "add X", "remove X"): in a repo with no product
   context it is the seed of `start-product`; otherwise a feature intent.
4. A product idea with no product context (no product docs, adopted sources
   or product code) → `start-product`. With product context already present →
   ask whether it is a new product or a feature of this one.
5. For `continue`, resume the named interruption or the only one. With several,
   ask which one (list choices only in dry run). With none, use `resume`.
   A feature draft routes to `feature` even during active development.
6. Nothing else → `resume`.
7. Two materially different readings remain → ask one question with both
   options and a recommendation. Never guess between them.

## Skill registry

A skill is installed when `../<name>/SKILL.md` exists relative to this
`run` skill (or the runtime lists `kickoff:<name>`). Check the file before
reporting a missing skill, including in dry runs.

| Capability | Skill | Execution | Owns |
| --- | --- | --- | --- |
| Discovery | `discovery` | Conversational | `vision`, `users`, `research/*` |
| Definition | `define` | Conversational | the PRD of record, `metrics`, `domains/*`, `glossary` |
| MVP | `mvp` | Conversational | `mvp`, `roadmap`, MVP approval decision |
| Feature | `feature` | Conversational | `features/*`, and through `define`/`mvp` contracts their deltas |
| Breakdown | `breakdown` | Automatic | `planning/backlog.md` items |
| Review | `review` | Automatic | backlog `reviewed` status and findings |
| Publish | `publish` | Automatic, after authorization | tracker items, `tracker` config, backlog `published` |
| Sync | `sync` | Automatic | drift reports and proposed patches |
| Status | `status` | Consultative | nothing (read-only) |

`define` continues the PRD of record wherever it lives
(`knowledge-base.md § Document of record`), `.shipit/product/prd.md`
included, and never creates a second one.

Nothing stands in for a missing `discovery` or `define`, also in an empty repo:
report which one is missing (§ Missing skill) and, when a PRD exists or a source
names one, its path. Do not hold the interview, suggest a second copy of the PRD
or substitute a skill from another plugin.

A skill the user asks for by name and this table does not have is not installed:
say so and offer the one that owns that work, `define` for a PRD interview.

## Rules

First match wins. For an explicit request (including continuation), check
only its dependencies in rules 2–4; a continuation also honors rule 8. If blocked, explain why and offer the
corrective step without running it unasked. Status stays available.

1. **Dry run.** Detect, derive, route through the rules below (installed check
   included), then report what would run and what it would write. Read-only
   tracker probes are allowed; no file writes, no tracker writes, no
   delegation, no questions beyond the report.

**Requested audit**, before rules 2–4. When the user asks to review or audit an
`approved` or `published` batch, those rules neither stop nor divert it: `review`
runs first, read-only, and reports defects, conflicts and gaps with their owner.
Then:

- **Published, or its approval is current** → stop there. Offer the owning skill
  without running it, and record no acceptance: correcting a defect would cost
  the approval or start a new batch, so the user decides.
- **Approval lost** → § Batch approval, from step 2. With a gap, stop there too:
  do not ask for the approval, and offer the owner without running it.

Either stop wins over § Automatic progression. A run with no such request, a
continuation or a request to publish follows rules 2–4 in order.

2. **Conflict** on a topic the next action depends on → the owning skill
   (business rules, requirements → `define`; scope → `mvp`; feature →
   `feature`), carrying both sources. Any source read can conflict, adopted or
   not. Recommend one only when evidence supports it (an accepted decision,
   a later date, observed behavior); otherwise say there is no basis. The user
   resolves it, or accepts it for a batch that waits for its approval: what that
   acceptance lets through is in `knowledge-base.md § Backlog`, and rules 6 and 8
   do not stop that work for the same conflict either, only for another drift or
   another wait; it is still reported.
3. **Stale or unverifiable scope approval** → `mvp` or `feature` to re-approve
   the affected scope. A feature-only batch does not depend on MVP approval.
4. **Stale backlog** (a covered scope was re-approved) → `breakdown`
   mode `delta`, then `review`; published items are changed only through a new
   publication batch. Never regenerate an existing backlog.
   Repeat `review` and approval (§ Batch approval) for an invalid approval only
   when the current batch claims `status: approved`. A reviewed batch awaits its
   first approval.
5. **Explicit intent.** A continuation of approved or generated work goes
   through rules 8–9. Otherwise route to its skill unless a prerequisite fails:
   `publish` needs P6 for this unpublished batch, and then follows
   § Publication; `breakdown` needs P3 (or an approved feature for a feature
   backlog); `review` needs a backlog. Then say which prerequisite is missing
   and offer its skill; do not run it unasked.
   A completed workflow is never restarted unless the user says so.
6. **Drift** — tracker items changed outside kickoff, or documents contradict
   observed behavior → `sync`.
7. **Existing implementation** without P1/P2 evidence → keep the derived
   state and report the gap. Check rules 8–9 before considering adoption.
8. **Waiting on others.** `waiting_on_others` on the current phase → route
   nowhere: report each open question with its owner and due date, and
   recommend continuing when the answer arrives. Do not re-delegate the
   interview or re-ask it; the phase stays in progress. An answer the user
   brings in the request lifts this rule.
9. **Pending work** before the product default, even in `ACTIVE_DEVELOPMENT`.
   Use the saved backlog and approvals (`knowledge-base.md § Backlog`):
   - An unpublished batch takes priority. Incomplete coverage → `breakdown`
     delta for the gaps. Generated → `review`. A complete feature-only
     batch needs no initial PRD.
   - `status: reviewed` → § Batch approval.
   - `status: approved` with P6 → § Publication.
   - Otherwise a currently approved feature without coverage for its approval
     decision → `breakdown` delta. Ignore drafts and already published work.
10. **State default** — for `existing_implementation`, route to `define` in
    `adoption` mode only if no pending work can proceed independently of
    the missing docs. Otherwise use `workflow-states.md § States`.

## Batch approval

The only way to approve a batch, whether it is `reviewed` (rule 9) or `approved`
with its approval lost (rule 4), and whether it holds an MVP, a feature or both.

1. **Review what is saved.** Run `review` first; on an `approved` batch it is a
   read-only audit. Skip it only when a `review` in this conversation, neither
   `failed` nor a dry run, already checked the backlog and its sources exactly as
   they are saved now: compare their digests with the ones it took before reading
   or, for a backlog it saved, with the one it noted of the version it prepared. A
   digest that is missing → review again; never take it from the file of now. The
   status, or a review from another conversation, does not say which text was
   checked. An acceptance `run` records is not a change; any other edit is. In a
   dry run, report that `review` would run and stop.
2. **Gaps** are never accepted. A scope approval that is not current → rule 3;
   one that waits for a `proposed` replacement → its owner, `mvp` or `feature`. A
   backlog that follows an earlier approval → `breakdown` (rule 4). A source that
   cannot be read → stop and name its owner. P4 missing → `breakdown`; leaving an
   approved requirement out is a change of scope (`mvp`, `feature`).
3. **Defects.** Show them all, the accepted ones as such, with their decision.
   Only those that no decision accepts for this batch
   (`knowledge-base.md § Backlog`) go to their owner, with their text in the
   brief when they have no ID. Then back to step 1: a batch `breakdown`
   corrected is `generated` and gets a normal review.
4. **When the owner changed nothing or is not installed**, stop, name the defect
   and say that it can be corrected or accepted. Record an acceptance when it is
   given, and go on.
5. **Ask for the approval** when no gap and no unaccepted defect is left. Before
   the question, name by ID each story that `review` did not inspect as older
   work, and say so: it is not a finding and does not hold the approval.
6. **Record the yes.** Right before, compare the digests again as in step 1. If
   anything changed, do not record it: route again from what is saved. The
   decision names the acceptances of the batch, as `knowledge-base.md § Backlog`
   says. An acceptance alone never approves the batch or authorizes publication.
   - **One save** (`../../../references/knowledge-base.md § Saving`) for the
     backlog and the decision, also when approving again a batch that lost its
     approval. In the backlog only the approval fields of its header may change:
     `status`, `decision` and `approved_on`. The sources that its last check
     compares again are those compared right before.
   - Any other difference, or a decision that cannot be saved → there is no
     approval: both end as the user saw them; say why and stop without asking
     again, also if there was an edit too. An edit that stops the save in its step
     4, or a decision someone else created with that name, with no failure → no
     approval either: the backlog ends as the user saw it and the other decision is
     not touched. Say which it was and route again.
   - An edit made to the backlog meanwhile is in it, or in the folder: in both
     cases say what it changed and name the place.

## Publication

How a batch with P6 reaches `publish`, whether the user asked for it or it is the
next step. `run` plans, asks and records; `publish` writes in the tracker.

1. **Destination.** Keys of `tracker` missing in the config
   (`context-detection.md § Tracker`) → delegate to `publish` without an
   authorization: it asks for them once, saves them, writes no ticket and closes
   `completed`. Then go on here.
2. **Plan** per `../../publish/references/plan.md`, read-only, without delegating.
   It is the only part of `publish` that `run` does itself. Its `status` decides:
   - `blocked` → the owner of each problem, by the rules above. One with no owner
     is of the destination, the tool or a ticket: say what a person has to settle,
     and stop.
   - `unauthorized` → show the plan once and ask one question for the whole batch.
     When something was authorized before, start with what changed.
   - `ready` or `complete` → delegate. Nothing is asked again, also in another
     session.
   - `published` or `unverified` → there is nothing to publish: say so and go on
     from the state.
3. **Record the yes** as § Record it of that file says. Plan again first: if it is
   not the plan the user saw, show the new one instead. Then delegate, naming the
   recorded authorization in the brief.

A no, or no answer, records nothing and the batch waits. When `publish` closes
`needs_approval`, something changed after the yes: back to step 2, once. A dry run
does step 2 without asking.

## Automatic progression

After delegation, keep the selected topic. Do not replay a fulfilled request
(including `continue`). Resume through § Rules from the
re-derived state (`workflow-states.md`), never the delegated skill's `next`,
`status` or `needs_user`. Continue to it without asking when all hold: the
next action is defined, its inputs exist, no open decision affects it, and it
is authorized (only `publish` and other tracker writes need explicit
authorization).

Pause, and say exactly why and what comes next, when:

- a material business decision or a scope approval is required;
- an external modification has no authorization in scope;
- a destructive change is proposed (removal, deletion, closing items);
- a required skill is missing or the next action needs an inaccessible
  tracker (local `breakdown` and `review` continue);
- a save of `run` failed, or an original set aside appears
  (`context-detection.md § Load order`, step 1);
- a delegated skill returns `needs_input`, `needs_approval`, `blocked` or
  `failed`;
- the user asked to stop or wrap up ("that's all for now"): report, naming
  the next step, and start nothing new;
- rule 8 (waiting on others) applies.

Typical chain after MVP approval: `breakdown` → `review` → present the backlog
summary (epics, story counts, findings, stories not inspected) → fix or
explicitly accept findings → one batch approval → the publication plan and its
authorization → `publish`.

## Loop guard

- At most 6 delegations per invocation.
- After each delegation, compare the derived state, conditions and saved
  artifact contents with those before the call. All unchanged → stop: no progress.
  Tickets that `publish` created, updated or linked count as progress even when it
  could not finish and no file changed; a `failed` one still pauses here, and the
  next run resumes it.
  A `review` that closes `skipped` is not a lack of progress: go on with what
  § Batch approval asks. If the owner of a defect then changes nothing, stop
  as its step 4 says. An acceptance the user gave inside a skill is recorded
  before comparing, and counts as progress.
- The same skill returning `failed` or `blocked` twice → stop.
- Before repeating A in A → B → A, stop for circular delegation only if
  all three match the start of the first A. A corrected backlog or changed
  findings count as progress even in `ACTIVE_DEVELOPMENT`.
- On stop, report the last state, what was attempted and the next action.

## Missing skill

The routed skill is not installed:

1. Do not run, imitate or partially perform its work.
2. Keep everything already saved; write nothing on its behalf.
3. Report: the capability, the skill name, what it would have done, and what the
   user can do now — accept a defect of the batch (§ Batch approval), work on an
   independent branch of the workflow (a feature, a status check), or wait for
   the skill.
4. Downstream steps that depend on it are reported as pending, not skipped.
5. A decision the missing skill would have asked (a conflict, a scope
   question) may still be put to the user; record the answer as an accepted
   decision so the owning skill applies it later. The document itself stays
   untouched and the condition stays reported until that skill runs.

The report goes in the overview's `Attention` and `Recommended next action`;
no separate block.
