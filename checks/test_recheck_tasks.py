#!/usr/bin/env python3
"""Check, with a stand-in for gh, that recheck_tasks.py starts the right runs again and says so when it can't."""
import json, os, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
T = pathlib.Path(tempfile.mkdtemp())
API, LOG = T / "api.json", T / "log"
(T / "gh").write_text(f"""#!{sys.executable}
import json, sys
path, post = sys.argv[2], sys.argv[3:] == ["-X", "POST"]
if post:
    open({str(LOG)!r}, "a").write(path + "\\n")
answers = json.load(open({str(API)!r}))
if path not in answers:
    sys.exit("gh: refused")
if answers[path] is not None:
    print(json.dumps(answers[path]))
""")
(T / "gh").chmod(0o755)
ENV = {**os.environ, "PATH": f"{T}:{os.environ['PATH']}", "GITHUB_REPOSITORY": "o/r"}
script = T / "recheck_tasks.py"
script.write_text((HERE / "recheck_tasks.py").read_text().replace("WAIT = 10", "WAIT = 0"))
bad = total = 0


def check(what, ok, detail=""):
    global bad, total
    total, bad = total + 1, bad + (not ok)
    print("ok  " if ok else "BAD ", what, "" if ok else f"-> {detail}")


def case(what, pulls, runs, started, code=0, refuse=(), **later):
    """PULLS: number -> commit. RUNS: commit -> [(id, status)]. STARTED: the run ids that must be started again."""
    listed = [{"number": n, "head": {"sha": sha}} for n, sha in pulls.items()]
    answers = {f"repos/o/r/pulls?state=open&per_page=100&page={n + 1}": listed[n * 100:n * 100 + 100] for n in range(len(listed) // 100 + 1)}
    for sha, found in runs.items():
        answers[f"repos/o/r/actions/workflows/one-task.yml/runs?event=pull_request_target&head_sha={sha}&per_page=100"] = {
            "workflow_runs": [{"id": i, "status": status} for i, status in found]}
        for i, _ in found:
            answers[f"repos/o/r/actions/runs/{i}"] = {"id": i, "status": "completed"}
            if i not in refuse:
                answers[f"repos/o/r/actions/runs/{i}/rerun"] = None
    API.write_text(json.dumps(answers))
    LOG.write_text("")
    p = subprocess.run([sys.executable, "-I", script], env=ENV, capture_output=True, text=True)
    got = [int(x) for x in re.findall(r"runs/(\d+)/rerun", LOG.read_text())]
    check(what, p.returncode == code and got == started, f"{p.returncode} {got} {p.stdout}{p.stderr}")


done = "completed"
case("no open pull requests", {}, {}, [])
case("one pull request", {5: "a"}, {"a": [(1, done)]}, [1])
case("only the newest run of a commit", {5: "a"}, {"a": [(1, done), (3, done), (2, done)]}, [3])
case("a run that is still going is started again after it ends", {5: "a"}, {"a": [(1, "in_progress")]}, [1])
case("every open pull request", {5: "a", 6: "b"}, {"a": [(1, done)], "b": [(2, done)]}, [1, 2])
case("more than one page", {n: f"s{n}" for n in range(1, 102)}, {f"s{n}": [(n, done)] for n in range(1, 102)}, list(range(1, 102)))
case("the check never ran", {5: "a"}, {"a": []}, [], code=1)
case("GitHub refuses one, and the other still starts", {5: "a", 6: "b"}, {"a": [(1, done)], "b": [(2, done)]}, [1, 2], code=1, refuse=[1])

flow = (HERE.parent / ".github/workflows/recheck-tasks.yml").read_text()
owner = re.findall(r"^\*[ \t]+@([\w-]+)[ \t]*$", (HERE.parent / ".github/CODEOWNERS").read_text(), re.M)
check("the workflow acts only on issues of the owner in CODEOWNERS", re.findall(r"^    if: (.*)$", flow, re.M) ==
      [f"github.event.issue.user.login == '{o}'" for o in owner] and len(owner) == 1, owner)
check("the workflow puts no event text in its commands", set(re.findall(r"github\.event[\w.]*", flow.split("steps:")[1])) ==
      {"github.event.repository.default_branch"}, flow)
print(f"{total} cases, {bad} wrong")
sys.exit(1 if bad else 0)
