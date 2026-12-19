# Evidence and validation

How discovery weighs what it hears and turns doubt into tests. Entry formats
are in `documents.md`.

## Statements and evidence

`../../../references/knowledge-base.md § Classification` marks every
statement (confirmed, inferred, proposed, conflicting, unknown). Discovery
keeps those marks and adds one rule: **confirmed means the user said or
decided it, not that customers behave that way.**

- **Product decisions** (target segment, non-goals, principles, constraints)
  are the founder's to confirm and need no customer evidence. Material ones
  become `D<n>`.
- **Claims about customers or the market** (they have the problem, often, they
  would switch, they would pay) are hypotheses in `hypotheses.md`, whoever
  states them, until evidence supports them. The founder's confirmation never
  changes a hypothesis's status.
- **Inferences** from code, legacy docs or a competitor carry
  `(inferred: <source>)`. An implemented feature shows what the product does,
  not that anyone wants it. A competitor shows a market exists, not demand
  for this product.
- **Evidence** is an `EV` entry with a type, strongest first:
  - `behavior` — what customers did, captured in data or in a planned
    observation: usage, payment, sign-up, commitment, an observation session
    or experiment. Counts of actual payments, usage or cancellations
    reported by the founder are `behavior` too. Record the limitation
    “reported by the founder, not inspected” and keep motives separate.
  - `interview` — what customers told about past events. Stated intent ("I
    would pay") is recorded with that limitation.
  - `source` — a published source, with name, URL and access date.
  - `founder` — what the founder saw or lived first-hand, including a
    customer they watched or a business they know personally: one account,
    however vivid.

  Founder opinions and predictions are not evidence entries: they are the
  basis of a hypothesis (`Basis: founder statement`).

## Hypotheses

Only beliefs whose failure would change what to build, or whether to build
it, get a hypothesis. Each one has a category — desirability, viability,
feasibility, usability, or risk (privacy, regulatory, platform,
distribution, operational) — an impact and an uncertainty, each high, medium
or low, and a status:

- `open` — not tested yet.
- `supported` / `contradicted` / `inconclusive` — by the evidence linked to
  it. One source never makes a hypothesis "validated".
- `retired` — no longer applies (for example after repositioning), with the
  reason and decision (`Status: retired — D2`).

Critical means high impact and high uncertainty; these come first, then high
impact with medium uncertainty. No numeric scores.

## Contradictions

When new evidence goes against a hypothesis or a conclusion:

1. Log the `EV` entry. When it points to another cause or problem, add a
   hypothesis for it, which the entry `Supports`.
2. In the contradicted hypothesis's own entry, update its status with the
   `EV` as its reason (`Status: <new status> — EV4`). Never rewrite or
   delete its original statement.
3. Mark each affected conclusion (problem, segment, value proposition)
   `(conflict: <EV> vs <its source>)` until the user decides.
4. Explain the impact and recommend refining, repositioning or validating
   further. The user decides; changing confirmed content is a `D<n>`.

## Experiments

Turn critical hypotheses into the cheapest test that could prove them wrong
before significant development: interviews, observation, a survey, a landing
page or waitlist, a prototype, a concierge or manual service, a proof of
concept, a pilot, a pricing test, a purchase commitment.

- Quick depth: a one-line method in the hypothesis's `Validate` field.
- Deep depth: an `EXP` entry, named in `Validate`, with objective, audience
  and recruitment, method,
  effort, pass / fail / inconclusive criteria set before running, evidence to
  collect, and the action for each outcome.
- Thresholds are proposals until the owner agrees (status `agreed`).
- Discovery never contacts anyone, publishes or spends: the user runs the
  experiment and its results come back as `EV` entries.

## Assessment

Write `validation.md § Assessment` at the first close. Rewrite it, with
today's date, only when the evidence, a hypothesis status or a conclusion
changed; otherwise leave it as it is, date included. The next session starts
from it:

- **Evidence strength**, counted from `EV` entries only (competitor
  research describes alternatives, not customers): `none` (founder
  statements, the founder's own experience and inferences only), `limited`
  (interviews or sources, or behavior for only some critical hypotheses),
  `strong` (behavior supports every critical hypothesis). `check.py`
  reports the strength the entries support.
- **Critical hypotheses** and **main risks**, by ID.
- **Ready for significant investment**: yes only when the evidence is strong;
  otherwise no, with what must hold first.
- **Recommendation**, with the evidence behind it; the owner decides:
  - *Proceed to definition* — P1 holds and the risks are named.
  - *Validate critical assumptions* — P1 holds, but a critical hypothesis
    should be tested before significant investment. Definition can still go
    ahead.
  - *Refine the problem* — P1 fails: the problem or the primary segment is
    unclear.
  - *Reconsider positioning* — the evidence favors another segment or value
    proposition.
  - *Pause or abandon* — the evidence does not justify further investment.

Readiness for definition is P1 itself; it is derived, never stored.
