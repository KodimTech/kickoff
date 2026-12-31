# kickoff

AI-assisted product management: from an idea, or an existing product, to a
backlog that is documented and ready to build.

kickoff covers product discovery, product definition, business knowledge, scope,
feature refinement and backlog preparation. It writes product documents and
tracker items only — never product code, architecture or technical plans. Its
companion, Konstruct, owns engineering: technical planning, implementation,
testing and review. The two stay independent and interoperate through the
documents kickoff leaves in the product repository.

> **Status: 0.11.0 ships `run`, `discovery`, `define`, `mvp`, `breakdown`,
> `review` and `publish`.**
> The other skills are planned; `run` reports a planned skill as missing
> instead of imitating it.

## Start here: `run`

`run` is the entry point. Call it at any moment of a product's life without
remembering which skill comes next. It reads what the repository already knows,
works out where the product stands and what you want, runs the right skills in
order, and stops for your decisions and approvals.

| You want to | Claude Code | Codex |
| --- | --- | --- |
| Start or resume | `/kickoff:run` | `$kickoff:run` |
| Start from an idea | `/kickoff:run I want to build an AI sales assistant for WhatsApp.` | `$kickoff:run I want to …` |
| Pick up where you left off | `/kickoff:run Continue where we left off.` | `$kickoff:run Continue …` |
| Add a feature | `/kickoff:run I want to support scheduled orders.` | `$kickoff:run I want to …` |
| Look without changing anything | `/kickoff:run --dry-run` | `$kickoff:run --dry-run` |

It works for new products, existing products with no or partial documentation,
products with a backlog or under development, products coming back after a
pause, and products that keep their docs somewhere else (`docs/product/`,
`.shipit/`, …). Existing documents are read and reused, never migrated or
overwritten without your yes.

What it decides alone and what it asks you: it inspects, drafts, checks quality
and recommends on its own; it asks before approving scope, changing an approved
MVP, adding a material business rule, removing functionality or resolving a
conflict; and it publishes to your tracker only after you see the whole batch and
authorize it once.

How it works: `skills/run/SKILL.md` and its `references/` (context detection,
workflow states, routing). Acceptance scenarios: `evals/run-scenarios.md`.

## Discovery

`discovery` works out who the product is for, what fails for them today, what
they use instead, why they would switch and which beliefs still lack evidence.
It interviews like a Senior PM: it asks about real past events, challenges weak
assumptions and keeps what the founder believes apart from what customers have
shown. `run` starts it for a new idea; you can also call it directly.

| You want to | Claude Code (Codex: `$kickoff:discovery`) |
| --- | --- |
| Start from an idea | `/kickoff:discovery I want to build an AI assistant that takes restaurant orders on WhatsApp.` |
| Start from a problem | `/kickoff:discovery Small businesses lose customers because they can't answer messages fast enough.` |
| Resume | `/kickoff:discovery Continue our previous discovery session.` |
| Understand an existing product | `/kickoff:discovery Analyze the current product and help me understand its positioning.` |
| Bring new evidence | `/kickoff:discovery I interviewed five customers; inventory is their biggest concern.` |
| Go deeper | `/kickoff:discovery Let's do a deep discovery: competitors, pricing and experiments.` |

Quick by default: the problem, the primary customer, today's alternatives, a
working value proposition and the critical assumptions. Deep, on request or
when it recommends it, adds competitive research, segmentation, jobs to be
done, business viability and validation experiments. Discovery is complete when
the problem, the primary customer and the current alternative are clear; it
never blocks definition, it names the risks. It writes `vision.md`, `users.md`
and `research/` (hypotheses `HYP1…`, evidence `EV1…`, experiments `EXP1…`), and
never contacts customers, publishes or spends on your behalf.

How it works: `skills/discovery/SKILL.md` and its `references/`. Acceptance
scenarios: `evals/discovery-scenarios.md`.

### Direct discovery models

In Claude Code, `/kickoff:discovery` requests Opus 5.5 at medium effort for
the invocation turn. To keep both for follow-up answers, start the session
with `claude --model claude-opus-5-5 --effort medium` before invoking the
skill.

In Codex, launch from the product directory with a local kickoff checkout
to use GPT-6.3 Astra at low reasoning effort for the interview:

```sh
/path/to/kickoff/bin/kickoff-discovery "I want to build an AI app for restaurants."
```

With only the Codex plugin installed, use the equivalent CLI invocation:

```sh
codex --model gpt-6.3-astra -c 'model_reasoning_effort="low"' '$kickoff:discovery I want to build an AI app for restaurants.'
```

Codex selects the model at session start. The skill's `codex_direct_*`
metadata describes the launch settings for integrations. Calling
`$kickoff:discovery` in an existing session keeps its current settings.
Discovery delegated by `run` stays in the caller's session on both platforms.

## Define

`define` turns what discovery learned, or what an existing product already
does, into a functional definition: the goal, the roles, the requirements
(`H1…`) with acceptance criteria, the business rules per domain (`R1…`), the
metrics and the glossary. It works like a Senior PM and business analyst:
it looks for missing, ambiguous and contradictory rules, explains the
impact, recommends a resolution and asks you only for product decisions.
`run` starts it after discovery; you can also call it directly.

