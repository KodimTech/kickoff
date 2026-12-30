#!/usr/bin/env python3
"""Check the structure of <repo>/.kickoff/planning/backlog.md and report P4.

Usage: python3 check.py [repo]

Prints a `P4:` line, the stories that cover each `In` requirement and feature
decision, the active criteria no story covers and one line per error (of the
missing IDs, only the first 20 epics and 20 stories); exits 1 when there are
errors. Format: ../references/backlog-format.md. An adopted backlog, MVP or PRD
keeps its own format, so it is reported as not checked; an adopted backlog that
does not exist is an error.
Whether a story says what its source says is the skill's judgment, not this
script's. Standard library only; never writes.
"""
import hashlib
import json
import re
import sys
from itertools import islice
from pathlib import Path
from urllib.parse import unquote

STATUSES = ("generated", "reviewed", "approved", "published")
BACKLOG, MVP = ".kickoff/planning/backlog.md", ".kickoff/product/mvp.md"
PRDS = (".kickoff/product/prd.md", ".shipit/product/prd.md")
REQUIRED = ("Epic", "Outcome", "Acceptance", "Covers", "Links")
ITEM = r" *(?:[-*+]|\d+[.)]) +"
# A code block: three or more ` or ~, also in the line of a list item, up to a line with only the same mark, at least as long. With another ` in
# its line, it is code inside the text. One in the line of an item stops at the next item that opens with that mark, or many would take seconds.
# shortcut: with more than 20 lines inside that start with its mark, it counts as never closed, or it would take seconds; raise it for a real sample.
OPEN = rf"^(?:(?P<item>{ITEM})| *)(?P<fence>(?P<mark>[`~])(?P=mark){{2,}})(?!(?P=mark)|(?<=`)[^\n]*`)[^\n]*\n"
INSIDE = rf"(?:(?! *(?P=fence))(?(item)(?!{ITEM}(?P=fence)))[^\n]*\n)*?"
CLOSE = r" *(?P=fence)(?P=mark)*[ \t\r]*$"
FENCE = re.compile(rf"{OPEN}{INSIDE}(?:(?!{CLOSE}) *(?P=fence)[^\n]*\n{INSIDE}){{0,20}}{CLOSE}", re.M)
LABEL = re.compile(r"^(Epic|Outcome|Stories|Acceptance|Covers|Links|Out of scope|Depends on|Prerequisites"
                   r"|Planning|Open question|Tracker):", re.M)
