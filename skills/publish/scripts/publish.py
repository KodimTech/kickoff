#!/usr/bin/env python3
"""Plan the publication of <repo>/.kickoff/planning/backlog.md, and record it once done.

Usage: python3 publish.py plan   <repo> [--target target.json] [--tracker tracker.json]
       python3 publish.py finish <repo> [--target target.json] [--tracker tracker.json]

`--target`: how the batch is represented, {"state", "parent", "dependencies"} and,
optional, {"labels", "links", "headings"}; without it, the one recorded with the
authorization. `--tracker`: what the agent read from the project, {"project_id",
"complete", "items": [{"ref", "key", "title", "body", "parent", "blocked_by", "trusted"}],
"others": [tickets of other projects: they only say what blocks what]}. `trusted` false:
who created the ticket cannot write in the project, so it is never an item; one with the
identity of an item and neither `true` nor `false` stops the plan, unless it is already
the `Tracker:` of that item. Both files, with every field: ../references/plan.md.

Prints one JSON object: status, items, pending operations, problems, the tickets of
strangers that look like an item (`foreign`), what nobody checked and the text that no
ticket of the batch carries (`unchecked`) and, when the plan is not authorized, the
text to record. `plan` writes nothing and exits 1 when it is `blocked`. `finish` exits
0 only when the batch is `published`; when every operation is in the tracker it writes
the references and `status: published` in the backlog, and nothing else: nothing at all
if what it was planned with changed. It never talks to a tracker. Standard library only.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import posixpath
import re
import shutil
import stat
import sys
import tempfile
import textwrap
from pathlib import Path
from urllib.parse import quote

spec = importlib.util.spec_from_file_location("breakdown_check", Path(__file__).resolve().parents[2] / "breakdown/scripts/check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

DESTINATION = ("provider", "workspace", "product", "project", "project_id")
RELATIONS = ("native", "body")
HEADING = "## Publication authorization"
RECORDED = re.compile(r"^```json kickoff-publication\n(.*)\n```$", re.M)
# With four spaces or a tab before it, Markdown reads it as code: a quote.
MARK = re.compile(r"^ {0,3}(kickoff:\S+) sha256:([0-9a-f]{64})[ \t\r]*$", re.M)
# What is a link, and what is code, is the same for the check of the backlog and for its tickets.
LINK = check.LINK
# Upper case counts, and /home needs something after the user: /users/42 and /home/promos are routes of a product. ~/.name is where a program keeps its files, whoever
# uses it. ~\, or the variable of the home or of OneDrive as a terminal, a Makefile or CMake writes it, is ~, but ${home.url} is of a product; the ~ of ~~~\n or \~\~
# is a mark. /run/media and /var/home are of other Linux; /host_mnt, /run/desktop and /System/Volumes, the disk in Docker Desktop and macOS. /mnt/c, /cygdrive/c and
# /c are a disk of Windows seen from WSL, Cygwin and Git Bash: all of the first two is of the machine, and /c/shoes is a route. \\wsl$ is the disk of Linux seen from
# Windows, and git writes it //wsl$. All of a disk of Windows, also %HOMEDRIVE%, is of the machine, except the folders of the system, whose name may have spaces: left
# with .. in the same path, they lead to any other. So is \Users\, but not in App\Users\, and a network folder, also as \\?\UNC\server, smb://, cifs://, afp:// or
# nfs://. JSON writes each \ twice, and Markdown the first two. B:\n stops even as a line break of JSON: nothing tells it from a folder. (?<![^\W_]) is \b without the
# _, which is no part of a word here: _C:\x_ is a path in italics. A run of bars is only tried from its first one, or it would take seconds.
PRIVATE = re.compile(r"(?i:(?<![^\W_])(?:file://\S*|(?:smb|cifs|afp|nfs)://\S+|(?!https?:)[a-z][\w+.-]{0,30}://file/\S*)"
                     r"|(?:(?<!\\)\\+|(?<![:/])(?<![^\W_])/+)wsl(?:\$|\.localhost)[\\/]+\S+)"
                     r"|(?:(?<![^\W_])[a-zA-Z]:(?:\\|(?<![^\W_]/[a-zA-Z]:)/)|(?i:%(?:SystemDrive|HOMEDRIVE)%|\$\{?env:(?:SystemDrive|HOMEDRIVE)[)}]{0,2})[\"']?[\\/])[\\/]*"
                     r"(?!(?i:Program Files|ProgramData|Windows)(?![\w-]|\.\w|[^\n`:*?\"<>|]{0,200}(?<!\.\.)[\\/]\.\.[\\/]))[^\s\\/:*?\"<>|]\S*"
                     r"|(?<!\\)(?<![^\W_])(?P<bar>\\{1,2})(?P=bar)(?:[?.]\\{1,2}(?i:UNC)\\{1,2})?\w[\w.@-]*(?:(?P=bar)|[\\/])[^\s\\/:*?\"<>|]\S*"
                     r"|(?<![./-])(?<![^\W_])(?:(?<!\\)\\{1,2}Users[\\/]|(?:(?<!:)/)?/(?i:[a-z]/Users)/|/(?:Users|(?:mnt|cygdrive)/[a-zA-Z]|Volumes"
                     r"|System/Volumes/Data|host_mnt|run/desktop/mnt/host|root|private/var|var/folders|run/media|var/home)/|~/(?!\.\w)|/home/[\w.@-]+/(?=\.?\w))(?!__?[^\w\s/]*(?:\s|$))\S+"
                     r"|(?:(?<![^\W_])(?<!~)~(?=\\+(?:\w|\.\.))|(?<![./-])(?<![^\W_])/home/\$[({]?(?:USER(?:NAME)?|LOGNAME|whoami)(?!\w)[)}]?"
                     r"|(?i:%(?:HOME|USERPROFILE|HOMEPATH|OneDrive(?:Consumer|Commercial)?)%|\$(?P<open>[({]\$?\{?|env\{)?(?:env:)?(?:HOME|USERPROFILE|HOMEPATH"
                     r"|OneDrive(?:Consumer|Commercial)?)(?!\w)(?(open)(?!\.)[^)}\s]{0,40}[)}]{1,2})))[\"']?[\\/]+(?![\\/]|\.\w|__?[^\w\s/]*(?:\s|$))\S+")
# The base of a link, without a user, a query or a fragment: any of them can carry a credential.
BASE = re.compile(r"https?://[^/?#@\s]+(?:/[^?#\s]*)?", re.I)
SECTIONS = ("Changes", "Published batches", "Review findings")


# --- the backlog

def blank(text):
    """`text` with its code blocks in blank and every other character in its place: a sample is never a heading, field or link."""
    return check.FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), text)


def parse(text):
    """{ID: item} in the order of the backlog."""
    mask = blank(text)
    found, item, last = {}, None, None
    heads = list(re.finditer(r"^(#{1,6}) (.+)\n?", mask, re.M))
    for head, after in zip(heads, [*heads[1:], None]):
        start, end = head.end(), after.start() if after else len(text)
        named = re.match(r"([ES]\d+)\. (.*)", head[2])
        if not named:
            # A heading inside an item ends what check.py reads of it, but its text belongs to the ticket.
            if len(head[1]) < 3:
                item = last = None
            elif item and len(head[1]) > item["level"]:
                item["rest"], item["span"] = item["rest"] + "\n\n" + text[head.start():end].strip(), (item["span"][0], end)
                if re.search(r"\w", text[start:end]):
                    item["within"].append(head[2].strip())
            else:
                item = None
                if last and text[start:end].strip():
                    last["beside"].append(head[2].strip())
            continue
        labels = list(check.LABEL.finditer(mask, start, end))
        item = last = {"level": len(head[1]), "title": named[2].strip(), "dropped": bool(check.DROPPED.search(named[2])),
                "intro": text[start:labels[0].start() if labels else end].strip(), "fields": [], "tracker": "", "rest": "", "beside": [], "within": [], "after": False,
                "said": check.fields(mask[start:end]), "span": (start, end), "last_line": text.count("\n", 0, len(text[:end].rstrip()))}
        found[named[1]] = item
        for label, following in zip(labels, [*labels[1:], None]):
            value = text[label.end():following.start() if following else end]
            value = re.sub(r"\A(?:[ \t]*\n)+|\A[ \t]+", "", value).rstrip()
            if label[1] == "Tracker":
                item["tracker"], _, value = value.partition("\n")
                item["tracker"] = item["tracker"].strip()
                item["rest"] += "\n\n" + value.strip()
                item["after"] = item["after"] or bool(re.search(r"\w", value))
            else:
                item["fields"].append((label[1], value))
    for item in found.values():
        values = item["said"]  # an ID in a sample is of nobody
        item["epic"] = next((f"E{n}" for n in check.ids("E", values.get("Epic", ""))), None)
        item["stories"] = [f"S{n}" for n in dict.fromkeys(check.ids("S", values.get("Stories", "")))]
        item["needs"] = [f"S{n}" for n in dict.fromkeys(check.ids("S", values.get("Depends on", "").split("—")[0]))]
    return found


def section(text, title):
    found = re.search(rf"^## {title}\s*\n(.*?)(?=^#{{1,2}} |\Z)", check.FENCE.sub("", text), re.M | re.S)
    return found[1] if found else ""


def loose_text(text, items):
    """The names of the parts of the backlog, outside its items and the format's sections, whose text goes in no ticket."""
    text = re.sub(r"\A---\n.*?\n---(?=\n|\Z)", "", text, count=1, flags=re.S)
    mask = blank(text)
    heads = list(re.finditer(r"^(?:#{1,6} [ES]\d+\. .*|#{1,2} (.+))\n?", mask, re.M))
    first = next((head.start() for head in heads if not head[1]), len(text))
    titles = {title for item in items.values() for title in (item["title"], check.DROPPED.sub("", item["title"]).strip()) if title}
    entry = re.compile("|".join([*map(re.escape, sorted(titles, key=len, reverse=True)), r"\b[ES]\d+\b"]), re.I)

    def says(start, end):
        for line, shown in zip(text[start:end].split("\n"), mask[start:end].split("\n")):
            if re.match(r"#{1,6} ", shown):
                continue
            # The index the format allows before the first epic: only IDs, titles, links and signs.
            if start < first and re.match(r"\s*(?:[-*+]|\d+[.)])\s", shown):
                line = entry.sub("", LINK.sub(lambda m: m["code"] or "", re.sub(r"^\s*\d+", "", line)))
            if re.search(r"\w", line):
                return True
        return False

    parts = [("the text before the first heading", 0, heads[0].start() if heads else len(text))]
    parts += [(f"the section `{head[1].strip()}`", head.end(), after.start() if after else len(text))
              for head, after in zip(heads, [*heads[1:], None]) if head[1] and head[1].strip() not in SECTIONS]
    return [name for name, start, end in parts if says(start, end)]


