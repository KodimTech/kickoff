# Running

There is no app, server, database or port: the product is Markdown skills and
standard-library scripts. Nothing has to be up first, and tickets can run in
parallel worktrees without sharing anything.

## A new worktree

Proven by a trial on 2026-12-29, from `b012b48`.

| Step | Command | Time |
| --- | --- | --- |
| Create it | `git worktree add <path outside the repository> -b <branch> origin/main` | seconds |
| Install, ignored files | none | — |
| Check it | `python3 -m unittest tests/test_breakdown_check.py` | 1 s |

Keep worktrees outside the repository. `tests/test_breakdown_skill.py:67` looks
for a cited file in every folder under the root, so an old copy in
`.claude/worktrees/` can be read instead of the real one: with one there,
`tests/test_shared_rules.py` fails on Python 3.9 and 3.12 and passes on 3.15.

## Trying a skill

Install the plugin in Claude Code or Codex: [README](../README.md). The launchers
in `bin/` need `codex` in the `PATH`: `bin/kickoff-mvp:4`.
