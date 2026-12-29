# Stack

What the plugin is and what each skill does: [README](../README.md).

| Fact | Value | Evidence |
| --- | --- | --- |
| Product | Markdown skills and references; no app, server or database | `skills/run/SKILL.md:1` |
| Distribution | Claude Code plugin and Codex plugin | `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3` |
| Marketplaces | One manifest per runtime | `.claude-plugin/marketplace.json:1`, `.agents/plugins/marketplace.json:1` |
| Scripts | Python 3, standard library only | `skills/discovery/scripts/check.py:10`, `evals/audit.py:11` |
| Python version | 3.9 or later, decided by the maintainer on 2026-12-29; the tests pass on 3.9.6, 3.12.15 and 3.15.2 | `python3 -m unittest`, exit 0 on each |
| Launchers | POSIX `sh` that executes `codex` | `bin/kickoff-discovery:4`, `bin/kickoff-mvp:4` |
| Tests | `unittest` | `tests/test_audit.py:6` |
| Dependencies, lockfile | None | no manifest in the tree |
| Lint, types, security, build, CI | None | no configuration and no `.github/` in the tree |

## Commands

| Purpose | Command | Result on `b012b48` |
| --- | --- | --- |
| All tests | `python3 -m unittest discover -s tests` | exit 0, 115 tests, 15 s; 13 s of them are `tests/test_audit.py` |
| One file | `python3 -m unittest {path}` | exit 0 with `tests/test_direct_launch.py` |

A worktree needs no setup and no ignored files: [running](running.md).
