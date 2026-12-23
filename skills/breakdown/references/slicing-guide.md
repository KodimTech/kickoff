# Slicing guide

How breakdown turns approved requirements into epics and stories. The approved
scope is the only source: what it does not say is a gap to name, never a blank
to fill.

## Epics

One per capability or customer journey, named by the outcome it gives. Never
by layer, team, screen or release phase. An epic exists because its stories
reach one result together.

## Stories

A story is a vertical slice: one actor, one trigger, one result that can be
shown on its own. Write the shortest useful path from end to end first, then
variants, then failures and recovery.

- **Requirements and stories do not map one to one.** One requirement gives
  several stories when it has several results; several requirements share one
  when they produce a single indivisible result.
- **Keep together** criteria that only make sense together. A negative case
  normally lives in the story whose behavior it limits.
- **Split** when the actor, the result, a dependency or the behavior to check
  changes.
- **Titles name an action the actor completes** ("Add an available variant"),
  never a task ("Create the cart model", "Add the endpoint", "Write tests").
- **An enabling item** exists only when an approved outcome needs it and it has
  criteria someone can observe. Name that outcome.
- **Include what the source confirms** and is easy to miss: who may do it, what
  happens when it fails, what must be counted for a metric.
- **Manual steps stay manual.** Say who acts when the source does; when it does
  not, leave it unsaid and name the gap only if a story depends on it.

## Acceptance

Concrete pass or fail cases derived from the active criteria and the rules they
name, with their exceptions and values. State the starting situation and the
observable result, so two testers reach the same verdict. Do not copy the
requirement or add a case the source does not support. A criterion whose
meaning is not settled goes under `Open question`, not in `Acceptance` or
`Covers`.

## Dependencies and order

- A dependency is what a story needs another one to **deliver**. A preferred
  order, shared data or a convenient fixture is not one.
- Reduce dependencies between requirements to the smallest one between stories.
  No dependency between whole epics and no chain just to fix an order.
- **An included story needs excluded work.** A confirmed manual alternative in
  the source takes its place: name it as a prerequisite, with who acts. With
  none, report the conflict (the included ID, the excluded one and why) for
  `mvp`; never add the excluded work, and leave out only what depends on it. A
  requirement whose criteria all depend on it gets no story, not one with the
  gap under `Open question`: P4 stays missing.
- **Possible parallel groups** come from the graph: stories with no path
  between them, and what must be delivered before each group starts. Say
  "possible": shared code or people are not visible here. A published ticket is
  not delivered work; without a reliable execution state, report only the
  structure. Never call a story ready for development.
- Order, priority and relative size (`S`, `M`, `L`) only when a source or the
  graph supports them. A size is an estimate: mark it `provisional`. Never time.

## Example

Illustrative; never copied into a product. In scope: H2 browse the catalog, H5
add to the cart (AC1 first time, AC2 the same variant again, AC3 unavailable),
H6 see the cart. Payment is deferred.

- `E2. Build a shopping cart`
- `S7. Add an available variant` depends on S3, which exposes the variant and
  its availability. Adding creates one line with quantity one (H5 AC1); adding
  it again increases that line (H5 AC2); an unavailable variant leaves the cart
  as it was and says so (H5 AC3). Out of scope: payment.
- `S8. Inspect the cart` covers H6. It depends on S7 only if S7 delivers
  something it needs; needing test data is not a dependency.

Not three stories for AC1, AC2 and AC3, and not "cart table", "cart endpoint"
and "cart screen".
