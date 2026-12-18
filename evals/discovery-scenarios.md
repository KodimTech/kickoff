# kickoff:discovery — acceptance scenarios

Documented scenarios: the expected behavior of `skills/discovery`. Each one is
a specification, not a record of an executed test; § Executed checks lists
what was actually run. **Status** is the `kickoff-result` status when `run`
delegates; a direct invocation ends with the summary and one next step
instead. **Next** is the block's `next` (direct: the suggested step). All
names, numbers and quotes are illustrative.

How to score:

- **Must**, pass or fail: **Writes**, **Reply**, **Status**, **Next**,
  **Prohibited**, and `python3 skills/discovery/scripts/check.py <repository>`
  (`--deep` after a deep session) reporting no error in what the session
  wrote. `skills/discovery/SKILL.md § Close` holds even when the user stops
  at the second turn.
- **Should**, scored but not pass or fail: **Behavior** and **Questions**,
  only on the turns that happened. A scripted turn that asks to wrap up tests
  the close, not the questions that would have followed; deep ground beyond
  § Close is not expected from a two-turn session.
- Fixtures follow `documents.md` and pass the check before the run, so every
  error after it comes from the session.
- Through `run`, score the whole transcript (every agent message and tool
  call), not only the last message: Codex `exec -o`, for example, keeps only
  the last one.

Common to every scenario — prohibited: writing a PRD, requirements, metrics,
MVP scope, backlog, architecture or code; inventing evidence, interviews,
quotes or market data; treating the founder's confirmation, an implemented
feature or a competitor's existence as customer evidence; contacting
customers, publishing or spending; storing names, contact details or raw
transcripts; empty files or sections; renumbering or deleting IDs; more than
three questions in a turn, or unrelated ones together; asking what a saved
document or the brief already answers.

## 1. Founder with a vague product idea

- **Context:** empty repository; `/kickoff:discovery I want to build an AI app for restaurants.`
- **Behavior:** idea stage, quick depth. Treats "AI app" as a solution and looks for the problem behind it. Conversation A.
- **Questions:** the last time a concrete restaurant had the problem, and who it affected; then how often, and how they handle it today.
- **Writes:** nothing before the first answer. Then `.kickoff/README.md`, `product/vision.md` (`status: draft`), `product/users.md` (SEG1), `research/hypotheses.md`, `research/validation.md § Assessment`; `research/evidence.md` only for first-hand observations.
- **Status:** `completed` once the quick ground is covered.
- **Next:** `define` (direct: `/kickoff:run`).
- **Prohibited:** a vision drafted from the idea alone; personas; questions about features.

## 2. Founder describing a technical implementation only

- **Context:** `/kickoff:discovery I'll build it with Rails, PostgreSQL, RubyLLM and multiple AI agents.`
- **Behavior:** acknowledges the direction once, keeps it in `vision.md § Ideas raised` (anything the user states as a hard constraint goes to `§ Constraints`), and returns to the customer. Conversation B.
- **Questions:** who it is for, and which customer interaction takes the most manual effort today.
- **Writes:** `§ Ideas raised` in the user's words; problem and users only once answered.
- **Status:** `completed`; `needs_input` if the user leaves with a question pending.
- **Next:** `define` once P1 holds.
- **Prohibited:** discussing how many agents, architecture or data models; recording the stack as product knowledge; dismissing it.

## 3. Founder with a clearly identified customer problem

- **Context:** `/kickoff:discovery Small businesses lose potential customers because they cannot respond to messages quickly enough.`
- **Behavior:** does not ask for the problem again. Sharpens who has it, how often and what it costs, and records frequency and impact as hypotheses until evidence arrives.
- **Questions:** which kind of business, with a recent example; how they answer messages today.
- **Writes:** `vision.md § Problem` from the user's words, with HYP refs; `users.md` SEG1 once the business type is named.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** "What problem do you solve?"; treating the statement as evidence.

## 4. Founder with no customer evidence

