# Agent instructions

`CLAUDE.md` is a symlink to this file. Keep this entry point short; put technical
rules in `.konstruct/` and link to their owning document.

## Read only what the task needs

| Task | Required context |
| --- | --- |
| What each skill does, `.kickoff/` layout, install | [README](README.md) |
| How `run` delegates to a skill and takes it back | [Delegation contract](references/delegation-contract.md) |

## Repository contract

[Konstruct configuration](.konstruct/config.json) defines verified commands,
permissions, languages and tracker. Read [stack](.konstruct/stack.md),
[conventions](.konstruct/conventions.md), [testing](.konstruct/testing.md) and
[running](.konstruct/running.md) before writing code. Ask about any relevant entry in `unknown[]`; do not guess.

## Keep context reliable

- Verify implementation claims against source, configuration and schema.
- If instructions conflict or a required decision is unresolved, ask the user.
- Update the owning document when a decision changes; avoid duplicate rules.
