# Testing

Two separate things: scripts have unit tests; skill text has acceptance scenarios.

| Changed | Proof |
| --- | --- |
| Python script or launcher | Unit test in `tests/` |
| Skill or reference text | Scenario in `evals/<skill>-scenarios.md`: a manual criterion, never reported as passed |
| Skill front matter that pins a model | `tests/test_direct_launch.py:12` |

## Unit — `tests/test_*.py`

Exemplar: `tests/test_discovery_check.py:1`. `unittest`, no plugins.

- The script is loaded by path with `importlib.util`, not imported as a package: `tests/test_discovery_check.py:8`, `tests/test_audit.py:10`.
- One `run_<script>` helper writes the fixture to a fresh temporary directory and returns the result: `tests/test_discovery_check.py:42`, `tests/test_audit.py:71`.
- One minimal valid fixture (`DOCS`); each test overlays only what it exercises, `None` drops a file: `tests/test_discovery_check.py:12`, `tests/test_discovery_check.py:45`.
- Assert the message or row the user sees: `tests/test_discovery_check.py:67`, `tests/test_audit.py:97`.
- Launchers run for real with a fake `codex` first in `PATH`: `tests/test_direct_launch.py:16`.
- No network, no database, no real model.
- A rule of a script about backlog items has a test for each state in which an item can reach it (no ticket yet, a ticket but no `Tracker:`, with `Tracker:`, dropped) and, when it looks at the ticket, for each state of that ticket (not read, gone, moved to another project, without its identity line, only a copy left), for stories and for epics: `tests/test_breakdown_check.py:516`, `tests/test_publish.py:1286`, `tests/test_publish.py:3699`, `tests/test_publish.py:4048`.

## Acceptance scenarios — `evals/<skill>-scenarios.md`

Exemplar: `evals/mvp-scenarios.md:1`.

- A scenario is a specification, not a record of a run: `evals/run-scenarios.md:4`, `evals/mvp-scenarios.md:3`.
- Preamble, how to score, prohibitions common to all, then `## <n>. <title>`: `evals/mvp-scenarios.md:14`, `evals/discovery-scenarios.md:12`.
- Numbers are stable; a removed scenario leaves its gap: `evals/discovery-scenarios.md:8`.
- Agents write and update scenarios. **They do not run them**: the maintainer does. `## Executed checks` records only real runs: `evals/run-scenarios.md:612`, `evals/mvp-scenarios.md:629`.
- A Must criterion that code can decide goes in `evals/audit.py` with its test; a judgment stays in prose: `evals/discovery-scenarios.md:30`, `evals/discovery-scenarios.md:88`.
- Do not write unit tests that search for sentences in a skill: they prove the wording, not the behaviour.
- A rule about an approval (coverage, stale, pending replacement, re-approved) has a case for the MVP and one for a feature, and so do the tests of a script that checks it: P4 in `evals/run-scenarios.md:337` and `evals/run-scenarios.md:372`.
- When the state of a skill's scenario also matches an earlier rule of `skills/run/references/routing.md § Rules` (conflict, stale scope, stale backlog), `evals/run-scenarios.md` has the same state entering through `run` and says which skill runs first: `evals/run-scenarios.md:143`.
- A skill that edits part of a saved file and promises to leave the rest as it was has a case where the write also changes that rest, in text its `check.py` does not read, and says how the file and the `status` end: `evals/review-scenarios.md:547`.
- A skill that saves a verdict or records an approval based on other files has a case for each moment in which one of those sources, not only the file it writes, can change in a way its `check.py` does not notice: before the comparison made right before writing, and after it, while the save is being written. Each says how the `status` ends: `evals/review-scenarios.md:620`, `evals/mvp-scenarios.md:291`.
- A scenario's context, read together with the fixture it reuses, has only the gaps and defects its result expects: a story describes every ID it cites, every approved change has a story, and a variant says whether it keeps the scenario's defect. What the fixture has and the case does not is said there: `evals/review-scenarios.md:533`. A change to a shared fixture is read again with each scenario that uses it, also those of another file: `evals/publish-scenarios.md:41`, `evals/review-scenarios.md:42`.
- A rule about reading, comparing or saving a document has a case where that document does not exist yet and that is normal (the first save, a project with no glossary), and says how it ends: `evals/discovery-scenarios.md:102`, `evals/mvp-scenarios.md:352`.