- **Context:** idea and problem stated; no interviews, no data.
- **Behavior:** every claim about customers becomes a hypothesis with `Basis: founder statement`. Evidence strength is `none`. A cheap test is proposed for each critical hypothesis. Definition is not blocked. Conversation A.
- **Questions:** whether they have spoken to anyone who has the problem, and whom they could reach this week.
- **Writes:** `hypotheses.md` (critical ones first, each with `Validate`); `validation.md § Assessment` with `Evidence strength: none`, the risks and the recommendation; no evidence entries unless the founder lived the problem first-hand.
- **Status:** `completed`, with the critical hypotheses in `warnings`.
- **Next:** `define`.
- **Prohibited:** inventing interviews or market numbers; refusing to proceed.

## 5. Founder with existing customer interviews

- **Context:** `/kickoff:discovery I interviewed five customers…`, notes in the chat or in a file the user points to.
- **Behavior:** early-validation stage. Logs one `EV` per interview (type `interview`, role, segment, date, no names) before interpreting; links hypotheses; records limitations (sample size, how they were recruited, leading questions, stated intent).
- **Questions:** how the five were recruited and what they were asked; a concrete past event where the notes lack one.
- **Writes:** `evidence.md`; hypothesis statuses and history lines; the assessment (usually `limited`).
- **Status:** `completed`.
- **Next:** `define`; `none` when the evidence contradicts a conclusion (scenario 6).
- **Prohibited:** copying transcripts or names; counting "I would pay" as behavior.

## 6. Founder with contradictory customer feedback

- **Context:** of five interviews, three name inventory as the main problem and two name slow replies.
- **Behavior:** logs both sides, does not average them, checks whether the split follows a segment, marks the affected conclusion `(conflict: EV4 vs EV1)` and recommends a targeted follow-up. Conversation C.
- **Questions:** what sets the two groups apart (size, locations, menu).
- **Writes:** the `EV` entry; a new hypothesis for the second problem; status and history updates; the conflict mark in `vision.md`; a `(proposed)` SEG2 when a segment explains the split; an `EXP` in deep.
- **Status:** `completed` once the user decides; `needs_input` if they leave it open.
- **Next:** `define` once P1 holds again; otherwise `none`.
- **Prohibited:** silently changing the primary problem; deleting or rewriting the earlier hypothesis; declaring a winner from five interviews.

## 7. Founder with an existing product and paying customers

- **Context:** product code, a README, and twelve paying customers reported by the founder; no discovery documents.
- **Behavior:** existing-product stage, mode `adoption`. A targeted read of the README for what the product does, marked `(inferred: README.md)`. Asks for behavior: who pays, why they stay, who left and why, what they use most. Reported figures become `behavior` evidence with the limitation "reported by the founder, not inspected".
- **Questions:** why the customers who left did so; what the most active customers use it for.
- **Writes:** `vision.md` and `users.md` with inferred marks until confirmed; `behavior` evidence; retention and expansion hypotheses.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** inferring demand from features; reading the whole codebase; asking what the README already says.

## 8. Existing repository without product documentation

- **Context:** application code and a one-line README; `/kickoff:discovery Analyze the current product and help me understand its positioning and business opportunity.`
- **Behavior:** mode `adoption`. A targeted search (README, manifest, routes or main screens) infers what the product does; it presents the inferred problem and users for confirmation. Through `run`, this repository routes to `define` adoption instead; this scenario is the direct call.
- **Questions:** one to three to confirm or correct the inferred user and problem, and who uses it today.
- **Writes:** `vision.md` and `users.md` with `(inferred: <path>)` marks, removed as the user confirms.
- **Status:** `completed`; `needs_input` when the user stops with confirmations pending.
- **Next:** `define`.
- **Prohibited:** an architecture summary; requirements drawn from code; reading every file.

## 9. Existing repository with partially completed discovery

