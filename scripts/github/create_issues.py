#!/usr/bin/env python3
"""
Create GitHub labels, milestones, epics and issues from docs/roadmap.md.

docs/roadmap.md is the source of truth. This script is idempotent: it skips any issue whose
"[ID]" title prefix already exists, so you can re-run it with a wider scope later.

Usage:
  python3 scripts/github/create_issues.py --scope sprint1 --dry-run
  python3 scripts/github/create_issues.py --scope sprint1
  python3 scripts/github/create_issues.py --scope all

Scopes:
  labels        labels only
  milestones    milestones only
  epics         labels + milestones + epic issues
  sprint1       epics + the issues listed in roadmap §5 "Sprint 1 starting issues"
  milestone:M1  epics + every issue in that milestone
  all           epics + every issue

Requires the GitHub CLI (`gh`) authenticated with write access to the repo.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROADMAP = ROOT / "docs" / "roadmap.md"
DEFAULT_REPO = "aisafetycmuafrica/safety_pulse"
BLOB = "https://github.com/{repo}/blob/main/{path}"

# Issues in epics that span several milestones, mapped to the milestone they belong to.
# Anything not listed uses the epic's first milestone.
MILESTONE_OVERRIDES = {
    **{i: "M0" for i in ["E2-1", "E2-2", "E2-3", "E2-4", "E2-8", "E2-12"]},
    **{f"E6-{n}": "M0" for n in range(1, 6)},
    **{f"E6-{n}": "M1" for n in range(6, 14)},
    **{f"E10-{n}": "M1" for n in range(1, 5)},
    **{f"E10-{n}": "M4" for n in range(5, 8)},
}

AREA_DOCS = {
    "api": ["docs/rest-api.md", "docs/data-model/README.md", "docs/architecture.md"],
    "web": ["docs/frontend-design/DESIGN.md", "docs/rest-api.md"],
    "worker": ["docs/architecture.md", "docs/diagrams/DIAGRAMS.md"],
    "ai": ["docs/architecture.md", "docs/diagrams/DIAGRAMS.md"],
    "infra": ["docs/architecture.md"],
    "content": ["docs/requirements.md"],
    "docs": ["docs/README.md"],
}

LABEL_COLORS = {
    "type:feature": "1D76DB", "type:task": "5319E7", "type:bug": "D73A4A", "type:docs": "0075CA",
    "type:spike": "FBCA04", "epic": "3E4B9E", "good first issue": "7057FF",
    "P0": "B60205", "P1": "D93F0B", "P2": "FBCA04",
    "size:S": "C2E0C6", "size:M": "91CA55", "size:L": "0E8A16",
}
AREA_COLOR = "0E7C66"
EPIC_COLOR = "BFD4F2"


@dataclass
class Milestone:
    key: str
    title: str
    weeks: tuple[int, int]
    goal: str


@dataclass
class Issue:
    id: str
    title: str
    area: str
    size: str
    priority: str
    req: str
    deps: str
    epic: str


@dataclass
class Epic:
    id: str
    name: str
    ws: str
    milestones: list[str]
    anchor: str
    issues: list[Issue] = field(default_factory=list)


# ── Parsing ─────────────────────────────────────────────────────────────────
def section(text: str, heading_re: str) -> str:
    m = re.search(heading_re + r".*?\n(.*?)(?=\n## |\Z)", text, re.S)
    if not m:
        sys.exit(f"roadmap.md: section {heading_re!r} not found")
    return m.group(1)


def table_rows(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s\-|:]+\|$", line):
            continue
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows[1:]  # drop header


def strip_md(s: str) -> str:
    return re.sub(r"\*\*|`", "", s).strip()


def github_anchor(heading: str) -> str:
    a = heading.strip().lower()
    a = re.sub(r"[^\w\- ]", "", a)
    return a.replace(" ", "-")


def parse_roadmap(text: str):
    milestones = []
    for r in table_rows(section(text, r"## 2\. Milestones")):
        name = strip_md(r[0])  # "M0 · Foundations"
        key = name.split()[0]
        w = [int(x) for x in re.findall(r"\d+", r[1])]
        milestones.append(Milestone(key, name, (w[0], w[-1]), strip_md(r[2])))

    epics: list[Epic] = []
    body = section(text, r"## 4\. Epics and issues")
    for m in re.finditer(r"^### (E\d+) · (.+?) \((.+?)\) · (M\d(?:–M\d)?)\s*$(.*?)(?=^### |\Z)", body, re.S | re.M):
        eid, name, ws, mrange, block = m.groups()
        ms = re.findall(r"M\d", mrange)
        if len(ms) == 2:
            ms = [f"M{i}" for i in range(int(ms[0][1]), int(ms[1][1]) + 1)]
        heading = f"{eid} · {name} ({ws}) · {mrange}"
        epic = Epic(eid, name, ws, ms, github_anchor(heading))
        for r in table_rows(block):
            epic.issues.append(Issue(r[0], r[1], r[2], r[3], r[4], r[5], r[6], eid))
        epics.append(epic)

    sprint1_block = section(text, r"## 5\. Suggested initial assignment")
    sprint1 = []
    for r in table_rows(sprint1_block):
        sprint1 += re.findall(r"E\d+-\d+", re.sub(r"\(.*?\)", "", r[2]))  # ignore "(after E2-1)" notes
    dod = section(text, r"## 6\. Definition of done").strip()
    return milestones, epics, list(dict.fromkeys(sprint1)), dod


# ── GitHub helpers ──────────────────────────────────────────────────────────
class GH:
    def __init__(self, repo: str, dry: bool):
        self.repo, self.dry = repo, dry

    def run(self, args: list[str], write: bool = True) -> str:
        if write and self.dry:
            return ""
        p = subprocess.run(["gh", *args], capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit(f"gh {' '.join(args[:3])} failed:\n{p.stderr}")
        return p.stdout

    def labels(self) -> set[str]:
        out = self.run(["label", "list", "-R", self.repo, "--limit", "500", "--json", "name"], write=False)
        return {x["name"] for x in json.loads(out or "[]")}

    def milestones(self) -> dict[str, int]:
        out = self.run(["api", f"repos/{self.repo}/milestones?state=all&per_page=100"], write=False)
        return {m["title"]: m["number"] for m in json.loads(out or "[]")}

    def issues(self) -> dict[str, dict]:
        out = self.run(["issue", "list", "-R", self.repo, "--state", "all", "--limit", "1000",
                        "--json", "number,title,url,body"], write=False)
        found = {}
        for i in json.loads(out or "[]"):
            m = re.match(r"^\[(E\d+(?:-\d+)?)\]", i["title"])
            if m:
                found[m.group(1)] = i
        return found


# ── Body builders ───────────────────────────────────────────────────────────
def doc_link(repo: str, path: str, anchor: str = "") -> str:
    return BLOB.format(repo=repo, path=path) + (f"#{anchor}" if anchor else "")


def req_links(repo: str, req: str) -> str:
    if not req:
        return "n/a"
    return f"{req} ([requirements](%s))" % doc_link(repo, "docs/requirements.md")


def epic_body(repo: str, e: Epic, existing: dict[str, dict]) -> str:
    lines = [
        f"**Workstream:** {e.ws} · **Milestones:** {', '.join(e.milestones)}",
        "",
        f"Source of truth: [roadmap.md › {e.id}]({doc_link(repo, 'docs/roadmap.md', e.anchor)})",
        "",
        "### Issues",
        "",
    ]
    for i in e.issues:
        ref = f"#{existing[i.id]['number']}" if i.id in existing else "_(not created yet)_"
        lines.append(f"- [ ] **{i.id}** {i.title} {ref}")
    lines += ["", "_Generated by `scripts/github/create_issues.py`. Re-run the script after editing the roadmap._"]
    return "\n".join(lines)


def issue_body(repo: str, i: Issue, epic_num: int | None, existing: dict[str, dict], dod: str) -> str:
    deps = re.findall(r"E\d+-\d+|E\d+-\*|M\d", i.deps)
    dep_txt = ", ".join(f"#{existing[d]['number']} ({d})" if d in existing else d for d in deps) or "none"
    docs = " · ".join(f"[{Path(p).name}]({doc_link(repo, p)})" for p in AREA_DOCS.get(i.area, []))
    return "\n".join([
        f"**Parent epic:** {'#' + str(epic_num) if epic_num else i.epic}",
        f"**Requirement:** {req_links(repo, i.req)}",
        f"**Depends on:** {dep_txt}",
        f"**Area:** `{i.area}` · **Size:** `{i.size}` · **Priority:** `{i.priority}`",
        "",
        "### Task",
        "",
        i.title,
        "",
        "### References",
        "",
        docs or "-",
        "",
        "### Definition of done",
        "",
        dod,
    ])


def issue_type(i: Issue) -> str:
    if "spike" in i.title.lower() or "benchmark" in i.title.lower():
        return "type:spike"
    if i.area == "docs":
        return "type:docs"
    if i.area in {"infra", "content"}:
        return "type:task"
    return "type:feature"


# ── Main ────────────────────────────────────────────────────────────────────
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", default="sprint1")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--start", default="2026-11-30", help="Monday of week 1 (YYYY-MM-DD)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    milestones, epics, sprint1, dod = parse_roadmap(ROADMAP.read_text())
    ms_by_key = {m.key: m for m in milestones}
    all_issues = {i.id: i for e in epics for i in e.issues}
    gh = GH(a.repo, a.dry_run)
    tag = "[dry-run] " if a.dry_run else ""

    # Which task issues are in scope
    if a.scope in ("labels", "milestones", "epics"):
        wanted: list[str] = []
    elif a.scope == "sprint1":
        wanted = sprint1
    elif a.scope == "all":
        wanted = list(all_issues)
    elif a.scope.startswith("milestone:"):
        k = a.scope.split(":", 1)[1]
        wanted = [iid for iid, i in all_issues.items() if milestone_for(i, epics) == k]
    else:
        sys.exit(f"unknown scope {a.scope}")
    unknown = [w for w in wanted if w not in all_issues]
    if unknown:
        sys.exit(f"roadmap §5 references unknown issues: {unknown}")

    # 1. Labels
    if a.scope != "milestones":
        have = gh.labels()
        areas = sorted({i.area for i in all_issues.values()})
        want = dict(LABEL_COLORS)
        want.update({f"area:{x}": AREA_COLOR for x in areas})
        want.update({f"epic:{e.id}": EPIC_COLOR for e in epics})
        desc = {f"epic:{e.id}": e.name[:100] for e in epics}
        n = 0
        for name, color in want.items():
            if name in have:
                continue
            gh.run(["label", "create", name, "-R", a.repo, "--color", color, "--description", desc.get(name, "")])
            n += 1
        print(f"{tag}labels: {n} created, {len(want) - n} already present")
        if a.scope == "labels":
            return

    # 2. Milestones
    start = dt.date.fromisoformat(a.start)
    have_ms = gh.milestones()
    n = 0
    for m in milestones:
        if m.title in have_ms:
            continue
        due = start + dt.timedelta(weeks=m.weeks[1] - 1, days=4)  # Friday of the last week
        gh.run(["api", f"repos/{a.repo}/milestones", "-f", f"title={m.title}", "-f", f"description={m.goal}",
                "-f", f"due_on={due.isoformat()}T23:59:00Z"])
        n += 1
    print(f"{tag}milestones: {n} created, {len(milestones) - n} already present")
    if a.scope == "milestones":
        return

    existing = gh.issues()

    # 3. Epic issues
    n = 0
    for e in epics:
        if e.id in existing:
            continue
        title = f"[{e.id}] {e.name}"
        url = gh.run(["issue", "create", "-R", a.repo, "--title", title, "--body", epic_body(a.repo, e, existing),
                      "--label", f"epic,epic:{e.id}", "--milestone", ms_by_key[e.milestones[0]].title]).strip()
        if url:
            existing[e.id] = {"number": int(url.rsplit("/", 1)[1]), "title": title, "url": url}
        print(f"{tag}  + {title}")
        n += 1
    print(f"{tag}epics: {n} created, {len(epics) - n} already present")

    # 4. Task issues (in roadmap order so dependencies usually exist first)
    order = [iid for iid in all_issues if iid in set(wanted)]
    n = 0
    for iid in order:
        if iid in existing:
            continue
        i = all_issues[iid]
        title = f"[{i.id}] {i.title}"
        labels = [issue_type(i), f"area:{i.area}", i.priority, f"size:{i.size}", f"epic:{i.epic}"]
        epic_num = existing.get(i.epic, {}).get("number")
        ms = ms_by_key[milestone_for(i, epics)].title
        url = gh.run(["issue", "create", "-R", a.repo, "--title", title,
                      "--body", issue_body(a.repo, i, epic_num, existing, dod),
                      "--label", ",".join(labels), "--milestone", ms]).strip()
        if url:
            existing[iid] = {"number": int(url.rsplit("/", 1)[1]), "title": title, "url": url}
        print(f"{tag}  + {title}  [{ms}; {', '.join(labels)}]")
        n += 1
    print(f"{tag}issues: {n} created, {len(order) - n} already present")

    # 5. Refresh epic task lists with links to the child issues
    if not a.dry_run:
        for e in epics:
            if e.id in existing:
                gh.run(["issue", "edit", str(existing[e.id]["number"]), "-R", a.repo,
                        "--body", epic_body(a.repo, e, existing)])
        print("epic task lists refreshed")


def milestone_for(i: Issue, epics: list[Epic]) -> str:
    if i.id in MILESTONE_OVERRIDES:
        return MILESTONE_OVERRIDES[i.id]
    epic = next(e for e in epics if e.id == i.epic)
    return epic.milestones[0]


if __name__ == "__main__":
    main()