# A code block or span, whose text is not a link, or the target of a link. As many ` as open a span close it, in its line or in a later one of its paragraph:
# a line that opens a block, a field, a list, a table, a quote or a heading ends it, or a loose ` would hide the links up to the next one. Markdown reads \\ and \`
# in order, before the spans, and a ` that nothing closes is only a sign. To look for links in more than one line, pass the text through `ended`.
STOPS = rf"(?<!\x1f\n)(?![ \t]*(?:$|[-*+>|#=_<]|\d+[.)]|`{{3}}|~{{3}})|{LABEL.pattern})"
SPAN = rf"(?P<escaped>\\`)?(?P<ticks>`+)(?!`)(?:(?(escaped)(?!\\``))(?:[^\n]|\n{STOPS}))*?(?<!`)(?P=ticks)(?!`)"
TARGET = r"\]\((?:<(?P<delimited>[^<>\n]*)>|(?P<bare>[^)\s]+))"
# The other ways to write a link, which a ticket does not carry, or not as a link: a definition, `[1]: path`, a space after the parenthesis and an HTML tag.
OTHER = (rf"^(?:{LABEL.pattern})?(?:[ \t>]|(?:[-*+]|\d+[.)])[ \t])*\[(?!\^|\s*\])[^\]\n]+\]:[ \t]*(?:<[^<>\n]*>|\S+)"
         r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?(?=[^\S\n]*$)|\]\(\s+[^\s)]+|(?i:<a\s[^<>\n]*?\bhref\s*=\s*[^\s>]+)""")
LINK = re.compile(rf"(?P<code>{FENCE.pattern}|{SPAN}|\\(?:\\|`+)|`+)|{TARGET}|(?P<other>{OTHER})", re.M)
DROPPED = re.compile(r"— dropped\b(.*)")
DROPPED_BODY = re.compile(r"(^#{1,6} [ES]\d+\. .*— dropped\b.*\n)(?:(?!#{1,6} .).*\n?)*", re.M)


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---(?:\n|$)", text, re.S)
    pairs = (line.split(" #")[0].partition(":") for line in (m.group(1).splitlines() if m else ()))
    return {k.strip(): v.strip() for k, sep, v in pairs if sep}


def ids(prefix, text):
    return [int(n) for n in re.findall(rf"\b{prefix}(\d+)\b", text)]


def items(text):
    """[(kind, number, title, body)] for each `## E<n>.` and `### S<n>.`; any other heading ends an item."""
    parts = re.split(r"^#{1,6} (.+)\n?", text, flags=re.M)
    found = ((re.match(r"([ES])(\d+)\. (.*)", h), body) for h, body in zip(parts[1::2], parts[2::2]))
    return [(m.group(1), int(m.group(2)), m.group(3), body) for m, body in found if m]


def fields(body):
    parts = LABEL.split(body)
    return {k: v.strip() for k, v in zip(parts[1::2], parts[2::2])}


def requirements(prd):
    """{H: (dropped, {AC: dropped})} from `**H1. …**` and its `- AC1: …` lines."""
    found, criteria = {}, {}
    for line in prd.splitlines():
        h = re.match(r"(?:#+ |\*\*)H(\d+)\b", line)
        ac = re.match(r"\s*- AC(\d+)\b:?(.*)", line)
        if h:
            criteria = {}
            found[int(h.group(1))] = (bool(re.search(r"— dropped \(D\d+\)", line)), criteria)
        elif ac:
            criteria[int(ac.group(1))] = bool(re.match(r"\s*dropped \(D\d+\)", ac.group(2)))
    return found


def scope(mvp):
    """{H: disposition} from the rows of the Scope table."""
    found = {}
    for line in mvp.splitlines():
        cells = [c.strip(" *`") for c in line.split("|")[1:-1]]
        h = ids("H", cells[0]) if cells else []
        disposition = next((c for c in cells[1:] if c in ("In", "Next", "Later")), None)
        if h and disposition:
            found[h[0]] = disposition
    return found


def anchors(text):
    """Heading anchors as GitHub generates them, repeated headings included."""
    found = set()
    for heading in re.findall(r"^#{1,6} (.+?)\s*$", FENCE.sub("", text), re.M):
        heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        slug = base = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        n = 0
        while slug in found:
            n += 1
            slug = f"{base}-{n}"
        found.add(slug)
    return found


def ended(text):
    """`text` with a mark at the end of each heading, quote, row of a table and comment: LINK takes no span past it."""
    return re.sub(r"^(?:[ \t]|(?:[-*+]|\d+[.)])[ \t])*(?:#{1,6}[ \t]|[>|]|<!--).*", "\\g<0>\x1f", text, flags=re.M)


def link_errors(path, text):
    errs = []
    for m in LINK.finditer(ended(text)):
        link = m["delimited"] or m["bare"]
        if m["other"]:
            errs.append(f"broken link {' '.join(m['other'].split())}: write it as [text](address)")
        if not link or re.match(r"[a-zA-Z][\w+.-]*:|//", link):
            continue
        name, _, anchor = unquote(link).partition("#")
        target = path.parent / name if name else path
        if not target.exists() or (anchor and target.suffix == ".md" and anchor not in anchors(read(target))):
            errs.append(f"broken link {link}")
    return errs


def latest_approval(decisions, name):
    """The last accepted decision on the same file as `name`: a later approval of the file renews the earlier ones."""
    path = decisions[name].get("path")
    same = [d for d, fm in decisions.items() if path and fm.get("status") == "accepted" and fm.get("path") == path]
    return max(same, key=lambda d: int(d[1:]), default=name)


def approval_errors(repo, decisions, name, label, evidence):
    """`evidence` is the decision whose path and digest prove the approval `name`; replacing either one is pending."""
    fm = decisions.get(name)
    if fm is None:
        return [f"{label} has no decision file"]
    errs, path, digest = [], decisions[evidence].get("path"), decisions[evidence].get("sha256")
    if fm.get("status") != "accepted":
        errs.append(f"{label} is {fm.get('status', 'without status')}, not accepted")
    elif not path or not digest:
        errs.append(f"{label} has no path and sha256: its approval cannot be verified")
    elif not (repo / path).is_file() or hashlib.sha256((repo / path).read_bytes()).hexdigest() != digest.lower():
        errs.append(f"{label} is stale: {path} changed after the approval")
    for other, replacement in decisions.items():
        replaced = ids("D", replacement.get("supersedes", ""))
        if replacement.get("status") == "proposed" and (int(name[1:]) in replaced or int(evidence[1:]) in replaced):
            errs.append(f"{label} has a pending replacement: {other}")
    return errs


def cycles(deps):
    """The shortest cycle, from its lowest ID, for each dependency that closes one: listing every cycle never ends."""
    found = []
    for start in sorted(deps):
        paths, seen = [[start]], set()
        for path in paths:  # grows as it goes: shortest first, then lowest IDs
            if start in deps[path[-1]]:
                found.append(path + [start])
            new = {n for n in deps[path[-1]] if n > start} - seen
            seen |= new
            paths += [path + [n] for n in sorted(new)]
    return found


def names(prefix, numbers):
    return ", ".join(f"{prefix}{n}" for n in numbers)


def check(repo):
    """(lines to print before `Errors:`, error messages)."""
    config = repo / ".kickoff/config.json"
    sources = json.loads(read(config)).get("sources", []) if config.is_file() else []
    adopted = {s.get("covers"): s["path"] for s in sources}
    if "backlog" in adopted:
        record = adopted["backlog"]
        if not (repo / record).exists():
            return [f"P4: missing — {record} is adopted and does not exist"], [f"adopted backlog {record} does not exist"]
        return [f"P4: not checked — {record} is adopted"], []
    path = repo / BACKLOG
    if not path.is_file():
        return ["P4: missing — no backlog"], []
    text = FENCE.sub("", read(path))
    fm, entries = front_matter(text), items(text)
    decisions = {f"D{m.group(1)}": front_matter(read(p)) for p in sorted((repo / ".kickoff/decisions").glob("D*.md"))
                 for m in [re.match(r"D(\d+)-", p.name)] if m}
    errs = []

    # Header and approval.
    status, source = fm.get("status", ""), fm.get("source", "")
    if status not in STATUSES:
        errs.append(f"status {status!r} is not one of: {', '.join(STATUSES)}")
    extra = [k for k in fm if k not in ("status", "source")]
    if status == "generated" and extra:
        errs.append(f"a generated batch carries only status and source, found: {', '.join(extra)}")
    if not source:
        errs.append("front matter has no source")
    elif not re.fullmatch(r"D\d+", source):
        errs.append(f"source {source!r} is not D<n>")
    elif status != "published":
        errs += approval_errors(repo, decisions, source, f"source {source}", source)

    # IDs.
    known = {k: {n for kind, n, _, _ in entries if kind == k} for k in "ES"}
    for kind in "ES":
        nums = [n for k, n, _, _ in entries if k == kind]
        errs += [f"{kind}{n} is defined twice" for n in sorted({n for n in nums if nums.count(n) > 1})]
        errs += [f"{kind}{n} is missing: IDs are never deleted, renumbered or reused"
                 for n in islice((n for n in range(1, max(nums, default=0)) if n not in known[kind]), 20)]
    live = {"E": {}, "S": {}}
    for kind, n, title, body in entries:
        dropped = DROPPED.search(title)
        if not dropped:
            live[kind][n] = fields(body)
            continue
        if not re.match(r" \(D\d+\): *\S", dropped.group(1)):
            errs.append(f"{kind}{n} is dropped without a decision and a reason")
    epics, stories = live["E"], live["S"]

    # Epic membership.
    listed = {n: ids("S", f.get("Stories", "")) for n, f in epics.items()}
    for e, members in listed.items():
        errs += [f"E{e} lists S{n}, which does not exist" for n in members if n not in known["S"]]
    for n, f in stories.items():
        own = ids("E", f.get("Epic", ""))[:1]
        errs += [f"S{n} has no {label}" for label in REQUIRED if not (own if label == "Epic" else f.get(label))]
        for e in own:
            if e not in known["E"]:
                errs.append(f"S{n} names E{e}, which does not exist")
            elif n not in listed.get(e, ()):
                errs.append(f"S{n} is not listed in E{e}")
        if own:
            errs += [f"E{e} lists S{n}, which names E{own[0]}" for e, members in listed.items()
                     if n in members and e != own[0]]

    # What each story covers.
    mvp_path, mvp = adopted.get("mvp", MVP), read(repo / MVP)
    prd_path = next((p for p in PRDS if (repo / p).is_file()), PRDS[0])
    prd = None if "prd" in adopted else requirements(read(repo / prd_path))
    disposition = scope(mvp) if "mvp" not in adopted else {}
    by_h, by_ac, by_feature = {}, set(), {}
    for n, f in sorted(stories.items()):
        published = bool(f.get("Tracker"))
        for ref in filter(None, (r.strip() for r in f.get("Covers", "").split(","))):
            h = re.fullmatch(r"H(\d+)(?: AC(\d+))?", ref)
            rule = re.fullmatch(r"([\w-]+) R(\d+)", ref)
            feature = re.fullmatch(r"F(\d+) / (D\d+)", ref)
            if h:
                req, ac = int(h.group(1)), h.group(2) and int(h.group(2))
                by_h.setdefault(req, []).append(n)
                by_ac.add((req, ac))
                gone, criteria = (prd or {}).get(req, (False, {}))
                if disposition and disposition.get(req) != "In":
                    errs.append(f"S{n} covers H{req}, which is {disposition[req]} in the MVP" if req in disposition
                                else f"S{n} covers H{req}, which is not in the MVP scope")
                elif prd is not None and (req not in prd or (ac and ac not in criteria)):
                    errs.append(f"S{n} covers {ref}, which the PRD does not define")
                elif (gone or criteria.get(ac)) and not published:
                    errs.append(f"S{n} covers {ref}, which is dropped")
            elif rule:
                domain = f"domains/{rule.group(1)}.md"
                if f"domain:{rule.group(1)}" not in adopted:
                    heading = re.search(rf"^#+ R{rule.group(2)}\b.*", read(repo / ".kickoff" / domain), re.M)
                    if not heading:
                        errs.append(f"S{n} covers {ref}, which {domain} does not define")
                    elif re.search(r"— dropped \(D\d+\)", heading.group(0)) and not published:
                        errs.append(f"S{n} covers {ref}, which is dropped")
            elif feature:
                decision = feature.group(2)
                by_feature.setdefault((int(feature.group(1)), decision), []).append(n)
                state = decisions.get(decision, {}).get("status")
                if decision not in decisions:
                    errs.append(f"S{n} {ref} has no decision file")
                elif state != "accepted" and not (published and state == "superseded"):
                    errs.append(f"S{n} {ref} is {state or 'without status'}, not accepted")
                elif not published and decision != source:  # the header already answers for `source`
                    errs += approval_errors(repo, decisions, decision, f"S{n} {ref}", latest_approval(decisions, decision))
            else:
                errs.append(f"S{n} Covers has {ref!r}, which is not H<n>, H<n> AC<n>, <domain> R<n> or F<n> / D<n>")

    # A feature approved again with no change: its published stories cover the new decision too.
    retained = re.search(r"^## Published batches\s*\n(.*?)(?=^#{1,2} |\Z)", text, re.M | re.S)
    for f, old, new in re.findall(r"\bF(\d+) / (D\d+) → (D\d+)", retained.group(1) if retained else ""):
        carried = {n for n in by_feature.get((int(f), old), ()) if stories[n].get("Tracker")}
        if carried and decisions.get(new, {}).get("status") in ("accepted", "superseded"):
            by_feature[int(f), new] = sorted(carried.union(by_feature.get((int(f), new), ())))

    # Links and dependencies.
    errs += link_errors(path, DROPPED_BODY.sub(r"\1", text))  # dropped work owes only its decision and reason
    deps = {}
    for n, f in sorted(stories.items()):
        wanted = set(ids("S", f.get("Depends on", "").split("—")[0]))
        errs += [f"S{n} depends on S{d}, which does not exist" for d in sorted(wanted - known["S"])]
        if n in wanted:
            errs.append(f"S{n} depends on itself")
        deps[n] = {d for d in wanted - {n} if d in stories}
    errs += ["dependency cycle: " + " → ".join(f"S{n}" for n in c) for c in cycles(deps)]

    # P4 per workflow-states.md: a feature batch answers for its own decision, an MVP batch for every `In`.
    included = [h for h, d in disposition.items() if d == "In"]
    approved = decisions.get(source, {}).get("path")
    feature_batch = approved != mvp_path if approved else not (mvp or "mvp" in adopted)
    features = {k: v for k, v in sorted(by_feature.items()) if not feature_batch or k[1] == source}
    active = {h: [ac for ac, gone in (prd or {}).get(h, (False, {}))[1].items() if not gone] for h in included}
    uncovered = [h for h in included if h not in by_h]
    unproven = [h for h in included if h in by_h and active[h] and not any((h, ac) in by_ac for ac in active[h])]
    if feature_batch and not features:
        p4 = f"P4: missing — no story for {source or 'its source'}"
    elif feature_batch or not (uncovered or unproven or "mvp" in adopted or not included):
        p4 = "P4: met"
        if features:
            p4 += ", if every approved change of " + "; ".join(
                f"F{f} / {d} has a story ({names('S', dict.fromkeys(v))})" for (f, d), v in features.items())
    elif "mvp" in adopted:
        p4 = f"P4: not checked — {mvp_path} is adopted"
    elif uncovered or unproven:
        p4 = "P4: missing — " + "; ".join(f"{gap} for {names('H', found)}" for gap, found in (
            ("no story", uncovered), ("no criterion covered", unproven)) if found)
    else:
        p4 = f"P4: missing — {mvp_path} has no In requirement"
    lines = [p4]
    lines += [f"H{h}: {names('S', dict.fromkeys(by_h.get(h, ()))) or 'none'}" for h in included]
    lines += [f"F{f} / {d}: {names('S', dict.fromkeys(v))}" for (f, d), v in sorted(by_feature.items())]

    left = [f"H{h} AC{ac}" for h in included for ac in active[h] if (h, ac) not in by_ac]
    skipped = [adopted[t] for t in ("mvp", "prd") if t in adopted]
    lines.append("Uncovered criteria: " + (f"not checked — {', '.join(skipped)} is adopted" if skipped
                                           else ", ".join(left) or "none"))
    return lines, list(dict.fromkeys(errs))


def main(argv):
    lines, errs = check(Path(argv[0] if argv else ".").resolve())
    print("\n".join(lines))
    print(f"Errors: {len(errs)}")
    for e in errs:
        print("- " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