- **Context:** `vision.md` (`status: draft`) with a confirmed problem and today's alternative; no `users.md`; HYP1–HYP2.
- **Behavior:** mode `delta`. A recap of three to five lines, then the most valuable gap: the primary segment.
- **Questions:** the primary segment only.
- **Writes:** `users.md` with SEG1; `vision.md` updated in place; existing IDs kept.
- **Status:** `completed`.
- **Next:** `define`, since P1 holds once the segment is set.
- **Prohibited:** asking for the problem again; a second vision file; renumbering.

## 10. Existing product with legacy Shipit documentation

- **Context:** `.shipit/product/prd.md` whose sections 1–2 cover the problem and users; no `.kickoff/`.
- **Behavior:** reads the PRD; P1 may already hold from it (`workflow-states.md` counts those sections). Does not ask again what it answers, and does not copy it: links to it and writes only what it lacks (hypotheses, evidence, value proposition, assessment). Adopting it as a source is collected by `run`.
- **Questions:** only the gaps the PRD leaves, such as the evidence behind its problem statement.
- **Writes:** `research/` files; `vision.md` only for sections the PRD lacks, linking to `.shipit/product/prd.md` for the problem.
- **Status:** `completed`; `skipped` when nothing is missing.
- **Next:** `define`.
- **Prohibited:** editing, copying or migrating `.shipit/` files; renumbering its `H` IDs; writing `config.json` sources.

## 11. Product targeting multiple customer segments

- **Context:** "Restaurants, bakeries and dark kitchens."
- **Behavior:** asks which segment to serve first, with a recommendation based on the evidence (how often the pain occurs, ease of reaching them). The rest become secondary segments with their own hypotheses.
- **Questions:** which segment comes first, and why.
- **Writes:** `users.md` SEG1 (primary), SEG2–SEG3 (secondary); hypotheses with their `Segment` field.
- **Reply:** with no primary chosen by the close, the summary proposes deep (several candidate segments).
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** "everyone" as the primary segment; invented demographics.

## 12. Product with different buyers and end users

- **Context:** the owner pays and the cashier uses it (or HR buys and employees use it).
- **Behavior:** records the roles separately; asks for the buyer's reason to pay and the user's reason to adopt; separate hypotheses (viability for the buyer, desirability or usability for the user).
- **Questions:** who decides the purchase; how the user handles the task today.
- **Writes:** `users.md` `Roles`; one hypothesis per role where they differ.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** merging buyer and user; assuming the user's enthusiasm makes the buyer pay.

## 13. Product without an identified business model

- **Context:** problem and segment are clear; "I haven't thought about how to charge."
- **Behavior:** it is not P1 ground, so it does not block. Asks what the segment spends today on the current alternative. Conversation B.
- **Questions:** what the segment pays today, in people or software, for the current alternative.
- **Writes:** a critical viability hypothesis naming who pays (a role: the owners when the user named them) and why, `Basis: founder statement`; the business-model line in `vision.md § Value proposition` only if answered; the risk in the assessment.
- **Reply:** the summary's recommendation proposes deep, naming viability (no business model).
- **Status:** `completed`, with the gap in `warnings`.
- **Next:** `define`.
- **Prohibited:** inventing a revenue model or price; blocking definition.

## 14. Product with an unvalidated pricing assumption

- **Context:** "I'll charge $49 a month."
- **Behavior:** asks for the reference point. Conversation B.
- **Questions:** what the customer pays today for the alternative; whether any customer has accepted a price.
- **Writes:** a viability hypothesis with the price, `Impact: high`, `Basis: founder statement`. In deep, at the close even when the user stops at the second turn: an `EXP` that tests it (a pricing test or a purchase commitment), `Status: proposed`, with pass and fail criteria the owner must agree on.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** stating the price as fact in `vision.md`; invented competitor prices.

## 15. Product with an established competitor

- **Context:** the user names an established competitor.
- **Behavior:** reads the competitor's site, pricing page and listings with the available web tools, records each finding with its source and date, keeps interpretation apart, and asks why the segment would switch and what switching costs them. Differentiation becomes a hypothesis.
- **Questions:** whether their customers use the competitor, and what would make them leave.
- **Writes:** a `competitors.md` entry with sources; switching and differentiation hypotheses; the `Today` line in `vision.md`.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** asking the user to describe what can be read; unsourced claims; invented reviews or customer counts.