def retained(text):
    """[(decision, {item IDs})] of each line of `Published batches`."""
    return [((re.search(r"Decision:\s*(D\d+)", line) or ["", ""])[1],
             set(re.findall(r"(?:^|,)\s*([ES]\d+)\b", line.partition("Items:")[2].split("·")[0])))
            for line in re.split(r"^- ", section(text, "Published batches"), flags=re.M)[1:]]


# --- the ticket

def absolute(links):
    """A replacement for LINK: a path relative to the backlog becomes one from the root of the repository."""
    def swap(m):
        link = m["delimited"] or m["bare"]
        if not link or re.match(r"[a-zA-Z][\w+.-]*:|/", link):
            return m[0]
        path, sep, anchor = link.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(check.BACKLOG), path)) if path else check.BACKLOG
        link = (links.rstrip("/") + "/" if links else "") + path + sep + anchor
        return f"](<{link}>" if m["delimited"] else f"]({link}"
    return swap


def content(name, items, target):
    """The title and the text of a ticket, without its last line."""
    def names(ids):
        return "\n".join(f"- {i}. {items[i]['title']}" for i in ids if i in items)
    item, headings, parts = items[name], target.get("headings") or {}, []
    for label, value in item["fields"]:
        if label in ("Epic", "Stories"):
            shown = names([item["epic"]] if label == "Epic" else (s for s in item["stories"] if s in items and not items[s]["dropped"]))
            if shown or label == "Stories":  # the IDs give way to the titles, and the samples stay
                value = "\n\n".join(filter(None, [shown, *(m[0] for m in check.FENCE.finditer(value))]))
        elif label == "Depends on":
            value = names(item["needs"]) + "\n\n" + value
        parts.append((label, value))
    if name[0] == "E":
        # The sources and the boundary of an epic are those of its stories.
        own = [(s, dict(items[s]["fields"])) for s in item["stories"] if s in items and not items[s]["dropped"]]
        covers = dict.fromkeys(c.strip() for s, _ in own for c in items[s]["said"].get("Covers", "").split(",") if c.strip())
        parts.append(("Covers", ", ".join(covers)))
        parts.append(("Out of scope", "\n\n".join(f"{s}:\n{f['Out of scope']}" for s, f in own if f.get("Out of scope"))))
    text = [item["intro"], *(f"## {headings.get(label, label)}\n\n{value}" for label, value in parts if value), item["rest"].strip()]
    return f"{name}. {item['title']}", LINK.sub(absolute(target.get("links") or ""), check.ended("\n\n".join(filter(None, text)))).replace("\x1f", "")


