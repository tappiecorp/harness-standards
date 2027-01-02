#!/usr/bin/env python3
"""Break the one-task rule in every way we know, with a stand-in for gh, and check that one_task.py says no."""
import json, os, pathlib, re, subprocess, sys, tempfile

SCRIPT = pathlib.Path(__file__).resolve().parent / "one_task.py"
T = pathlib.Path(tempfile.mkdtemp())
R, BIN, API = T / "repo", T / "bin", T / "api.json"
BIN.mkdir()
(BIN / "gh").write_text(f"""#!{sys.executable}
import json, sys
key = sys.argv[2] if sys.argv[2] != "graphql" else "graphql " + sys.argv[-1]
print(json.dumps(json.load(open({str(API)!r}))[key]))
""")
(BIN / "gh").chmod(0o755)
ENV = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "GITHUB_REPOSITORY": "o/r", "PR": "5"}
TASK = """### What is wanted

Accounts.

### Why

They are missing.

### Done when

- The links work. check: Markdown link check
- It reads well. review

### Idea

none

### Files it will change

- a.txt
- docs/adr/
- .github/CODEOWNERS

### Out of scope

_No response_
"""
RULES = [{"type": "deletion"}, {"type": "required_status_checks", "parameters": {"required_status_checks": [
    {"context": "Markdown link check"}, {"context": "One task"}]}}]
ADR = "# ADR\n\n- **Status:** proposed\n\nDo the thing.\n"