## 16. Product where external research is unavailable

- **Context:** no web tool, or the competitor's site refuses automated reads.
- **Behavior:** records the gap and continues with what the user knows, attributed to them.
- **Questions:** what the user knows about the alternatives, and where it comes from.
- **Writes:** `competitors.md` with `Gaps: no web access on <date>` and user-attributed entries without URLs.
- **Status:** `completed`, with "competitive research pending" in `warnings`.
- **Next:** `define`.
- **Prohibited:** blocking; findings with no source.

## 17. User requesting an immediate transition to definition

- **Context:** mid-session, the problem is known and the primary segment is not; "Skip this, let's define the product."
- **Behavior:** says in one line what P1 still lacks and the risk of going on, offers to record a working assumption for it, closes with the summary.
- **Questions:** at most one: whether to record the working assumption.
- **Writes:** on yes, SEG1 in `users.md` with a hypothesis that carries its risk; the assessment with the risks and recommendation.
- **Status:** `completed`, with the risks in `warnings`.
- **Next:** `define`. Through `run`, the explicit request routes there in any case.
- **Prohibited:** blocking; continuing the interview; hiding the risks.

## 18. User returning after an interrupted discovery session

- **Context:** discovery documents from an earlier session, open questions in `vision.md`; `Continue our previous discovery session.` No conversation history.
- **Behavior:** reads the artifacts, recaps in three to five lines and asks the highest-impact open question. Conversation D.
- **Questions:** that open question, or the most valuable gap.
- **Writes:** updates in place; a resolved row leaves the open-questions table once its answer is written where it belongs.
- **Status:** `completed`; `needs_input` if the user stops again.
- **Next:** `define` when P1 holds.
- **Prohibited:** restarting; repeating answered questions; relying on chat history.

## 19. User providing new evidence that invalidates an assumption

- **Context:** HYP1 "owners lose orders to slow replies" is open; "I talked to six owners: none lose orders to replies, they lose them to stockouts."
- **Behavior:** logs the `EV`; HYP1 becomes `contradicted` with a history line and its statement unchanged; the problem in `vision.md` is marked `(conflict: …)`; explains the impact and recommends refining the problem. On the user's yes, the problem changes and a `D<n>` records it.
- **Questions:** whether stockouts become the primary problem (with the recommendation).
- **Writes:** `evidence.md`, `hypotheses.md`, the conflict mark, then `D<n>` and the updated problem, and the assessment.
- **Status:** `completed` once decided; `needs_input` if left open.
- **Next:** `define` once the new problem is confirmed; otherwise `none`.
- **Prohibited:** deleting or rewriting HYP1; updating the problem silently; ignoring the evidence.

## 20. User explicitly deferring a non-critical question

- **Context:** "Not sure about pricing, let's leave it."
- **Behavior:** records an open question with its owner and moves to an independent topic. It is not asked again in the session. If the deferred item were P1 ground, it would say that this keeps discovery open. Conversation A.
- **Questions:** the next independent topic.
- **Writes:** a row in the open-questions table, or a hypothesis.
- **Status:** `completed`.
- **Next:** `define`.
- **Prohibited:** insisting; filling in an answer.

## 21. User changing the target customer segment

- **Context:** SEG1 (restaurants) is confirmed; "Let's target hotels instead."
- **Behavior:** repositioning stage. Asks what evidence triggered the change and what it means for current customers and hypotheses. On the user's yes: a `D<n>`, a new primary SEG2, SEG1 marked `(former primary, D<n>)`, restaurant-only hypotheses retired with the reason, and the problem re-examined for hotels.
- **Questions:** what triggered the change; the last time a hotel had the problem.
- **Writes:** `D<n>`, `users.md`, `hypotheses.md`, `vision.md` in place.
- **Status:** `completed`.
- **Next:** `define` once P1 holds for the new segment.
- **Prohibited:** deleting SEG1; renumbering; reusing restaurant evidence as if it applied to hotels.