def plain(text):
    """`text` without the differences of blank space a tracker may introduce. Inside a code block, line breaks and spaces are the sample."""
    text, parts, end = text.replace("\r\n", "\n").replace("\r", "\n"), [], 0
    for block in check.FENCE.finditer(text):
        # Nor does a tracker have to give back the marks around a sample: its language and what is before it are of the text.
        first, *code, _ = block[0].split("\n")
        before, _, language = first.partition(block["fence"])
        # The list a sample is in may indent its fences and its code by a different amount.
        # Blank lines are of the sample too, except at its edges.
        code = textwrap.dedent("\n".join(line.rstrip() for line in code).strip("\n"))
        parts += [" ".join(text[end:block.start()].split()), " ".join(f"{before} ```{language.strip()}".split()), code, "```"]
        end = block.end()
    return "\n".join(filter(None, [*parts, " ".join(text[end:].split())]))


def digest(title, body):
    return hashlib.sha256(json.dumps([plain(title), plain(body)]).encode()).hexdigest()


def unmark(body):
    """(text, key, digest): the identity line `publish` puts at the end is taken apart from the text. In a sample it is a quote."""
    # Looking for the samples of a long text made on purpose takes long, and most tickets have no such line.
    marks = list(MARK.finditer(blank(body))) if MARK.search(body) else []
    return (body[:marks[-1].start()] + body[marks[-1].end():], marks[-1][1], marks[-1][2]) if marks else (body, None, None)


def private(text):
    """The first path of this machine, or link that leaves the repository, or None."""
    text = text.replace("\\/", "/")  # the JSON of PHP writes each / so
    outside = (m["delimited"] or m["bare"] for m in LINK.finditer(check.ended(text)) if m["delimited"] or m["bare"])
    found = PRIVATE.search(text)
    return found[0] if found else next((link for link in outside if re.search(r"(?:^|/)\.\.(?:[/#]|$)", link)), None)


def claimed(ticket):
    return ticket.get("key") or unmark(ticket.get("body") or "")[1]


def identity(ticket):
    """What a ticket says it is, unless who created it cannot write in the project: anybody can compute that line."""
    return None if ticket.get("trusted") is False else claimed(ticket)


def mentions(ticket, key):
    """Whether the text of a ticket has the key of an item, and not that of another one that starts the same, wherever it is."""
    return bool(re.search(rf"{re.escape(key)}(?!\d)", ticket.get("body") or ""))


# --- what lets a batch be published

def read_decisions(repo):
    """{D<n>: (front matter, whole text)}"""
    files = {f"D{m[1]}": check.read(p) for p in sorted((repo / ".kickoff/decisions").glob("D*.md"))
             for m in [re.match(r"D(\d+)-", p.name)] if m}
    return {name: (check.front_matter(text), text) for name, text in files.items()}


def eligibility(repo, text, items, decisions, problem):
    """Report what keeps an unpublished batch from being published: approvals, coverage, findings. Returns what was not checked."""
    header, metas = check.front_matter(text), {name: meta for name, (meta, _) in decisions.items()}
    status, name, source = header.get("status", ""), header.get("decision", ""), header.get("source", "")
    if status != "approved":
        problem("backlog_approval", f"the batch is {status or 'without status'}, not approved", owner="review")
    else:
        for error in check.approval_errors(repo, metas, name, name or "the batch", name):
            problem("backlog_approval", error, owner="review")
        path = metas.get(name, {}).get("path")
        if path and path != check.BACKLOG:
            problem("backlog_approval", f"{name} approves {path}, not the backlog", owner="review")

    # check.py names the approval at fault at the start of its message.
    lines, errors = check.check(repo)
    unchecked = [line for line in lines if "not checked" in line]
    unchecked += [f"{part} of the backlog goes in no ticket" for part in loose_text(text, items)]

    def behind(decision, owner):
        """`breakdown` when the scope has a later approval that is current: only the backlog is left behind."""
        latest = check.latest_approval(metas, decision) if decision in metas else decision
        return "breakdown" if latest != decision and not check.approval_errors(repo, metas, latest, latest, latest) else owner

    config = json.loads(check.read(repo / ".kickoff/config.json") or "{}")
    mvp = next((s["path"] for s in config.get("sources", []) if s.get("covers") == "mvp"), check.MVP)
    path = metas.get(source, {}).get("path")
    cited = any(re.search(rf"/ {re.escape(source)}\b", i["said"].get("Covers", "")) for i in items.values())
    owner = "mvp" if path == mvp or (not path and not cited) else "feature"
    if lines[0].startswith("P4: missing"):
        problem("coverage", lines[0], owner="breakdown")
    for error in errors:
        story = re.match(r"(S\d+) F\d+ / (D\d+) (?:is|has) ", error)
        if error.startswith(f"source {source} "):
            problem("scope_approval", error, owner=behind(source, owner))
        elif story:
            problem("scope_approval", error, story[1], behind(story[2], "feature"))
        elif not error.startswith("broken link "):
            problem("coverage", error, owner="breakdown")
    # check.py does not say which story has a broken link, and one in published or dropped work holds nothing.
    kept = blank(text)
    for item in reversed(items.values()):
        if item["tracker"] or item["dropped"]:
            kept = kept[:item["span"][0]] + kept[item["span"][1]:]
    for error in dict.fromkeys(check.link_errors(repo / check.BACKLOG, kept)):
        problem("coverage", error, owner="breakdown")
    history = {i for _, ids in retained(text) for i in ids}
    for i, item in items.items():
        if item["tracker"] and i not in history:
            problem("coverage", f"{i} has `Tracker: {item['tracker']}` and no line of `Published batches` names it: it may be of a sample, or that line is missing or incomplete",
                    i, "breakdown")
        if item["tracker"] or item["dropped"]:
            # It can be history, or a condition of the story that follows.
            unchecked += [f"the text after `Tracker:` in {i} goes in no ticket of the batch"] if item["after"] else []
            unchecked += [f"the text under `{title}`, after {i}, goes in no ticket of the batch" for title in item["within"] + item["beside"]]
        elif item["beside"]:
            problem("coverage", f"no ticket would carry the text under `{'`, `'.join(item['beside'])}`, after {i}", owner="breakdown")
        epic = items.get(item["epic"])
        if not item["tracker"] and not item["dropped"] and epic and epic["dropped"] and not epic["tracker"]:
            problem("coverage", f"{i} is in {item['epic']}, which is dropped", owner="breakdown")

    if status != "approved":
        return unchecked
    findings = re.split(r"^### (RV\d+)\. (.*)\n?", section(text, "Review findings"), flags=re.M)
    findings = {n: body for n, title, body in zip(findings[1::3], findings[2::3], findings[3::3]) if not title.rstrip().endswith("— resolved")}
    if header.get("open_findings") != str(len(findings)):
        problem("findings", f"open_findings is {header.get('open_findings', 'missing')} and {len(findings)} findings are open", owner="review")
    # What was authorized quotes titles of the backlog: it accepts nothing.
    approval = readable_text(decisions.get(name, ({}, ""))[1]).split(HEADING)[0]
    earlier = [(d, blank(decisions.get(d, ({}, ""))[1])) for d, _ in retained(text)]
    for finding, body in findings.items():
        for accepted in re.findall(rf"\b{finding},\s*(D\d+)\b", approval):
            meta, reason = decisions.get(accepted, ({}, ""))
            if (meta.get("status") == "accepted" and re.search(rf"^Scope:.*\b{finding}\b", readable_text(reason), re.M)
                    and not any(d == accepted or re.search(rf"\b{accepted}\b", old) for d, old in earlier)):
                break
        else:
            found = re.search(r"^Owner: *(\w+)", body, re.M)
            problem("findings", f"{finding} is open and {name} names no accepted decision that accepts it for this batch",
                    finding, found[1] if found else "review")
    return unchecked


