# Interview guide

How discovery talks to the user. The stance is
`../../../references/senior-pm.md`; what can be looked up is never asked
(`../../../references/grilling.md § Facts are yours, decisions are theirs`).

## Stage

Read the stage from the evidence, not from the user's label. Mention it only
when it changes the plan.

| Stage | Signals | Focus | Open with |
| --- | --- | --- | --- |
| Idea | No customers, no interviews | The problem, who has it, alternatives, critical assumptions, cheap tests | The last time the problem happened, and to whom |
| Early validation | Interviews, experiments or research exist | Evidence quality, segments, repeated behavior, contradictions, remaining risk | What they saw: log it as evidence before interpreting it |
| Existing product | Code, users or revenue | Actual behavior, usage, feedback, adoption barriers, retention, revenue, unsolved problems | Who uses and pays today, and why they stay or leave |
| Repositioning | A new audience, model or value proposition | Why now, earlier assumptions, impact on current customers, new risks | The evidence behind the change |

## Depth

**Quick** (default) covers P1's ground — the primary problem (and secondary
ones when they matter), the primary segment (any other segment the user
names is kept as secondary), the current workflow and alternatives — plus a
working value proposition and the three to five critical assumptions, each
with a way to test it. When the user raises money, the next question is what
the segment pays today for its current alternative and, for a price, what
it is based on and whether anyone has accepted it (the hypothesis it
needs: `../SKILL.md § Close`). It writes `vision.md`,
`users.md`, `hypotheses.md` and `validation.md § Assessment`; `evidence.md`
when evidence exists.

**Deep** adds competitive research (§ Research), segmentation that compares
segments and sets an ideal customer profile, Jobs to be Done, business
viability (monetization and acquisition assumptions), evidence assessment, risk
analysis and experiments (`EXP`). Run it when the user asks; the close
recommends it when a trigger holds (`../SKILL.md § Close`). The user picks.

At either depth the user can stop or move on to definition at any time;
discovery is complete when P1 holds (`../../run/references/workflow-states.md`).
A deep request after P1 continues in `delta`: no restart, no repeated
questions.

## Dimensions

Ground to cover, not a script or an order. Skip whatever the documents or
earlier answers already settle.

- **Origin** — where the idea came from, whether the founder lived the
  problem, whether customers asked, why now → `vision.md § Why now`.
- **Problem** — who, when, how often, how they notice, what it costs (time,
  money, stress), what happens if nothing changes, urgent or optional. Ask
  "why" until you reach a cause the customer would recognize; the proposed
  feature is not the problem → `vision.md § Problem`.
- **Customers** — segments by behavior and context, not invented personas.
  User, buyer, decision-maker and administrator can be different people. B2B:
  industry, size, workflow, tools, purchasing authority, budget. B2C: habits,
  motivation, context, how they buy → `users.md`.
- **Jobs** (deep) — "When <situation>, I want to <motivation>, so I can
  <outcome>", functional, emotional or social, only where it clarifies →
  `users.md`.
- **Workflow and alternatives** — manual work, software, spreadsheets,
  messaging, staff, outsourcing, workarounds, doing nothing. What works, what
  frustrates, what they pay, what switching costs → `vision.md § Problem`;
  `competitors.md` in deep.
- **Value proposition** — the outcome, for whom, and why it beats today's
  alternative. "AI-powered", "better UX", "more efficient" or "innovative"
  are not benefits: ask which measurable benefit backs them →
  `vision.md § Value proposition`; unproven claims become hypotheses.
- **Viability** (deep) — who pays and why, what they spend today, evidence
  of willingness to pay, the pricing assumption, cost drivers, acquisition
  channels, distribution. For AI products, when relevant: inference and
  platform costs, human fallback, accuracy needed, support load, provider
  dependency. No financial projections without data →
  `vision.md § Value proposition`, hypotheses.
- **Vision** — the long-term customer and business outcome, principles,
  constraints, non-goals, independent of implementation → `vision.md`.
- **Success signals** — early, measurable signs the opportunity is real
  (pilot sign-ups, current spend, frequency, time saved). Final metrics
  belong to definition → `vision.md § Success signals`.

## Asking

- Use what the user has said. Resolve references ("this competitor",
  "them") against what was just named; a competitor can be a product, a
  feature of one or a workaround. When a reference stays ambiguous, take the
  likeliest reading, say which in one line and go on. Every segment,
  alternative, competitor or figure the user mentions is recorded,
  attributed to them, and never asked for again. Ask only for what is still
  unknown.
- One to three related questions per turn, those that remove the most
  uncertainty; one when in doubt. Never unrelated questions together.
- Past behavior over predictions, real examples over opinions. No leading
  questions.

  Weak: "Would restaurants pay for an AI assistant that answers customers?"

  Strong: "Think of the last time a restaurant lost an order because it
  replied late. What happened? How do they handle those messages today? Have
  they already paid for anything to fix it?"

- Say why a question matters when that is not obvious. When the evidence
  supports an answer, recommend it instead of asking.
- Accept partial answers. Let the user defer. Never ask permission to
  continue.
- At the end of a dimension block, recap in three to five lines together
  with the next question.

## Challenging

When an assumption is weak, say in a few lines: the concern, its impact if
wrong, the evidence that is missing and a cheap way to get it. Then record
it as a hypothesis and move on. Raise real concerns only: no praise by
default, no objections for show. Disagree once; the user decides.

## Redirects

| Signal | Do |
| --- | --- |
| Talks stack, frameworks or agents | Keep what the user states as a constraint in `vision.md § Constraints` and the rest in `§ Ideas raised`, then return to the customer: "That gives us a useful implementation direction. Before deciding how many agents we need, which customer interactions take the most manual effort today?" |
| "I don't know" | If it matters, say why; record it as an open question, or as a hypothesis with a way to find out; continue with an independent topic. Never fill it in. |
| Defers a topic | Open question with its owner; continue. Only P1 ground keeps discovery open. |
| Wants definition now | Stop interviewing. In one or two lines, name what P1 still lacks and the risk of going on. Propose a concrete working assumption for it, drawn from what is saved or said, as a single yes-or-no question. Ask nothing else: what the product should do belongs to definition. On yes, record it where it belongs (a segment in `users.md`) with a hypothesis for its risk; then close (`../SKILL.md § Close`). Never block. |
| Brings new evidence | Log it as evidence first, then weigh it (`evidence-and-validation.md § Contradictions`). |
| Several segments, no primary | Ask which to serve first, recommending from the evidence; the others become secondary. |

## Research

In deep, or whenever a competitor is named. Read the facts, do not ask for
them: with web tools (or a sub-agent), look at direct and indirect
competitors and substitutes, their positioning, public pricing, limitations,
customer complaints and underserved segments. Prefer primary sources: the
vendor's site, pricing page, documentation, app-store listing. Record each
finding with its source name, URL and access date, and keep our
interpretation apart (`documents.md § research/competitors.md`). Never invent
market size, prices, reviews, customer counts, market share or statistics.
Without web access, write the gap in `competitors.md`, compare the
alternatives the user named from what they know, attributed to them, and go
on.