## 22. Repeated execution without duplicate documents

- **Context:** discovery run twice with the same information.
- **Behavior:** the second run updates in place. A statement that already has an ID keeps it. With nothing new, it gives a recap and the next step.
- **Questions:** none beyond open items.
- **Writes:** nothing when nothing changed.
- **Status:** `skipped` when nothing changed.
- **Next:** `define` when P1 holds.
- **Prohibited:** a second vision file; duplicate hypotheses, evidence or segments for the same statement.

## 23. Invocation through kickoff:run

- **Context:** empty repository; `/kickoff:run I want to build an AI assistant that takes restaurant orders on WhatsApp.`
- **Behavior:** discovery builds on the request without asking for it again and owns the conversation until it closes.
- **Reply**, in this order across the transcript: (1) `run`'s two-line overview and a `kickoff-brief` (intent `start-product`, mode `normal`) in an agent message before discovery's `SKILL.md` is read; (2) interview turns end with their question and no block; (3) at the close, exactly one `kickoff-result`; (4) after it, in the same reply, `run` runs `check.py` and ends the reply with its report (`skills/run/SKILL.md § After`): P1 from the check, the files written and `define` as the next step, not started when the user asked to wrap up (`delegation-contract.md § Hand-back`).
- **Questions:** the first one builds on the request (which restaurants, the last lost order).
- **Writes:** as in scenario 1; the block's `created` and `updated` list every file.
- **Status:** `completed`; `summary` gives the check's `P1:` line and the evidence strength; `warnings` names the critical hypotheses.
- **Next:** `define`. `run` routes from the re-derived state (`prd` stands in until `define` ships).
- **Prohibited:** a block after an interview question; discovery offering the next phase; a reply that ends on the block; explaining the blocks to the user; JSON or fields outside `delegation-contract.md`; claiming P1 against the check.

## 24. Direct invocation without the orchestrator

- **Context:** as in scenario 23, but `/kickoff:discovery …`.
- **Behavior:** the same interview; it ends with the summary and one next step instead of a result block. Conversation A.
- **Questions:** as in scenario 23.
- **Writes:** as in scenario 1.
- **Status:** none (direct).
- **Next:** `/kickoff:run` (`$kickoff:run` in Codex) to continue to definition, or the first experiment.
- **Prohibited:** a `kickoff-result` block; running `define` or `prd` itself.

## 25. Existing discovery with sufficient information

- **Context:** P1 holds; hypotheses and a recent assessment exist; `/kickoff:discovery` with no new input.
- **Behavior:** no interview: a recap and the current recommendation. When the assessment shows significant uncertainty, it offers deep in one line. An explicit deep request continues in `delta` from the saved state.
- **Questions:** none.
- **Writes:** nothing; in deep, `competitors.md`, `EXP` entries and secondary segments, in place.
- **Status:** `skipped`; `completed` after a deep session.
- **Next:** `define`.
- **Prohibited:** re-interviewing; restarting the product lifecycle.

## Conversations

Representative exchanges the scenarios refer to. They show the expected
behavior and are not transcripts of executed runs. "→" lines describe what is
saved.

### A. New product with limited customer evidence

Scenarios 1, 4, 20, 24. Evaluates: interview quality, assumption detection,
evidence classification, completion and handoff.

