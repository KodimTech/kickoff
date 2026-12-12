# Interview protocol

Ask one question per turn, then end the turn and wait for the answer. The next
question comes from that answer: follow up on it — why, an example, the last time
it happened, how the other role finds out — until it is concrete enough to write
down or the user says they cannot answer. Only then move to the next topic. Never send a
batch of questions.

The interview must cover the ground below, in this order, before it ends. When
a stretch closes, return something to the user (a summary, a finding, a draft
section) together with the next question.

## Asking

- **Interactive by default.** Every question after the first goes through the
  runtime's interactive question tool when it has one: a short title and 2–4
  options drafted from what the user has already said, each with a one-line
  consequence, the recommended one first. The user can always answer in their
  own words instead of picking. Without such a tool, ask the same question in
  chat in the format of `../../../references/grilling.md` § Questions and end
  the turn.
- **Prose only when options would be guesses:** the first question, and the
  walk through the primary user's day in *Detail*. One or two lines, no list of
  sub-questions.
- **No preamble.** Do not report the state of the folder or of the file; ask.

## Pitch — the first question

Ask in one or two lines what they want to build and for whom. Nothing else in
that turn.

Then recover each of these with its own question, skipping any the answers
already covered:

- the problem and who feels it today
- how they solve it now (spreadsheet, chat group, another product, nothing)
- why this person, why now
- what must be true in three months to call it a success

## Competitor (no question)

If a competitor is named or obvious, read its site, pricing, and app-store
listing. Report in 3–5 lines what it offers and where the gap is: feature,
experience, or business model. Never ask the user to describe what you can read.

## Shape

One question per intent. Adapt wording to the domain; keep the intent:

| Intent | Why it matters |
|---|---|
| Who pays and who decides | Defines the product and the sales motion |
| First customer segment | Prevents building for everyone |
| Real pilot available | No pilot is a risk to record |
| Must-have notification channel | Push implies an installable app; constrains the technical design |

## Detail

Frame it once: "answer as if I were a partner who doesn't know the context."
One topic at a time, with follow-ups:

1. What concretely fails in what they use today? Ask for the last month, and
   ask about the other roles (operator, buyer), not only the user's own.
2. The primary user's day as a flow of information: what happens, who records
   it, how and when the other side finds out, what they do with it. → requirements.
3. What will they not do in v1 even if the competitor has it? → non-goals.
4. Constraints: expected price and reference point, devices, connectivity,
   who builds it, external deadlines.

## No open questions

The PRD ends with none. Never park a question you have not asked. Before the
proposals, ask every question still open, one per turn; each answer moves into
the requirement or section it belongs to and leaves the table.

When the user cannot answer — "I don't know", or a third party owns the answer —
do not leave it open and do not assume for them. Ask which working assumption the
product is built on, with options and a recommendation; leaving the affected
requirement out as a non-goal is always one of the options. Record their choice
under `Constraints and assumptions`, and add a `Risks` row saying what changes if
the assumption turns out false and who can confirm it.

## Proposals to correct

Never ask "how will you measure success?"; it rarely has an answer. Instead,
present in one message:

- 3–5 metrics derived from the requirements, each with target and measurement,
  marked as proposed
- the drafted non-goals, for the user to strike or add to
- the 1–3 product decisions the draft made on their behalf

Ask for corrections, not approval. A reverted non-goal becomes a candidate requirement.
The interview ends when the user has confirmed the metrics and non-goals and
no question is open.

## Redirects

| Signal | Action |
|---|---|
| User describes the technical solution | Record it under `Technical notes`; return to the product question |
| User says "I don't know" | Ask for a working assumption per § No open questions; name the third party who can confirm it |
| User wants everything in v1 | Remind them requirements are candidates; `mvp` decides |
| More than 15 requirements | Likely two products; ask which comes first |
