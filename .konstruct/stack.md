# Stack

What the plugin is and what each skill does: [README](../README.md).

| Fact | Value | Evidence |
| --- | --- | --- |
| Product | Markdown skills and references; no app, server or database | `skills/run/SKILL.md:1` |
| Distribution | Claude Code plugin and Codex plugin, 0.6.0 | `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3` |
| Marketplaces | One manifest per runtime | `.claude-plugin/marketplace.json:1`, `.agents/plugins/marketplace.json:1` |
| Scripts | Python 3, standard library only | `skills/discovery/scripts/check.py:10`, `evals/audit.py:11` |
| Python version | Unpinned; verified with 3.15.2 | `python3 --version`, exit 0 |
| Launchers | POSIX `sh` that executes `codex` | `bin/kickoff-discovery:4`, `bin/kickoff-mvp:4` |
| Tests | `unittest` | `tests/test_audit.py:5` |
| Dependencies, lockfile | None | no manifest in the tree |
| Lint, types, security, build, CI | None | no configuration and no `.github/` in the tree |

## Commands

| Purpose | Command | Result on `06132f5` |
| --- | --- | --- |
| All tests | `python3 -m unittest discover -s tests` | exit 0, 23 tests, 1 s |
| One file | `python3 -m unittest {path}` | exit 0 with `tests/test_direct_launch.py` |

A worktree needs no setup and no ignored files.

## Unknown

- `stack.python_min_version`: the oldest Python the scripts must support is not stated anywhere.
