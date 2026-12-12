# kickoff

Guided project kickoff: from an idea to a board that is ready to build.

kickoff is the project manager for the first phase of a project. It takes an idea
to a repository with a PRD, an MVP cut, a tech design, and goals, epics and tickets
in your tracker. It writes documents and tickets only — never product code. It ends
where [shipit](https://github.com/KodimTech/shipit) begins.

kickoff is for new projects only. For an app that already has code, use shipit
(`/shipit:product-discovery` writes its PRD after reading the code).

> **Status: 0.2.0 ships `prd`.** The other skills are planned.

## The flow

1. **Start.** `start` creates the empty repository — folder, git, and an optional
   GitHub remote. Run it again at any point: it looks at which documents exist,
   tells you which step you are on and what comes next.
2. **PRD.** `prd` interviews you in the chat, one question at a time, and writes
   the product requirements.
3. **MVP.** `mvp` reads the PRD and cuts what ships first.
4. **Tech design.** `tech-design` writes the data model, modules, integrations and
   requirements. It does not choose the stack.
5. **Plan.** `plan` turns the MVP and the tech design into goals, epics and tickets
   with their dependencies, shows them in the chat for your approval, and only then
   publishes them to your tracker.

Then shipit takes over: it picks the template and scaffolds the code (planned —
shipit has no `scaffold` skill yet), runs `init`, and executes the tickets.

Documents are written in the target repository where shipit already looks for
them: the PRD at `.shipit/product/prd.md`, the MVP cut at `.shipit/product/mvp.md`
and the tech design at `.shipit/tech-design.md`.

## Skills

| Skill | What it does | Status |
| --- | --- | --- |
| `start` | Creates the repo; on every run, says which step you are on and what comes next | Planned |
| `prd` | Interviews you one question at a time and writes the PRD | Shipped |
| `mvp` | Cuts what ships first from the PRD | Planned |
| `tech-design` | Data model, modules, integrations, requirements — not the stack | Planned |
| `plan` | Goals, epics and tickets with dependencies, approved in the chat, then published | Planned |

## Trackers

Planned: Linear, Jira, Shortcut, GitHub Issues and Plane. Each project records which
tracker it uses in a small config file. `plan` asks which one; it never assumes.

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

Start a new session after installing. In Claude Code the skill is `/kickoff:prd`.

## kickoff and shipit

kickoff plans; shipit builds. kickoff stops once the board is ready. shipit picks up
from there: it scaffolds the project, runs `/shipit:init` to write the `.shipit/`
contract, and executes the tickets kickoff filed.

## License

MIT. See `LICENSE`.
