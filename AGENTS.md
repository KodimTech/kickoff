# Agent instructions

`CLAUDE.md` is a symlink to this file. Keep this entry point short; put technical
rules in `.shipit/rules/`, explanations in `.shipit/docs/`, and link to their
owning document.

## Read only what the task needs

| Task | Required context |
| --- | --- |
| What each skill does, `.kickoff/` layout, install | [README](README.md) |
| How `run` delegates to a skill and takes it back | [Delegation contract](references/delegation-contract.md) |

<!-- shipit:contract -->
## Repository contract

[Shipit configuration](.shipit/config.json) defines verified commands, layers and
tracker. Read [stack](.shipit/stack.md), [conventions](.shipit/conventions.md) and
the applicable [layer rule](.shipit/rules/) before writing code. Ask about any
relevant entry in `unknown[]`; do not guess.
<!-- /shipit:contract -->

## Keep context reliable

- Verify implementation claims against source, configuration and schema.
- If instructions conflict or a required decision is unresolved, ask the user.
- Update the owning document when a decision changes; avoid duplicate rules.