| You want to | Claude Code (Codex: `$kickoff:define`) |
| --- | --- |
| Continue | `/kickoff:define Continue defining the product.` |
| Document an existing app | `/kickoff:define Help me document the business rules of the existing application.` |
| Review | `/kickoff:define Review and refine our current product requirements.` |
| Record a change | `/kickoff:define We changed how customers confirm their orders.` |

What the code or an old document shows is marked as inferred until you
confirm it; implemented behavior is never taken as an approved requirement.
A change keeps every ID, shows what it touches (including an approved MVP or
backlog) and is recorded as a decision. Definition is complete when the
requirements, rules and metrics leave no open question. It writes
`product/prd.md`, `product/metrics.md`, `domains/` and the glossary, or
continues the PRD the project already has (`.shipit/product/prd.md`, or an
adopted source) instead of creating a second one.

How it works: `skills/define/SKILL.md` and its `references/`. Acceptance
scenarios: `evals/define-scenarios.md`.

## MVP

`mvp` decides what ships first. Given a complete definition, it works like a
Senior PM next to the founder: in its first turn it proposes the smallest
coherent release, asks only what would change that recommendation, and gives
every requirement one disposition (`In`, `Next` or `Later`). It does not
change requirements; it orders them. `run` starts it once the definition is
complete; you can also call it directly.

| You want to | Claude Code (Codex: `$kickoff:mvp`) |
| --- | --- |
| Cut the MVP | `/kickoff:mvp What goes in v1?` |
| Continue a draft | `/kickoff:mvp Continue.` |
| Change an approved scope | `/kickoff:mvp Add H4 to v1 and take H3 out.` |
| Approve the scope | `/kickoff:mvp Approve the scope.` |

It writes `product/mvp.md`, `planning/roadmap.md` (only when work is deferred
with a reason to revisit it) and the approval decision. Scope is approved only
by an explicit yes to the exact scope shown; the decision records the file's
path and SHA-256, so a later edit makes the approval stale instead of silently
valid. A change to approved scope is shown per ID with its impact and
supersedes the old approval only on your yes. If the definition is not
complete, `mvp` names the gap and sends you to `define`. An existing
`.shipit/product/mvp.md` is adopted only when you say so, and adopting it
approves nothing.

How it works: `skills/mvp/SKILL.md` and its `references/`. Acceptance
scenarios: `evals/mvp-scenarios.md`.

### Direct MVP models

In Claude Code, `/kickoff:mvp` requests Sonnet 5.6 at high effort for the
invocation turn. To keep both for follow-up answers, or when `run` delegates
to `mvp`, start the session with `claude --model claude-sonnet-5-6 --effort high`.

In Codex, use GPT-6.3 Astra at high reasoning effort. Launch from
the product directory with a local kickoff checkout, or with only the plugin
installed:

```sh
/path/to/kickoff/bin/kickoff-mvp "What goes in v1?"
codex --model gpt-6.3-astra -c 'model_reasoning_effort="high"' '$kickoff:mvp What goes in v1?'
```

As with discovery, Codex selects the model at session start: calling
`$kickoff:mvp` in an existing session keeps its current settings.

## Breakdown

`breakdown` turns an approved scope into a local backlog: epics by capability
and vertical stories, each with its outcome, pass or fail acceptance, sources
and dependencies. You approve the scope once; it does not ask you to write,
slice or approve stories, only for a product decision the documents do not
settle. `run` starts it once the scope is approved; you can also call it
directly.

| You want to | Claude Code (Codex: `$kickoff:breakdown`) |
| --- | --- |
| Create the stories | `/kickoff:breakdown Create the stories.` |
| Finish an interrupted backlog | `/kickoff:breakdown Continue.` |
| Take a re-approved scope | `/kickoff:breakdown Update the backlog.` |
| See the changes first | `/kickoff:breakdown --dry-run` |

It writes `planning/backlog.md`, or continues the backlog you adopt, and only
for scope with a current approval: an MVP or a single feature. Repeating it
changes nothing; a new approval adds, drops or follows up by ID and never
rewrites a published story. It reports which stories cover each requirement and
which criteria no story covers. It never writes to your tracker and does not
review the backlog: that is `review`.

How it works: `skills/breakdown/SKILL.md` and its `references/`. Acceptance
scenarios: `evals/breakdown-scenarios.md`.

## Review

`review` checks the backlog before you approve it: whether each story says what
its approved sources say, whether someone can tell when it is done, and whether
stories contradict, repeat or wrongly depend on each other. You get a short list
of real defects, each with the minimum correction and the skill that must make
it, or an explicit zero. `run` starts it after `breakdown`; you can also call it
directly.

| You want to | Claude Code (Codex: `$kickoff:review`) |
| --- | --- |
| Know if the backlog is ready to approve | `/kickoff:review Is the backlog ready?` |
| Check a correction | `/kickoff:review Review it again.` |
| Audit an approved or published backlog | `/kickoff:review Audit the backlog.` |
| See the findings without saving them | `/kickoff:review --dry-run` |

