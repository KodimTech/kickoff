#!/usr/bin/env python3
"""Check the discovery documents in <repo>/.kickoff/ and report P1.

Usage: python3 check.py [repo] [--deep]

Prints a `P1:` line, the evidence strength the documents support and one line
per integrity error; exits 1 when there are errors. Formats:
../references/documents.md. Reads only field labels, markers, IDs and
enumerated values, which stay in English in every document language.
Standard library only; never writes.
"""
import json
import re
import sys
from pathlib import Path

OWNER = {"SEG": "product/users.md", "HYP": "research/hypotheses.md",
         "EV": "research/evidence.md", "EXP": "research/validation.md"}
ENUM = {
    "Category": {"desirability", "viability", "feasibility", "usability", "risk"},
    "Impact": {"high", "medium", "low"},
    "Uncertainty": {"high", "medium", "low"},
    "Status": {"open", "supported", "contradicted", "inconclusive", "retired"},
    "Type": {"behavior", "interview", "source", "founder"},
    "EXP Status": {"proposed", "agreed", "running", "done", "dropped"},
    "Evidence strength": {"none", "limited", "strong"},
}
HYP_REQUIRED = ["Category", "Impact", "Uncertainty", "Status", "Basis"]
BASIS = re.compile(r"(founder statement|proposed|EV\d+(\s*,\s*EV\d+)*|\(?inferred: .+\)?)\.?$")
REF = re.compile(r"\b(SEG|HYP|EXP|EV|D)(\d+)\b")
ENTRY = re.compile(r"^##\s+(SEG|HYP|EV|EXP)(\d+)\b(.*)$")
PLACEHOLDER = re.compile(r"<(?!https?:|/|!--|br\b)[^<>\n]{1,80}>")
UNRESOLVED = re.compile(r"\b(TBD|TODO)\b|\(proposed\)")  # open questions per workflow-states.md
CONTACT = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|\+\d[\d\s().-]{7,}\d")


def fields(body):
    """`Key: value` pairs, several per line when separated by ` · `."""
    out = {}
    for line in body.splitlines():
        for part in line.split(" · "):
            m = re.match(r"^\s*-?\s*([A-Z][A-Za-z ]{1,40}?):\s*(.*)$", part)
            if m and m.group(1) not in out:
                out[m.group(1)] = m.group(2).strip()
    return out


def entries(text):
    """[(prefix, number, heading rest, body)] for each `## <ID>` section."""
    found, cur = [], None
    for line in text.splitlines():
        m = ENTRY.match(line)
        if m or line.startswith("## ") or line.startswith("# "):
            cur = [m.group(1), int(m.group(2)), m.group(3), ""] if m else None
            if cur:
                found.append(cur)
        elif cur:
            cur[3] += line + "\n"
    return found


def section_at(text, pos):
    """The `## ` section of text that contains offset pos."""
    end = text.find("\n## ", pos)
    return text[text.rfind("\n## ", 0, pos) + 1:end if end >= 0 else len(text)]


def first_word(value):
    return re.split(r"[\s:,.—-]", value.strip().lower(), maxsplit=1)[0] if value.strip() else ""


def structure_errors(name, text):
    errs, lines = [], text.splitlines()
    in_code, prev_heading = False, None
    for i, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for m in PLACEHOLDER.finditer(line):
            errs.append(f"{name}:{i + 1}: placeholder {m.group(0)!r}")
        if name == "research/evidence.md":
            for m in CONTACT.finditer(line):
                errs.append(f"{name}:{i + 1}: contact detail {m.group(0)!r}")
        h = re.match(r"^(#{2,6})\s", line)
        if h or line.startswith("# "):
            level = len(h.group(1)) if h else 1
            if prev_heading and level <= prev_heading[1]:
                errs.append(f"{name}:{prev_heading[0] + 1}: empty section {lines[prev_heading[0]]!r}")
            # An ID entry may be just its heading (a segment named with nothing known yet).
            prev_heading = (i, level) if level >= 2 and not ENTRY.match(line) else None
        elif line.strip() and line.strip() != "---":
            prev_heading = None
        if re.match(r"^\|\s*:?-{3,}", line) and i > 0 and lines[i - 1].startswith("|"):
            if i + 1 >= len(lines) or not lines[i + 1].startswith("|"):
                errs.append(f"{name}:{i + 1}: empty table")
    if prev_heading:
        errs.append(f"{name}:{prev_heading[0] + 1}: empty section {lines[prev_heading[0]]!r}")
    return errs