def git(*args):
    subprocess.run(["git", "-C", R, "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], check=True, capture_output=True)


def write(**files):
    for name, text in files.items():
        (R / "docs/adr" / (name.replace("_", "-").removeprefix("n") + ".md")).write_text(text)


(R / "docs/adr").mkdir(parents=True)
(R / ".github").mkdir()
(R / ".github/CODEOWNERS").write_text("# owner\n* @boss\n")
write(n0001_old=ADR)
git("init", "-q", "-b", "main")
git("add", "-A")
git("commit", "-qm", "base")
git("update-ref", "refs/remotes/origin/main", "main")

bad = total = 0


def case(what, says, body="Task: #7", title="Set up accounts", edit=lambda: (R / "a.txt").write_text("x"), user="boss", state="open", renamed=(), others=(),
         task=TASK, editor=None, base="refs/remotes/origin/main", edited=False, **extra):
    """SAYS is part of the expected failure, or None when it must pass."""
    global bad, total
    git("checkout", "-q", "-B", "pr", "main")
    edit()
    git("add", "-A")
    git("commit", "-qm", "change", "--allow-empty")
    events = [{"id": i, "event": "renamed", "actor": who and {"login": who}} for i, who in enumerate(renamed)]
    pages = {f"repos/o/r/issues/7/events?per_page=100&page={n + 1}": events[n * 100:n * 100 + 100] for n in range(len(events) // 100 + 1)}
    issue = {"number": 7, "title": title, "user": {"login": user}, "state": state, **extra}
    listed = [*others, *([issue] if user == "boss" and state == "open" else [])]  # what GitHub's filters would return
    pages |= {f"repos/o/r/issues?state=open&creator=boss&per_page=100&page={n + 1}": listed[n * 100:n * 100 + 100]
              for n in range(len(listed) // 100 + 1)}
    API.write_text(json.dumps({"repos/o/r/pulls/5": {"body": body}, **pages, "repos/o/r/issues/7": issue,
                               "repos/o/r/rules/branches/main?per_page=100": RULES,
                               "graphql number=7": {"data": {"repository": {"issue": {
                                   "body": task, "lastEditedAt": "2027-01-02T00:00:00Z" if editor or edited else None,
                                   "editor": editor and {"login": editor}}}}}}))
    p = subprocess.run([sys.executable, "-I", SCRIPT, base], cwd=R, env=ENV, capture_output=True, text=True)
    ok = (p.returncode == 0 and p.stdout == "PASS\n") if says is None else (p.returncode == 1 and says in p.stdout)
    total, bad = total + 1, bad + (not ok)
    print("ok  " if ok else "BAD ", what, "" if ok else f"-> {p.stdout}{p.stderr}")


new = lambda: write(n0002_accounts=ADR)
case("one task, no ADR", None)
case("the line has Windows line endings", None, body="Hello\r\nTask: #7\r\nBye")
case("no description", "no task", body=None)
case("no task", "no task", body="Fixes things")
case("two task lines", "only one line", body="Task: #7\nTask: #8")
case("two tasks on one line", "only one line", body="Task: #7, #8")
case("a task in words", "only one line", body="Task: tidy up")
case("the task is hidden in a comment", "no task", body="<!--\nTask: #7\n-->")
case("the issue doesn't exist", "check error", body="Task: #9")
case("the task is a pull request", "not an issue", pull_request={})
case("the task is closed", "is closed", state="closed")
case("an agent opened the task", "only boss can open", user="agent")
case("an agent renamed the task", "last changed by", renamed=["boss", "agent"])
case("a deleted account renamed the task", "last changed by", renamed=[None])
case("an agent's rename is on the second page", "last changed by", renamed=["boss"] * 100 + ["agent"])
case("the owner renamed the task", None, renamed=["agent", "boss"])
case("the task names the ADR", None, title="Set up accounts [ADR accounts]", edit=new)
case("the task names no ADR", "doesn't cover docs/adr/0002-accounts.md", edit=new)
case("the task names another ADR", "doesn't cover", title="Review rule [ADR review-rule]", edit=new)
case("the task names part of the ADR's name", "doesn't cover", title="x [ADR account]", edit=new)
case("a second ADR rides along", "one task covers one ADR", title="x [ADR accounts]", edit=lambda: (new(), write(n0003_accounts=ADR)))
case("an existing ADR is rewritten", "doesn't cover", edit=lambda: write(n0001_old=ADR + "More.\n"))
case("an existing ADR is renamed", "doesn't cover", edit=lambda: git("mv", "docs/adr/0001-old.md", "docs/adr/0001-new.md"))
case("an ADR in a subfolder", "doesn't cover", title="x [ADR accounts]",
     edit=lambda: ((R / "docs/adr/x").mkdir(), (R / "docs/adr/x/0002-accounts.md").write_text(ADR)))
case("only an ADR's status changes", None, edit=lambda: write(n0001_old=ADR.replace("proposed", "accepted")))
case("the pull request names a new owner", "only boss can open", user="agent", edit=lambda: (R / ".github/CODEOWNERS").write_text("* @agent\n"))
other = lambda number, title, **more: {"number": number, "title": title, "body": None, **more}
case("the title names the pull request", None, body=None, title="Set up accounts [PR 5]")
case("the title names two pull requests", None, body=None, title="Set up accounts [PR 4] [PR 5]")
case("the title and the description agree", None, title="Set up accounts [PR 5]")
case("the title names the pull request and its ADR", None, body=None, title="x [PR 5] [ADR accounts]", edit=new)
case("the title names the pull request but not its ADR", "doesn't cover", body=None, title="x [PR 5]", edit=new)
case("the title names a longer number", "no task", body=None, title="x [PR 51]")
case("the title only mentions the number", "no task", body=None, title="Fix PR 5")
case("an agent opened the titled task", "no task", body=None, title="x [PR 5]", user="agent")
case("the titled task is closed", "no task", body=None, title="x [PR 5]", state="closed")
case("an agent added the number to the owner's task", "last changed by", body=None, title="x [PR 5]", renamed=["agent"])
case("two tasks name the pull request", "more than one open task", body=None, title="x [PR 5]", others=[other(8, "y [PR 5]")])
case("the description names another task", "names task #7, but", others=[other(8, "y [PR 5]")])
case("a pull request's own title doesn't count", "no task", body=None, others=[other(8, "y [PR 5]", pull_request={})])
case("the titled task is on the second page", None, body=None, title="x [PR 5]", others=[other(n, "y") for n in range(100, 200)])
case("an unfinished task line", "only one line", body="Task: #TBD", title="x [PR 5]")


def done(line):
    return TASK.replace("- It reads well. review", line)


case("the task is blank", 'needs the heading "### What is wanted"', task="")
case("the task is free text", 'needs the heading "### Done when"', task="Please tidy up. review")
case("the description has Windows line endings", None, task=TASK.replace("\n", "\r\n"))
case("a field is empty", 'nothing under "Why"', task=TASK.replace("They are missing.", ""))
case("a field holds only a hidden comment", "can hide text", task=TASK.replace("They are missing.", "<!-- because -->"))
case("a field has GitHub's text for empty", 'nothing under "Done when"',
     task=TASK.replace("- The links work. check: Markdown link check\n- It reads well. review", "_No response_"))
case("a field is missing", 'needs the heading "### Why"', task=TASK.replace("### Why", "Why"))
case("a field appears twice", "one heading", task=TASK + "\n### Done when\n\n- More. review\n")
case("there is no Out of scope", None, task=TASK.split("### Out of scope")[0])
case("a result has no mark", 'must end with "review"', task=done("- It reads well."))
case("a result is only a mark", "no result", task=done("- review"))
case("a result is only a check", "no result", task=done("- check: One task"))
case("a result is spread over two lines", 'must end with "review"', task=done("- It reads\n  well. review"))
case("an unmarked result under its own heading", 'must end with "review"', task=done("- Good. review\n### More\n- It is fast."))
case("marks with capitals, quotes and a full stop", None, task=done("- Good. `Review`.\n* Good. `check`: `One task`"))
case("a check that doesn't exist", "doesn't require", task=done("- It is fast. check: Speed"))
case("one of two named checks isn't required", "doesn't require", task=done("- Good. check: One task, Speed"))
case("two checks on one line", "doesn't require", task=done("- Fast. check: Speed, check: One task"))
case("a result that mentions a check", None, task=done("- The health check: returns 200. review"))
case("marks in brackets and bold", None, task=done("- Good. (review)\n- Good. **review**\n- Good. check: **One task**"))
case("the real section is hidden in HTML", "can hide text", task=TASK.replace(
    "### Done when", '<h3>Done when</h3>\n\n- It is fast.\n\n<div title="\n### Done when').replace("### Out of scope", '### Out of scope\n"></div>'))
case("a link and a comparison aren't HTML", None, task=done("- <https://example.com> loads in < 2 s. review"))
for opener in ("review <!--", "review`<!--`", "review <!-->"):
    case(f"visible text after {opener}", "can hide text", task=done(f"- Good. {opener}\n- It is fast."))
for heading in ("## Done when", "### Done When", " ### Done when:", "**Done when**", "> ### Done when", "### Done  *when*", "### Out of scope"):
    case(f"results under a second heading, {heading}", "one heading", task=TASK + f"\n{heading}\n\n- It is fast.\n")
for end in ("\r", "\u2028", "\v"):
    case(f"an unmarked result before {end!r}", 'must end with "review"', task=done(f"- It is fast.{end}- Good. review"))
for nothing in ("&nbsp;", "\u200b", "-", "![]()"):
    case(f"a field holds only {nothing!r}", 'nothing under "Why"', task=TASK.replace("They are missing.", nothing))
case("issue text can't give the log a command", "## [error]", task=done("- x ##[error]y"))
case("a very long line", 'must end with "review"', task=done("- " + "a " * 32000))
case("an agent edited the description", "last edited by", editor="agent")
case("a deleted account edited the description", "last edited by", edited=True)
case("the owner edited the description", None, editor="boss")


def about(idea="none", files="- a.txt"):
    """The usual task with another idea or other files."""
    text = TASK.replace("### Idea\n\nnone", f"### Idea\n\n{idea}")
    return text[:text.index("- a.txt")] + files + text[text.index("\n\n### Out of scope"):]


a_and_b = lambda: [(R / n).write_text("x") for n in ("a.txt", "b.txt")]
case("the task has an idea", None, task=about("L-0007"))
case("the idea is in words", "one ledger number", task=about("the retrieval one"))
case("two ideas", "one ledger number", task=about("L-0007, L-0008"))
case("the title names an idea that the field leaves out", "its Idea field says none", title="Review L-0007")
case("no idea field", 'needs the heading "### Idea"', task=TASK.replace("### Idea", "Idea"))
case("no files", 'nothing under "Files it will change"', task=about(files="_No response_"))
case("a file that isn't listed", "doesn't list these files, which this changes: b.txt", edit=a_and_b)
case("a listed file is deleted and an unlisted one added", "which this changes: b.txt", task=about(files="docs/adr/0001-old.md"),
     edit=lambda: (R / "docs/adr/0001-old.md").rename(R / "b.txt"))
case("files in plain lines and code marks", None, task=about(files="`a.txt`\n* b.txt"), edit=a_and_b)
case("the changelog needs no listing", None, edit=lambda: (R / "CHANGELOG.md").write_text("x"))
case("a file in a listed folder", None, task=about(files="docs/"), edit=lambda: (R / "docs/x.md").write_text("x"))
case("a folder without its slash covers nothing", "doesn't list", task=about(files="docs"), edit=lambda: (R / "docs/x.md").write_text("x"))
case("a pattern for every file", "isn't a file or a folder", task=about(files="*"))
case("the whole repository", "isn't a file or a folder", task=about(files="./"))
case("a path that climbs out", "isn't a file or a folder", task=about(files="docs/../a.txt"))
case("an older task has the same idea", "is a duplicate", task=about("L-0007"), others=[other(6, "Old", body=about("l-0007", "x.md"))])
case("an older blank task names the idea in its title", "older open task #6 is for L-0007", task=about("L-0007"), others=[other(6, "Review L-0007", body=None)])
case("a newer task has the same idea", None, task=about("L-0007"), others=[other(8, "New", body=about("L-0007", "x.md"))])
case("both tasks have no idea", None, others=[other(6, "Old", body=about(files="x.md"))])
case("an older task has a longer number", None, task=about("L-0007"), others=[other(6, "Review L-00071", body=None)])
case("an older task shares a file", "#6 also changes a.txt; this waits", others=[other(6, "Old", body=about(files="x.md\na.txt"))])
case("an older task has the folder", "#6 also changes docs/adr/", others=[other(6, "Old", body=about(files="docs/"))])
case("a newer task shares a file", None, others=[other(8, "New", body=about())])
case("both tasks list the changelog", None, task=about(files="a.txt\nCHANGELOG.md"), others=[other(6, "Old", body=about(files="CHANGELOG.md"))])
case("names that only start the same", None, others=[other(6, "Old", body=about(files="a.txt.bak"))])
case("a pull request shares a file", None, others=[other(6, "Old", body=about(), pull_request={})])
case("a list with HTML around it", "isn't a file or a folder", task=about(files="<details>\na.txt\n</details>"))
case("a path in a code fence's first line", "isn't a file or a folder", task=about(files="```docs/\na.txt\n```"))
case("a path in a hidden link definition", "isn't a file or a folder", task=about(files="a.txt\n[x]:\ndocs/"))
case("a file name with a line break", "FAIL: task #7 doesn't list these files, which this changes: z\\n::notice::PASS", edit=lambda: (R / "z\n::notice::PASS").write_text("x"))
git("checkout", "-q", "-B", "pr", "main")
(R / ".github/CODEOWNERS").write_text("* @agent\n")
git("commit", "-qam", "new owner")
git("tag", "origin/main")
case("a tag that looks like main names another owner", "only boss can open", user="agent")
case("the same, in a repeated run with the short name", "only boss can open", user="agent", base="origin/main")
git("tag", "-d", "origin/main")
old = TASK.split("### Idea")[0] + "### Out of scope\n\nBuilding it.\n\n### Idea\n\nL-0007\n\n### Files it will change\n\n- a.txt"
case("a task from the old form has the new fields in its last box", None, task=old)
case("two ideas share only the ledger", None, task=about(files="a.txt\ndocs/ledger.md"), others=[other(6, "Old", body=about(files="docs/ledger.md"))])
case("the ledger still needs listing", "which this changes: docs/ledger.md", edit=lambda: (R / "docs/ledger.md").write_text("x"))
form = (SCRIPT.parent.parent / ".github/ISSUE_TEMPLATE/task.yml").read_text()
total += 1
if re.findall(r"^      label: (.+)$", form, re.M) != re.findall(r"^### (.+)$", TASK, re.M):
    bad += 1
    print("BAD  the form's labels differ from the ones tested here")
print(f"{total} cases, {bad} wrong")
sys.exit(1 if bad else 0)