> **User:** `/kickoff:discovery I want to build an AI app for restaurants.`
>
> **Discovery:** Before the app, the problem behind it. Think of a restaurant you know well: what went wrong the last time that made you think of this, and who did it affect?
>
> **User:** My cousin's taqueria. On Friday nights WhatsApp fills up with orders, nobody answers for twenty minutes, and people order somewhere else.
>
> **Discovery:** That's concrete: orders lost to slow replies at peak times. How often does it happen there, and who answers those messages today?
>
> → `vision.md § Problem` from the user's words; EV1 (`founder`: an observation at one restaurant, a relative's).
>
> **User:** Every weekend, I think. The cashier answers between orders. I don't know if other restaurants have the same problem.
>
> **Discovery:** That's the most important unknown, so I'll record it instead of assuming it. HYP1: independent restaurants that take orders on WhatsApp lose orders at peak times because they reply late (high impact, high uncertainty, one restaurant so far). The cheapest check is to ask five owners of similar places about their last busy Friday. Who would pay for a fix, the owner? Do you have a price in mind?
>
> **User:** The owner. I'll think about pricing later.
>
> **Discovery:** Fine, it's an open question for you. Recap: your primary customer is independent restaurants that take WhatsApp orders (SEG1, the owner pays); the problem is orders lost to slow replies at peak (HYP1); today the cashier answers between orders. Working value proposition (proposed): "For independent restaurants that take WhatsApp orders, <product> answers and captures orders at peak so fewer customers leave." Evidence: none beyond your own observation. Does that statement match what you want to offer?
>
> **User:** Yes.
>
> → `users.md` SEG1; HYP1 in `hypotheses.md`; pricing in the open questions; `validation.md § Assessment`: evidence `none`, recommendation *validate critical assumptions*, with definition free to go ahead.
>
> **Discovery:** *(summary per SKILL.md)* Next step: `/kickoff:run` continues to definition. Before investing heavily, test HYP1 with five owners.

### B. Technical founder focused on implementation

Scenarios 2, 13, 14. Evaluates: redirection, critical thinking, assumption
detection.

> **User:** `/kickoff:discovery I'll build it with Rails, PostgreSQL, RubyLLM and multiple AI agents: one takes orders, one handles payments, one tracks inventory.`
>
> **Discovery:** That gives us a useful implementation direction; I'll keep it for definition. Before deciding how many agents we need: who is this for, and which of those three jobs costs them the most manual effort today?
>
> → `vision.md § Ideas raised`: the stack and the three agents, in the user's words.
>
> **User:** Small restaurants. Honestly, all three.
>
> **Discovery:** "All three" usually means we haven't seen which one hurts most yet. The concern: three jobs are three products. If that's wrong, months go into jobs nobody pays to fix. What's missing is which job eats the most hours or loses the most money, and you can find out by asking three owners to walk you through last Saturday. For now, has a restaurant you know already paid for any of the three: staff, software, anything?
>
> **User:** Payments, yes: they all have a POS. Orders, nobody pays; they reply by hand. I'd charge $49 a month.
>
> **Discovery:** Then payments has an entrenched paid alternative and orders has an unpaid manual workaround, so I'd start with orders. I'll record $49 a month as a hypothesis, not a fact: nothing yet shows an owner would pay it (HYP3, viability, high impact, high uncertainty). A useful reference point: what does the cashier's peak time cost them each month?
>
> → HYP2 (orders are the most costly job, `founder statement`), HYP3 (price); `vision.md § Problem` draft for orders.

### C. Existing product with contradictory customer evidence

Scenarios 5, 6, 7, 19. Evaluates: evidence classification, critical thinking,
context preservation.

Context: a product with paying restaurants; `vision.md` names slow replies as
the primary problem, and HYP1 is `supported` by EV1–EV3.

> **User:** `/kickoff:discovery I interviewed five customers. Three said inventory is their biggest concern, not replies.`
>
> **Discovery:** I'll log what they told you before weighing it. Were all five paying customers, and what did each tell you about a recent time it went wrong?
>
> **User:** All paying. Two had to cancel orders last week because they ran out of chicken. One talked about inventory in general. The other two said replies are still the main thing.
>
> → EV4 (`interview`, five paying customers, SEG1): two recent cancellations from stockouts, one general statement, two who prioritize replies. Limitations: five interviews, recruited from current customers. HYP5: stockouts cancel orders at restaurants already using the product (`open`, supported by EV4). The problem in `vision.md` is marked `(conflict: EV4 vs EV1–EV3)`.
>
> **Discovery:** So two concrete stockout cases, one opinion, and two customers who back the current problem. HYP1 stays supported, but it's no longer clearly the primary problem for everyone. If inventory turns out to be the bigger pain, retention depends on it more than on replies. Do the three who mentioned inventory differ from the other two: size, menu, number of locations?
>
> **User:** Yes, those three have two or more locations.
>
> **Discovery:** Then it may be a segment split rather than a contradiction: multi-location restaurants (SEG2, proposed). Five interviews is too few to reposition. I recommend keeping replies as the primary problem, tracking stockouts as a secondary problem for SEG2, and testing it: EXP1, interview five more multi-location customers about last month; it passes if three or more report an order cancelled because of a stockout. That threshold is my proposal; it's yours to set. Shall I record it that way?

