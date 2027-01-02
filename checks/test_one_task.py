#!/usr/bin/env python3
"""Break the one-task rule in every way we know, with a stand-in for gh, and check that one_task.py says no."""
import json, os, pathlib, subprocess, sys, tempfile

SCRIPT = pathlib.Path(__file__).resolve().parent / "one_task.py"
T = pathlib.Path(tempfile.mkdtemp())
R, BIN, API = T / "repo", T / "bin", T / "api.json"
BIN.mkdir()
(BIN / "gh").write_text(f"""#!{sys.executable}
import json, sys
print(json.dumps(json.load(open({str(API)!r}))[sys.argv[2]]))
""")
(BIN / "gh").chmod(0o755)
ENV = {**os.environ, "PATH": f"{BIN}:{os.environ['PATH']}", "GITHUB_REPOSITORY": "o/r", "PR": "5"}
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

bad = total = 0


def case(what, says, body="Task: #7", title="Set up accounts", edit=lambda: (R / "a.txt").write_text("x"), user="boss", state="open", renamed=(), others=(), **extra):
    """SAYS is part of the expected failure, or None when it must pass."""
    global bad, total
    git("checkout", "-q", "-B", "pr", "main")
    edit()
    git("add", "-A")
    git("commit", "-qm", "change", "--allow-empty")
    events = [{"id": i, "event": "renamed", "actor": who and {"login": who}} for i, who in enumerate(renamed)]
    pages = {f"repos/o/r/issues/7/events?per_page=100&page={n + 1}": events[n * 100:n * 100 + 100] for n in range(len(events) // 100 + 1)}
    task = {"number": 7, "title": title, "user": {"login": user}, "state": state, **extra}
    listed = [*others, *([task] if user == "boss" and state == "open" else [])]  # what GitHub's filters would return
    pages |= {f"repos/o/r/issues?state=open&creator=boss&per_page=100&page={n + 1}": listed[n * 100:n * 100 + 100]
              for n in range(len(listed) // 100 + 1)}
    API.write_text(json.dumps({"repos/o/r/pulls/5": {"body": body}, **pages, "repos/o/r/issues/7": task}))
    p = subprocess.run([sys.executable, "-I", SCRIPT, "main"], cwd=R, env=ENV, capture_output=True, text=True)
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
other = lambda number, title, **more: {"number": number, "title": title, **more}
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
print(f"{total} cases, {bad} wrong")
sys.exit(1 if bad else 0)