def check(repo, deep=False):
    kb = repo / ".kickoff"
    docs = {str(p.relative_to(kb)): p.read_text(encoding="utf-8")
            for p in sorted(kb.rglob("*.md"))} if kb.is_dir() else {}
    errs = []
    for name, text in docs.items():
        errs += structure_errors(name, text)

    for name in ("product/vision.md", "product/users.md"):
        if name in docs and not re.match(r"---\n(.*\n)*?status: (draft|approved|superseded)\n(.*\n)*?---\n",
                                         docs[name]):
            errs.append(f"{name}: front matter needs status: draft | approved | superseded")

    # IDs: defined once, in their owning file, numbered 1..n with no gaps.
    defined, parsed = {}, {}
    for prefix, name in OWNER.items():
        parsed[prefix] = [e for e in entries(docs.get(name, "")) if e[0] == prefix]
        nums = [e[1] for e in parsed[prefix]]
        defined[prefix] = set(nums)
        for n in sorted({n for n in nums if nums.count(n) > 1}):
            errs.append(f"{name}: {prefix}{n} defined twice")
        for n in sorted(set(range(1, max(nums, default=0) + 1)) - set(nums)):
            errs.append(f"{name}: {prefix}{n} missing: IDs are never deleted, renumbered or reused")
    defined["D"] = {int(m.group(1)) for n in docs if (m := re.match(r"decisions/D(\d+)-", n))}
    # shortcut: a product whose own vocabulary matches EV<n> or D<n> (a car model, "D1") is reported as an
    # undefined ID; narrow this to field values if such a product shows up.
    for name, text in docs.items():
        for p, n in sorted({(m.group(1), int(m.group(2))) for m in REF.finditer(text)}):
            if n not in defined[p]:
                errs.append(f"{name}: {p}{n} is referenced but not defined")

    hyps = {e[1]: fields(e[3]) for e in parsed["HYP"]}
    evs = {e[1]: fields(e[3]) for e in parsed["EV"]}
    exps = {e[1]: (e[2], fields(e[3]), e[3]) for e in parsed["EXP"]}

    # A supported or contradicted status rests on linked evidence (evidence-and-validation.md § Hypotheses).
    for n, f in hyps.items():
        status = first_word(f.get("Status", ""))
        link = {"supported": "Supports", "contradicted": "Contradicts"}.get(status)
        if link and not any(re.search(rf"\bHYP{n}\b", e.get(link, "")) for e in evs.values()):
            errs.append(f"research/hypotheses.md: HYP{n} is {status} and no EV {link} names it")

    for n, f in hyps.items():
        for key in HYP_REQUIRED:
            if key not in f:
                errs.append(f"research/hypotheses.md: HYP{n} has no {key}")
            elif key == "Basis" and not BASIS.match(f[key]):
                errs.append(f"research/hypotheses.md: HYP{n} Basis {f[key]!r} is not one of: "
                            "founder statement, proposed, EV<n>, (inferred: <source>)")
            elif key in ENUM and first_word(f[key]) not in ENUM[key]:
                errs.append(f"research/hypotheses.md: HYP{n} {key} {f[key]!r} is not one of: "
                            + ", ".join(sorted(ENUM[key])))
    for n, f in evs.items():
        if first_word(f.get("Type", "")) not in ENUM["Type"]:
            errs.append(f"research/evidence.md: EV{n} Type {f.get('Type')!r} is not one of: "
                        + ", ".join(sorted(ENUM["Type"])))
    tests = {}
    for n, (heading, f, body) in exps.items():
        refs = tests[n] = {int(x) for x in re.findall(r"HYP(\d+)", heading)}
        if not refs:
            errs.append(f"research/validation.md: EXP{n} heading names no HYP it tests")
        if first_word(f.get("Status", "")) not in ENUM["EXP Status"]:
            errs.append(f"research/validation.md: EXP{n} Status {f.get('Status')!r} is not one of: "
                        + ", ".join(sorted(ENUM["EXP Status"])))
        for key in ("Pass if", "Fail if"):
            if not re.search(rf"\b{key}:\s*\S", body):
                errs.append(f"research/validation.md: EXP{n} has no {key}")

    critical = [n for n, f in hyps.items() if first_word(f.get("Impact", "")) == "high"
                and first_word(f.get("Uncertainty", "")) == "high"
                and first_word(f.get("Status", "")) != "retired"]
    for n in critical:
        validate = hyps[n].get("Validate", "")
        if not validate:
            errs.append(f"research/hypotheses.md: HYP{n} is critical and has no Validate")
        # Deep: Validate names an EXP whose heading names this HYP.
        elif deep and not any(n in tests.get(int(x), ()) for x in re.findall(r"\bEXP(\d+)", validate)):
            errs.append(f"research/hypotheses.md: HYP{n} is critical and no EXP tests it (deep)")

    # Evidence strength the entries support (evidence-and-validation.md § Assessment).
    support = {}
    for n, f in evs.items():
        for h in re.findall(r"HYP(\d+)", f.get("Supports", "")):
            support.setdefault(int(h), set()).add(first_word(f.get("Type", "")))
    types = {first_word(f.get("Type", "")) for f in evs.values()}
    if critical and all("behavior" in support.get(n, ()) for n in critical):
        strength = "strong"
    elif types & {"behavior", "interview", "source"}:
        strength = "limited"
    else:
        strength = "none"

    if hyps:
        a = fields(docs.get("research/validation.md", ""))
        if "Evidence strength" not in a:
            errs.append("research/validation.md: no Assessment (Evidence strength, Ready for "
                        "significant investment, Recommendation)")
        else:
            if first_word(a["Evidence strength"]) != strength:
                errs.append(f"research/validation.md: Evidence strength {first_word(a['Evidence strength'])!r}, "
                            f"the evidence entries support {strength!r}")
            ready = first_word(a.get("Ready for significant investment", ""))
            if ready not in {"yes", "no"}:
                errs.append("research/validation.md: Ready for significant investment is not yes or no")
            elif ready == "yes" and strength != "strong":
                errs.append("research/validation.md: Ready for significant investment is yes "
                            f"and the evidence is {strength!r}, not strong")
            if not a.get("Recommendation"):
                errs.append("research/validation.md: Assessment has no Recommendation")

    readme = docs.get("README.md")
    linkable = [n for n in docs if n.startswith(("product/", "research/"))]
    if linkable and readme is None:
        errs.append("README.md: missing; it links each document")
    for n in linkable:
        if readme is not None and n not in readme:
            errs.append(f"README.md: does not link {n}")

    return p1(repo, docs), strength, errs


