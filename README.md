# kickoff

AI-assisted product management: from an idea, or an existing product, to a
backlog that is documented and ready to build.

kickoff covers product discovery, product definition, business knowledge, scope,
feature refinement and backlog preparation. It writes product documents and
tracker items only — never product code, architecture or technical plans. Its
companion, Konstruct, owns engineering: technical planning, implementation,
testing and review. The two stay independent and interoperate through the
documents kickoff leaves in the product repository.

> **Status: 0.4.0 ships `run`, `prd` and `discovery`.** The other skills are
> planned; `run` reports a planned skill as missing instead of imitating it.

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
conflict; and it publishes to your tracker only after one batch approval.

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

## Skills

| Skill | Responsibility | Execution | Status |
| --- | --- | --- | --- |
| `run` | Entry point and orchestrator | — | Shipped |
| `prd` | One interview, one question at a time, that writes the PRD for a new product | Conversational | Shipped |
| `discovery` | Product discovery and problem identification | Conversational | Shipped |
| `define` | Product definition and business knowledge | Conversational | Planned |
| `mvp` | MVP scope and prioritization | Conversational | Planned |
| `feature` | Feature definition and refinement | Conversational | Planned |
| `breakdown` | Epics and user stories | Automatic | Planned |
| `review` | Backlog quality and readiness | Automatic | Planned |
| `publish` | Publication to the configured tracker | Automatic | Planned |
| `sync` | Product knowledge synchronization | Automatic | Planned |
| `status` | Progress and context report | Consultative | Planned |

Until `define` ships, `run` offers `prd` to define new products with no code.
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
`references/knowledge-base.md`. `prd` still writes `.shipit/product/prd.md`,
which `run` reads as a product source.

## Trackers

Linear, Jira, Shortcut, GitHub Issues and Plane, through the tracker tools
connected to your agent. The project records its tracker in
`.kickoff/config.json`; kickoff asks which one the first time it needs it and
never assumes.

## Install

### Claude Code

```
/plugin marketplace add lbarroeta/kickoff
/plugin install kickoff@kickoff
```

### Codex

```
codex plugin marketplace add lbarroeta/kickoff
codex plugin add kickoff@kickoff
```

Start a new session after installing, then run `/kickoff:run` (Claude Code) or
`$kickoff:run` (Codex).

## License

MIT. See `LICENSE`.
