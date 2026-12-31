# Conventions

Copy the shape of the exemplar.

## Skills — `skills/<name>/`

Exemplar: `skills/mvp/SKILL.md:1`.

- One lowercase word per skill; `name:` equals the folder: `skills/run/SKILL.md:2`, `skills/mvp/SKILL.md:2`.
- Front matter has `name`, `description` and `metadata` with `input`, `output` and `writes_product_code: false`: `skills/run/SKILL.md:4`, `skills/mvp/SKILL.md:6`.
- `description` starts with "Use" and says what the skill is not for: `skills/run/SKILL.md:3`, `skills/mvp/SKILL.md:5`.
- The body opens with `## Read`, then `## Workflow`: `skills/run/SKILL.md:19`, `skills/mvp/SKILL.md:23`.
- Shared references are linked from the skill's folder as `../../references/<file>.md`: `skills/run/SKILL.md:21`, `skills/mvp/SKILL.md:25`.
- Detail only one skill needs lives in its own `references/` and is listed in `## Read`: `skills/run/SKILL.md:30`, `skills/mvp/SKILL.md:43`.
- A skill that `run` delegates to closes with a `kickoff-result` block, as `references/delegation-contract.md:34` defines: `skills/discovery/SKILL.md:199`, `skills/mvp/SKILL.md:283`.
- A command names scripts from `<this skill's folder>/`, never from the working directory: `skills/discovery/SKILL.md:156`, `skills/run/SKILL.md:64`.
- Skills write product documents and tracker items only, never product code: `references/decision-boundaries.md:43`.

## Shared references — `references/`

Exemplar: `references/decision-boundaries.md:1`.

- One topic per kebab-case file, sentence-case title on line 1: `references/decision-boundaries.md:1`, `references/delegation-contract.md:1`.
- Direct rules under `##`, not narrative: `references/decision-boundaries.md:14`, `references/delegation-contract.md:27`.
- A rule lives in one file; the others cite it as `file.md § Section` and add only what is theirs, never its cases in other words: `skills/run/SKILL.md:42`, `skills/mvp/SKILL.md:26`.

## Scripts

- Standard library only; read-only, except `publish.py finish`, which writes the backlog (`skills/publish/scripts/publish.py`); the docstring gives usage, output and exit code: `skills/discovery/scripts/check.py:2`, `evals/audit.py:2`.
- What is inside a code block is a sample, never a heading, field, link, marker or ID, also inside the value of a field; nor is a link inside a span of code, with one backquote or several, in one line or in more. A script that looks for one of those in Markdown skips the blocks with `FENCE` (`skills/breakdown/scripts/check.py:34`) and looks for links only with `LINK` of that file, never with a pattern of its own; text of more than one line goes first through its `ended`, or a loose backquote hides a real link (`skills/breakdown/scripts/check.py:124`): `skills/publish/scripts/publish.py:79`, `skills/publish/scripts/publish.py:106`.
- What a script was not given (a ticket nobody read, a field left out) is unknown, never "there is none": it says what is missing, and stops when a write depends on it: `skills/publish/scripts/publish.py:490`, `skills/publish/scripts/publish.py:600`.
- A yes that a script takes from a decision (an authorization, an accepted finding) counts only when it is whole, in view and given in that decision; what cannot be read for sure is not a yes. Skipping `FENCE` is not enough, because a comment, HTML or a block that nobody closed hides it too: read it through `readable_text` (`skills/publish/scripts/publish.py:705`): `skills/publish/scripts/publish.py:326`, `skills/publish/scripts/publish.py:712`.

## Things that change together

- Release: the version in `.claude-plugin/plugin.json:3`, `.codex-plugin/plugin.json:3` and the status line in `README.md:13`.
- Direct-launch model or effort of `discovery` or `mvp`: the skill's front matter (`skills/mvp/SKILL.md:3`, `skills/mvp/SKILL.md:7`), its launcher (`bin/kickoff-mvp:4`), the README (`README.md:78`, `README.md:161`) and `tests/test_direct_launch.py:37`.
- Behaviour of a skill: its scenarios in `evals/<skill>-scenarios.md`. See [testing](testing.md).
- What a shared rule holds or lets through (a conflict, a stale approval, an open question): every skill with a gate on that state, also one that does not cite the rule yet, and the rules of `run`. Search by the state, not by the citation: an accepted conflict is in `skills/breakdown/SKILL.md:111`, `skills/mvp/SKILL.md:82` and `skills/run/references/routing.md:97`.
- What counts as the same text of a ticket (`plain`, `skills/publish/scripts/publish.py:202`): what each tracker guide says about how the text comes back, and a test with the text as that tracker returns it: `skills/publish/references/trackers/plane.md:32`, `skills/publish/references/trackers/linear.md:21`.

## Git

- Commits: `<type>(<skill or area>): <imperative>`, in English. 45 of the 47 non-merge commits on `main`; a squash merge takes the PR title instead (#12).
- Branches: `<type>/KICKOFF-<n>-<slug>`, as in `feat/KICKOFF-13-mvp`. Older ones have no ticket.
- PR title: `[KICKOFF-<n>] <type>(<skill>): <Spanish text>`. The form of #8, #9, #10, #12 and #13; older ones have no ticket.
