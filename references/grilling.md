# Grilling

Read by `define` and `mvp` for the format of their questions. It sets how open
decisions are put to the user; what counts as essential stays with each skill's
own policy.

> Adapted from **grilling** in mattpocock/skills —
> https://github.com/mattpocock/skills — MIT License.

## The design tree

Interview until you and the user share one understanding. Every decision branches
into the decisions that hang off it. The **frontier** is every decision whose
prerequisites are settled: what can be asked now without guessing at an answer
not yet heard.

## Questions

Ask one question per turn: the one on the frontier whose answer unlocks the
most. Use the runtime's interactive question tool when it has one; otherwise ask
in chat and end the turn.

```
❓ **<title>**: <body; options as a list when there are any>

➡️ <recommended answer>
```

- Give each question a title and a recommended answer the evidence
  supports. When none does (two sources disagree and nothing shows which
  governs), give what each option would change instead; the user chooses.
- Multiple choice where the options are known.
- Word each question so "yes" accepts the recommendation.
- A question that depends on another still open waits for its answer.
- After each answer, recompute the frontier and ask the next.

## Facts are yours, decisions are theirs

Never ask the user what you can read — a competitor's site, a document or link
they point to. Look it up first; a sub-agent with a fresh context may fetch facts
where the runtime has one. Only the questions downstream of a pending lookup wait
for it. Business, product and trade-off decisions go to the user, each with its
recommendation where the evidence supports one.

## Done

The frontier is empty: every branch visited, nothing silently assumed.