# --- the authorization

def recorded(name, decision):
    """The last authorization in the decision `name`, or None. One that cannot be read, or that is not of that decision, authorizes nothing."""
    blocks = authorizations(name, decision[1]) if decision else []
    try:
        found = json.loads(blocks[-1]) if blocks else None
    except ValueError:
        return None
    return found if isinstance(found, dict) and all(isinstance(found.get(k), dict) for k in ("destination", "target", "items")) else None


def differences(old, destination, target, batch):
    """One line for each thing of the plan that the authorization `old` does not cover."""
    lines = []
    for part, new in (("destination", destination), ("target", target)):
        was = old[part]
        moved = [f"{k} {json.dumps(was.get(k), ensure_ascii=False)} → {json.dumps(new.get(k), ensure_ascii=False)}"
                 for k in dict.fromkeys([*was, *new]) if (was.get(k) or None) != (new.get(k) or None)]
        if moved:
            lines.append(f"{part}: {', '.join(moved)}")
    elsewhere = bool(lines)  # already said: what each ticket needs because of it is not repeated
    for i in batch:
        was, why = old["items"].get(i["id"]), []
        if was is None:
            why.append("it was not in what was authorized")
        else:
            changed = was.get("text") != i["text"]
            if changed:
                why.append("its approved text changed")
            if was.get("ref") not in (None, i["ref"]) and not elsewhere:
                why.append(f"its ticket was {was['ref']}, now {i['ref'] or 'none'}")
            if i["action"] == "update" and was.get("action") != "update" and (changed or not elsewhere):
                why.append(f"{i['ref']} already exists with an earlier text, and its update was not shown")
            elif not i["ref"]:
                new = [ref for ref in i["same_title"] if ref not in was.get("same_title", [])]
                if new:
                    why.append(f"{', '.join(new)} has the same title, or the identity of this item in a quote or in a line that changed")
        if why:
            lines.append(f"{i['id']}: {'; '.join(why)}")
    current = {i["id"] for i in batch}
    return lines + [f"{name}: it is no longer in the batch" for name in old["items"] if name not in current]


def authorization(decision, destination, target, shown, batch):
    """What `run` adds to the decision once the user says yes: a part to read and the same plan as data."""
    where = " · ".join(f"{k} {v}" for k, v in destination.items())
    how = " · ".join(f"{k} {json.dumps(v, ensure_ascii=False)}" for k, v in target.items())
    lines = []
    for i in shown:
        line = f"- {i['action']} {i['id']}. {i['title']}"
        if i["action"] == "update":
            line += f" ({', '.join(i['fields'])})"
        if i["ref"]:
            line += f" — {i['ref']}"
        if i["epic"]:
            line += f" — in {i['epic']}"
        if i["depends_on"]:
            line += f" — blocked by {', '.join(i['depends_on'])}"
        if i["same_title"] and not i["ref"]:
            line += f" — another ticket has the same title, or its identity in a quote or in a line that changed: {', '.join(i['same_title'])}"
        lines.append(line)
    data = {"destination": destination, "target": target,
            "items": {i["id"]: {k: i[k] for k in ("action", "ref", "text", "same_title")} for i in batch}}
    return (f"{HEADING}\n\nBatch: {decision}\nDestination: {where}\nTarget: {how}\n\n" + "\n".join(lines)
            + f"\n\n```json kickoff-publication\n{json.dumps(data, ensure_ascii=False)}\n```")


# --- the plan