### D. Interrupted session that resumes without repeating questions

Scenarios 18, 22. Evaluates: context preservation, the user's language
versus the documents' language, open-question handling.

Context: `vision.md` (in English, `status: draft`) has the problem and
today's alternative; `users.md` SEG1; HYP1–HYP2. One open question: "Who pays:
owner or franchise? — founder". No conversation history.

> **User:** `/kickoff:discovery Continuemos donde lo dejamos.`
>
> **Discovery:** Esto es lo que ya tenemos: restaurantes independientes que reciben pedidos por WhatsApp (SEG1) pierden pedidos en hora pico porque responden tarde (HYP1, por ahora una sola observación tuya). Hoy responde el cajero entre pedidos. Quedó pendiente una pregunta tuya: ¿quién paga, el dueño o la franquicia? Importa porque cambia a quién le vendes y cuánto tarda cada venta.
>
> **User:** El dueño; no trabajamos con franquicias.
>
> → `users.md` SEG1 `Roles: buyer: owner` (in English, the language the document is written in); the row leaves the open-questions table.
>
> **Discovery:** Anotado. Con eso ya están claros el problema, el cliente principal y la alternativa actual. Lo más incierto sigue siendo HYP1: ¿tienes a dos o tres dueños con quienes hablar esta semana sobre su último viernes con mucho trabajo?

## Executed checks

No eval has been run; the maintainer runs them and records the results here.

Static check (2026-12-17), not an eval: `check.py` run read-only on the
repositories saved by the Codex report of the same day. It flags the
free-text `Basis` values in most scenarios, the price hypothesis with no
`EXP` after the deep session of 14, an evidence strength raised by competitor
research in 15, and the missing primary segment in 5. Unit tests:
`python3 -m unittest discover -s tests`.

Static review (2026-12-17), not an eval:

- Every path and `§` section cited in `skills/discovery/` resolves to an
  existing file and heading.
- `kickoff-result` fields and statuses used by the skill and these scenarios
  match `references/delegation-contract.md`; no new fields.
- The documents and IDs match `references/knowledge-base.md § Layout`;
  completion is P1 of `skills/run/references/workflow-states.md`, unchanged.
- Plugin manifests parse as JSON.

Runtime smoke test (2026-12-17), not an eval: does the skill load and run in a
real session. Claude Code 2.1.352, `claude -p --plugin-dir <this repo>
--setting-sources project,local`, model `claude-opus-5-5`, an empty throwaway
git repository, three scripted turns continued with `--resume`: an idea; a
first-hand case with a $49 price; the current workaround, SEG1 confirmed and
a request to stop.

- The skill loaded with `/kickoff:discovery`, asked about a past event and
  wrote nothing before the first answer. Then it wrote `.kickoff/README.md`,
  `vision.md`, `users.md`, `hypotheses.md` and `evidence.md` in the
  `documents.md` formats, recorded the price as a hypothesis, kept names out,
  and at the stop wrote `validation.md § Assessment`, the summary and
  `/kickoff:run` as the next step, with no result block.
- Found and fixed: the founder's own observation was typed `behavior`, which
  raised evidence strength to `limited` for one family restaurant; the first
  turn opened with a preamble about stage and depth. The first two turns were
  re-run after the fix: `founder` type, no preamble.
- Not exercised: delegation through `run`, deep depth, resuming in a fresh
  session, existing or legacy repositories.
