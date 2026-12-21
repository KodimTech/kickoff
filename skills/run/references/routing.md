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
| PRD interview (legacy) | `prd` | Conversational | `.shipit/product/prd.md` |

`define` continues the PRD of record wherever it lives
(`knowledge-base.md § Document of record`), `.shipit/product/prd.md`
included, and never creates a second one. `prd` runs only when the user
names it, or as the stand-in below when `define` is not installed.

Before reporting missing `discovery` or `define`, check for product code,
`config.json` sources and native documents. In a code-free repo with no PRD
or with `.shipit/product/prd.md` as the sole authoritative PRD, use installed
`prd` for the interview. This includes empty repos with no idea yet and
draft visions without a PRD. Carry confirmed facts and open questions forward.
If another path owns the PRD (even if missing), or ownership is unclear, name
the source and report the missing skill. Never suggest creating a second copy
or substitute a skill from another plugin.

## Rules

First match wins. For an explicit request (including continuation), check
only its dependencies in rules 2–4; a continuation also honors rule 8. If blocked, explain why and offer the
corrective step without running it unasked. Status stays available.

1. **Dry run.** Detect, derive, route through the rules below (installed check
   included), then report what would run and what it would write. Read-only
   tracker probes are allowed; no file writes, no tracker writes, no
   delegation, no questions beyond the report.
2. **Conflict** on a topic the next action depends on → the owning skill
   (business rules, requirements → `define`; scope → `mvp`; feature →
   `feature`), carrying both sources. Any source read can conflict, adopted or
   not. Recommend one only when evidence supports it (an accepted decision,
   a later date, observed behavior); otherwise say there is no basis. The user
   resolves it.
3. **Stale or unverifiable scope approval** → `mvp` or `feature` to re-approve
   the affected scope. A feature-only batch does not depend on MVP approval.
4. **Stale backlog** (a covered scope was re-approved) → `breakdown`
   mode `delta`, then `review`; published items are changed only through a new
   publication batch. Never regenerate an existing backlog.
   Repeat `review` and approval for an invalid approval only when the current
   batch claims `status: approved`. A reviewed batch awaits its first approval.
5. **Explicit intent.** A continuation of approved or generated work goes
   through rules 8–9. Otherwise route to its skill unless a prerequisite fails:
   `publish` needs P6 for this unpublished batch; `breakdown` needs P3 (or an
   approved feature for a feature backlog); `review` needs a backlog. Then say
   which prerequisite is missing and offer its skill; do not run it unasked.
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
   - `status: reviewed` → show the findings. Route any the user has not
     explicitly accepted to their owners, then review the corrections.
     With zero findings or all remaining findings explicitly accepted,
     `run` presents the batch for approval (dry run: report only). Record
     each accepted finding in the batch approval decision. Acceptance alone
     never approves the batch or authorizes publication.
   - `status: approved` with P6 → `publish` only with authorization for
     this batch.
   - Otherwise a currently approved feature without coverage for its approval
     decision → `breakdown` delta. Ignore drafts and already published work.
10. **State default** — for `existing_implementation`, route to `define` in
    `adoption` mode only if no pending work can proceed independently of
    the missing docs. Otherwise use `workflow-states.md § States`.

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
- a delegated skill returns `needs_input`, `needs_approval`, `blocked` or
  `failed`;
- the user asked to stop or wrap up ("that's all for now"): report, naming
  the next step, and start nothing new;
- rule 8 (waiting on others) applies.

Typical chain after MVP approval: `breakdown` → `review` → present the backlog
summary (epics, story counts, findings) → fix or explicitly accept findings
→ one batch approval → `publish`.

## Loop guard

- At most 6 delegations per invocation.
- After each delegation, compare the derived state, conditions and saved
  artifact contents with those before the call. All unchanged → stop: no progress.
- The same skill returning `failed` or `blocked` twice → stop.
- Before repeating A in A → B → A, stop for circular delegation only if
  all three match the start of the first A. A corrected backlog or changed
  findings count as progress even in `ACTIVE_DEVELOPMENT`.
- On stop, report the last state, what was attempted and the next action.

## Missing skill

The routed skill is not installed:

1. Do not run, imitate or partially perform its work.
2. Keep everything already saved; write nothing on its behalf.
3. Report: the capability, the skill name, what it would have done, and what
   the user can do now — use an eligible stand-in per § Skill registry,
   work on an independent branch of the workflow (a feature, a
   status check), or wait for the skill.
4. Downstream steps that depend on it are reported as pending, not skipped.
5. A decision the missing skill would have asked (a conflict, a scope
   question) may still be put to the user; record the answer as an accepted
   decision so the owning skill applies it later. The document itself stays
   untouched and the condition stays reported until that skill runs.

The report goes in the overview's `Attention` and `Recommended next action`;
no separate block.