def make_plan(repo, given, snapshot):
    """(the plan, the exact bytes of the backlog it comes from, {ID: reference} of the batch)."""
    plan = {"status": "blocked", "decision": None, "source": None, "destination": {}, "target": None,
            "counts": {"create": 0, "update": 0, "reuse": 0, "link": 0}, "items": [], "separate": [], "drift": [], "foreign": [],
            "unchecked": [], "pending": [], "authorization": None, "differences": [], "problems": []}
    problems = plan["problems"]

    def problem(code, detail, id=None, owner=None, **more):
        same = next((p for p in problems if (p["code"], p["id"], p["owner"]) == (code, id, owner)), None)
        if same:
            same["detail"] += "; " + detail
        else:
            problems.append({"code": code, "id": id, "owner": owner, "detail": detail, **more})

    config = json.loads(check.read(repo / ".kickoff/config.json") or "{}")
    adopted = next((s["path"] for s in config.get("sources", []) if s.get("covers") == "backlog"), None)
    if adopted:
        problem("adopted", f"{adopted} is adopted: plan and record its publication by reading it")
        return plan, b"", {}
    path = repo / check.BACKLOG
    if not path.is_file():
        problem("coverage", "there is no backlog", owner="breakdown")
        return plan, b"", {}
    raw = path.read_bytes()
    text = raw.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    header, items, decisions = check.front_matter(text), parse(text), read_decisions(repo)
    published, name = header.get("status") == "published", header.get("decision", "")
    plan["decision"], plan["source"] = header.get("decision"), header.get("source")

    # The batch, and what is only checked: the published epics and stories it uses, and those whose ticket a person made.
    live = {i: item for i, item in items.items() if not item["dropped"]}
    if published:
        # The current batch may be retained already, when only its approval changed.
        before = {i for decision, ids in retained(text) if decision != name for i in ids}
        batch, used = [i for i in live if i not in before], set()
        for i in batch:
            if not live[i]["tracker"]:
                problem("reference", "the batch says it is published and this item has no reference", i)
    else:
        plan["unchecked"] = eligibility(repo, text, items, decisions, problem)
        batch = [i for i in live if not live[i]["tracker"]]
        used = {n for i in batch for n in (live[i]["epic"], *live[i]["needs"]) if n in items and items[n]["tracker"]} | {i for d, ids in retained(text) if not d for i in ids if i in live and live[i]["tracker"]}
    unfinished = bool(published and problems)

    # Where it goes and how it is represented.
    tracker = config.get("tracker") or {}
    destination = plan["destination"] = {k: tracker[k] for k in (*DESTINATION, "team") if str(tracker.get(k) or "").strip()}
    linear = str(destination.get("provider")).strip().lower() == "linear"  # it creates no issue without a team
    missing = [k for k in (*DESTINATION, *(["team"] if linear else [])) if k not in destination]
    if missing:
        problem("unconfigured", f"`tracker` in .kickoff/config.json has no {', '.join(missing)}", missing=missing)
    allowed = recorded(name, decisions.get(name))
    # What was sent is compared with the target it was sent with.
    target = allowed["target"] if allowed and (published or given is None) else given or {}
    target = plan["target"] = {k: target[k] for k in ("state", "labels", "parent", "dependencies", "links", "headings") if k in target}
    valid = {"state": isinstance(target.get("state"), str) and target["state"].strip(),
             "parent": target.get("parent") in RELATIONS, "dependencies": target.get("dependencies") in RELATIONS,
             "labels": isinstance(target.get("labels") or [], list),
             "links": not target.get("links") or isinstance(target["links"], str) and BASE.fullmatch(target["links"]),
             "headings": isinstance(target.get("headings") or {}, dict)}
    wrong = [k for k, ok in valid.items() if not ok]
    if wrong and batch and not published:
        problem("representation", f"the target does not say how to represent: {', '.join(wrong)}")
    texts = {i: content(i, items, {} if wrong else target) for i in batch}
    for i in batch:
        local = private("\n\n".join(texts[i]))
        if local and not published:
            problem("private", f"the ticket would carry a path that only exists on this machine: {local}", i, "breakdown")
        # Without its samples: the identity line would go inside this one as soon as somebody adds another to the ticket.
        opened = re.search(check.OPEN, check.FENCE.sub("·", texts[i][1] + "\n"), re.M)
        if opened and not published:
            problem("coverage", f"the ticket would carry a code block that is never closed: {opened[0].strip()}", i, "breakdown")
    nests, links = target.get("parent") == "native", target.get("dependencies") == "native"

    # What the tracker has.
    entries, others = (snapshot or {}).get("items"), (snapshot or {}).get("others") or []
    readable = snapshot is not None and snapshot.get("complete") is True and isinstance(entries, list) and isinstance(others, list) and all(
        isinstance(t, dict) and t.get("ref") and isinstance(t["ref"], str) for t in [*entries, *others])
    if not readable:
        problem("tracker", "the project was not read, or not whole: nothing proves that a ticket does not exist")
    elif not missing and str(snapshot.get("project_id")) != str(destination["project_id"]):
        problem("tracker", f"what was read is the project {snapshot.get('project_id')}, not {destination['project_id']}")
        readable = False
    others = {t["ref"]: t for t in others} if readable and not missing else {}  # of other projects: they only say what blocks what
    tickets = {t["ref"]: t for t in entries if t["ref"] not in others} if readable and not missing else None
    known = {item["tracker"]: i for i, item in items.items() if item["tracker"]}  # reference → ID
    refs, unclear, keys = {i: item["tracker"] or None for i, item in items.items()}, set(), {}
    if tickets is not None:
        base = ":".join(["kickoff", *(quote(str(destination[k]), safe="") for k in ("product", "project_id"))])
        keys, matches = {i: f"{base}:{i}" for i in items}, {}
        for ref in sorted(tickets):
            # Reading the samples of a long text takes long: only of the ones that name this project.
            if tickets[ref].get("key") or f"{base}:" in (tickets[ref].get("body") or ""):
                matches.setdefault(identity(tickets[ref]), []).append(ref)
        for i in (n for n in items if n in batch or n in used):
            ref, found = refs[i], matches.get(keys[i], [])
            if ref:
                # Whoever created it, a ticket that says it is another item is the wrong reference.
                other = claimed(tickets[ref]) if ref in tickets else None
                copies = [copy for copy in found if copy != ref and tickets[copy].get("trusted") is True]
                if ref not in tickets:
                    problem("reference", f"{ref} is {'in another project' if ref in others else 'not in the tracker'}", i)
                elif (twin := next((n for n in items if n != i and items[n]["tracker"] == ref), i)) != i or (other or "").startswith("kickoff:") and other != keys[i]:
                    problem("reference", f"{ref} is the ticket of {twin if twin != i else other}", i)
                elif copies:
                    problem("identity", f"{', '.join([ref, *copies])} have the identity of this item", i)
                else:
                    continue
                unclear.add(i)
            elif len(found) > 1:
                problem("identity", f"{', '.join(found)} have the identity of this item", i)
                unclear.add(i)
            elif found and found[0] in known:
                problem("reference", f"{found[0]} has the identity of this item and is the reference of {known[found[0]]}", i)
                unclear.add(i)
            elif found:
                refs[i] = found[0]
            elif away := [ref for ref, t in others.items() if identity(t) == keys[i] or t.get("trusted") is not False and mentions(t, keys[i])]:
                problem("reference", f"{', '.join(away)} has the identity of this item, or has it in a quote, cut or changed, and is in another project", i)
                unclear.add(i)
        for i, ref in ((i, ref) for i in items for ref in matches.get(keys[i], []) if ref != items[i]["tracker"] and not isinstance(tickets[ref].get("trusted"), bool)):
            problem("tracker", f"{ref} has the identity of this item and was read without its trusted, true or false", i)
            unclear.add(i)
        unread = [ref for ref, t in {**tickets, **others}.items() if t.get("trusted") is not False and not t.get("key")
                  and not isinstance(t.get("body"), str) and ref not in known]
        if unread and not published and any(not refs[i] and i not in unclear for i in batch):
            problem("tracker", f"nobody read whose tickets these are, without a key or a text: {', '.join(sorted(unread))}")
            unclear.update(i for i in batch if not refs[i])
        known.update({ref: i for i in items for ref in matches.get(keys[i], []) if ref not in known})

    titles = {i: {plain(t).casefold() for t in (item["title"], f"{i}. {item['title']}")} for i, item in items.items()}
    # A ticket whose identity line became a quote, or was changed, may still be the item: it is asked, not created again in silence.
    alike = {i: sorted(ref for ref, t in (tickets or {}).items() if (ref != refs.get(o := known.get(ref)) or items[o]["dropped"] and claimed(t) != keys.get(o)) and (
                 plain(t.get("title") or "").casefold() in titles[i] or i in keys and mentions(t, keys[i]))) for i in items}
    strangers = {ref: t.get("key") for ref, t in (tickets or {}).items() if t.get("trusted") is False and ref not in known}

    # Each ticket against what is approved now.
    fields, parents, missing_links = {}, [], []
    for i in batch:
        ticket = (tickets or {}).get(refs[i]) if i not in unclear else None
        needs = [n for n in live[i]["needs"] if n in live and n != i]
        if ticket is None:
            missing_links += [(i, n) for n in needs]
            continue
        needed = ["title", "body", *(["parent"] if nests else []), *(["blocked_by"] if links else [])]
        unread = [k for k in needed if k not in ticket or k != "parent" and not isinstance(ticket[k], list if k == "blocked_by" else str)]
        if unread:
            problem("tracker", f"{refs[i]} was read without its {', '.join(unread)}", i)
            continue
        body, _, sent = unmark(ticket["body"])
        said = [k for k, now, then in zip(("title", "body"), (ticket["title"], body), texts[i])
                if plain(now) != plain(then) and not wrong]
        intact = sent == digest(ticket["title"], body)
        above = refs[live[i]["epic"]] if live[i]["epic"] in refs else None
        moved = nests and ticket["parent"] != above and live[i]["epic"] not in unclear and (published or ticket["parent"] is not None)
        if moved and not published and above is None and ticket["parent"] in alike.get(live[i]["epic"], []) and ticket["parent"] not in strangers:
            problem("edited", f"{i} is in {ticket['parent']}, which has the title of this item, or its identity in a quote or in a line that changed", live[i]["epic"])
            moved = False
        kept = ([] if intact and not published else said) + (["parent"] if moved else [])
        if kept and not published:
            problem("edited", f"{refs[i]} has another {', '.join(kept)} and it is not what `publish` sent", i)
        if said and intact and not published:
            fields[i] = said
        if nests and ticket["parent"] is None and live[i]["epic"]:
            parents.append(i)
        if links:
            blockers = {known.get(ref) for ref in ticket["blocked_by"]} - {None}
            if blockers - set(needs) or published and set(needs) - blockers:
                kept.append("blocked_by")
            missing_links += [(i, n) for n in needs if n not in blockers]
        if kept:
            plan["drift"].append({"id": i, "fields": kept})
    if links and tickets and not published:
        unread, around = set(), {**tickets, **others}
        for i in batch:
            for n in (n for n in live[i]["needs"] if n in live and n != i):
                chains, seen = [[refs[n] or n]], set()  # an item without a ticket goes by its ID
                for chain in chains:  # it grows while it is read
                    last = chain[-1]
                    if last == refs[i]:
                        problem("relation", f"{i} depends on {n}, and that closes a cycle, where each one waits for the next: {' → '.join([refs[i], *chain])}", i)
                        break
                    if last in seen:
                        continue
                    seen.add(last)
                    if last not in around and last not in items:
                        # What is linked already closes no new cycle, and a reference that leads nowhere is said above.
                        if (i, n) in missing_links and last not in unread and known.get(last) not in unclear:
                            unread.add(last)
                            problem("tracker", f"{last} was not read, and it is in the chain that blocks {i}", known.get(last))
                        continue
                    item, ticket = known.get(last, last), around.get(last, {"blocked_by": []})
                    waits = ticket.get("blocked_by")
                    if not isinstance(waits, list):
                        waits = []
                        if (i, n) in missing_links and refs[i] and item not in batch and last not in unread:  # one of the batch is said above
                            unread.add(last)
                            problem("tracker", f"{last} was read without its blocked_by, and what depends on it already exists", known.get(last))
                    approved = [refs[m] or m for m in live[item]["needs"] if m in live and m != item] if item in batch else []
                    chains += [[*chain, ref] for ref in (*waits, *approved)]

    # What is shown.
    plan["foreign"] = [{"id": i, "ref": ref} for i in items for ref in sorted(strangers) if strangers[ref] == keys[i] or ref in alike[i]]
    for i in (n for n in items if n in batch or n in used):
        item, action = items[i], "update" if i in fields else "reuse" if i in used or published else "create"
        plan["items"].append({
            "id": i, "title": item["title"], "epic": item["epic"], "depends_on": [n for n in item["needs"] if n in live and n != i],
            "action": action, "ref": refs[i], "fields": fields.get(i, []),
            "same_title": [ref for ref in alike[i] if ref not in strangers]})
        plan["counts"][action] += 1
    if links:
        plan["counts"]["link"] = sum(len(i["depends_on"]) for i in plan["items"] if i["id"] in batch)
    named = set(re.findall(r"^[-*] +([ES]\d+)\b", section(text, "Changes"), re.M))
    for i, item in items.items():
        if item["dropped"]:
            found = sorted(ref for ref, owner in known.items() if owner == i and ref != item["tracker"] and i not in unclear)
            if item["tracker"]:
                found = [item["tracker"], *found] if i in named else []
            # Of several with its identity, only the one in `Tracker:` is surely its own: another may be a copy somebody gave other work.
            ours = [ref for ref in found if ref != item["tracker"] or claimed(t := (tickets or {}).get(ref, {})) == keys.get(i) or mentions(t, keys[i])]
            for ref in found:
                ticket = (tickets or {}).get(ref, {})
                says = claimed(ticket) or ""
                # Without an identity that counts, one in a quote or in a line that changed is enough to not propose it.
                names = [says] if says.startswith("kickoff:") else re.findall(r"kickoff:[^\s:`]+:[^\s:`]+:[ES]\d+", ticket.get("body") or "")
                owner = next((n for n in live if refs[n] == ref or keys.get(n) in names), next((key for key in names if key != keys.get(i)), None))
                # A title is only a hint: any identity counts more, but a copy keeps the one of the first.
                if not owner and (not names or ref != item["tracker"]):
                    owner = next((f"{n}, by its title" for n in live if plain(ticket.get("title") or "").casefold() in titles[n]), None)
                if ref != item["tracker"] and len(ours) > 1:
                    plan["unchecked"].append(f"{ref} has the identity of {i}, which is dropped, and so has {', '.join(o for o in ours if o != ref)}: it may be a copy with other work, and closing it is not proposed")
                elif owner:
                    plan["unchecked"].append(f"{ref} {'is the `Tracker:`' if ref == item['tracker'] else 'has the identity'} of {i}, which is dropped, and the ticket of {owner}: closing it is not proposed")
                elif not (says.startswith("kickoff:") or isinstance(ticket.get("body"), str)):
                    plan["unchecked"].append(f"{ref} is the `Tracker:` of {i}, which is dropped, and nobody read it in the project: closing it is not proposed")
                else:
                    plan["separate"].append({"id": i, "ref": ref})
            if not found and not item["tracker"]:  # it may be of somebody else: it is not proposed for closing
                plan["unchecked"] += [f"{ref} has the identity of {i}, which is dropped, in a quote or in a line that changed: it may be its ticket"
                                      for ref in alike[i] if ref not in strangers and mentions(tickets[ref], keys[i])]

    sent = {i: refs[i] for i in batch}
    if published:
        plan["status"] = "blocked" if unfinished else "unverified" if problems else "published"
    if published or problems:
        return plan, raw, sent

    # What is left to do, epics first and relations last.
    shown = {i["id"]: i for i in plan["items"]}
    pending = []
    for i in sorted(batch, key=lambda i: i[0] != "E"):
        title, body = texts[i]
        body += f"\n\n{keys[i]} sha256:{digest(title, body)}"
        if not refs[i]:
            pending.append({"op": "create", "id": i, "key": keys[i], "title": title, "body": body,
                            "parent": live[i]["epic"] if nests else None, "state": target["state"], "labels": target.get("labels") or []})
        elif i in fields:
            pending.append({"op": "update", "id": i, "title": title, "body": body})
    pending += [{"op": "parent", "id": i, "parent": live[i]["epic"]} for i in parents]
    pending += [{"op": "link", "id": i, "blocked_by": n} for i, n in missing_links if links]

    # An authorization covers the text of the backlog; how it is written in the ticket is the target's.
    contents = [{**shown[i], "text": digest(*content(i, items, {}))} for i in batch]
    # Also when nothing is left to write: the reference that is saved is the one that was authorized.
    if not differences(allowed, destination, target, contents) if allowed else not pending:
        plan["status"], plan["pending"] = "ready" if pending else "complete", pending
        return plan, raw, sent
    last, seen = name, set()
    while not allowed and last in decisions and last not in seen:  # what the replaced approval authorized is only compared
        seen.add(last)
        last = next((f"D{n}" for n in check.ids("D", decisions[last][0].get("supersedes", ""))), None)
        allowed = recorded(last, decisions.get(last))
    plan["status"] = "unauthorized"
    plan["differences"] = differences(allowed, destination, target, contents) if allowed else []
    plan["authorization"] = authorization(name, destination, target, plan["items"], contents)
    return plan, raw, sent


