#!/usr/bin/env python3
"""Run the One task check again on every open pull request, because an issue has changed.

python3 -I recheck_tasks.py    with GITHUB_REPOSITORY and GH_TOKEN set

It reads nothing that people wrote: no titles, no descriptions. It can't pass a check, only ask for a new answer.
GitHub keeps the same commit for a repeated run, but one-task.yml always takes its script from the newest main.
Exit 0: every check was started again. Exit 1: at least one wasn't.
"""
import json, os, subprocess, sys, time

WAIT = 10  # seconds between looks at a check that is still running


def api(path, *args):
    p = subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}", *args],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip())
    return json.loads(p.stdout or "null")


def open_pulls():
    found, page = [], 1
    while True:
        more = api(f"pulls?state=open&per_page=100&page={page}")
        found += [(p["number"], p["head"]["sha"]) for p in more]
        if len(more) < 100:
            return found
        page += 1


def recheck(sha):
    """Start the newest run again. One that is still going may have read the old issue, so wait for it to end."""
    runs = api(f"actions/workflows/one-task.yml/runs?event=pull_request_target&head_sha={sha}&per_page=100")["workflow_runs"]
    if not runs:
        raise RuntimeError("the check has never run on its latest commit")
    run = max(runs, key=lambda r: r["id"])
    while run["status"] != "completed":  # the workflow's time limit ends this
        time.sleep(WAIT)
        run = api(f"actions/runs/{run['id']}")
    api(f"actions/runs/{run['id']}/rerun", "-X", "POST")


if __name__ == "__main__":
    failed = False
    for number, sha in open_pulls():
        try:
            recheck(sha)
            print(f"#{number}: started again")
        except Exception as e:  # go on with the others
            failed = True
            print(f"#{number}: FAIL: {e}")
    sys.exit(1 if failed else 0)
