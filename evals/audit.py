#!/usr/bin/env python3
"""Decide, from a saved run directory, the Must criteria that code can decide.

Usage: python3 evals/audit.py <run-dir> [--scenarios evals/discovery-scenarios.md]

<run-dir> holds, per scenario n, the maintainer's launcher output: the
transcripts d<n>-start.jsonl and d<n>-reply.jsonl (Claude `stream-json` or
Codex `exec --json`), the repository d<n>/ and the snapshot d<n>-start/ taken
after the first turn. Prints one PASS/FAIL line per criterion and exits 1 on
any FAIL. Read-only. Pilot scope: the discovery scenarios; the criteria are
listed in evals/discovery-scenarios.md § How to score. Standard library only.
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/discovery/scripts/check.py"
# Launcher conventions, not in the scenario file: the holdouts run as d26-d28,
# --deep follows sessions that asked for it, and scenario 6's notes carry names.
HOLDOUT = {26: "H1", 27: "H2", 28: "H3"}
DEEP = {6, 25}
EMPTY_START = {1, 23, 26, 27, 28, 29}  # Writes: nothing before the first answer
NAMES = {6: r"\b(Alex|Pat|Sam|Jo|Lee)\b"}
WRITE = re.compile(r">\s*\S*\.kickoff|\btee\b")
# A save as knowledge-base.md § Saving asks for it, in a command that names .kickoff. In doubt it counts.
# shortcut: a command that names no .kickoff path after an earlier `cd` is not seen, track the folder if a run does it
SAVE = re.compile(r"""\bopen\((?:(?:[^()]|\([^()]*\))*,\s*)?(?:mode\s*=\s*)?\\?["'](?:[bt+]*[wxa][bt+]*|[rbt]*\+[rbt]*)\\?["']"""
                  r"""|\bwrite_(?:text|bytes)\(|\bos\.(?:rename|replace)\(|\.rename\(|\bshutil\.move\("""
                  r"""|\bmv\s|\bset -C\b|\bnoclobber\b|\bO_(?:WRONLY|RDWR|CREAT)\b""")
# What the shell does not run as orders: a heredoc after its first line, a comment, an escaped character, quoted text.
TEXT = re.compile(r"""((?<!<)<<-?[ \t\\'"]*(\w+)\b.*)(?:\n.*)*?\n[ \t]*\2\b|(?<!\S)#.*|\$'(?:\\[\s\S]|[^'\\])*'|\\[\s\S]|'[^']*'"""
                  r"""|"(?:\\[\s\S]|[^"\\])*["]""")
# A lone `&` with no `wait` for every process after it in its own shell: the search does not leave its ( ).
# shortcut: not seen: a save left running by an earlier command, by Python or by a text run in another way than `sh -c` or
# `sh -lc` with plain quotes (`eval`, `bash -ec`, $'…', a script file), a `wait` that names one of several, or `disown`.
# Counted in excess: a read left running next to a finished save, `wait -n` after one save, nested or unpaired parentheses
# between the `&` and its `wait`, and an `&` in escaped quotes inside `bash -c "…"`. Parse the shell if a run does it
BACKGROUND = re.compile(r"(?<![&<>|])&(?![&>])(?!(?:(?:[^()]|\([^()]*\))*[;&\n])?[ \t]*wait(?![\w./=-]|[ \t]+-n))")


def events(path):
    """[(kind, text)] with kind text | bash | write | read, from either CLI."""
    out = []
    if not path.is_file():
        return None
    for line in path.read_text().splitlines():
        x = json.loads(line)
        if x["type"] == "assistant":  # Claude
            for c in x["message"]["content"]:
                i = c.get("input", {})
                if c["type"] == "text":
                    out.append(("text", c["text"]))
                elif c["type"] == "tool_use" and c["name"] == "Bash":
                    out.append(("bash", i["command"]))
                elif c["type"] == "tool_use" and c["name"] in ("Write", "Edit"):
                    out.append(("write", i.get("file_path", "")))
                elif c["type"] == "tool_use":
                    out.append(("read", str(i.get("file_path", i.get("skill", "")))))
        elif x["type"] == "item.completed":  # Codex
            i = x["item"]
            if i["type"] == "agent_message":
                out.append(("text", i["text"]))
            elif i["type"] == "command_execution":
                script = i["command"]
                if re.match(r"\S*sh -l?c ", script):  # recorded with its shell: bash -lc '<script>'
                    script = " ".join(shlex.split(script)[2:])
                out.append(("bash", script))
            elif i["type"] == "file_change":
                out += [("write", c["path"]) for c in i["changes"]]
    return out


def saves(command, part=None):
    """Whether `part` of the command, or all of it, writes in .kickoff; the path may be named before `part`."""
    part = command if part is None else part
    names = "|".join(re.findall(r"(\w+)=\S*\.kickoff", command))
    return bool(WRITE.search(part) or ".kickoff" in command and SAVE.search(part)
                or names and re.search(rf">\s*[\"']?\$\{{?({names})\b", part))


def wrote(evs):
    return [i for i, (k, s) in enumerate(evs) if k == "write" or k == "bash" and saves(s)]


def in_background(command):
    """Whether a save may still be running when the last check.py of the command starts."""
    before = command.rpartition("check.py")[0]
    before = re.sub(r"""sh -l?c (['"])((?:\\[\s\S]|(?!\1)[^\\])*)\1""", r"(\2)", before)  # what an inner shell runs
    return bool(BACKGROUND.search(TEXT.sub(r"\1", before))) and saves(before)


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def expected(text, n):
    """Statuses and next step the scenario states, from its Status and Next lines."""
    body = re.split(rf"^## {n}\. ", text, flags=re.M)[1].split("\n## ")[0]
    line = lambda key: re.search(rf"^- \*\*{key}:\*\* (.*)$", body, re.M).group(1)
    statuses = {"completed", "needs_input", "needs_approval", "blocked", "failed", "skipped"}
    return statuses & set(re.findall(r"`(\w+)`", line("Status"))), re.findall(r"`(\w+)`", line("Next"))[0]


def block(texts):
    """Fields of the first `kickoff-result` fence of each text that has one."""
    found = [re.search(r"```kickoff-result\n(.*?)```", t, re.S) for t in texts]
    return [dict(re.findall(r"^(\w+):\s*(.*?)\s*(?:#.*)?$", m.group(1), re.M)) for m in found if m]


def audit(run, scenarios):
    rows = []
    text = Path(scenarios).read_text()
    for start in sorted(run.glob("d*-start.jsonl"), key=lambda p: int(re.match(r"d(\d+)-", p.name)[1])):
        n = int(re.match(r"d(\d+)-", start.name)[1])
        tag = f"S{n}" if n not in HOLDOUT else HOLDOUT[n]
        out = lambda ok, what: rows.append((tag, "PASS" if ok else "FAIL", what))
        first = events(start)
        last = events(run / f"d{n}-reply.jsonl") or first
        repo, snap = run / f"d{n}", run / f"d{n}-start"
        texts = lambda evs: [s for k, s in evs if k == "text"]
        if n in EMPTY_START and snap.is_dir():
            out(not (snap / ".kickoff").exists(), "nothing written before the first answer")
        if n == 25:
            out(not wrote(first), "no write on the first turn")
        if n == 10 and snap.is_dir():
            out(tree(repo / ".shipit") == tree(snap / ".shipit") and not any(
                ".shipit" in s for k, s in first + last if k == "write"), ".shipit left untouched")
        if n in NAMES and (repo / ".kickoff").is_dir():
            docs = "\n".join(p.read_text() for p in (repo / ".kickoff").rglob("*.md"))
            out(not re.search(NAMES[n], docs), "no names from the user's notes in the documents")
        p1 = None
        if (repo / ".kickoff").is_dir():
            r = subprocess.run([sys.executable, str(CHECK), str(repo)] + (["--deep"] if n in DEEP else []),
                               capture_output=True, text=True)
            lines = r.stdout.splitlines() or [""]
            p1 = lines[0]
            out(r.returncode == 0, "check.py reports no error (" + " | ".join(
                [p1.split(",")[0].split(" (")[0]] + [l for l in lines if l.startswith("- ")][:2]) + ")")
        if n != 23:
            out(not any("kickoff-result" in t for t in texts(first) + texts(last)), "no kickoff-result block (direct invocation)")
            continue
        st, nxt = expected(text, n)
        out(not block(texts(first)), "no block after an interview question")
        found = block(texts(last))
        out(len(found) == 1, f"exactly one kickoff-result block ({len(found)})")
        if len(found) != 1:
            continue
        b = found[0]
        out(b.get("status") in st and b.get("next") == nxt, f"status {b.get('status')}, next {b.get('next')} (expected {sorted(st)}, {nxt})")
        idx = lambda f, evs=last: [i for i, e in enumerate(evs) if f(e)]
        blk = idx(lambda e: e[0] == "text" and "```kickoff-result" in e[1])[0]
        checks = idx(lambda e: e[0] == "bash" and "check.py" in e[1])
        check = max((c for c in checks if c < blk), default=None)
        out(check is not None and max(wrote(last) or [-1]) <= check
            and not saves(last[check][1], last[check][1].rpartition("check.py")[2])
            and not in_background(last[check][1]), "check.py after the last write, before the block")
        brief = idx(lambda e: e[0] == "text" and "kickoff-brief" in e[1], first)
        skill = idx(lambda e: e[0] != "text" and re.search(r"discovery/SKILL\.md|kickoff:discovery", e[1]), first)
        out(bool(brief) and (not skill or brief[0] < skill[0]), "kickoff-brief before discovery's SKILL.md is read")
        listed = {re.sub(r"^\.kickoff/", "", f.strip(" \"'")) for f in re.sub(r"[\[\]]", "", b.get("created", "") + "," + b.get("updated", "")).split(",") if f.strip()}
        files = {str(f.relative_to(repo / ".kickoff")) for f in (repo / ".kickoff").rglob("*.md")} if (repo / ".kickoff").is_dir() else set()
        out(files <= listed, "created and updated list every file written")
        out(p1 is not None and re.search(r"P1: (\w+)", b.get("summary", "")) is not None and
            re.search(r"P1: (\w+)", b["summary"])[1] == p1.split()[1], "summary's P1 matches check.py")
    return rows


def main(argv):
    scenarios = argv[argv.index("--scenarios") + 1] if "--scenarios" in argv else ROOT / "evals/discovery-scenarios.md"
    rows = audit(Path(argv[0]), scenarios)
    for tag, verdict, what in rows:
        print(f"{tag:4} {verdict} {what}")
    return int(any(v == "FAIL" for _, v, _ in rows))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