# --- what a decision shows

# What a decision does not show as its own text, or nobody can tell: its header, a code block, a comment, an HTML element, a definition, which Markdown never shows, and an
# indented sample. One that nobody closed goes on to the end; a code block inside a quote, to the end of the quote.
START = r"^(?:[ \t>]|(?:[-*+]|\d+[.)])[ \t])*"  # what may be in a line before one of them
HEADER = r"\A---\n(?s:.*?)\n---$"
UNCLOSED = rf"^(?=[ \t\d.)*+-]*>){START}(?:`{{3}}|~{{3}})[^\n]*(?:\n[ \t]*>[^\n]*)*|{START}(?:`{{3,}}(?![^\n]*`)|~{{3}})(?s:.*)"
COMMENT = rf"(?:{START}|(?<!`))<!--(?s:.*?)-->"
ELEMENT = rf"{START}<(?:[!?]|(?!(?:a|br|hr|img)\b)(?P<tag>[a-zA-Z][\w-]*)(?=[\s/>]))(?s:.*</(?P=tag)\s*>|.*)"
# Its title may go on to the end of the paragraph, which a heading, a block or HTML also ends.
DEFINITION = rf"{START}\[[^\]\n]+\]:[^\n]*(?:\n(?![ \t>]*$|{START}(?:#{{1,6}}[ \t]|`{{3}}|~{{3}}|<))[^\n]*)*"
INDENTED = r"(?: {4}(?! *(?:`{3}|~{3}))|\t)[^\n]*"
SAMPLE = rf"^[ \t]*\n(?![ \t]*(?:$|(?:[-*+]|\d+[.)])[ \t])){INDENTED}(?:\n(?:{INDENTED}|[ \t]*$))*"  # one that starts as a list may be one
HIDDEN = re.compile("|".join((HEADER, check.FENCE.pattern, UNCLOSED, COMMENT, ELEMENT, DEFINITION, SAMPLE)), re.M)


