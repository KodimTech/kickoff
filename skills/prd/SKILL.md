---
name: prd
description: Use only when the user asks for `prd` by name, or when `define` is not installed — the legacy interview that writes `.shipit/product/prd.md` for a new product with no code, one question at a time. Product definition, including continuing an existing `.shipit/product/prd.md`, belongs to `define`. Not for an app that already has code, MVP scoping (`mvp`), tickets (`plan`) or code.
metadata:
  input: interview
  output: .shipit/product/prd.md
  writes_product_code: false
---

# kickoff prd

Turn an idea into a PRD that `mvp` can scope without re-asking anything
essential. The PRD is the product of a live interview; the user never reads it
to find out what to answer.

## Required

- A new project. The folder already holds product code (source files, or a
  package manifest such as `package.json`, `Gemfile`, `pyproject.toml`,
  `go.mod`) → stop in one line: this skill is for new projects; for an existing
  app run `/shipit:product-discovery`, which reads the code first.
- Before interviewing, check `.kickoff/config.json` sources and
  `.kickoff/product/prd.md`. If another path owns the PRD or ownership is
  unclear, name the path and stop without writing. This skill can only
  maintain `.shipit/product/prd.md`.
- `.kickoff/product/vision.md` and `users.md`, when `discovery` wrote them:
  read them first and do not ask again what they answer. A hypothesis there
  stays one in the PRD, never a confirmed fact or a requirement.
- `../../references/senior-pm.md` — owns the stance: how answers are weighed
  and how requirements are written.
- `../../references/product-context.md` — owns the file set, language and IDs.
- `references/interview-protocol.md` — owns the interview: one question per
  turn, the ground it must cover, and what to propose instead of ask.
- `assets/prd-template.md` — owns the PRD structure. Fill it; do not add or
  rename sections.

## Rules

- Product only. No models, tables, libraries or architecture. Implementation
  ideas the user raises go to the template's `Technical notes` section.
- Requirements are candidates. This skill never decides what enters the MVP.
- The chat and the PRD follow the language the user is writing in.
- Save `.shipit/product/prd.md` after each stretch of the interview, not only at
  the end; create `.shipit/product/` if missing. Gaps stay visible as open
  questions; never fill them with assumptions.
- `.shipit/product/prd.md` exists → update it: keep confirmed content and IDs,
  interview only for what is missing or what the user says changed.
  When resuming with proposed metrics and only external questions left,
  run “Proposals to correct” this turn. Ask for corrections to the metrics
  and non-goals even while someone else owes an answer. On confirmation,
  remove the proposed markers and preserve any unanswered rows.
- Domain terms that crystallize in the interview go to `.shipit/glossary.md` as
  they resolve, per `../../references/domain-model.md § Working with it`.
- No product code, git or tracker writes. The file is ready for the user to
  commit.

## Done

`.shipit/product/prd.md` exists and the user has confirmed the non-goals and
metrics. Reply with at most three sentences naming the product decisions the
draft made on the user's behalf, then list open questions with owners. Do not
summarize the document. When delegated, offer no next step: `run` continues
in the same reply (`../../references/delegation-contract.md § Result`).
Otherwise, next step: `/kickoff:mvp` once no open question remains.
