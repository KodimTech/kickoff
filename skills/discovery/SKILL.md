---
name: discovery
description: Use to understand a product opportunity before defining it — a new idea, a customer problem, an existing product's positioning, new customer evidence, or "continue discovery" ("I want to build X", "small businesses lose customers because…", "I interviewed five customers", "analyze the current product's opportunity"). Interviews like a Senior PM, separates customer evidence from founder belief, and keeps `.kickoff/product/vision.md`, `users.md` and `.kickoff/research/`. Quick by default, deep on request. Not for the PRD or requirements (`define`, `prd`), MVP scope (`mvp`), tickets or code.
metadata:
  input: an idea, a problem, new evidence, or nothing (resume)
  output: .kickoff/product/vision.md, .kickoff/product/users.md, .kickoff/research/*
  writes_product_code: false
---

# kickoff discovery

Take an idea, a problem or an existing product to an opportunity the user
understands: who it is for, what fails for them today, what they do instead,
why they would switch, and which beliefs still lack evidence. Optimize for
learning: the next question is the one that removes the most uncertainty.

## Read

- `../../references/senior-pm.md` — the stance.
- `../../references/knowledge-base.md` — layout, status front matter,
  decisions, classification.
- `../../references/decision-boundaries.md` — what needs confirmation or
  authorization.
- `../../references/delegation-contract.md` — brief and result, when `run`
  delegates.
- `../run/references/workflow-states.md § Completion predicates` — P1, the
  only definition of discovery complete.
- `references/interview-guide.md` — stage, depth, dimensions, questions,
  challenges, redirects, research.
- `references/evidence-and-validation.md` — evidence versus belief,
  hypotheses, contradictions, experiments, assessment.
- `references/documents.md` — what each document holds, entry formats, IDs.

## Workflow

1. **Load context**, read-only, only what discovery needs:
   - A `kickoff-brief` is the starting point: never ask what its `request`,
     `read_first` or `confirmed_decisions` answer; take its `open_questions`
     first.
   - Otherwise: `.kickoff/product/vision.md`, `users.md` and
     `.kickoff/research/`; `.kickoff/config.json` `sources`; legacy sources
     per `../run/references/context-detection.md § Legacy candidates`;
     `README.md`. Code only by targeted search, to learn what the product
     does.
   - Sort what you find into confirmed, inferred, hypothesis and open; note
     which conclusions the request may change and whether P1 already holds.
2. **Pick stage and depth** (`interview-guide.md § Stage` and
   `interview-guide.md § Depth`): quick unless the user asks for deep. The brief's `mode`, or the repository when
   invoked directly, sets how to write: `normal` (no discovery documents),
   `adoption` (an existing product without them: legacy docs and code are
   inferred inputs), `delta` (discovery documents exist: change only what
   differs, keep IDs).
3. **Open.** With saved discovery: a recap of three to five lines, then the
   most valuable open item. Without: the first question. No preamble about
   the folder, the stage or the depth. Never restart an interview whose
   answers are saved.
4. **Interview** per `interview-guide.md`. After each block of answers, save
   (§ Writing) before asking on.
5. **Close** when the depth's ground is covered, the user stops or the user
   wants to move on: update `research/validation.md § Assessment`, show
   § Summary, end per § Result.

## Writing

- Documents and entries per `references/documents.md`; layout and ownership
  per `knowledge-base.md`. Create a file on its first real content. If this
  session creates `.kickoff/`, also create `.kickoff/README.md`; link each new
  document from it.
- Update in place: read the document whole first, keep every ID, never
  delete an entry (retire it, with the reason).
- A legacy or adopted document that covers a topic stays the authoritative
  copy: link to it and write only what it lacks. Never edit, copy or migrate
  it; adopting it is the user's yes, collected by `run`.
- A change to confirmed content — the primary segment, the primary problem
  or the value proposition — is a material decision: on the user's yes,
  record it as `D<n>` (`knowledge-base.md § Decisions`).
- Interviews are summarized as evidence: role, segment and date; never
  names, contact details or raw transcripts.
- Documents follow `../../references/product-context.md § Language`; talk to
  the user in theirs.

## Never

- Write a PRD, requirements, metrics, MVP scope, backlog, architecture, stack
  choices or code. Feature and technical ideas the user raises are kept in
  `vision.md § Ideas raised`, never as requirements.
- Invent evidence, interviews, quotes, market size, prices, reviews, customer
  counts or statistics. A gap stays a gap.
- Treat the founder's confirmation, an implemented feature or a competitor's
  existence as customer evidence (`evidence-and-validation.md § Statements
  and evidence`).
- Contact customers, publish pages or spend money: propose the experiment;
  the user runs it.
- Block definition: say what P1 still lacks and the risk of going on, then
  let the user go.

## Summary

At milestones and at the close, only the lines that have content:

```md
# Discovery — <product>

Opportunity: <one sentence>
Primary customer: <SEG1, in one line>
Problem: <primary; secondary ones when relevant>
Today they use: <current alternatives>
Value proposition: <the working statement>
Evidence: <EV entries by type, or "founder statements only">
Critical assumptions: <HYP IDs, one line each>
Next validation: <EXP or method for the most critical>
Assessment: P1 <met | missing: …> · evidence <none | limited | strong> · ready for significant investment <yes | no: why>
Recommendation: <an outcome from evidence-and-validation.md § Assessment, and why>
```

## Result

Discovery is complete when P1 holds. Neither depth adds a condition.

- **Delegated** (`run` sent a brief): end with one `kickoff-result` block and
  offer no next phase. `status`: `completed` when the session's work is
  saved; `needs_input` when the user stops with a question of theirs pending;
  `skipped` when there was nothing to change. `summary` states P1 and the
  evidence strength; `warnings` names the critical hypotheses and main risks;
  `next: define` when P1 holds and the recommendation is to proceed or to
  validate, otherwise `none`. Everything in the block is already saved in the
  documents.
- **Direct**: end with § Summary and one next step: `/kickoff:run`
  (`$kickoff:run` in Codex) to continue to definition, or the experiment to
  run first.