def readable_text(text):
    """`text` with what a decision does not show in blank."""
    return HIDDEN.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), text)


def authorizations(name, text):
    """What each block of an authorization that is in view says; nothing, when what is above it is not what `authorization` writes for the decision `name`."""
    above, seen = re.compile(rf"^{HEADING}\n\nBatch: {name}\nDestination: .*\nTarget: .*\n\n(?:- .*\n)*\n\Z", re.M), readable_text(text)
    blocks = ((above.search(text, 0, block.start()), m[1]) for block in HIDDEN.finditer(text) if (m := RECORDED.fullmatch(block[0])))
    return [said if found and seen.startswith(HEADING, found.start()) else "" for found, said in blocks]


# --- the only write

def put(path, content, mode):
    """Create `path` with `content`, never over another file."""
    with open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as file:  # nobody else reads it meanwhile
        file.write(content)
        file.flush()
        os.fsync(file.fileno())
    os.chmod(path, mode)


def place(path, folder, content, mode):
    """`put`, and take away what it left when it fails. A file that was already there is somebody else's, and it stays."""
    try:
        put(path, content, mode)
    except FileExistsError:
        raise
    except OSError:
        if os.path.lexists(path):
            take_out(path, folder, "new version", content.startswith)
        raise


def take_out(path, folder, name, spare=lambda content: False):
    """Move a file to `folder`, which may be on another disk, or delete it when it is `spare`. If it cannot be kept there, it goes back."""
    moved = path.with_name(f".{path.name}.{folder.name}")
    os.rename(path, moved)
    try:
        content = moved.read_bytes()
        if not spare(content):
            (folder / name).write_bytes(content)
    except OSError:
        with contextlib.suppress(OSError):
            (folder / name).unlink()
        if not os.path.lexists(path):
            os.rename(moved, path)
        raise
    moved.unlink()


def current(path):
    """What a file has, or None when there is none or it cannot be read."""
    try:
        return path.read_bytes()
    except OSError:
        return None


