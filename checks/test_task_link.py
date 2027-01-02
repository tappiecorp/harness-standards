#!/usr/bin/env python3
"""Draft tasks that do and don't overlap open ones, with a stand-in for GitHub, and check what task_link.py answers."""
import os, pathlib, re, sys
from urllib.parse import parse_qs, urlsplit

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import one_task, task_link

os.environ["GITHUB_REPOSITORY"] = "o/r"
one_task.owner = lambda base: "boss"
one_task.required_checks = lambda base: {"One task"}
DRAFT = {"title": "Write it & more", "wanted": "A standard.", "why": "None exists.", "done": "- It reads well. review\n- It passes. check: One task",
         "idea": "L-0007", "files": "standards/retrieval.md\nREADME.md"}
total = bad = 0


def task(number, title, idea="none", files="x.md"):
    return {"number": number, "title": title, "body": f"### Idea\n\n{idea}\n\n### Files it will change\n\n{files}"}


def case(what, code, says, tasks=(), **change):
    global total, bad
    one_task.open_tasks = lambda boss: list(tasks)
    draft = {k: v for k, v in {**DRAFT, **change}.items() if v is not None}
    got, lines = task_link.main(draft)
    links = [x for x in lines if x.startswith("https://")]
    ok = got == code and any(says in x for x in lines) and len(links) == (code == 0)
    if ok and links:
        ok = {k: v[0] for k, v in parse_qs(urlsplit(links[0]).query).items()} == {"template": "task.yml", **draft}
    total, bad = total + 1, bad + (not ok)
    print("ok  " if ok else "BAD ", what, "" if ok else f"-> {got} {lines}")


case("no open tasks", 0, "No overlap found with the 0 open tasks")
case("nothing in common", 0, "No overlap found with the 1 open tasks", [task(1, "Other", "L-0008")])
case("the same idea", 1, "use open task #1", [task(1, "Other", "L-0007")])
case("the same idea in a blank task's title", 1, "use open task #1", [{"number": 1, "title": "Review L-0007", "body": None}])
case("a shared file", 0, "#1 (Other) also changes README.md", [task(1, "Other", files="README.md")])
case("the same idea and a shared file elsewhere", 1, "use open task #2", [task(1, "A", files="README.md"), task(2, "B", "L-0007")])
case("a blank task without an idea", 0, "only an idea number could match: #1", [{"number": 1, "title": "Tidy", "body": None}])
case("an open task with an unreadable file list", 0, "aren't plain paths, so a shared file could be missed: #1", [task(1, "Other", files="README.md, x.md")])
case("an open task with a second file list", 0, "a shared file could be missed: #1", [task(1, "Other", files="x.md\n\n### Files it will change\n\nREADME.md")])
case("out of scope is passed on", 0, "No overlap", **{"out-of-scope": "Building it."})
case("the files are missing", 1, 'nothing under "Files it will change"', files=None)
case("a result has no mark", 1, 'must end with "review"', done="- It reads well.")
case("a field that the form doesn't have", 1, "wrong: ['owner']", owner="me")
case("no title", 1, "needs a title", title=None)
form = (HERE.parent / ".github/ISSUE_TEMPLATE/task.yml").read_text()
total += 1
if dict(zip(re.findall(r"^    id: (.+)$", form, re.M), re.findall(r"^      label: (.+)$", form, re.M))) != task_link.LABELS:
    bad += 1
    print("BAD  the form's fields differ from the ones in task_link.py")
print(f"{total} cases, {bad} wrong")
sys.exit(1 if bad else 0)