def primary_heading(rest):
    return "(primary" in rest.lower() and "former primary" not in rest.lower()


def legacy(repo):
    """Legacy or adopted sources that cover the problem, users or PRD."""
    other = [p for p in (".shipit/product/prd.md",) if (repo / p).exists()]
    config = repo / ".kickoff/config.json"
    if config.exists():
        sources = json.loads(config.read_text(encoding="utf-8")).get("sources", [])
        other += [s["path"] for s in sources if s.get("covers") in {"vision", "users", "prd"}]
    return other


def p1(repo, docs):
    vision, users = docs.get("product/vision.md", ""), docs.get("product/users.md", "")
    missing = []
    # The primary problem is the text before `Today:` in its section, or the **Primary.** paragraph.
    today = re.search(r"^Today:[ \t]*(\S.*)$", vision, re.M)
    primary = re.search(r"^\*\*Primary\.\*\*\s*(.+(?:\n(?!Today:).+)*)", vision, re.M) or (
        today and re.search(r"(?:^|\n)#[^\n]*\n((?:(?!#)[^\n]*\n)*?)Today:", vision[:today.end()]))
    if not today:
        missing.append("today's alternative (Today: in product/vision.md)")
    elif UNRESOLVED.search(today.group(1)):
        missing.append("a confirmed alternative (Today: in product/vision.md is TBD, TODO or (proposed))")
    if not primary or not primary.group(1).strip():
        missing.append("the primary problem (product/vision.md, before Today:)")
    elif not re.search(r"\b(HYP|EV)\d+", primary.group(1)):
        missing.append("an EV or HYP reference for the primary problem")
    elif UNRESOLVED.search(primary.group(1)):
        missing.append("a confirmed primary problem (product/vision.md has it TBD, TODO or (proposed))")
    seg = [e for e in entries(users) if e[0] == "SEG" and primary_heading(e[2])]
    if not seg:
        missing.append("a primary segment (## SEG<n>. … (primary) in product/users.md)")
    elif any("(proposed)" in e[2] for e in seg):
        missing.append("a confirmed primary segment (product/users.md has it (proposed))")
    # A conflict mark anywhere in the problem's section or the primary segment's entry keeps P1 open.
    conflict = re.compile(r"(?:\(|;)\s*conflict:")
    if any(m and conflict.search(section_at(vision, m.start(1))) for m in (primary, today)):
        missing.append("a resolved conflict in the problem section of product/vision.md")
    if any(conflict.search(e[2] + e[3]) for e in seg):
        missing.append("a resolved conflict on the primary segment (product/users.md)")

    other = legacy(repo)
    if missing:
        line = "P1: missing — " + "; ".join(missing)
        if other:
            line += f" (from .kickoff/ alone; also judge {', '.join(other)} per workflow-states.md P1)"
        return line
    # Open questions are the only tables in these files; skip header and separator rows.
    questions = [l for text in (vision, users)
                 for l in [l for l in text.splitlines() if l.startswith("|")][2:]]
    if not questions:
        return "P1: met"
    return ("P1: met, unless one of these open questions is about the primary problem, "
            "the primary segment or today's alternative:\n" + "\n".join("  " + q for q in questions))


def main(argv):
    deep = "--deep" in argv
    args = [a for a in argv if a != "--deep"]
    repo = Path(args[0] if args else ".").resolve()
    line, strength, errs = check(repo, deep)
    print(line)
    print(f"Evidence strength supported by the entries: {strength}")
    print(f"Errors: {len(errs)}")
    for e in errs:
        print("- " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