def sources(repo, adopted):
    """{path: content} of the files that decide whether the batch is published and where, without the backlog and what its save puts beside it. It never raises."""
    backlog = os.path.realpath(repo / check.BACKLOG)  # it may be a link to another .md of the folder
    # The walk enters no folder that is a link, or it may never end. In these four, which may be one, what decides something is at the first level.
    folders = [*os.walk(repo / ".kickoff"), *(next(os.walk(repo / ".kickoff" / top), ("", [], [])) for top in ("decisions", "domains", "features", "product"))]
    inside = (os.path.relpath(os.path.join(folder, name), repo) for folder, _, names in folders for name in names if name.endswith(".md"))

    def own(name):
        """Whether it is the backlog or its original. Where upper case does not count, another name of the same file is too."""
        real = os.path.realpath(repo / name)
        mine = next((path for path in (backlog, f"{backlog}.kickoff-original") if real.casefold() == path.casefold()), None)
        with contextlib.suppress(OSError):  # one that does not exist is no other file
            return mine is not None and (real == mine or os.path.samefile(real, mine))
        return False

    # Only a regular file is read: a pipe or a device may never end.
    return {name: current(repo / name) if os.path.isfile(repo / name) else None
            for name in {".kickoff/config.json", *inside, *adopted} if not own(name)}


def save(path, raw, refs, changed):
    """Add the references and `status: published` to the backlog, or raise OSError: ../../../references/knowledge-base.md § Saving.

    `changed()` names the sources that are not what the plan read."""
    path = path.resolve()
    lines = re.findall(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+\Z", raw.decode("utf-8"))
    items = parse("".join(re.sub(r"[\r\n]+\Z", "\n", line) for line in lines))
    end = re.search(r"[\r\n]+\Z", lines[0])[0]
    for number in range(1, len(lines)):
        if lines[number].rstrip() == "---":
            break
        lines[number] = re.sub(r"^(\s*status\s*:\s*)approved\b", r"\1published", lines[number])
    for i, ref in refs.items():
        last = items[i]["last_line"]
        lines[last] = lines[last] + f"Tracker: {ref}{end}" if lines[last].endswith(("\r", "\n")) else f"{lines[last]}{end}Tracker: {ref}"
    text = "".join(lines)
    result = text.replace("\r\n", "\n").replace("\r", "\n")
    if check.front_matter(result).get("status") != "published" or any(parse(result)[i]["tracker"] != ref for i, ref in refs.items()):
        raise OSError("the prepared copy does not read back as published")
    new, mode = text.encode("utf-8"), stat.S_IMODE(path.stat().st_mode)
    aside = path.with_name(path.name + ".kickoff-original")
    folder, keep, checking = Path(tempfile.mkdtemp(prefix="kickoff-publish-")), False, False
    try:
        (folder / "copy").write_bytes(raw)
        trial = path.with_name(f".{path.name}.{folder.name}")
        try:
            put(trial, new, mode)
        finally:
            trial.unlink(missing_ok=True)
        try:
            open(aside, "xb").close()  # the name is taken before the original goes there: nobody else's file is written over
        except FileExistsError as error:
            raise OSError(f"{aside} is already there: a save was cut short") from error
        try:
            os.replace(path, aside)
        except OSError:
            # Under a name that nobody else uses, no other save can put the original there between looking at it and deleting it.
            taken = aside.with_name(f".{aside.name}.{folder.name}")
            with contextlib.suppress(OSError):  # one that stays is named below
                os.rename(aside, taken)
                if taken.stat().st_size:  # somebody else's save put the original there: it goes back, never over another file
                    os.link(taken, aside)
                taken.unlink()
            raise
        keep, ours = True, b""  # what this save puts under the name
        try:
            if aside.read_bytes() != raw:
                raise OSError("the backlog changed while it was being saved")
            ours = new
            place(path, folder, new, mode)
            checking = True
            moved = changed()
            if current(path) != new or current(aside) != raw or moved:
                if os.path.lexists(path):
                    take_out(path, folder, "replaced version")
                ours = raw
                place(path, folder, raw, mode)
                raise OSError(f"{', '.join(moved)} changed while the backlog was being saved" if moved
                              else "the backlog was not what was prepared once it was saved")
        except OSError as error:
            if isinstance(error, FileExistsError):
                ours = b""
            with contextlib.suppress(OSError):  # what cannot be undone stays, and is named below
                found = current(path)
                if not os.path.lexists(path):
                    os.rename(aside, path)
                # Beside a file that this save left cut short, the original stays.
                elif found is not None and (found == ours or not ours.startswith(found)):
                    take_out(aside, folder, "original", lambda content: checking and content == raw)
            raise
        keep = False
        try:
            aside.unlink()
        except OSError as error:
            print(f"the backlog is saved, and this file has to be deleted by hand: {error}", file=sys.stderr)
    except OSError as error:
        said, there = [str(error)], os.path.lexists(path)
        if not there:
            said.append(f"there is no {path}")
        elif current(path) != raw:
            said.append(f"{path} is not what was approved")
        left = [p for p in (aside, *path.parent.glob(f".*.{folder.name}")) if os.path.lexists(p)]
        said += [f"{p} is left in the repository" for p in left]
        kept = sorted(p.name for p in folder.iterdir())
        keep = keep and bool(checking or left or not there or len(kept) > 1)
        if keep:
            said.append(f"what this save kept is in {folder}, a temporary folder: {', '.join(kept)}")
        raise OSError("; ".join(said)) from error
    finally:
        if not keep:
            shutil.rmtree(folder, ignore_errors=True)


def main(argv):
    parser = argparse.ArgumentParser(description="Plan the publication of an approved backlog, and record it once done.")
    parser.add_argument("command", choices=("plan", "finish"))
    parser.add_argument("repo", type=Path)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--tracker", type=Path)
    args = parser.parse_args(argv)
    repo = args.repo.resolve()
    target, tracker = (json.loads(p.read_text(encoding="utf-8")) if p else None for p in (args.target, args.tracker))
    # Which files are adopted, or approved by a decision, is read once: in the middle of a save, a configuration half written would raise.
    config = json.loads(check.read(repo / ".kickoff/config.json") or "{}")
    adopted = {*(s["path"] for s in config.get("sources", []) if s.get("path")), check.PRDS[1]}
    with contextlib.suppress(OSError, UnicodeDecodeError):  # with a backlog of its own the plan says it, and without one nothing is saved
        adopted |= {meta["path"] for meta, _ in read_decisions(repo).values() if meta.get("path")}
    before = sources(repo, adopted)

    def changed():
        now = sources(repo, adopted)
        return sorted(name for name in {*before, *now} if before.get(name) != now.get(name))
    plan, raw, refs = make_plan(repo, target, tracker)
    if args.command == "finish":
        saved = False
        if plan["status"] == "complete":
            try:
                save(repo / check.BACKLOG, raw, refs, changed)
                saved = True
                plan = make_plan(repo, target, tracker)[0]  # what is reported is read back from the saved file
            except OSError as error:
                plan["status"] = "blocked"
                plan["problems"].append({"code": "save", "id": None, "owner": None, "detail": str(error)})
        plan["saved"] = saved
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return int(plan["status"] != "published" if args.command == "finish" else plan["status"] == "blocked")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
