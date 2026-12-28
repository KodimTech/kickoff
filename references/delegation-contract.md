# Delegation contract

How `run` hands work to another kickoff skill and how that skill reports back.
Every kickoff skill that `run` may delegate to follows it. Plain Markdown: no
runtime, framework or file exchange.

## Brief (run → skill)

`run` starts a delegation with one short block in the conversation, then loads
the skill (the runtime's skill invocation, or by reading `../<skill>/SKILL.md`
and following it):

```kickoff-brief
skill: mvp
intent: define-mvp            # from run's routing.md § Intents
state: DEFINITION_COMPLETE
request: "<the user's words, verbatim, when they asked for something>"
mode: normal                  # normal | adoption | delta
read_first: [.kickoff/product/prd.md, .kickoff/decisions/D2-pricing.md]
confirmed_decisions: [D2, D3]
open_questions: ["Online payments in v1?"]
authorizations: []            # e.g. "publish batch E1–E4, S1–S23 (D7)"
language: es
dry_run: false
```

- `read_first` is a starting point, not a limit; the skill loads what it needs.
- `mode: adoption` — existing product: legacy docs and code are inputs,
  classified per `knowledge-base.md § Classification`.
- `mode: delta` — approved artifacts exist: change only what differs, keep IDs.
- The skill never asks the user what `confirmed_decisions` or `read_first`
  already answer.

## Result (skill → run)

A delegation lasts until the skill closes. A conversational skill may take
several turns: each interview turn ends with its question and carries no
block. At its close the skill writes exactly one block:

```kickoff-result
status: completed             # completed | needs_input | needs_approval | blocked | failed | skipped
summary: "MVP cut drafted: 9 of 14 requirements in v1."
created: [.kickoff/product/mvp.md]
updated: [.kickoff/product/prd.md]
decisions_confirmed: [D4]
decisions_pending: ["Multiple branches in v1?"]
blockers: []
warnings: ["H7 depends on a payment provider not chosen"]
next: breakdown               # a skill name, or none
needs_user: false
```

The block is the skill's last word, not the reply's: the skill offers the
user no next phase, and `run` takes over (§ Hand-back).

| Status | Meaning | run does |
| --- | --- | --- |
| `completed` | The skill's own work is done and saved — not that a phase is complete | re-derive state, route from it |
| `needs_input` | The skill closed with something only the user can answer still open | stop; report what is pending and where it is recorded |
| `needs_approval` | A draft awaits the user's approval | present it, collect a batch approval |
| `blocked` | A prerequisite or capability is missing | stop, report the blocker and the next action |
| `failed` | It tried and could not finish | stop, report; never retry the same call blindly |
| `skipped` | Nothing to do (already up to date) | re-derive state, route from it |

## Hand-back

In the same reply, after the block, `run` resumes at its step 7
(`skills/run/SKILL.md`): it re-derives state from the saved files and ends the
reply with its report or the next delegation. Run and the skill are the same
agent in one reply, so a `discovery/scripts/check.py` output from after the
last write of the reply already is the check of the saved files: `run` uses it
and runs the check itself only when there is none or something was written
after it. This holds in whatever turn the skill closes, also when the user's
last message was an answer to the skill. The reply never ends on the block,
and the user never has to say "continue".

## Rules

- **Artifacts are the truth.** After every delegation `run` re-derives state
  from the saved files and the tracker, whatever the block says. `status`
  only tells `run` whether to stop for the user; `next` and `needs_user` are
  advice. None of them can satisfy a completion predicate or choose the next
  skill: routing uses the re-derived state. When the advice disagrees with it,
  report the difference and follow the state.
- **No block.** A skill that ends without one (for example `prd`, written before
  this contract) gets no status of its own: re-derive and route as above.
- **Never simulate.** A skill that is not installed is not run, imitated or
  reported as done. `run` reports it per `skills/run/references/routing.md §
  Missing skill`.
- `created` and `updated` list every file the skill wrote, so the user sees all
  side effects. A dry run lists what *would* be written and writes nothing.
- **Tracker items** go in the same fields, with their local ID and reference:
  the ones created in `created` (`S1 → STORE-2`), the ones updated or linked in
  `updated` (`S3 → STORE-5: blocked by S2`). What is uncertain or pending goes in
  `warnings` or `blockers`. They are listed also when the skill closes `failed` or
  `blocked`: they are in the tracker all the same.