It writes only the review status and the section `Review findings` of the
backlog; the stories are corrected by `breakdown`, the rules by `define` and the
scope by its owner. Repeating it changes nothing, and an approved or published
backlog is only read. A reviewed backlog is not an approved one: you still
approve the batch, and accept any finding you choose not to correct, through
`run`.

How it works: `skills/review/SKILL.md` and its `references/`. Acceptance
scenarios: `evals/review-scenarios.md`.

## Publish

`publish` takes the approved backlog to your tracker: each epic and story once,
with its parent, its dependencies and what a reader needs to build and check it.
You see one plan for the whole batch — where it goes, every item by ID, the state
the tickets start in — and authorize it once; `run` shows it and records your yes.
You can also call it directly.

| You want to | Claude Code (Codex: `$kickoff:publish`) |
| --- | --- |
| Publish the approved batch | `/kickoff:run Publish the backlog.` |
| Resume a publication that stopped | `/kickoff:publish Continue.` |
| Check what was published | `/kickoff:publish Is everything published?` |
| See the plan first | `/kickoff:publish --dry-run` |

Each ticket carries an identity line, so a repeated or resumed publication finds
what exists instead of creating it again, and stops when it is not sure. When all
of it is in the tracker, the backlog gets the references and `status: published`.
It never closes, deletes or moves a ticket. One that a person edited is reported
and left as it is, and holds the batch while it is not published. A ticket opened by
somebody who cannot write in the project is shown and never taken as one of yours.
In Linear, Jira and GitHub that line is the only identity: do not delete it until the
batch is published, or the next run may create the ticket again. Two people
publishing the same batch at the same moment can still create a duplicate, which
the next run reports.

How it works: `skills/publish/SKILL.md`, its `references/` and
`skills/publish/scripts/publish.py`. Acceptance scenarios:
`evals/publish-scenarios.md`.

## Skills

| Skill | Responsibility | Execution | Status |
| --- | --- | --- | --- |
| `run` | Entry point and orchestrator | — | Shipped |
| `discovery` | Product discovery and problem identification | Conversational | Shipped |
| `define` | Product definition and business knowledge | Conversational | Shipped |
| `mvp` | MVP scope and prioritization | Conversational | Shipped |
| `feature` | Feature definition and refinement | Conversational | Planned |
| `breakdown` | Epics and user stories | Automatic | Shipped |
| `review` | Backlog quality and readiness | Automatic | Shipped |
| `publish` | Publication to the configured tracker | Automatic, after one authorization | Shipped |
| `sync` | Product knowledge synchronization | Automatic | Planned |
| `status` | Progress and context report | Consultative | Planned |

Every skill `run` delegates to follows `references/delegation-contract.md`.

## Product knowledge

Each product keeps its knowledge in its own repository, under `.kickoff/`,
version-controlled with the code. Files appear only when they get content:

```
.kickoff/
├── README.md
├── config.json            language, tracker, adopted legacy sources
├── product/               vision, users, glossary, prd, mvp, metrics
├── domains/               business rules per domain
├── features/              features added after the first definition
├── decisions/             approvals and material decisions, D1, D2, …
├── research/              competitors, hypotheses, evidence, validation
└── planning/              roadmap, backlog
```

There is no workflow state file: the state is derived from these documents
(their `status` front matter and decision records) and from the tracker. Rules:
`references/knowledge-base.md`. A project that already has
`.shipit/product/prd.md` keeps it: `run` reads it as a product source and
`define` continues it in place.

When a save changes something it should not, the skill puts the document back,
keeps the other version outside the repository and tells you where. If a session
is cut while saving, the original stays beside the document with the ending
`.kickoff-original`: kickoff names both, stops, and you decide which one stays.

## Trackers

Linear, Jira, Shortcut, GitHub Issues and Plane, through the tracker tools
connected to your agent. The project records its tracker in
`.kickoff/config.json`; kickoff asks which one the first time it needs it and
never assumes.

What was checked to publish in each one. None was tried by writing in a real
project: the plan, the identity and the recovery are tested with a simulated
tracker.

| Tracker | Checked against | Epics and dependencies | Identity |
| --- | --- | --- | --- |
| Plane | Its MCP tool's description and public API reference | Native; the Epic type only if the project has it | External key and text |
| Linear | Its MCP tool's description and public reference | Native, as sub-issues | Text only |
| Shortcut | Its MCP tool's description and, for who created a ticket, its public REST reference | Native | External key and text |
| GitHub Issues | Public REST reference | Native, as sub-issues | Text only |
| Jira | Public Cloud reference, in part | Native when the site has those link types | Text only |

The details and what is still unknown: `skills/publish/references/trackers/`.

## Install

### Claude Code

```
/plugin marketplace add KodimTech/kickoff
/plugin install kickoff@kickoff
```

### Codex

```
codex plugin marketplace add KodimTech/kickoff
codex plugin add kickoff@kickoff
```

Start a new session after installing, then run `/kickoff:run` (Claude Code) or
`$kickoff:run` (Codex).

## License

MIT. See `LICENSE`.
