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

Every delegated skill ends its work with exactly one block:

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

| Status | Meaning | run does |
| --- | --- | --- |
| `completed` | The work is done and saved | re-derive state, continue |
| `needs_input` | A question is pending with the user | stop; the conversation continues in the skill |
| `needs_approval` | A draft awaits the user's approval | present it, collect a batch approval |
| `blocked` | A prerequisite or capability is missing | stop, report the blocker and the next action |
| `failed` | It tried and could not finish | stop, report; never retry the same call blindly |
| `skipped` | Nothing to do (already up to date) | re-derive state, continue |

## Rules

- **Artifacts are the truth.** After every delegation `run` re-derives state
  from the files and the tracker. The block explains; it never overrides what
  the artifacts show.
- **No block.** A skill that ends without one (for example `prd`, written before
  this contract) is treated as `completed` only if the artifacts it owns now
  meet their completion criteria; otherwise as `needs_input`.
- **Never simulate.** A skill that is not installed is not run, imitated or
  reported as done. `run` reports it per `skills/run/references/routing.md §
  Missing skill`.
- `created` and `updated` list every file the skill wrote, so the user sees all
  side effects. A dry run lists what *would* be written and writes nothing.
